"""Permanent defensive research storage integration."""

import argparse
import hashlib
import json
import os
import tempfile
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

from defensive_feature_dataset import (
    build_defensive_datasets,
    validate_defensive_datasets,
)

from defensive_feature_storage import (
    ACTUAL_TABLES,
    HISTORY_TABLES,
    CONTEXT_TABLE,
    REGISTRY_TABLE,
    BUILD_MANIFEST,
    SOURCE_MANIFEST,
    build_defensive_fingerprint,
    prepare_defensive_storage,
)

from defense_historical_trends import (
    KEYS,
    EXTRA_KEYS,
)

DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

VERSION = "1.0.0"


def utc_now():

    return datetime.now(
        timezone.utc
    ).isoformat()


def sha256_file(path):

    digest = hashlib.sha256()

    with Path(path).open("rb") as stream:

        for block in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):

            digest.update(block)

    return digest.hexdigest()


def verify_backup(backup):

    backup = Path(backup)

    if not backup.is_file():
        raise FileNotFoundError(backup)

    if backup.resolve() == DB_PATH.resolve():
        raise ValueError(
            "Backup cannot be the live database"
        )

    if Path(str(DB_PATH) + ".wal").exists():
        raise RuntimeError(
            "Active database WAL detected"
        )

    original_hash = sha256_file(DB_PATH)
    backup_hash = sha256_file(backup)

    if original_hash != backup_hash:
        raise RuntimeError(
            "Backup checksum mismatch"
        )

    return backup_hash


def table_keys(table):

    if table == REGISTRY_TABLE:

        return [
            "feature_family",
            "feature_name",
        ]

    if table == CONTEXT_TABLE:
        return list(KEYS)

    for mapping in (
        ACTUAL_TABLES,
        HISTORY_TABLES,
    ):

        for family, name in mapping.items():

            if name == table:

                return (
                    list(KEYS)
                    + EXTRA_KEYS.get(family, [])
                )

    raise ValueError(
        f"Unknown table: {table}"
    )


def quote(identifier):

    return '"' + identifier.replace(
        '"', '""'
    ) + '"'


def normalize_frame(frame):

    frame = frame.copy()

    for column in frame.columns:

        if column in (
            "season",
            "week",
            "def_prior_games",
        ):

            frame[column] = pd.to_numeric(
                frame[column],
                errors="raise",
            ).astype("Int64")

        elif column.endswith(
            ("_eligible", "_verified")
        ) or column == "research_only":

            frame[column] = frame[
                column
            ].astype("boolean")

        elif pd.api.types.is_numeric_dtype(
            frame[column]
        ) and not pd.api.types.is_bool_dtype(
            frame[column]
        ):

            frame[column] = pd.to_numeric(
                frame[column],
                errors="raise",
            ).astype("Float64")

        elif pd.api.types.is_object_dtype(
            frame[column]
        ):

            frame[column] = frame[
                column
            ].astype("string")

    return frame


def stage_frame(connection, table, frame):

    frame = normalize_frame(frame)

    keys = table_keys(table)

    if frame[keys].isna().any().any():
        raise ValueError(
            f"Null keys: {table}"
        )

    if frame.duplicated(keys).any():
        raise ValueError(
            f"Duplicate keys: {table}"
        )

    existing = {
        row[0]
        for row in connection.execute(
            "SHOW TABLES"
        ).fetchall()
    }

    connection.register(
        "incoming_frame",
        frame,
    )

    try:

        if table not in existing:

            connection.execute(
                f"""
                CREATE TABLE {quote(table)} AS
                SELECT * FROM incoming_frame
                """
            )

        elif table == REGISTRY_TABLE:

            connection.execute(
                f"""
                CREATE OR REPLACE TABLE
                    {quote(table)} AS
                SELECT DISTINCT *
                FROM (
                    SELECT * FROM {quote(table)}
                    UNION ALL BY NAME
                    SELECT * FROM incoming_frame
                )
                """
            )

        else:

            connection.execute(
                f"""
                CREATE OR REPLACE TABLE
                    {quote(table)} AS
                SELECT * FROM {quote(table)}
                UNION ALL BY NAME
                SELECT * FROM incoming_frame
                """
            )

    finally:

        connection.unregister(
            "incoming_frame"
        )


