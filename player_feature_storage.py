
import json
import uuid

from datetime import datetime, timezone
from pathlib import Path
from player_feature_source_manifest import (
    record_source_fingerprint,
)
import duckdb
import pandas as pd

from player_feature_storage_config import (
    DEFAULT_DB_PATH,
    STORAGE_SCHEMA_VERSION,
    STORAGE_KEYS,
    SUPPORTING_TABLES,
    MANIFEST_TABLE,
    build_storage_column_map,
    get_storage_table_names,
)


def quote_identifier(value):
    return '"' + str(value).replace('"', '""') + '"'


def table_exists(connection, table):
    return connection.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_schema = 'main'
          AND table_name = ?
        """,
        [table],
    ).fetchall()[0][0] > 0


def prepare_storage_frames(datasets):
    """Prepare and validate all storage partitions."""

    features = datasets["candidate_features"]
    registry = datasets["feature_registry"]
    availability = datasets["availability"]

    keys = list(STORAGE_KEYS)

    if features.empty:
        raise ValueError("Empty candidate dataset")

    if registry["column_name"].duplicated().any():
        raise ValueError("Duplicate registry columns")

    for column in [
        "approved_for_pregame",
        "approved_for_model_training",
    ]:
        if not registry[column].eq(False).fillna(False).all():
            raise ValueError(
                f"Unexpected feature approval: {column}"
            )

    for column in [
        "pregame_feature_eligible",
        "model_training_eligible",
    ]:
        if not availability[column].eq(False).fillna(False).all():
            raise ValueError(
                f"Unexpected eligibility: {column}"
            )

    if not availability["availability_status"].eq(
        "historical_research_only"
    ).fillna(False).all():
        raise ValueError("Invalid availability status")

    frames = {}

    column_map = build_storage_column_map()

    expected_features = {
        column
        for columns in column_map.values()
        for column in columns
        if column not in keys
    }

    if set(features.columns) - set(keys) != expected_features:
        raise ValueError("Candidate feature schema mismatch")

    for table, columns in column_map.items():
        frames[table] = features[columns]

    for partition, table in SUPPORTING_TABLES.items():
        frames[table] = datasets[partition]

    reference_keys = features[keys]

    for table, frame in frames.items():

        if frame.columns.duplicated().any():
            raise ValueError(
                f"Duplicate columns: {table}"
            )

        if table == SUPPORTING_TABLES["feature_registry"]:
            continue

        if frame[keys].isna().any().any():
            raise ValueError(
                f"Missing storage identifiers: {table}"
            )

        if frame.duplicated(keys).any():
            raise ValueError(
                f"Duplicate storage records: {table}"
            )

        if not frame[keys].equals(reference_keys):
            raise ValueError(
                f"Storage key alignment failed: {table}"
            )

    return frames


def create_manifest_table(connection):
    connection.execute(f"""
        CREATE TABLE IF NOT EXISTS
        {quote_identifier(MANIFEST_TABLE)} (
            build_id VARCHAR PRIMARY KEY,
            season INTEGER NOT NULL,
            created_at_utc VARCHAR NOT NULL,
            storage_schema_version VARCHAR NOT NULL,
            player_records BIGINT NOT NULL,
            candidate_features INTEGER NOT NULL,
            table_counts_json VARCHAR NOT NULL,
            storage_mode VARCHAR NOT NULL,
            pregame_feature_eligible BOOLEAN NOT NULL,
            model_training_eligible BOOLEAN NOT NULL,
            source_lineage_verified BOOLEAN NOT NULL
        )
    """)


def create_or_validate_table(
    connection,
    table,
    frame,
    primary_keys,
):
    """Create a new table or verify its existing schema."""

    table_sql = quote_identifier(table)

    connection.register(
        "_player_storage_input",
        frame,
    )

    try:
        incoming = connection.execute("""
            DESCRIBE
            SELECT * FROM _player_storage_input
        """).fetchall()

        incoming_schema = [
            (row[0], row[1])
            for row in incoming
        ]

        if table_exists(connection, table):

            existing = connection.execute(
                f"DESCRIBE {table_sql}"
            ).fetchall()

            existing_schema = [
                (row[0], row[1])
                for row in existing
            ]

            if existing_schema != incoming_schema:
                raise ValueError(
                    f"Existing schema mismatch: {table}"
                )

        else:

            definitions = [
                f"{quote_identifier(name)} {dtype}"
                for name, dtype in incoming_schema
            ]

            key_sql = ", ".join(
                quote_identifier(key)
                for key in primary_keys
            )

            definitions.append(
                f"PRIMARY KEY ({key_sql})"
            )

            connection.execute(
                f"CREATE TABLE {table_sql} "
                f"({', '.join(definitions)})"
            )

    finally:
        connection.unregister(
            "_player_storage_input"
        )


def insert_frame(connection, table, frame):

    connection.register(
        "_player_storage_input",
        frame,
    )

    try:
        connection.execute(f"""
            INSERT INTO {quote_identifier(table)}
            BY NAME
            SELECT *
            FROM _player_storage_input
        """)

    finally:
        connection.unregister(
            "_player_storage_input"
        )


def write_player_feature_season(
    datasets,
    season,
    database_path=DEFAULT_DB_PATH,
    *,
    allow_write=False,
    replace_existing=False,
    source_fingerprint=None,
):
    """Persist one season in a single transaction."""

    if not allow_write:
        raise PermissionError(
            "Explicit database write approval required"
        )

    database_path = Path(database_path)

    if not database_path.is_file():
        raise FileNotFoundError(database_path)

    season = int(season)

    frames = prepare_storage_frames(datasets)

    features = datasets["candidate_features"]

    if set(features["season"].unique()) != {season}:
        raise ValueError(
            "Storage input must contain exactly "
            "the requested season"
        )

    registry_table = SUPPORTING_TABLES[
        "feature_registry"
    ]

    build_id = uuid.uuid4().hex

    connection = duckdb.connect(
        str(database_path)
    )

    transaction_started = False

    try:

        connection.execute("BEGIN TRANSACTION")
        transaction_started = True

        existing_player_tables = {
            table
            for table in get_storage_table_names()
            if table_exists(connection, table)
        }

        if existing_player_tables and (
            existing_player_tables
            != set(get_storage_table_names())
        ):
            raise ValueError(
                "Incomplete existing player storage schema"
            )

        create_manifest_table(connection)

        existing_build = connection.execute(
            f"""
            SELECT COUNT(*)
            FROM {quote_identifier(MANIFEST_TABLE)}
            WHERE season = ?
            """,
            [season],
        ).fetchall()[0][0]

        if existing_build and not replace_existing:
            raise ValueError(
                f"Season {season} already stored"
            )

        counts = {}

        for table, frame in frames.items():

            primary_keys = (
                ["column_name"]
                if table == registry_table
                else list(STORAGE_KEYS)
            )

            create_or_validate_table(
                connection,
                table,
                frame,
                primary_keys,
            )

            table_sql = quote_identifier(table)

            if table == registry_table:

                existing_count = connection.execute(
                    f"SELECT COUNT(*) FROM {table_sql}"
                ).fetchall()[0][0]

                if existing_count:

                    connection.register(
                        "_registry_input",
                        frame,
                    )

                    try:
                        differences = connection.execute(
                            f"""
                            SELECT COUNT(*)
                            FROM (
                                (
                                    SELECT * FROM {table_sql}
                                    EXCEPT
                                    SELECT * FROM _registry_input
                                )
                                UNION ALL
                                (
                                    SELECT * FROM _registry_input
                                    EXCEPT
                                    SELECT * FROM {table_sql}
                                )
                            )
                            """
                        ).fetchall()[0][0]

                    finally:
                        connection.unregister(
                            "_registry_input"
                        )

                    if differences:
                        raise ValueError(
                            "Feature registry changed; "
                            "schema migration required"
                        )

                else:
                    insert_frame(
                        connection,
                        table,
                        frame,
                    )

                counts[table] = len(frame)
                continue

            existing_rows = connection.execute(
                f"""
                SELECT COUNT(*)
                FROM {table_sql}
                WHERE season = ?
                """,
                [season],
            ).fetchall()[0][0]

            if existing_rows:

                if not replace_existing:
                    raise ValueError(
                        f"Existing season rows: {table}"
                    )

                connection.execute(
                    f"""
                    DELETE FROM {table_sql}
                    WHERE season = ?
                    """,
                    [season],
                )

            insert_frame(
                connection,
                table,
                frame,
            )

            stored_count = connection.execute(
                f"""
                SELECT COUNT(*)
                FROM {table_sql}
                WHERE season = ?
                """,
                [season],
            ).fetchall()[0][0]

            if stored_count != len(frame):
                raise ValueError(
                    f"Stored row count mismatch: {table}"
                )

            counts[table] = stored_count

        connection.execute(
            f"""
            INSERT INTO {quote_identifier(MANIFEST_TABLE)}
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                build_id,
                season,
                datetime.now(timezone.utc).isoformat(),
                STORAGE_SCHEMA_VERSION,
                len(features),
                len(features.columns) - len(STORAGE_KEYS),
                json.dumps(counts, sort_keys=True),
                "historical_research_only",
                False,
                False,
                False,
            ],
        )

        if source_fingerprint is not None:
            record_source_fingerprint(
                connection=connection,
                build_id=build_id,
                season=season,
                fingerprint=source_fingerprint,
            )

        connection.execute("COMMIT")
        transaction_started = False

        return {
            "build_id": build_id,
            "season": season,
            "player_records": len(features),
            "tables_written_or_validated": len(counts) + 1,
            "table_counts": counts,
            "storage_mode": "historical_research_only",
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        }

    except Exception:

        if transaction_started:
            connection.execute("ROLLBACK")

        raise

    finally:
        connection.close()

