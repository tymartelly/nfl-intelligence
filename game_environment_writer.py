"""Permanent game environment storage initialization."""

import argparse
import json
import os
import shutil
import tempfile
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

from game_environment_source import KEYS

from game_environment_history import (
    build_environment_datasets,
)

from game_environment_storage import (
    DB_PATH,
    ACTUAL_TABLES,
    HISTORY_TABLES,
    CONTEXT_TABLE,
    REGISTRY_TABLE,
    BUILD_MANIFEST,
    SOURCE_MANIFEST,
    file_sha256,
    build_environment_fingerprint,
    prepare_environment_storage,
)

VERSION = "1.0.0"

SEASONS = tuple(range(2016, 2027))

FLAGS = (
    "publication_time_verified",
    "pregame_feature_eligible",
    "model_training_eligible",
)

DATA_TABLES = (
    set(ACTUAL_TABLES.values())
    | set(HISTORY_TABLES.values())
    | {CONTEXT_TABLE, REGISTRY_TABLE}
)


def utc_now():

    return datetime.now(
        timezone.utc
    ).isoformat()


def quote(identifier):

    return '"' + identifier.replace(
        '"', '""'
    ) + '"'


def verify_backup(backup):

    backup = Path(backup).resolve()

    if not backup.is_file():

        raise FileNotFoundError(backup)

    if backup == DB_PATH.resolve():

        raise ValueError(
            "Backup cannot be the live database"
        )

    if Path(str(DB_PATH) + ".wal").exists():

        raise RuntimeError(
            "Database WAL exists"
        )

    original_hash = file_sha256(DB_PATH)

    backup_hash = file_sha256(backup)

    if original_hash != backup_hash:

        raise RuntimeError(
            "Backup does not match live database"
        )

    return backup_hash


def table_keys(table):

    if table == REGISTRY_TABLE:

        return [
            "feature_family",
            "feature_name",
        ]

    if table == BUILD_MANIFEST:

        return ["build_id"]

    if table == SOURCE_MANIFEST:

        return ["build_id", "season"]

    return KEYS


def normalize_frame(frame, table):

    frame = frame.copy()

    for column in frame.columns:

        if column in (
            "season",
            "week",
            "offense_game_number",
            "env_prior_games",
        ):

            frame[column] = pd.to_numeric(
                frame[column],
                errors="raise",
            ).astype("Int64")

        elif column in FLAGS or column in (
            "research_only",
            "current_game_excluded",
        ):

            frame[column] = frame[column].astype(
                "boolean"
            )

        elif column == "game_order_timestamp":

            frame[column] = pd.to_datetime(
                frame[column],
                errors="raise",
            )

        elif column.startswith(
            (
                "env_last_",
                "env_season_",
                "opp_",
            )
        ):

            frame[column] = pd.to_numeric(
                frame[column],
                errors="raise",
            ).astype("Float64")

        elif pd.api.types.is_bool_dtype(
            frame[column]
        ):

            frame[column] = frame[column].astype(
                "boolean"
            )

        elif pd.api.types.is_numeric_dtype(
            frame[column]
        ):

            frame[column] = frame[column].astype(
                "Float64"
            )

        elif not pd.api.types.is_datetime64_any_dtype(
            frame[column]
        ):

            frame[column] = frame[column].astype(
                "string"
            )

    if table == REGISTRY_TABLE:

        frame["feature_dtype"] = "Float64"

    return frame


