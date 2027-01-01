"""Chronological opponent-adjusted defensive research."""

import pandas as pd

from defense_position import (
    build_position_defense,
    METRICS,
)

from defense_game_context import (
    align_position_defense,
)

VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "defense_team",
    "model_position",
]

MIN_PRIOR_GAMES = 3

ADJUSTMENT_METRICS = list(METRICS.values())


def calculate_opponent_adjustments(frame):

    frame = frame.copy()

    groups = [
        "season",
        "offense_team",
        "model_position",
    ]

    frame = frame.sort_values(
        groups + [
            "game_order_timestamp",
            "game_id",
        ]
    ).reset_index(drop=True)

    if frame.duplicated(
        groups + ["game_order_timestamp"]
    ).any():
        raise ValueError(
            "Conflicting offensive chronology"
        )

    output = frame[
        KEYS + [
            "offense_team",
            "game_order_timestamp",
            "defense_home",
            "game_type",
        ]
    ].copy()

    grouped = frame.groupby(
        groups, sort=False
    )

    output["opponent_prior_games"] = (
        grouped.cumcount()
    )

    features = {}

    for metric in ADJUSTMENT_METRICS:

        prior_mean = grouped[metric].transform(
            lambda x: x.shift(1).expanding(
                min_periods=MIN_PRIOR_GAMES
            ).mean()
        )

        prior_count = grouped[metric].transform(
            lambda x: x.shift(1).expanding(
                min_periods=1
            ).count()
        ).fillna(0)

        features[
            f"opp_prior_{metric}_mean"
        ] = prior_mean

        features[
            f"opp_prior_{metric}_sample_count"
        ] = prior_count

        features[
            f"adj_{metric}"
        ] = frame[metric] - prior_mean

    output = pd.concat(
        [
            output,
            pd.DataFrame(
                features, index=output.index
            ),
        ],
        axis=1,
    )

    output["adjustment_schema_version"] = VERSION

    output["adjustment_method"] = (
        "actual_minus_opponent_prior_season_mean"
    )

    output["research_only"] = True
    output["publication_time_verified"] = False
    output["pregame_feature_eligible"] = False
    output["model_training_eligible"] = False

    return output


def build_opponent_adjusted_defense():

    position = align_position_defense(
        build_position_defense()
    )

    return calculate_opponent_adjustments(
        position
    )
