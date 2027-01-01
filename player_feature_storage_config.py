
from pathlib import Path

from player_feature_dataset import DATASET_KEYS

from player_feature_registry import (
    build_candidate_allowlist,
)


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

STORAGE_SCHEMA_VERSION = "1.0.0"

FEATURE_FAMILY_TABLES = {
    "rolling_performance":
        "player_features_rolling",

    "season_performance":
        "player_features_season",

    "season_production":
        "player_features_production",

    "weighted_efficiency":
        "player_features_weighted",

    "historical_variability":
        "player_features_variability",

    "historical_role_trend":
        "player_features_role",

    "historical_coverage":
        "player_features_coverage",
}

SUPPORTING_TABLES = {
    "historical_actuals":
        "player_historical_actuals",

    "player_context":
        "player_feature_context",

    "availability":
        "player_feature_availability",

    "feature_registry":
        "player_feature_registry",
}

MANIFEST_TABLE = "player_feature_manifest"

STORAGE_KEYS = tuple(DATASET_KEYS)


def build_storage_column_map():
    """Map every candidate feature to its storage table."""

    allowlist = build_candidate_allowlist()

    table_columns = {
        table: list(STORAGE_KEYS)
        for table in FEATURE_FAMILY_TABLES.values()
    }

    for feature, family in allowlist.items():

        if family not in FEATURE_FAMILY_TABLES:
            raise ValueError(
                f"Unknown feature family: {family}"
            )

        table = FEATURE_FAMILY_TABLES[family]

        table_columns[table].append(feature)

    assigned = [
        column
        for columns in table_columns.values()
        for column in columns
        if column not in STORAGE_KEYS
    ]

    if len(assigned) != len(set(assigned)):
        raise ValueError(
            "Duplicate storage feature assignments"
        )

    if set(assigned) != set(allowlist):
        raise ValueError(
            "Incomplete storage feature assignments"
        )

    return table_columns


def get_storage_table_names():
    """Return all proposed player storage tables."""

    return (
        list(FEATURE_FAMILY_TABLES.values())
        + list(SUPPORTING_TABLES.values())
        + [MANIFEST_TABLE]
    )


def get_feature_storage_table(feature):
    """Resolve a registered feature's storage location."""

    allowlist = build_candidate_allowlist()

    family = allowlist.get(feature)

    if family is None:
        return None

    return FEATURE_FAMILY_TABLES[family]


def build_storage_plan():
    """Describe storage without creating database tables."""

    table_columns = build_storage_column_map()

    return {
        "storage_schema_version":
            STORAGE_SCHEMA_VERSION,

        "database_path":
            str(DEFAULT_DB_PATH),

        "storage_keys":
            list(STORAGE_KEYS),

        "feature_tables":
            table_columns,

        "supporting_tables":
            SUPPORTING_TABLES.copy(),

        "manifest_table":
            MANIFEST_TABLE,

        "candidate_feature_count":
            sum(
                len(columns) - len(STORAGE_KEYS)
                for columns in table_columns.values()
            ),

        "total_tables":
            len(get_storage_table_names()),

        "storage_mode":
            "historical_research_only",

        "pregame_feature_eligible":
            False,

        "model_training_eligible":
            False,
    }
