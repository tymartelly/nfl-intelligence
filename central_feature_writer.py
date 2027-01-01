"""Transactional central feature metadata storage."""

import argparse
import gc
import hashlib
import json
import uuid

from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

from central_feature_registry import (
    DB_PATH,
    build_central_registry,
)

from central_matchup_spine import (
    KEYS,
    build_matchup_spine,
    validate_keys,
)

from central_temporal_validation import (
    build_temporal_feature_catalog,
)

from central_category_catalog import (
    build_central_category_catalog,
)

from central_quality_audit import (
    build_position_quality_audit,
)

from central_feature_quality import (
    build_feature_quality_report,
)

from central_player_features import (
    build_player_feature_matrix,
    quote,
)

from central_player_outcomes import (
    POSITION_OUTCOMES,
)

from central_source_fingerprint import (
    build_central_fingerprint,
)

VERSION = "1.0.0"

SEASONS = tuple(range(2016, 2027))

POSITIONS = ("QB", "RB", "WR", "TE")

TABLE_KEYS = {
    "central_feature_registry": [
        "central_feature_id",
    ],
    "central_feature_context": KEYS,
    "central_feature_availability": KEYS,
    "central_temporal_catalog": [
        "central_feature_id",
    ],
    "central_category_catalog": [
        "category_id",
    ],
    "central_feature_quality": [
        "audit_season",
        "model_position",
        "central_feature_id",
    ],
    "central_feature_duplicates": [
        "season",
        "position",
        "audit_block",
        "feature_id",
    ],
    "central_feature_correlations": [
        "season",
        "position",
        "feature_a",
        "feature_b",
    ],
    "central_outcome_registry": [
        "model_position",
        "outcome_name",
    ],
    "central_build_manifest": [
        "build_id",
    ],
    "central_source_manifest": [
        "build_id",
        "season",
    ],
}


def utc_now():

    return datetime.now(
        timezone.utc
    ).isoformat()


def file_sha256(path):

    digest = hashlib.sha256()

    with Path(path).open("rb") as handle:

        while True:

            block = handle.read(
                8 * 1024 * 1024
            )

            if not block:

                break

            digest.update(block)

    return digest.hexdigest()


def verify_backup(backup_path):

    source = Path(DB_PATH).resolve()

    backup = Path(backup_path).resolve()

    if source == backup:

        raise ValueError(
            "Backup must be a separate file"
        )

    if not backup.is_file():

        raise FileNotFoundError(backup)

    if source.stat().st_size != backup.stat().st_size:

        raise ValueError(
            "Backup size mismatch"
        )

    source_hash = file_sha256(source)

    backup_hash = file_sha256(backup)

    if source_hash != backup_hash:

        raise ValueError(
            "Backup SHA-256 mismatch"
        )

    return {
        "backup_path": str(backup),
        "database_sha256": source_hash,
        "backup_sha256": backup_hash,
        "backup_bytes":
            backup.stat().st_size,
    }


def inspect_existing_tables():

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        return {
            row[0]
            for row in connection.execute(
                "SHOW TABLES"
            ).fetchall()
        }


def require_initial_build():

    existing = inspect_existing_tables()

    collisions = (
        set(TABLE_KEYS) & existing
    )

    if collisions:

        raise RuntimeError(
            "Initial central integration refused. "
            f"Existing central tables: "
            f"{sorted(collisions)}"
        )

    return existing


def build_outcome_registry():

    records = []

    for position, outcomes in (
        POSITION_OUTCOMES.items()
    ):

        for outcome in outcomes:

            records.append({
                "model_position": position,
                "outcome_name": outcome,
                "source_table":
                    "player_historical_actuals",
                "outcome_type":
                    "historical_full_game_actual",
                "research_only": True,
                "pregame_feature_eligible": False,
                "model_training_eligible": False,
                "registry_version": VERSION,
            })

    return pd.DataFrame(records)


def build_all_fingerprints(registry):

    results = {}

    for season in SEASONS:

        print(
            f"Fingerprinting {season}",
            flush=True,
        )

        results[season] = (
            build_central_fingerprint(
                season,
                registry=registry,
            )
        )

    return results


