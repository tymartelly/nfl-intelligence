"""Read-only historical evidence audit."""

import re

from pathlib import Path

import duckdb
import pandas as pd

from historical_evidence_registry import (
    build_evidence_registry,
)

from historical_source_policy import (
    build_source_policy_catalog,
)

VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")

SOURCE_TABLES = (
    "schedules",
    "player_stats",
    "team_stats",
    "prediction_pbp_archive",
    "prediction_pbp_supplement",
    "participation_injury_reports",
    "participation_depth_roles",
    "participation_availability",
    "player_feature_source_manifest",
    "participation_source_manifest",
    "defense_source_manifest",
    "environment_source_manifest",
    "central_source_manifest",
    "central_temporal_catalog",
)

EXACT_TIME_FIELDS = {
    "gameday",
    "gametime",
    "timestamp",
    "datetime",
    "date_modified",
    "published_at",
    "retrieved_at",
    "created_at",
    "updated_at",
    "modified_at",
    "issued_at",
    "effective_at",
    "available_at",
    "completed_at",
    "completion_time",
    "publication_time",
    "kickoff_time",
    "start_time",
    "end_time",
}

TIME_PATTERN = re.compile(
    r"(?:^|_)"
    r"(?:timestamp|datetime|"
    r"published_at|publication_time|"
    r"retrieved_at|retrieval_time|"
    r"modified_at|date_modified|"
    r"updated_at|created_at|"
    r"issued_at|effective_at|"
    r"available_at|captured_at|"
    r"completed_at|completion_time|"
    r"kickoff_time|start_time|end_time|"
    r"kickoff_utc|cutoff_utc|"
    r"publication_utc|completion_utc)"
    r"(?:_|$)"
)


def is_timestamp_field(column_name, data_type):

    name = str(column_name).lower()

    dtype = str(data_type).upper()

    if (
        dtype.startswith("TIMESTAMP")
        or dtype in (
            "DATE",
            "TIME",
            "TIME WITH TIME ZONE",
        )
    ):
        return True

    return (
        name in EXACT_TIME_FIELDS
        or TIME_PATTERN.search(name) is not None
    )


def classify_timestamp_field(column_name):

    name = str(column_name).lower()

    if any(
        term in name
        for term in (
            "retrieved",
            "retrieval",
            "captured",
        )
    ):
        return "acquisition_timestamp"

    if any(
        term in name
        for term in (
            "modified",
            "updated",
        )
    ):
        return "modification_timestamp"

    if (
        name in ("gameday", "gametime")
        or "kickoff" in name
        or "cutoff" in name
        or "game_order" in name
    ):
        return "schedule_reference_timestamp"

    if any(
        term in name
        for term in (
            "published",
            "publication",
        )
    ):
        return "publication_candidate_unverified"

    if any(
        term in name
        for term in (
            "completion",
            "completed",
            "end_time",
        )
    ):
        return "completion_candidate_unverified"

    return "other_timestamp_unverified"


def quote(identifier):

    return '"' + str(identifier).replace(
        '"', '""'
    ) + '"'


def build_timestamp_inventory(
    database_path=DB_PATH,
):

    connection = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        schema = connection.execute("""
            SELECT
                table_name,
                column_name,
                data_type
            FROM information_schema.columns
            WHERE table_schema = 'main'
            ORDER BY table_name, ordinal_position
        """).fetchdf()

        records = []

        for table in SOURCE_TABLES:

            fields = schema.loc[
                schema["table_name"].eq(table)
            ]

            if fields.empty:
                continue

            candidates = [
                row
                for row in fields.itertuples(index=False)
                if is_timestamp_field(
                    row.column_name,
                    row.data_type,
                )
            ]

            if not candidates:
                continue

            expressions = ["COUNT(*)"]

            expressions.extend(
                f"COUNT({quote(row.column_name)})"
                for row in candidates
            )

            counts = connection.execute(
                "SELECT "
                + ", ".join(expressions)
                + " FROM "
                + quote(table)
            ).fetchall()[0]

            total = counts[0]

            for index, row in enumerate(candidates):

                observed = counts[index + 1]

                records.append({
                    "table": table,
                    "column": row.column_name,
                    "data_type": row.data_type,
                    "classification": (
                        classify_timestamp_field(
                            row.column_name
                        )
                    ),
                    "total_records": total,
                    "observed_records": observed,
                    "missing_records": total - observed,
                    "coverage_pct": (
                        100 * observed / total
                        if total else 0.0
                    ),
                    "evidence_authenticated": False,
                    "publication_verified": False,
                    "completion_verified": False,
                })

        return pd.DataFrame(records)

    finally:

        connection.close()


def build_historical_evidence_audit(
    database_path=DB_PATH,
):

    sources = build_evidence_registry()

    policies = build_source_policy_catalog()

    timestamps = build_timestamp_inventory(
        database_path
    )

    return {
        "sources": sources,
        "policies": policies,
        "timestamps": timestamps,
        "registered_sources": len(sources),
        "source_policy_records": len(policies),
        "timestamp_fields": len(timestamps),
        "verified_completion_records": 0,
        "verified_publication_records": 0,
        "approved_training_features": 0,
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "audit_version": VERSION,
    }