def validate_staged_table(
    connection,
    table,
):

    keys = table_keys(table)

    key_sql = ", ".join(
        quote(key) for key in keys
    )

    null_sql = " OR ".join(
        f"{quote(key)} IS NULL"
        for key in keys
    )

    null_count = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM {quote(table)}
        WHERE {null_sql}
        """
    ).fetchall()[0][0]

    duplicate_count = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT {key_sql}
            FROM {quote(table)}
            GROUP BY {key_sql}
            HAVING COUNT(*) > 1
        )
        """
    ).fetchall()[0][0]

    if null_count or duplicate_count:

        raise ValueError(
            f"{table}: "
            f"null keys={null_count}, "
            f"duplicate keys={duplicate_count}"
        )

    columns = {
        row[0]
        for row in connection.execute(
            f"DESCRIBE {quote(table)}"
        ).fetchall()
    }

    for flag in (
        "pregame_feature_eligible",
        "model_training_eligible",
        "publication_time_verified",
    ):

        if flag not in columns:
            continue

        invalid = connection.execute(
            f"""
            SELECT COUNT(*)
            FROM {quote(table)}
            WHERE {quote(flag)}
                IS DISTINCT FROM FALSE
            """
        ).fetchall()[0][0]

        if invalid:

            raise ValueError(
                f"Invalid eligibility: "
                f"{table}.{flag}"
            )

    return connection.execute(
        f"""
        SELECT COUNT(*)
        FROM {quote(table)}
        """
    ).fetchall()[0][0]