def prepare_quality_metadata(registry):

    profiles = []

    duplicates = []

    correlations = []

    for season in SEASONS:

        for position in POSITIONS:

            print(
                f"\nQUALITY METADATA: "
                f"{season} {position}",
                flush=True,
            )

            audit = build_position_quality_audit(
                season,
                position,
                registry=registry,
            )

            profiles.append(
                audit["profiles"].copy()
            )

            if not audit["duplicates"].empty:

                duplicates.append(
                    audit["duplicates"].copy()
                )

            del audit

            gc.collect()

        # Bounded correlation audit:
        # QB rolling performance only.

        dataset = build_player_feature_matrix(
            season,
            positions=["QB"],
            families=["rolling_performance"],
            include_quarantined=True,
            registry=registry,
        )

        report = build_feature_quality_report(
            dataset,
            position="QB",
            calculate_duplicates=True,
            calculate_correlations=True,
        )

        if not report["correlations"].empty:

            frame = report[
                "correlations"
            ].copy()

            frame["season"] = season

            frame["position"] = "QB"

            correlations.append(frame)

        del dataset, report

        gc.collect()

    quality = pd.concat(
        profiles,
        ignore_index=True,
    )

    duplicate_frame = (
        pd.concat(
            duplicates,
            ignore_index=True,
        )
        if duplicates
        else pd.DataFrame({
            "feature_id":
                pd.Series(dtype="string"),
            "duplicate_of":
                pd.Series(dtype="string"),
            "relationship":
                pd.Series(dtype="string"),
            "observed_records":
                pd.Series(dtype="int64"),
            "season":
                pd.Series(dtype="int64"),
            "position":
                pd.Series(dtype="string"),
            "audit_block":
                pd.Series(dtype="string"),
        })
    )

    correlation_frame = (
        pd.concat(
            correlations,
            ignore_index=True,
        )
        if correlations
        else pd.DataFrame({
            "feature_a":
                pd.Series(dtype="string"),
            "feature_b":
                pd.Series(dtype="string"),
            "correlation":
                pd.Series(dtype="float64"),
            "paired_observations":
                pd.Series(dtype="int64"),
            "relationship":
                pd.Series(dtype="string"),
            "feature_family":
                pd.Series(dtype="string"),
            "season":
                pd.Series(dtype="int64"),
            "position":
                pd.Series(dtype="string"),
        })
    )

    for frame in (
        quality,
        duplicate_frame,
        correlation_frame,
    ):

        frame["research_only"] = True

        frame["pregame_feature_eligible"] = False

        frame["model_training_eligible"] = False

    return quality, duplicate_frame, correlation_frame


def prepare_metadata():

    registry = build_central_registry()

    fingerprints = build_all_fingerprints(
        registry
    )

    context = build_matchup_spine()

    validate_keys(
        context,
        KEYS,
        "central context",
    )

    if not context[
        "matchup_identity_valid"
    ].all():

        raise ValueError(
            "Invalid central matchup identities"
        )

    availability = context[
        KEYS + [
            "reference_cutoff_utc",
            "matchup_identity_valid",
            "schedule_publication_verified",
        ]
    ].copy()

    availability["research_only"] = True

    availability["publication_time_verified"] = False

    availability["pregame_feature_eligible"] = False

    availability["model_training_eligible"] = False

    availability["availability_version"] = VERSION

    temporal = build_temporal_feature_catalog(
        registry
    )

    categories = build_central_category_catalog(
        registry
    )

    quality, duplicates, correlations = (
        prepare_quality_metadata(
            registry
        )
    )

    outcomes = build_outcome_registry()

    tables = {
        "central_feature_registry": registry,
        "central_feature_context": context,
        "central_feature_availability": availability,
        "central_temporal_catalog": temporal,
        "central_category_catalog": categories,
        "central_feature_quality": quality,
        "central_feature_duplicates": duplicates,
        "central_feature_correlations": correlations,
        "central_outcome_registry": outcomes,
    }

    return tables, fingerprints


def validate_metadata(tables):

    for table, frame in tables.items():

        validate_keys(
            frame,
            TABLE_KEYS[table],
            table,
        )

        if frame.columns.duplicated().any():

            raise ValueError(
                f"Duplicate columns: {table}"
            )

        for flag in (
            "pregame_feature_eligible",
            "model_training_eligible",
        ):

            if flag in frame.columns:

                if (
                    frame[flag].isna().any()
                    or not frame[flag].eq(False).all()
                ):

                    raise PermissionError(
                        f"Unexpected eligibility: "
                        f"{table}/{flag}"
                    )

        if "research_only" in frame.columns:

            if not frame[
                "research_only"
            ].eq(True).fillna(False).all():

                raise PermissionError(
                    f"Research restriction missing: "
                    f"{table}"
                )

    return True


def normalize_frame(frame):

    result = frame.copy()

    for name in result.columns:

        if pd.api.types.is_object_dtype(
            result[name]
        ):

            result[name] = (
                result[name].astype("string")
            )

    return result


