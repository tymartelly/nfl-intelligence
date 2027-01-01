"""Historical position-specific defensive performance."""

import numpy as np
import pandas as pd

from player_usage import build_player_game_usage
from team_identity import normalize_team

VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "defense_team",
    "model_position",
]

POSITIONS = ("QB", "RB", "WR", "TE")

METRICS = {
    "attempts": "passing_attempts_allowed",
    "completions": "completions_allowed",
    "passing_yards": "passing_yards_allowed",
    "passing_tds": "passing_tds_allowed",
    "passing_interceptions": "interceptions_recorded",
    "sacks_suffered": "sacks_recorded",
    "passing_air_yards": "passing_air_yards_allowed",
    "carries": "carries_allowed",
    "rushing_yards": "rushing_yards_allowed",
    "rushing_tds": "rushing_tds_allowed",
    "targets": "targets_allowed",
    "receptions": "receptions_allowed",
    "receiving_yards": "receiving_yards_allowed",
    "receiving_tds": "receiving_tds_allowed",
    "receiving_air_yards": "receiving_air_yards_allowed",
    "receiving_yards_after_catch": "yac_allowed",
    "total_touches": "touches_allowed",
    "total_opportunities": "opportunities_allowed",
    "scrimmage_yards": "scrimmage_yards_allowed",
    "scrimmage_tds": "scrimmage_tds_allowed",
}

RATIOS = {
    "completion_rate_allowed": (
        "completions_allowed",
        "passing_attempts_allowed",
    ),
    "passing_yards_per_attempt_allowed": (
        "passing_yards_allowed",
        "passing_attempts_allowed",
    ),
    "passing_td_rate_allowed": (
        "passing_tds_allowed",
        "passing_attempts_allowed",
    ),
    "interception_rate": (
        "interceptions_recorded",
        "passing_attempts_allowed",
    ),
    "rushing_yards_per_carry_allowed": (
        "rushing_yards_allowed",
        "carries_allowed",
    ),
    "rushing_td_rate_allowed": (
        "rushing_tds_allowed",
        "carries_allowed",
    ),
    "catch_rate_allowed": (
        "receptions_allowed",
        "targets_allowed",
    ),
    "receiving_yards_per_target_allowed": (
        "receiving_yards_allowed",
        "targets_allowed",
    ),
    "receiving_yards_per_reception_allowed": (
        "receiving_yards_allowed",
        "receptions_allowed",
    ),
    "receiving_td_rate_allowed": (
        "receiving_tds_allowed",
        "targets_allowed",
    ),
    "adot_allowed": (
        "receiving_air_yards_allowed",
        "targets_allowed",
    ),
    "yac_per_reception_allowed": (
        "yac_allowed",
        "receptions_allowed",
    ),
    "yards_per_touch_allowed": (
        "scrimmage_yards_allowed",
        "touches_allowed",
    ),
}


def safe_ratio(numerator, denominator):

    return numerator.div(
        denominator.where(denominator.gt(0))
    ).replace([np.inf, -np.inf], np.nan)


def calculate_position_defense(usage):

    required = {
        "season",
        "game_id",
        "player_id",
        "team_normalized",
        "opponent_team",
        "model_position",
        *METRICS,
    }

    missing = required - set(usage.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    frame = usage.loc[
        usage["model_position"].isin(POSITIONS)
    ].copy()

    frame["defense_team"] = (
        frame["opponent_team"].map(normalize_team)
    )

    frame["offense_team"] = (
        frame["team_normalized"].map(normalize_team)
    )

    if frame[KEYS].isna().any().any():
        raise ValueError("Missing defensive identifiers")

    if frame["defense_team"].eq(
        frame["offense_team"]
    ).any():
        raise ValueError("Invalid opposing team")

    player_keys = [
        "season",
        "game_id",
        "player_id",
        "offense_team",
    ]

    if frame.duplicated(player_keys).any():
        raise ValueError("Duplicate player-game records")

    grouped = frame.groupby(
        KEYS,
        sort=False,
        dropna=False,
    )

    result = grouped[list(METRICS)].sum(
        min_count=1
    ).rename(columns=METRICS)

    result["offensive_player_records"] = (
        grouped["player_id"].nunique()
    )

    result["offense_team"] = (
        grouped["offense_team"].first()
    )

    if grouped["offense_team"].nunique().gt(1).any():
        raise ValueError("Conflicting opposing offenses")

    for source, destination in METRICS.items():

        known = grouped[source].count()

        result[f"{destination}_known_records"] = known

        complete = known.eq(grouped.size())

        result[f"{destination}_complete"] = complete

        # Partial totals must not appear as complete totals.
        result[destination] = (
            result[destination].where(complete)
        )

    for name, (numerator, denominator) in RATIOS.items():

        result[name] = safe_ratio(
            result[numerator],
            result[denominator],
        )

    result["passing_attempts_plus_sacks_allowed"] = (
        result["passing_attempts_allowed"]
        + result["sacks_recorded"]
    )

    result["sack_rate"] = safe_ratio(
        result["sacks_recorded"],
        result["passing_attempts_plus_sacks_allowed"],
    )

    result = result.reset_index()

    result["defense_schema_version"] = VERSION

    result["defense_source"] = "player_stats"

    result["defense_data_type"] = (
        "historical_full_game_actual"
    )

    result["research_only"] = True
    result["publication_time_verified"] = False
    result["pregame_feature_eligible"] = False
    result["model_training_eligible"] = False

    return result


def build_position_defense():

    usage = build_player_game_usage()

    if "team_normalized" not in usage.columns:

        if "team" not in usage.columns:
            raise ValueError("Missing source team column")

        usage = usage.copy()

        usage["team_normalized"] = (
            usage["team"].map(normalize_team)
        )

    return calculate_position_defense(usage)