def initialize_defensive_storage(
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

    expected_tables = (
        set(ACTUAL_TABLES.values())
        | set(HISTORY_TABLES.values())
        | {
            CONTEXT_TABLE,
            REGISTRY_TABLE,
        }
    )

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        existing = {
            row[0]
            for row in connection.execute(
                "SHOW TABLES"
            ).fetchall()
        }

    conflicts = existing & (
        expected_tables
        | {BUILD_MANIFEST, SOURCE_MANIFEST}
    )

    if conflicts:

        raise RuntimeError(
            f"Defensive tables already exist: "
            f"{sorted(conflicts)}"
        )

    source_records = []

    with tempfile.TemporaryDirectory(
        prefix="defense_stage_",
        dir=str(DB_PATH.parent),
    ) as directory:

        stage_path = (
            Path(directory)
            / "defensive_stage.duckdb"
        )

        with duckdb.connect(
            str(stage_path)
        ) as stage:

            for season in range(2016, 2027):

                season_started = (
                    time.perf_counter()
                )

                print(
                    f"\nBUILDING SEASON {season}",
                    flush=True,
                )

                before = (
                    build_defensive_fingerprint(
                        season
                    )
                )

                datasets = (
                    build_defensive_datasets(
                        season
                    )
                )

                validate_defensive_datasets(
                    datasets
                )

                tables = (
                    prepare_defensive_storage(
                        datasets
                    )
                )

                after = (
                    build_defensive_fingerprint(
                        season
                    )
                )

                if (
                    before["season_fingerprint"]
                    != after["season_fingerprint"]
                ):

                    raise RuntimeError(
                        f"Source changed: {season}"
                    )

                for table, frame in tables.items():

                    stage_frame(
                        stage,
                        table,
                        frame,
                    )

                source_records.append({
                    "build_id": build_id,
                    "season": season,
                    "captured_at_utc": utc_now(),
                    "season_fingerprint":
                        after["season_fingerprint"],
                    "fingerprint_version":
                        after["fingerprint_version"],
                    "source_details_json":
                        json.dumps(
                            after["source_details"],
                            sort_keys=True,
                            default=str,
                        ),
                    "publication_time_verified":
                        False,
                    "model_training_eligible":
                        False,
                })

                print(
                    "Season staged:",
                    season,
                    "| Tables:", len(tables),
                    "| Records:",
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
                    flush=True,
                )

                del datasets
                del tables

            staged_tables = {
                row[0]
                for row in stage.execute(
                    "SHOW TABLES"
                ).fetchall()
            }

            if staged_tables != expected_tables:

                raise ValueError(
                    "Unexpected staged table inventory"
                )

            print(
                "\nVALIDATING STAGED TABLES",
                flush=True,
            )

            counts = {}

            for table in sorted(staged_tables):

                counts[table] = (
                    validate_staged_table(
                        stage,
                        table,
                    )
                )

                print(
                    table,
                    "| Records:", counts[table],
                    "| PASS",
                    flush=True,
                )

            source_frame = pd.DataFrame(
                source_records
            )

            manifest_frame = pd.DataFrame([{
                "build_id": build_id,
                "captured_at_utc": utc_now(),
                "storage_version": VERSION,
                "start_season": 2016,
                "end_season": 2026,
                "season_count": 11,
                "data_table_count": len(counts),
                "total_records": sum(
                    counts.values()
                ),
                "row_counts_json": json.dumps(
                    counts,
                    sort_keys=True,
                ),
                "backup_path": str(
                    verified_backup
                ),
                "backup_sha256": backup_hash,
                "publication_time_verified":
                    False,
                "model_training_eligible":
                    False,
            }])

            stage.register(
                "source_frame",
                source_frame,
            )

            stage.execute(
                f"""
                CREATE TABLE {SOURCE_MANIFEST} AS
                SELECT * FROM source_frame
                """
            )

            stage.unregister("source_frame")

            stage.register(
                "manifest_frame",
                manifest_frame,
            )

            stage.execute(
                f"""
                CREATE TABLE {BUILD_MANIFEST} AS
                SELECT * FROM manifest_frame
                """
            )

            stage.unregister("manifest_frame")

            stage.execute("CHECKPOINT")

        print(
            "\nVERIFYING SOURCES BEFORE INTEGRATION",
            flush=True,
        )

        for record in source_records:

            current = build_defensive_fingerprint(
                record["season"]
            )

            if (
                current["season_fingerprint"]
                != record["season_fingerprint"]
            ):

                raise RuntimeError(
                    "Source changed after staging: "
                    f'{record["season"]}'
                )

        verify_backup(verified_backup)

        stage_sql_path = (
            stage_path.resolve()
            .as_posix()
            .replace("'", "''")
        )

        all_tables = sorted(
            expected_tables
            | {BUILD_MANIFEST, SOURCE_MANIFEST}
        )

        print(
            "\nSTARTING PERMANENT TRANSACTION",
            flush=True,
        )

        with duckdb.connect(
            str(DB_PATH)
        ) as connection:

            connection.execute(
                f"""
                ATTACH '{stage_sql_path}'
                AS defense_stage (READ_ONLY)
                """
            )

            connection.execute(
                "BEGIN TRANSACTION"
            )

            try:

                for table in all_tables:

                    connection.execute(
                        f"""
                        CREATE TABLE {quote(table)} AS
                        SELECT *
                        FROM defense_stage.{quote(table)}
                        """
                    )

                    if table in expected_tables:

                        keys = table_keys(table)

                    elif table == SOURCE_MANIFEST:

                        keys = [
                            "build_id",
                            "season",
                        ]

                    else:

                        keys = ["build_id"]

                    key_sql = ", ".join(
                        quote(key)
                        for key in keys
                    )

                    connection.execute(
                        f"""
                        ALTER TABLE {quote(table)}
                        ADD PRIMARY KEY ({key_sql})
                        """
                    )

                    if table in counts:

                        actual = (
                            connection.execute(
                                f"""
                                SELECT COUNT(*)
                                FROM {quote(table)}
                                """
                            ).fetchall()[0][0]
                        )

                        if actual != counts[table]:

                            raise RuntimeError(
                                f"Row count mismatch: "
                                f"{table}"
                            )

                    print(
                        "Integrated:", table,
                        flush=True,
                    )

                connection.execute("COMMIT")

            except BaseException:

                connection.execute("ROLLBACK")

                raise

            finally:

                connection.execute(
                    "DETACH defense_stage"
                )

    print("\nDEFENSIVE STORAGE: PASS")
    print("Build ID:", build_id)
    print("Seasons:", 11)
    print("Permanent tables:", len(all_tables))
    print("Data records:", sum(counts.values()))
    print("Source fingerprints:", len(source_records))

    print(
        "Elapsed seconds:",
        round(
            time.perf_counter() - started,
            2,
        ),
    )

    print("Network requests: 0")
    print("NFL predictions generated: 0")
    print("Models trained: 0")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--allow-write",
        action="store_true",
    )

    parser.add_argument(
        "--verified-backup",
        default=os.environ.get(
            "DEFENSE_VERIFIED_BACKUP"
        ),
    )

    args = parser.parse_args()

    initialize_defensive_storage(
        allow_write=args.allow_write,
        verified_backup=args.verified_backup,
    )


if __name__ == "__main__":
    main()
