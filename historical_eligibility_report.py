"""Unified historical feature eligibility reassessment."""

from pathlib import Path

import duckdb
import pandas as pd

from historical_feature_dependencies import (
    build_feature_dependency_catalog,
)

VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")

DEVELOPMENT_SEASONS = tuple(range(2016, 2023))
VALIDATION_SEASONS = (2023, 2024)
HOLDOUT_SEASONS = (2025, 2026)

RESEARCH_SEASONS = (
    DEVELOPMENT_SEASONS + VALIDATION_SEASONS
)


def load_eligibility_inputs(database_path=DB_PATH):

    connection = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        registry = connection.execute("""
            SELECT *
            FROM central_feature_registry
        """).fetchdf()

        temporal = connection.execute("""
            SELECT *
            FROM central_temporal_catalog
        """).fetchdf()

    finally:

        connection.close()

    return registry, temporal


def build_historical_eligibility_report(
    database_path=DB_PATH,
):

    registry, temporal = load_eligibility_inputs(
        database_path
    )

    required = {
        "central_feature_id",
        "source_engine",
        "feature_family",
        "candidate_feature",
        "current_game_excluded",
    }

    if not required.issubset(registry.columns):
        raise ValueError(
            "Missing registry columns: "
            + str(required - set(registry.columns))
        )

    if registry["central_feature_id"].duplicated().any():
        raise ValueError("Duplicate feature identifiers")

    if "central_feature_id" not in temporal.columns:
        raise ValueError("Missing temporal identifiers")

    if temporal["central_feature_id"].duplicated().any():
        raise ValueError("Duplicate temporal identifiers")

    temporal_fields = [
        column
        for column in (
            "central_feature_id",
            "temporal_validation_status",
            "lineage_verified",
            "source_completion_verified",
            "source_publication_verified",
        )
        if column in temporal.columns
    ]

    features = registry.merge(
        temporal[temporal_fields],
        on="central_feature_id",
        how="left",
        validate="one_to_one",
        suffixes=("", "_temporal"),
        indicator="temporal_record_match",
    )

    dependencies = build_feature_dependency_catalog(
        registry
    )

    dependencies = dependencies.loc[
        dependencies["season"].isin(
            RESEARCH_SEASONS
        )
    ].copy()

    features = features.merge(
        dependencies[
            [
                "source_engine",
                "feature_family",
                "season",
                "candidate_dependencies",
                "season_end_restriction_present",
                "unknown_source_present",
            ]
        ],
        on=[
            "source_engine",
            "feature_family",
        ],
        how="left",
        validate="many_to_many",
    )

    if features["season"].isna().any():
        raise ValueError("Missing dependency policies")

    features["research_priority"] = (
        "supplemental_evidence_required"
    )

    core = features["source_engine"].eq("player")

    core |= (
        features["source_engine"].eq("defense")
        & features["feature_family"].eq("position")
    )

    core |= (
        features["source_engine"].eq("environment")
        & features["feature_family"].eq("schedule")
    )

    features.loc[
        core,
        "research_priority",
    ] = "core_evidence_priority"

    retrospective = (
        features["season_end_restriction_present"]
        .eq(True)
    )

    retrospective |= (
        features["source_engine"].eq("environment")
        & features["feature_family"].eq("weather")
    )

    features.loc[
        retrospective,
        "research_priority",
    ] = "restricted_retrospective"

    unresolved = (
        features["unknown_source_present"].eq(True)
        | features["temporal_record_match"].ne("both")
    )

    features.loc[
        unresolved,
        "research_priority",
    ] = "unresolved_source"

    if "integration_status" in features.columns:

        unresolved_integration = features[
            "integration_status"
        ].isin([
            "unresolved_source_column",
            "unresolved_join_keys",
        ])

        features.loc[
            unresolved_integration,
            "research_priority",
        ] = "unresolved_source"

    candidate = (
        features["candidate_feature"]
        .eq(True)
        .fillna(False)
    )

    features.loc[
        ~candidate,
        "research_priority",
    ] = "excluded_non_candidate"

    features["current_game_exclusion_unverified"] = (
        ~features["current_game_excluded"]
        .eq(True)
        .fillna(False)
    )

    features["exact_observation_lineage_verified"] = False

    features["historical_completion_verified"] = False

    features["historical_publication_verified"] = False

    features["historical_schedule_verified"] = False

    features["pregame_population_verified"] = False

    features["pregame_feature_eligible"] = False

    features["model_training_eligible"] = False

    features["research_only"] = True

    features["eligibility_version"] = VERSION

    if features.duplicated(
        ["central_feature_id", "season"]
    ).any():
        raise ValueError(
            "Duplicate feature-season assessments"
        )

    return features


def summarize_historical_eligibility(features):

    return (
        features.groupby(
            [
                "source_engine",
                "research_priority",
            ],
            dropna=False,
        )
        .agg(
            feature_definitions=(
                "central_feature_id",
                "nunique",
            ),
            feature_season_records=(
                "season",
                "size",
            ),
            approved_records=(
                "model_training_eligible",
                "sum",
            ),
        )
        .reset_index()
    )


def build_eligibility_blockers(features):

    candidates = features.loc[
        features["candidate_feature"].eq(True)
    ]

    return pd.DataFrame([
        {
            "blocker": "current_game_exclusion",
            "affected_records": int(
                candidates[
                    "current_game_exclusion_unverified"
                ].sum()
            ),
            "resolved": False,
        },
        *[
            {
                "blocker": blocker,
                "affected_records": len(candidates),
                "resolved": False,
            }
            for blocker in (
                "exact_observation_lineage",
                "authenticated_game_completion",
                "authenticated_source_publication",
                "historical_schedule_availability",
                "pregame_player_population",
                "explicit_feature_approval",
            )
        ],
    ])


def get_approved_historical_features():

    return []


def require_historical_training_authorization():

    raise PermissionError(
        "Historical feature eligibility remains unresolved."
    )
