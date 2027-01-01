"""Conservative historical feature dependency registry."""

import pandas as pd

from historical_source_policy import (
    assess_source_dependencies,
)

VERSION = "1.0.0"

ENGINE_DEPENDENCIES = {

    "player": (
        "schedules",
        "player_stats",
        "team_stats",
        "play_by_play",
    ),

    "participation": (
        "schedules",
        "player_stats",
        "snap_counts",
        "weekly_rosters",
        "depth_charts",
        "injury_reports",
        "play_by_play",
        "play_participation",
    ),

    "defense": (
        "schedules",
        "player_stats",
        "team_stats",
        "play_by_play",
        "play_participation",
    ),

    "environment": (
        "schedules",
        "team_stats",
        "play_by_play",
        "snap_counts",
        "weekly_rosters",
        "injury_reports",
        "observed_weather",
    ),
}

FAMILY_DEPENDENCIES = {

    ("defense", "position"): (
        "schedules",
        "player_stats",
    ),

    ("environment", "weather"): (
        "schedules",
        "observed_weather",
    ),

    ("environment", "schedule"): (
        "schedules",
    ),
}


def get_candidate_dependencies(engine, family):

    engine = str(engine).strip().lower()
    family = str(family).strip().lower()

    dependencies = FAMILY_DEPENDENCIES.get(
        (engine, family)
    )

    if dependencies is not None:
        return dependencies

    return ENGINE_DEPENDENCIES.get(
        engine,
        ("unregistered_dataset",),
    )


def assess_feature_dependencies(
    engine,
    family,
    season,
):

    dependencies = get_candidate_dependencies(
        engine,
        family,
    )

    assessment = assess_source_dependencies(
        dependencies,
        season,
    )

    return {
        "source_engine": engine,
        "feature_family": family,
        "season": season,
        "candidate_dependencies": dependencies,
        "dependency_count": len(dependencies),
        "season_end_restriction_present": (
            assessment[
                "season_end_restriction_present"
            ]
        ),
        "unknown_source_present": (
            assessment["unknown_source_present"]
        ),
        "dependency_mapping_verified": False,
        "observation_lineage_verified": False,
        "model_training_eligible": False,
        "research_only": True,
        "dependency_version": VERSION,
    }


def build_feature_dependency_catalog(registry):

    required = {
        "source_engine",
        "feature_family",
    }

    if not required.issubset(registry.columns):
        raise ValueError("Missing registry columns")

    families = registry[
        ["source_engine", "feature_family"]
    ].drop_duplicates()

    return pd.DataFrame([
        assess_feature_dependencies(
            row.source_engine,
            row.feature_family,
            season,
        )
        for row in families.itertuples(index=False)
        for season in range(2016, 2027)
    ])