def stage_frame(connection, table, frame):

    frame = normalize_frame(frame, table)

    keys = table_keys(table)

    if frame[keys].isna().any().any():

        raise ValueError(
            f"Null primary keys: {table}"
        )

    if frame.duplicated(keys).any():

        raise ValueError(
            f"Duplicate primary keys: {table}"
        )

    existing = {
        row[0]
        for row in connection.execute(
            "SHOW TABLES"
        ).fetchall()
    }

    name = quote(table)

    connection.register(
        "incoming_frame",
        frame,
    )

    try:

        if table not in existing:

            connection.execute(f"""
                CREATE TABLE {name} AS
                SELECT * FROM incoming_frame
            """)

        else:

            old_schema = {
                row[0]: row[1]
                for row in connection.execute(
                    f"DESCRIBE {name}"
                ).fetchall()
            }

            new_schema = {
                row[0]: row[1]
                for row in connection.execute(
                    "DESCRIBE incoming_frame"
                ).fetchall()
            }

            if old_schema != new_schema:

                differences = {
                    column: (
                        old_schema.get(column),
                        new_schema.get(column),
                    )
                    for column in (
                        set(old_schema)
                        | set(new_schema)
                    )
                    if old_schema.get(column)
                    != new_schema.get(column)
                }

                raise ValueError(
                    f"Cross-season schema mismatch "
                    f"in {table}: {differences}"
                )

            if table == REGISTRY_TABLE:

                connection.execute(f"""
                    CREATE OR REPLACE TABLE {name} AS
                    SELECT DISTINCT *
                    FROM (
                        SELECT * FROM {name}
                        UNION ALL BY NAME
                        SELECT * FROM incoming_frame
                    )
                """)

            else:

                connection.execute(f"""
                    INSERT INTO {name} BY NAME
                    SELECT * FROM incoming_frame
                """)

    finally:

        connection.unregister(
            "incoming_frame"
        )


def validate_table(connection, table):

    name = quote(table)

    keys = table_keys(table)

    key_sql = ", ".join(
        quote(column)
        for column in keys
    )

    null_sql = " OR ".join(
        f"{quote(column)} IS NULL"
        for column in keys
    )

    null_count = connection.execute(f"""
        SELECT COUNT(*)
        FROM {name}
        WHERE {null_sql}
    """).fetchall()[0][0]

    duplicates = connection.execute(f"""
        SELECT COUNT(*)
        FROM (
            SELECT {key_sql}
            FROM {name}
            GROUP BY {key_sql}
            HAVING COUNT(*) > 1
        )
    """).fetchall()[0][0]

    if null_count or duplicates:

        raise ValueError(
            f"Invalid keys: {table}"
        )

    columns = {
        row[0]
        for row in connection.execute(
            f"DESCRIBE {name}"
        ).fetchall()
    }

    for flag in FLAGS:

        if flag not in columns:
            continue

        invalid = connection.execute(f"""
            SELECT COUNT(*)
            FROM {name}
            WHERE {quote(flag)}
                IS DISTINCT FROM FALSE
        """).fetchall()[0][0]

        if invalid:

            raise ValueError(
                f"Invalid eligibility: "
                f"{table}/{flag}"
            )

    if "research_only" in columns:

        invalid = connection.execute(f"""
            SELECT COUNT(*)
            FROM {name}
            WHERE research_only
                IS DISTINCT FROM TRUE
        """).fetchall()[0][0]

        if invalid:

            raise ValueError(
                f"Non-research rows: {table}"
            )

    return connection.execute(
        f"SELECT COUNT(*) FROM {name}"
    ).fetchall()[0][0]


def validate_relationships(connection):

    context = quote(CONTEXT_TABLE)

    for table in (
        set(ACTUAL_TABLES.values())
        | set(HISTORY_TABLES.values())
    ):

        name = quote(table)

        orphans = connection.execute(f"""
            SELECT COUNT(*)
            FROM {name} d
            LEFT JOIN {context} c
                ON d.season = c.season
                AND d.game_id = c.game_id
                AND d.offense_team = c.offense_team
            WHERE c.game_id IS NULL
        """).fetchall()[0][0]

        if orphans:

            raise ValueError(
                f"Orphan records: {table}"
            )

    registry = connection.execute(f"""
        SELECT feature_family, feature_name
        FROM {quote(REGISTRY_TABLE)}
    """).fetchall()

    schemas = {}

    for family, table in HISTORY_TABLES.items():

        schemas[family] = {
            row[0]
            for row in connection.execute(
                f"DESCRIBE {quote(table)}"
            ).fetchall()
        }

    for family, feature in registry:

        if feature not in schemas.get(
            family, set()
        ):

            raise ValueError(
                f"Unresolved registered feature: "
                f"{family}/{feature}"
            )


