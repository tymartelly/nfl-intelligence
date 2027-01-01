"""Position-specific statistical model research profiles."""

from dataclasses import dataclass, asdict

from player_model_registry import (
    build_model_registry,
    get_model_definition,
)

VERSION = "1.0.0"

POSITION_FEATURE_GROUPS = {
    "QB": (
        "passing_volume",
        "passing_efficiency",
        "rushing_usage",
        "pressure",
        "offensive_line",
        "defensive_matchup",
        "game_environment",
        "player_availability",
    ),
    "RB": (
        "rushing_volume",
        "rushing_efficiency",
        "receiving_usage",
        "red_zone_usage",
        "offensive_line",
        "defensive_matchup",
        "game_environment",
        "player_availability",
    ),
    "WR": (
        "receiving_volume",
        "target_share",
        "air_yards",
        "receiving_efficiency",
        "participation",
        "red_zone_usage",
        "coverage",
        "game_environment",
        "player_availability",
    ),
    "TE": (
        "receiving_volume",
        "target_share",
        "receiving_efficiency",
        "participation",
        "red_zone_usage",
        "coverage",
        "defensive_matchup",
        "game_environment",
        "player_availability",
    ),
}

TARGET_FEATURE_GROUPS = {
    "passing_yards": (
        "passing_volume",
        "passing_efficiency",
        "pressure",
        "offensive_line",
    ),
    "passing_tds": (
        "passing_volume",
        "passing_efficiency",
        "red_zone_usage",
        "scoring_environment",
    ),
    "rushing_yards": (
        "rushing_volume",
        "rushing_usage",
        "rushing_efficiency",
        "offensive_line",
    ),
    "rushing_tds": (
        "rushing_volume",
        "red_zone_usage",
        "goal_line_usage",
        "scoring_environment",
    ),
    "receiving_yards": (
        "receiving_volume",
        "target_share",
        "air_yards",
        "receiving_efficiency",
    ),
    "receptions": (
        "receiving_volume",
        "target_share",
        "participation",
        "receiving_efficiency",
    ),
    "receiving_tds": (
        "receiving_volume",
        "red_zone_usage",
        "target_share",
        "scoring_environment",
    ),
}


@dataclass(frozen=True)
class PositionModelProfile:

    model_id: str
    position: str
    outcome: str
    outcome_type: str
    position_feature_groups: tuple
    priority_feature_groups: tuple
    candidate_methods: tuple
    minimum_development_records: int
    research_only: bool = True
    training_authorized: bool = False
    prediction_authorized: bool = False
    profile_version: str = VERSION


def build_position_profiles():

    profiles = []

    for model in build_model_registry():

        profiles.append(
            PositionModelProfile(
                model_id=model.model_id,
                position=model.position,
                outcome=model.outcome,
                outcome_type=model.outcome_type,
                position_feature_groups=(
                    POSITION_FEATURE_GROUPS[
                        model.position
                    ]
                ),
                priority_feature_groups=(
                    TARGET_FEATURE_GROUPS[
                        model.outcome
                    ]
                ),
                candidate_methods=tuple(
                    model.candidate_methods
                ),
                minimum_development_records=500,
            )
        )

    return tuple(profiles)


def get_position_profile(position, outcome):

    definition = get_model_definition(
        position,
        outcome,
    )

    for profile in build_position_profiles():

        if profile.model_id == definition.model_id:

            return profile

    raise ValueError(
        "Position model profile unavailable"
    )


def export_position_profiles():

    return [
        asdict(profile)
        for profile in build_position_profiles()
    ]
