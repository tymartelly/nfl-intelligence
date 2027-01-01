
import numpy as np
import pandas as pd

from player_season_features import (
    build_player_season_features,
)


VARIABILITY_SCHEMA_VERSION = "1.0.0"

VARIABILITY_WINDOWS = (3, 5, 8)

VARIABILITY_METRICS = [
    # Quarterback production
    "attempts",
    "completions",
    "passing_yards",
    "passing_tds",
    "passing_interceptions",
    "passing_yards_per_attempt",
    "completion_pct",

    # Rushing production
    "carries",
    "rushing_yards",
    "rushing_tds",
    "yards_per_carry",
    "carry_share",

    # Receiving production
    "targets",
    "receptions",
    "receiving_yards",
    "receiving_tds",
    "catch_rate",
    "yards_per_target",
    "yards_per_reception",
    "receiving_air_yards",
    "average_depth_of_target",
    "calculated_target_share",
    "calculated_air_yards_share",

    # Combined workload
    "total_touches",
    "total_opportunities",
    "scrimmage_yards",
    "scrimmage_tds",
    "yards_per_touch",
    "touch_share",
    "opportunity_share",

    # Situational workload
    "filtered_qb_dropbacks",
    "filtered_qb_scrambles",
    "filtered_red_zone_pass_attempts",
    "filtered_red_zone_carries",
    "filtered_red_zone_targets",
    "filtered_inside_5_carries",
    "filtered_inside_5_targets",
]


CV_METRICS = {
    "attempts",
    "completions",
    "passing_yards",
    "passing_tds",
    "carries",
    "rushing_yards",
    "rushing_tds",
    "targets",
    "receptions",
    "receiving_yards",
    "receiving_tds",
    "total_touches",
    "total_opportunities",
    "scrimmage_yards",
    "scrimmage_tds",
    "filtered_qb_dropbacks",
    "filtered_qb_scrambles",
    "filtered_red_zone_pass_attempts",
    "filtered_red_zone_carries",
    "filtered_red_zone_targets",
    "filtered_inside_5_carries",
    "filtered_inside_5_targets",
}


def calculate_variability_features(players):
    """Calculate prior-game variability statistics."""

    players = players.copy()

    players = players.sort_values(
        [
            "player_id",
            "season",
            "game_order_timestamp",
            "game_id",
        ]
    ).reset_index(drop=True)

    missing = [
        metric for metric in VARIABILITY_METRICS
        if metric not in players.columns
    ]

    if missing:
        raise ValueError(
            f"Missing variability metrics: {missing}"
        )

    grouping = [
        players["player_id"],
        players["season"],
    ]

    numeric = players[
        VARIABILITY_METRICS
    ].apply(
        pd.to_numeric,
        errors="coerce",
    ).astype("float64")

    numeric = numeric.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    # Exclude current-game statistics.

    prior = numeric.groupby(
        grouping,
        sort=False,
    ).shift(1)

    def align(frame):
        return frame.reset_index(
            level=[0, 1],
            drop=True,
        ).reindex(players.index)

    feature_frames = []

    scopes = [
        (f"last_{window}", window)
        for window in VARIABILITY_WINDOWS
    ]

    scopes.append(("std", None))

    for prefix, window in scopes:

        grouped = prior.groupby(
            grouping,
            sort=False,
        )

        if window is None:

            historical = grouped.expanding(
                min_periods=1,
            )

        else:

            historical = grouped.rolling(
                window=window,
                min_periods=1,
            )

        counts = align(
            historical.count()
        ).fillna(0).astype("int64")

        means = align(historical.mean())

        standard_deviations = align(
            historical.std(ddof=1)
        )

        medians = align(
            historical.median()
        )

        minimums = align(
            historical.min()
        )

        maximums = align(
            historical.max()
        )

        q10 = align(
            historical.quantile(0.10)
        )

        q25 = align(
            historical.quantile(0.25)
        )

        q75 = align(
            historical.quantile(0.75)
        )

        q90 = align(
            historical.quantile(0.90)
        )

        features = {}

        for metric in VARIABILITY_METRICS:

            name = f"{prefix}_{metric}"

            count = counts[metric]

            features[
                f"{name}_variability_sample_count"
            ] = count

            features[
                f"{name}_standard_deviation"
            ] = standard_deviations[
                metric
            ].where(count.ge(2))

            features[
                f"{name}_median"
            ] = medians[metric]

            features[
                f"{name}_minimum"
            ] = minimums[metric]

            features[
                f"{name}_maximum"
            ] = maximums[metric]

            # Require at least four observations
            # for quartile-based summaries.

            features[
                f"{name}_p25"
            ] = q25[metric].where(count.ge(4))

            features[
                f"{name}_p75"
            ] = q75[metric].where(count.ge(4))

            features[
                f"{name}_iqr"
            ] = (
                q75[metric] - q25[metric]
            ).where(count.ge(4))

            # Require at least eight observations
            # for lower and upper tail summaries.

            features[
                f"{name}_p10"
            ] = q10[metric].where(count.ge(8))

            features[
                f"{name}_p90"
            ] = q90[metric].where(count.ge(8))

            if metric in CV_METRICS:

                mean = means[metric]

                valid = (
                    count.ge(2)
                    & mean.gt(0)
                    & minimums[metric].ge(0)
                )

                features[
                    f"{name}_coefficient_of_variation"
                ] = (
                    standard_deviations[metric]
                    .div(mean.where(valid))
                    .replace(
                        [np.inf, -np.inf],
                        np.nan,
                    )
                )

        feature_frames.append(
            pd.DataFrame(
                features,
                index=players.index,
            )
        )

    players = pd.concat(
        [players, *feature_frames],
        axis=1,
    )

    if players.columns.duplicated().any():
        raise ValueError(
            "Duplicate variability feature names"
        )

    players["variability_schema_version"] = (
        VARIABILITY_SCHEMA_VERSION
    )

    players["variability_scope"] = (
        "same_season_prior_recorded_games"
    )

    players["pregame_feature_eligible"] = False

    return players


def build_player_variability(
    start_season=2016,
    end_season=2026,
):
    """Build the complete variability dataset."""

    players, diagnostics = (
        build_player_season_features(
            start_season=start_season,
            end_season=end_season,
        )
    )

    original_count = len(players)
    original_columns = len(players.columns)

    players = calculate_variability_features(
        players
    )

    if len(players) != original_count:
        raise ValueError(
            "Variability calculation changed row count"
        )

    diagnostics["variability_records"] = (
        len(players)
    )

    diagnostics["variability_metrics"] = (
        len(VARIABILITY_METRICS)
    )

    diagnostics["variability_columns_added"] = (
        len(players.columns) - original_columns
    )

    return players, diagnostics