def attach_manifests(
    tables,
    fingerprints,
    backup,
):

    build_id = str(uuid.uuid4())

    captured = utc_now()

    counts = {
        name: len(frame)
        for name, frame in tables.items()
    }

    tables["central_build_manifest"] = (
        pd.DataFrame([{
            "build_id": build_id,
            "captured_at_utc": captured,
            "build_version": VERSION,
            "start_season": min(SEASONS),
            "end_season": max(SEASONS),
            "season_count": len(SEASONS),
            "table_count": len(TABLE_KEYS),
            "row_counts_json":
                json.dumps(counts),
            "backup_path":
                backup["backup_path"],
            "backup_sha256":
                backup["backup_sha256"],
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        }])
    )

    records = []

    for season, fingerprint in (
        fingerprints.items()
    ):

        records.append({
            "build_id": build_id,
            "season": season,
            "captured_at_utc": captured,
            "season_fingerprint":
                fingerprint["season_fingerprint"],
            "fingerprint_version":
                fingerprint["fingerprint_version"],
            "code_sha256":
                fingerprint["code_sha256"],
            "source_details_json":
                json.dumps(
                    fingerprint,
                    default=str,
                    sort_keys=True,
                ),
            "source_lineage_verified": False,
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        })

    tables["central_source_manifest"] = (
        pd.DataFrame(records)
    )

    return build_id


def write_metadata(tables):

    if set(tables) != set(TABLE_KEYS):

        raise ValueError(
            "Incomplete central table inventory"
        )

    validate_metadata(tables)

    with duckdb.connect(
        str(DB_PATH),
        read_only=False,
    ) as connection:

        connection.execute(
            "BEGIN TRANSACTION"
        )

        try:

            existing = {
                row[0]
                for row in connection.execute(
                    "SHOW TABLES"
                ).fetchall()
            }

            if existing & set(TABLE_KEYS):

                raise RuntimeError(
                    "Central tables already exist"
                )

            for table, frame in tables.items():

                print(
                    f"Writing {table}: "
                    f"{len(frame):,} records",
                    flush=True,
                )

                normalized = normalize_frame(
                    frame
                )

                connection.register(
                    "central_write_frame",
                    normalized,
                )

                try:

                    connection.execute(f"""
                        CREATE TABLE {quote(table)}
                        AS SELECT *
                        FROM central_write_frame
                    """)

                    primary_key = ", ".join(
                        quote(key)
                        for key in TABLE_KEYS[table]
                    )

                    connection.execute(f"""
                        ALTER TABLE {quote(table)}
                        ADD PRIMARY KEY ({primary_key})
                    """)

                    count = connection.execute(f"""
                        SELECT COUNT(*)
                        FROM {quote(table)}
                    """).fetchall()[0][0]

                    if count != len(frame):

                        raise ValueError(
                            f"Row count mismatch: "
                            f"{table}"
                        )

                finally:

                    connection.unregister(
                        "central_write_frame"
                    )

            connection.execute("COMMIT")

        except BaseException:

            connection.execute("ROLLBACK")

            raise


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--allow-write",
        action="store_true",
    )

    parser.add_argument(
        "--backup",
        type=Path,
    )

    args = parser.parse_args()

    existing = require_initial_build()

    if not args.allow_write:

        print("CENTRAL STORAGE PLAN")

        print(
            "Existing database tables:",
            len(existing),
        )

        print(
            "Proposed central tables:",
            len(TABLE_KEYS),
        )

        print(
            "Expected total tables:",
            len(existing) + len(TABLE_KEYS),
        )

        for table in TABLE_KEYS:

            print(table)

        print("\nWRITER PREFLIGHT: PASS")
        print("Write authorization: NOT GRANTED")
        print("Permanent database writes: 0")

        return

    if args.backup is None:

        raise PermissionError(
            "Verified backup path required"
        )

    backup = verify_backup(
        args.backup
    )

    print("Initial backup verification: PASS")

    tables, before = prepare_metadata()

    validate_metadata(tables)

    print("\nMetadata validation: PASS")

    after = build_all_fingerprints(
        build_central_registry()
    )

    for season in SEASONS:

        if (
            before[season]["season_fingerprint"]
            != after[season]["season_fingerprint"]
        ):

            raise RuntimeError(
                f"Source changed during preparation: "
                f"{season}"
            )

    print("Source stability validation: PASS")

    backup = verify_backup(
        args.backup
    )

    build_id = attach_manifests(
        tables,
        after,
        backup,
    )

    write_metadata(tables)

    print("\nCENTRAL STORAGE INTEGRATION: PASS")
    print("Build ID:", build_id)
    print("Seasons:", len(SEASONS))
    print("New tables:", len(tables))

    print(
        "Metadata records:",
        sum(len(frame) for frame in tables.values()),
    )

    print("Network requests: 0")
    print("Models trained: 0")
    print("NFL predictions generated: 0")


if __name__ == "__main__":

    main()
