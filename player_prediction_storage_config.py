"""Player statistical output storage configuration."""

from pathlib import Path

VERSION = "1.0.0"

SCHEMA_VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")

CUTOFF_MINUTES = 60

TABLE_NAMES = (
    "prediction_runs",
    "prediction_models",
    "prediction_records",
    "prediction_distributions",
    "prediction_feature_provenance",
    "prediction_evidence_links",
    "prediction_actual_outcomes",
    "prediction_evaluations",
)

LEGACY_TARGET_SCHEMA_VERSION = "1.0.0"

TARGET_SCHEMA_VERSION = "2.0.0"

# Original 13-pair target schema, preserved unchanged.
LEGACY_POSITION_TARGETS = {
    "QB": (
        "passing_yards",
        "passing_tds",
        "rushing_yards",
    ),
    "RB": (
        "rushing_yards",
        "receiving_yards",
        "receptions",
        "rushing_tds",
    ),
    "WR": (
        "receiving_yards",
        "receptions",
        "receiving_tds",
    ),
    "TE": (
        "receiving_yards",
        "receptions",
        "receiving_tds",
    ),
}

# Target schema 2.0.0: all 25 developed position-target pairs.
# Every legacy pair is retained, so existing record identities are unchanged.
POSITION_TARGETS = {
    "QB": (
        "passing_yards",
        "passing_tds",
        "passing_attempts",
        "passing_completions",
        "passing_interceptions",
        "rushing_yards",
        "rushing_attempts",
        "rushing_tds",
    ),
    "RB": (
        "rushing_yards",
        "rushing_attempts",
        "rushing_tds",
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
    ),
    "WR": (
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
        "rushing_yards",
        "rushing_attempts",
    ),
    "TE": (
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
    ),
}

VALIDATION_TIERS = (
    "retrospective",
    "strict_historical",
    "prospective",
)

SUPPORTED_QUANTILES = (
    0.05,
    0.10,
    0.25,
    0.50,
    0.75,
    0.90,
    0.95,
)


def get_storage_policy():

    return {
        "storage_version": VERSION,
        "schema_version": SCHEMA_VERSION,
        "cutoff_minutes": CUTOFF_MINUTES,
        "table_count": len(TABLE_NAMES),
        "supported_position_target_pairs": sum(
            len(targets)
            for targets in POSITION_TARGETS.values()
        ),
        "target_schema_version": TARGET_SCHEMA_VERSION,
        "legacy_position_target_pairs": sum(
            len(targets)
            for targets in LEGACY_POSITION_TARGETS.values()
        ),
        "immutable_record_versions_required": True,
        "utc_timestamps_required": True,
        "synthetic_testing_authorized": True,
        "permanent_storage_authorized": False,
        "real_output_storage_authorized": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "production_authorized": False,
    }


def require_permanent_storage():

    raise PermissionError(
        "Permanent prediction storage is not authorized."
    )


def require_real_output_storage():

    raise PermissionError(
        "Real statistical output storage is not authorized."
    )
