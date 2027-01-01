"""Transactional Phase 5 participation storage."""

import json
import uuid
import duckdb

from pathlib import Path
from datetime import datetime, timezone

from player_participation_storage import (
    prepare_participation_storage,
)

from player_participation_dataset import KEYS

from player_participation_fingerprint import (
    build_shared_fingerprint,
    build_participation_fingerprint,
)

DATABASE_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

VERSION = "1.0.0"

BUILD_MANIFEST = "participation_build_manifest"
SOURCE_MANIFEST = "participation_source_manifest"

SEASONS = tuple(range(2016, 2027))

EXPECTED_TABLES = {
    "participation_snap_history",
    "participation_depth_roles",
    "participation_injury_reports",
    "participation_play_actuals",
    "participation_advanced_actuals",
    "participation_lagged_features",
    "participation_route_coverage",
    "participation_route_distribution",
    "participation_availability",
    "participation_feature_registry",
}


def quote_identifier(value):

    return '"' + value.replace('"', '""') + '"'


def get_table_keys(name):

    if name == "participation_feature_registry":

        return ["feature_name"]

    if name == "participation_route_distribution":

        return KEYS + ["route_type"]

    return list(KEYS)


def table_names(db):

    return {
        row[0]
        for row in db.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'main'
        """).fetchall()
    }


def capture_fingerprints():

    shared = build_shared_fingerprint()

    result = {}

    for season in SEASONS:

        print(
            f"Fingerprinting {season}...",
            flush=True,
        )

        result[season] = (
            build_participation_fingerprint(
                season,
                shared=shared,
            )
        )

    return result


def create_manifest_tables(db):

    db.execute("""
        CREATE TABLE participation_build_manifest (
            build_id VARCHAR PRIMARY KEY,
            captured_at_utc VARCHAR NOT NULL,
            schema_version VARCHAR NOT NULL,
            seasons_json VARCHAR NOT NULL,
            row_counts_json VARCHAR NOT NULL,
            table_count INTEGER NOT NULL,
            research_only BOOLEAN NOT NULL,
            pregame_feature_eligible BOOLEAN NOT NULL,
            model_training_eligible BOOLEAN NOT NULL
        )
    """)

    db.execute("""
        CREATE TABLE participation_source_manifest (
            build_id VARCHAR NOT NULL,
            season INTEGER NOT NULL,
            captured_at_utc VARCHAR NOT NULL,
            season_fingerprint VARCHAR NOT NULL,
            fingerprint_version VARCHAR NOT NULL,
            source_details_json VARCHAR NOT NULL,
            source_lineage_verified BOOLEAN NOT NULL,
            pregame_feature_eligible BOOLEAN NOT NULL,
            model_training_eligible BOOLEAN NOT NULL,
            PRIMARY KEY (build_id, season)
        )
    """)


def create_research_table(db, name, frame):

    keys = get_table_keys(name)

    if frame[keys].isna().any().any():

        raise ValueError(
            f"Missing primary keys: {name}"
        )

    if frame.duplicated(keys).any():

        raise ValueError(
            f"Duplicate primary keys: {name}"
        )

    for flag in (
        "pregame_feature_eligible",
        "model_training_eligible",
    ):

        if (
            frame[flag].isna().any()
            or frame[flag].any()
        ):

            raise ValueError(
                f"Invalid eligibility: {name}"
            )

    table = quote_identifier(name)

    primary_key = ", ".join(
        quote_identifier(key)
        for key in keys
    )

    db.register("incoming_frame", frame)

    try:

        db.execute(
            f"CREATE TABLE {table} AS "
            "SELECT * FROM incoming_frame"
        )

        db.execute(
            f"ALTER TABLE {table} "
            f"ADD PRIMARY KEY ({primary_key})"
        )

        count = db.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchall()[0][0]

        if count != len(frame):

            raise ValueError(
                f"Row count mismatch: {name}"
            )

    finally:

        db.unregister("incoming_frame")

    return count


def initialize_participation_storage(
    *,
    allow_write=False,
    verified_backup=None,
):

    if not allow_write:

        raise PermissionError(
            "Explicit write authorization required"
        )

    if verified_backup is None:

        raise ValueError(
            "Verified database backup required"
        )

    backup = Path(verified_backup)

    if not backup.is_file():

        raise FileNotFoundError(backup)

    from player_participation_fingerprint import (
        sha256_file,
    )

    if sha256_file(backup) != sha256_file(
        DATABASE_PATH
    ):

        raise ValueError(
            "Backup does not match current database"
        )

    with duckdb.connect(
        str(DATABASE_PATH),
        read_only=True,
    ) as db:

        existing = table_names(db)

    proposed = EXPECTED_TABLES | {
        BUILD_MANIFEST,
        SOURCE_MANIFEST,
    }

    conflicts = existing & proposed

    if conflicts:

        raise ValueError(
            f"Existing participation tables: {conflicts}"
        )

    print("\nCAPTURING INITIAL SOURCE STATE")

    before = capture_fingerprints()

    print("\nBUILDING HISTORICAL PARTICIPATION")

    tables = prepare_participation_storage()

    if set(tables) != EXPECTED_TABLES:

        raise ValueError(
            "Unexpected storage table inventory"
        )

    print("\nVERIFYING SOURCE STATE")

    after = capture_fingerprints()

    for season in SEASONS:

        if (
            before[season]["season_fingerprint"]
            != after[season]["season_fingerprint"]
        ):

            raise ValueError(
                f"Source changed during build: {season}"
            )

    if sha256_file(backup) != sha256_file(
        DATABASE_PATH
    ):

        raise ValueError(
            "Database changed since verified backup"
        )

    build_id = str(uuid.uuid4())

    captured_at = datetime.now(
        timezone.utc
    ).isoformat()

    row_counts = {}

    with duckdb.connect(
        str(DATABASE_PATH)
    ) as db:

        db.execute("BEGIN TRANSACTION")

        try:

            if table_names(db) & proposed:

                raise ValueError(
                    "Participation tables already exist"
                )

            create_manifest_tables(db)

            for name, frame in tables.items():

                print(
                    f"Writing {name}: "
                    f"{len(frame):,} records",
                    flush=True,
                )

                row_counts[name] = (
                    create_research_table(
                        db, name, frame
                    )
                )

            db.execute("""
                INSERT INTO participation_build_manifest
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                build_id,
                captured_at,
                VERSION,
                json.dumps(SEASONS),
                json.dumps(
                    row_counts,
                    sort_keys=True,
                ),
                len(tables),
                True,
                False,
                False,
            ])

            for season in SEASONS:

                fingerprint = after[season]

                db.execute("""
                    INSERT INTO participation_source_manifest
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, [
                    build_id,
                    season,
                    captured_at,
                    fingerprint["season_fingerprint"],
                    fingerprint["fingerprint_version"],
                    json.dumps(
                        fingerprint["source_details"],
                        sort_keys=True,
                        default=str,
                    ),
                    False,
                    False,
                    False,
                ])

            manifest_count = db.execute("""
                SELECT COUNT(*)
                FROM participation_source_manifest
                WHERE build_id = ?
            """, [build_id]).fetchall()[0][0]

            assert manifest_count == len(SEASONS)

            assert proposed.issubset(
                table_names(db)
            )

            db.execute("COMMIT")

        except Exception:

            db.execute("ROLLBACK")

            print(
                "Transaction rolled back.",
                flush=True,
            )

            raise

    return {
        "build_id": build_id,
        "captured_at_utc": captured_at,
        "row_counts": row_counts,
        "seasons": list(SEASONS),
        "new_tables": len(proposed),
        "previous_table_count": len(existing),
    }
