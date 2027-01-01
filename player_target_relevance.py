"""Descriptive target-specific feature relevance."""

import pandas as pd

from player_position_profiles import (
    get_position_profile,
)

VERSION = "1.0.0"

GROUP_KEYWORDS = {
    "passing_volume": (
        "pass_attempt", "dropback", "completion",
    ),
    "passing_efficiency": (
        "passing_yards", "yards_per_attempt",
        "cpoe", "passing_epa",
    ),
    "rushing_volume": (
        "carries", "rush_attempt", "rushing_share",
    ),
    "rushing_usage": (
        "scramble", "carries", "rush_attempt",
    ),
    "rushing_efficiency": (
        "rushing_yards", "yards_per_carry",
        "rushing_epa",
    ),
    "receiving_volume": (
        "targets", "receptions",
    ),
    "target_share": (
        "target_share", "wopr",
    ),
    "air_yards": (
        "air_yards", "adot",
    ),
    "receiving_efficiency": (
        "receiving_yards", "yards_per_target",
        "catch_rate", "yards_per_reception",
    ),
    "red_zone_usage": (
        "red_zone", "redzone", "inside_20",
        "inside_10", "inside_5",
    ),
    "goal_line_usage": (
        "inside_5", "goal_to_go",
    ),
    "participation": (
        "snap", "participation", "on_field",
    ),
    "pressure": (
        "pressure", "sack", "pass_rusher",
    ),
    "offensive_line": (
        "offensive_line", "ol_continuity",
    ),
    "coverage": (
        "coverage", "man_zone",
    ),
    "scoring_environment": (
        "team_points", "game_total_points",
        "touchdown_rate", "scoring",
    ),
    "game_environment": (
        "pace", "neutral", "pass_rate",
        "game_script", "clock_gap",
    ),
    "defensive_matchup": (
        "defense", "defensive", "opponent",
    ),
    "player_availability": (
        "injury", "availability", "depth_role",
    ),
}


def identify_feature_groups(feature_name):

    name = str(feature_name).lower()

    return tuple(
        group
        for group, keywords in (
            GROUP_KEYWORDS.items()
        )
        if any(
            keyword in name
            for keyword in keywords
        )
    )


def build_target_relevance_catalog(
    registry,
    position,
    outcome,
):

    profile = get_position_profile(
        position,
        outcome,
    )

    if registry[
        "central_feature_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate feature identifiers"
        )

    priority = set(
        profile.priority_feature_groups
    )

    supporting = set(
        profile.position_feature_groups
    )

    records = []

    for row in registry.to_dict("records"):

        groups = set(
            identify_feature_groups(
                row["source_feature_name"]
            )
        )

        priority_matches = groups & priority

        supporting_matches = (
            groups & supporting
        )

        if priority_matches:

            classification = "priority_research"

        elif supporting_matches:

            classification = "supporting_research"

        else:

            classification = "unclassified_research"

        records.append({
            "central_feature_id": (
                row["central_feature_id"]
            ),
            "position": profile.position,
            "outcome": profile.outcome,
            "source_engine": row["source_engine"],
            "matched_groups": ";".join(
                sorted(groups)
            ),
            "priority_matches": len(
                priority_matches
            ),
            "supporting_matches": len(
                supporting_matches
            ),
            "relevance_classification": (
                classification
            ),
            "empirically_validated": False,
            "research_only": True,
            "model_training_eligible": False,
            "pregame_feature_eligible": False,
            "relevance_version": VERSION,
        })

    return pd.DataFrame(records)
