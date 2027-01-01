"""Central feature catalog and source mapping."""

from pathlib import Path

import duckdb
import pandas as pd

DB_PATH = Path("data/nfl_intelligence.duckdb")

VERSION = "1.0.0"

PLAYER_TABLES = {
    "rolling_performance": "player_features_rolling",
    "season_performance": "player_features_season",
    "season_production": "player_features_production",
    "weighted_efficiency": "player_features_weighted",
    "historical_variability": "player_features_variability",
    "historical_role_trend": "player_features_role",
    "historical_coverage": "player_features_coverage",
}

PLAYER_KEYS = (
    "season",
    "game_id",
    "player_id",
    "team_normalized",
)

DEFENSE_EXTRA_KEYS = {
    "position": ("model_position",),
    "adjusted": ("model_position",),
    "coverage": (
        "coverage_category",
        "coverage_label",
    ),
    "front": ("box_category",),
    "explosive": ("explosive_definition",),
    "situational": (
        "situation",
        "play_category",
    ),
}


def query(sql, params=None):

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as con:

        return con.execute(
            sql,
            params or [],
        ).fetchdf()


def load_physical_schema():

    frame = query("""
        SELECT
            table_name,
            column_name,
            data_type
        FROM information_schema.columns
        WHERE table_schema = 'main'
    """)

    return {
        (row.table_name, row.column_name):
        row.data_type
        for row in frame.itertuples(index=False)
    }


def make_record(
    engine,
    family,
    feature,
    table,
    classification,
    *,
    candidate=True,
    current_game_excluded=None,
    source_version=None,
    join_keys=(),
):

    if not candidate:

        status = "excluded_non_candidate"

    elif current_game_excluded is not True:

        status = "quarantined_temporal_review"

    elif engine == "defense" and family in (
        "coverage",
        "front",
        "explosive",
        "situational",
    ):

        status = "requires_category_expansion"

    else:

        status = "research_candidate"

    return {
        "central_feature_id":
            f"{engine}__{family}__{feature}",
        "source_engine": engine,
        "feature_family": family,
        "source_feature_name": feature,
        "source_table": table,
        "source_classification": classification,
        "source_registry_version": source_version,
        "join_keys": ",".join(join_keys),
        "candidate_feature": candidate,
        "current_game_excluded":
            current_game_excluded,
        "integration_status": status,
        "research_only": True,
        "publication_time_verified": False,
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
        "central_registry_version": VERSION,
    }


def load_player_registry():

    source = query("""
        SELECT *
        FROM player_feature_registry
    """)

    records = []

    for row in source.itertuples(index=False):

        candidate = bool(row.candidate_feature)

        table = PLAYER_TABLES.get(
            row.feature_family
        )

        historical_families = (
            "rolling_performance",
            "season_performance",
            "season_production",
            "weighted_efficiency",
            "historical_variability",
            "historical_role_trend",
            "historical_coverage",
        )

        current_game_excluded = (
            True
            if candidate
            and row.feature_family
            in historical_families
            else None
        )

        records.append(make_record(
            "player",
            row.feature_family,
            row.column_name,
            table,
            row.category,
            candidate=candidate,
            current_game_excluded=(
                current_game_excluded
            ),
            source_version=row.registry_version,
            join_keys=PLAYER_KEYS,
        ))

    return records


def load_participation_registry():

    source = query("""
        SELECT *
        FROM participation_feature_registry
    """)

    records = []

    for row in source.itertuples(index=False):

        lagged = (
            row.feature_family in (
                "snap_history",
                "lagged_features",
            )
            and row.classification
                == "lagged_research_candidate"
        )

        records.append(make_record(
            "participation",
            row.feature_family,
            row.feature_name,
            row.storage_table,
            row.classification,
            current_game_excluded=(
                True if lagged else None
            ),
            source_version=row.registry_version,
            join_keys=PLAYER_KEYS,
        ))

    return records


def load_defense_registry():

    source = query("""
        SELECT *
        FROM defense_feature_registry
    """)

    records = []

    for row in source.itertuples(index=False):

        keys = (
            "season",
            "game_id",
            "defense_team",
        ) + DEFENSE_EXTRA_KEYS.get(
            row.feature_family,
            (),
        )

        records.append(make_record(
            "defense",
            row.feature_family,
            row.feature_name,
            f"defense_history_{row.feature_family}",
            row.source_type,
            current_game_excluded=(
                bool(row.current_game_excluded)
            ),
            source_version=row.registry_version,
            join_keys=keys,
        ))

    return records


def load_environment_registry():

    source = query("""
        SELECT *
        FROM environment_feature_registry
    """)

    records = []

    for row in source.itertuples(index=False):

        records.append(make_record(
            "environment",
            row.feature_family,
            row.feature_name,
            f"environment_history_{row.feature_family}",
            "lagged_historical_research",
            current_game_excluded=(
                bool(row.current_game_excluded)
            ),
            source_version=row.registry_version,
            join_keys=(
                "season",
                "game_id",
                "offense_team",
            ),
        ))

    return records


def build_central_registry():

    records = (
        load_player_registry()
        + load_participation_registry()
        + load_defense_registry()
        + load_environment_registry()
    )

    registry = pd.DataFrame(records)

    schema = load_physical_schema()

    registry["physical_data_type"] = [
        schema.get((table, feature))
        for table, feature in zip(
            registry["source_table"],
            registry["source_feature_name"],
        )
    ]

    registry["physical_column_resolved"] = (
        registry["physical_data_type"].notna()
    )

    registry["current_game_excluded"] = (
        registry["current_game_excluded"]
        .astype("boolean")
    )

    unresolved = (
        registry["candidate_feature"]
        & ~registry["physical_column_resolved"]
    )

    registry.loc[
        unresolved,
        "integration_status",
    ] = "unresolved_source_column"

    missing_keys = []

    for row in registry.itertuples(index=False):

        if not row.candidate_feature:

            missing_keys.append("")
            continue

        keys = row.join_keys.split(",")

        missing = [
            key for key in keys
            if (row.source_table, key)
            not in schema
        ]

        missing_keys.append(
            ",".join(missing)
        )

    registry["missing_source_join_keys"] = (
        missing_keys
    )

    invalid_keys = (
        registry["candidate_feature"]
        & registry["missing_source_join_keys"].ne("")
    )

    registry.loc[
        invalid_keys,
        "integration_status",
    ] = "unresolved_source_join_keys"

    if registry[
        "central_feature_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate central feature identifiers"
        )

    return registry.sort_values(
        [
            "source_engine",
            "feature_family",
            "source_feature_name",
        ]
    ).reset_index(drop=True)


def get_research_candidates(registry=None):

    if registry is None:

        registry = build_central_registry()

    return registry.loc[
        registry["candidate_feature"]
        & registry["physical_column_resolved"]
        & registry["missing_source_join_keys"].eq("")
    ].copy()


def get_approved_training_features():

    return []


def get_approved_pregame_features():

    return []


def get_approved_chronological_research_features():

    from dual_validation_tiers import (
        CHRONOLOGICAL_RESEARCH_FEATURE_IDS,
    )

    return list(
        CHRONOLOGICAL_RESEARCH_FEATURE_IDS
    )


def get_approved_chronological_research_pregame_features():

    return get_approved_chronological_research_features()
