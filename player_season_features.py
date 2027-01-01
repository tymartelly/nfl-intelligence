
import numpy as np
import pandas as pd

from player_rolling_features import (
    build_player_rolling_features,
    get_rolling_metrics,
)

from player_usage import safe_divide


SEASON_SCHEMA_VERSION = "1.0.0"


CUMULATIVE_METRICS = [
    "attempts",
    "completions",
    "passing_yards",
    "passing_tds",
    "passing_interceptions",
    "sacks_suffered",
    "passing_attempts_plus_sacks",
    "passing_air_yards",
    "carries",
    "rushing_yards",
    "rushing_tds",
    "targets",
    "receptions",
    "receiving_yards",
    "receiving_tds",
    "receiving_air_yards",
    "receiving_yards_after_catch",
    "total_touches",
    "total_opportunities",
    "scrimmage_yards",
    "scrimmage_tds",
    "team_pass_attempts",
    "team_attempts_plus_sacks",
    "team_carries",
    "team_targets",
    "team_receptions",
    "team_receiving_air_yards",
    "team_touches",
    "team_opportunities",
    "filtered_qb_dropbacks",
    "filtered_qb_scrambles",
    "filtered_red_zone_pass_attempts",
    "filtered_red_zone_carries",
    "filtered_red_zone_targets",
    "filtered_red_zone_receptions",
    "filtered_inside_10_carries",
    "filtered_inside_10_targets",
    "filtered_inside_5_carries",
    "filtered_inside_5_targets",
    "filtered_goal_to_go_play_carries",
    "filtered_goal_to_go_play_targets",
]


WEIGHTED_METRICS = {
    "completion_pct": (
        "completions", "attempts", 100
    ),
    "passing_yards_per_attempt": (
        "passing_yards", "attempts", 1
    ),
    "passing_td_rate": (
        "passing_tds", "attempts", 1
    ),
    "interception_rate": (
        "passing_interceptions", "attempts", 1
    ),
    "sack_rate": (
        "sacks_suffered",
        "passing_attempts_plus_sacks",
        1,
    ),
    "yards_per_carry": (
        "rushing_yards", "carries", 1
    ),
    "rushing_td_rate": (
        "rushing_tds", "carries", 1
    ),
    "catch_rate": (
        "receptions", "targets", 1
    ),
    "yards_per_target": (
        "receiving_yards", "targets", 1
    ),
    "yards_per_reception": (
        "receiving_yards", "receptions", 1
    ),
    "average_depth_of_target": (
        "receiving_air_yards", "targets", 1
    ),
    "yac_per_reception": (
        "receiving_yards_after_catch",
        "receptions",
        1,
    ),
    "receiving_td_rate": (
        "receiving_tds", "targets", 1
    ),
    "yards_per_touch": (
        "scrimmage_yards", "total_touches", 1
    ),
    "pass_attempt_share": (
        "attempts", "team_pass_attempts", 1
    ),
    "passing_opportunity_share": (
        "passing_attempts_plus_sacks",
        "team_attempts_plus_sacks",
        1,
    ),
    "carry_share": (
        "carries", "team_carries", 1
    ),
    "target_share": (
        "targets", "team_targets", 1
    ),
    "reception_share": (
        "receptions", "team_receptions", 1
    ),
    "air_yards_share": (
        "receiving_air_yards",
        "team_receiving_air_yards",
        1,
    ),
    "touch_share": (
        "total_touches", "team_touches", 1
    ),
    "opportunity_share": (
        "total_opportunities",
        "team_opportunities",
        1,
    ),
}


def calculate_season_features(players):
    """Calculate same-season prior-game summaries."""

    players = players.copy()

    players = players.sort_values(
        [
            "player_id",
            "season",
            "game_order_timestamp",
            "game_id",
        ]
    ).reset_index(drop=True)

    metrics = list(dict.fromkeys(
        get_rolling_metrics()
        + CUMULATIVE_METRICS
    ))

    missing = [
        metric for metric in metrics
        if metric not in players.columns
    ]
    for metric in missing:
        players[metric] = np.nan

    grouping = [
        players["player_id"],
        players["season"],
    ]

    numeric = players[metrics].apply(
        pd.to_numeric,
        errors="coerce",
    ).astype("float64")

    numeric = numeric.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    # Shift before calculating any season summaries.

    prior = numeric.groupby(
        grouping,
        sort=False,
    ).shift(1)

    counts = (
        prior.notna()
        .astype("int64")
        .groupby(grouping, sort=False)
        .cumsum()
    )

    sums = (
        prior.fillna(0)
        .groupby(grouping, sort=False)
        .cumsum()
    )

    # Preserve missing values where no valid
    # historical observations exist.

    sums = sums.mask(counts.eq(0))

    means = sums.div(
        counts.where(counts.gt(0))
    )

    features = {}

    features["std_games_recorded"] = (
        players.groupby(
            ["player_id", "season"],
            sort=False,
        ).cumcount()
    )

    for metric in metrics:

        features[
            f"std_{metric}_mean"
        ] = means[metric]

        features[
            f"std_{metric}_sample_count"
        ] = counts[metric]

    for metric in CUMULATIVE_METRICS:

        features[
            f"std_{metric}_observed_total"
        ] = sums[metric]

        features[
            f"std_{metric}_complete"
        ] = (
            counts[metric].eq(
                features["std_games_recorded"]
            )
            & features["std_games_recorded"].gt(0)
        )

    # Weighted rates use only games in which
    # both numerator and denominator are known.

    for metric, definition in WEIGHTED_METRICS.items():

        numerator, denominator, scale = definition

        paired = (
            prior[numerator].notna()
            & prior[denominator].notna()
        )

        numerator_total = (
            prior[numerator]
            .where(paired, 0)
            .groupby(grouping, sort=False)
            .cumsum()
        )

        denominator_total = (
            prior[denominator]
            .where(paired, 0)
            .groupby(grouping, sort=False)
            .cumsum()
        )

        paired_count = (
            paired.astype("int64")
            .groupby(grouping, sort=False)
            .cumsum()
        )

        weighted = safe_divide(
            numerator_total,
            denominator_total,
        ) * scale

        features[
            f"std_weighted_{metric}"
        ] = weighted.mask(paired_count.eq(0))

        features[
            f"std_weighted_{metric}_sample_count"
        ] = paired_count

    features["std_weighted_wopr"] = (
        1.5 * features["std_weighted_target_share"]
        + 0.7 * features["std_weighted_air_yards_share"]
    )

    season_frame = pd.DataFrame(
        features,
        index=players.index,
    )

    players = pd.concat(
        [players, season_frame],
        axis=1,
    )

    players["season_feature_schema_version"] = (
        SEASON_SCHEMA_VERSION
    )

    players["season_feature_scope"] = (
        "same_season_prior_recorded_games"
    )

    players["pregame_feature_eligible"] = False

    return players


def build_player_season_features(
    start_season=2016,
    end_season=2026,
):
    """Build rolling and season-to-date features."""

    players, diagnostics = (
        build_player_rolling_features(
            start_season=start_season,
            end_season=end_season,
        )
    )

    original_count = len(players)

    players = calculate_season_features(players)

    if len(players) != original_count:
        raise ValueError(
            "Season features changed row count"
        )

    diagnostics["season_feature_records"] = (
        len(players)
    )

    diagnostics["season_cumulative_metrics"] = (
        len(CUMULATIVE_METRICS)
    )

    diagnostics["season_weighted_metrics"] = (
        len(WEIGHTED_METRICS)
    )

    return players, diagnostics