def initialize_environment_storage(
    *,
    allow_write=False,
    verified_backup=None,
):

    if not allow_write:

        raise PermissionError(
            "Explicit write approval required"
        )

    if not verified_backup:

        raise ValueError(
            "Verified backup required"
        )

    started = time.perf_counter()

    backup_hash = verify_backup(
        verified_backup
    )

    build_id = str(uuid.uuid4())

    expected_tables = DATA_TABLES | {
        BUILD_MANIFEST,
        SOURCE_MANIFEST,
    }

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        original_tables = {
            row[0]
            for row in connection.execute(
                "SHOW TABLES"
            ).fetchall()
        }

    conflicts = (
        original_tables & expected_tables
    )

    if conflicts:

        raise RuntimeError(
            f"Environment tables already exist: "
            f"{sorted(conflicts)}"
        )

    free_space = shutil.disk_usage(
        DB_PATH.parent
    ).free

    if free_space < 2 * DB_PATH.stat().st_size:

        raise RuntimeError(
            "Insufficient staging disk space"
        )

    fingerprints = {}
    source_records = []

    with tempfile.TemporaryDirectory(
        prefix="environment_stage_",
        dir=DB_PATH.parent,
    ) as directory:

        stage_path = (
            Path(directory)
            / "environment_stage.duckdb"
        )

        with duckdb.connect(
            str(stage_path)
        ) as stage:

            for season in SEASONS:

                season_started = (
                    time.perf_counter()
                )

                print(
                    f"\nBUILDING SEASON {season}",
                    flush=True,
                )

                before = (
                    build_environment_fingerprint(
                        season
                    )
                )

                datasets = (
                    build_environment_datasets(
                        season
                    )
                )

                tables = (
                    prepare_environment_storage(
                        datasets
                    )
                )

                if set(tables) != DATA_TABLES:

                    raise ValueError(
                        "Unexpected table inventory"
                    )

                after = (
                    build_environment_fingerprint(
                        season
                    )
                )

                fingerprint = before[
                    "season_fingerprint"
                ]

                if fingerprint != after[
                    "season_fingerprint"
                ]:

                    raise RuntimeError(
                        f"Source changed: {season}"
                    )

                for table, frame in tables.items():

                    stage_frame(
                        stage,
                        table,
                        frame,
                    )

                fingerprints[season] = (
                    fingerprint
                )

                source_records.append({
                    "build_id": build_id,
                    "season": season,
                    "captured_at_utc": utc_now(),
                    "season_fingerprint": fingerprint,
                    "fingerprint_version":
                        before["fingerprint_version"],
                    "source_details_json": json.dumps(
                        before["source_details"],
                        sort_keys=True,
                        default=str,
                    ),
                    "publication_time_verified": False,
                    "model_training_eligible": False,
                })

                print(
                    "Season:", season,
                    "| Staged records:",
                    sum(
                        len(frame)
                        for frame in tables.values()
                    ),
                    "| Seconds:",
                    round(
                        time.perf_counter()
                        - season_started,
                        2,
                    ),
                    "| PASS",
                    flush=True,
                )

                del datasets, tables

            print(
                "\nVALIDATING STAGED DATABASE",
                flush=True,
            )

            counts = {}

            for table in sorted(DATA_TABLES):

                counts[table] = validate_table(
                    stage,
                    table,
                )

                print(
                    table,
                    "| Records:", counts[table],
                    "| PASS",
                )

            validate_relationships(stage)

            print(
                "Registry and relationships: PASS"
            )

            stage_frame(
                stage,
                SOURCE_MANIFEST,
                pd.DataFrame(source_records),
            )

            manifest = pd.DataFrame([{
                "build_id": build_id,
                "captured_at_utc": utc_now(),
                "storage_version": VERSION,
                "start_season": min(SEASONS),
                "end_season": max(SEASONS),
                "season_count": len(SEASONS),
                "data_table_count": len(DATA_TABLES),
                "total_records": sum(counts.values()),
                "row_counts_json": json.dumps(
                    counts,
                    sort_keys=True,
                ),
                "backup_path": str(
                    verified_backup
                ),
                "backup_sha256": backup_hash,
                "publication_time_verified": False,
                "model_training_eligible": False,
            }])

            stage_frame(
                stage,
                BUILD_MANIFEST,
                manifest,
            )

            validate_table(
                stage,
                SOURCE_MANIFEST,
            )

            validate_table(
                stage,
                BUILD_MANIFEST,
            )

            staged_tables = {
                row[0]
                for row in stage.execute(
                    "SHOW TABLES"
                ).fetchall()
            }

            if staged_tables != expected_tables:

                raise RuntimeError(
                    "Staging inventory mismatch"
                )

            stage.execute("CHECKPOINT")

        print(
            "\nVERIFYING SOURCE FINGERPRINTS",
            flush=True,
        )

        for season in SEASONS:

            current = (
                build_environment_fingerprint(
                    season
                )
            )

            if current[
                "season_fingerprint"
            ] != fingerprints[season]:

                raise RuntimeError(
                    f"Source changed: {season}"
                )

        verify_backup(verified_backup)

        print(
            "All source fingerprints: PASS"
        )

        print(
            "\nSTARTING PERMANENT TRANSACTION",
            flush=True,
        )

        with duckdb.connect(
            str(DB_PATH)
        ) as live:

            escaped_path = str(
                stage_path.resolve()
            ).replace("'", "''")

            live.execute(
                f"ATTACH '{escaped_path}' "
                "AS environment_stage "
                "(READ_ONLY)"
            )

            try:

                live.execute(
                    "BEGIN TRANSACTION"
                )

                current_tables = {
                    row[0]
                    for row in live.execute(
                        "SHOW TABLES"
                    ).fetchall()
                }

                if current_tables != original_tables:

                    raise RuntimeError(
                        "Live table inventory changed"
                    )

                for table in sorted(
                    expected_tables
                ):

                    name = quote(table)

                    live.execute(f"""
                        CREATE TABLE {name} AS
                        SELECT *
                        FROM environment_stage.main.{name}
                    """)

                    key_sql = ", ".join(
                        quote(column)
                        for column in table_keys(table)
                    )

                    live.execute(f"""
                        ALTER TABLE {name}
                        ADD PRIMARY KEY ({key_sql})
                    """)

                    actual_count = validate_table(
                        live,
                        table,
                    )

                    expected_count = (
                        counts[table]
                        if table in counts
                        else len(SEASONS)
                        if table == SOURCE_MANIFEST
                        else 1
                    )

                    if actual_count != expected_count:

                        raise RuntimeError(
                            f"Row count mismatch: "
                            f"{table}"
                        )

                validate_relationships(live)

                live.execute("COMMIT")

            except BaseException:

                live.execute("ROLLBACK")
                raise

            finally:

                live.execute(
                    "DETACH environment_stage"
                )

    print(
        "\nPERMANENT ENVIRONMENT INTEGRATION: PASS"
    )

    print("Build ID:", build_id)
    print("Seasons:", len(SEASONS))
    print("New tables:", len(expected_tables))
    print("Data records:", sum(counts.values()))
    print("Registered features:", counts[REGISTRY_TABLE])
    print("Source fingerprints:", len(fingerprints))

    print(
        "Elapsed seconds:",
        round(
            time.perf_counter() - started,
            2,
        ),
    )

    print("Network requests: 0")
    print("Models trained: 0")
    print("NFL predictions generated: 0")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--allow-write",
        action="store_true",
    )

    parser.add_argument(
        "--verified-backup",
        default=os.environ.get(
            "ENVIRONMENT_VERIFIED_BACKUP"
        ),
    )

    args = parser.parse_args()

    initialize_environment_storage(
        allow_write=args.allow_write,
        verified_backup=args.verified_backup,
    )


if __name__ == "__main__":
    main()
