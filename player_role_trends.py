
import numpy as np
import pandas as pd

from player_variability import (
    build_player_variability,
)


ROLE_TREND_SCHEMA_VERSION = "1.0.0"

RECENT_WINDOW = 3
BASELINE_WINDOW = 5

ROLE_METRICS = [
    # Quarterback workload
    "attempts",
    "passing_attempts_plus_sacks",
    "pass_attempt_share",
    "passing_opportunity_share",
    "filtered_qb_dropbacks",
    "filtered_qb_scrambles",

    # Rushing workload
    "carries",
    "carry_share",
    "filtered_non_scramble_carries",

    # Receiving workload
    "targets",
    "receptions",
    "calculated_target_share",
    "calculated_air_yards_share",
    "receiving_air_yards",
    "calculated_wopr",

    # Combined involvement
    "total_touches",
    "total_opportunities",
    "touch_share",
    "opportunity_share",

    # Scoring opportunities
    "filtered_red_zone_pass_attempts",
    "filtered_red_zone_carries",
    "filtered_red_zone_targets",
    "filtered_inside_10_carries",
    "filtered_inside_10_targets",
    "filtered_inside_5_carries",
    "filtered_inside_5_targets",
    "filtered_goal_to_go_play_carries",
    "filtered_goal_to_go_play_targets",
    "filtered_red_zone_carries_share",
    "filtered_red_zone_targets_share",
]


POSITION_ROLE_METRICS = {
    "QB": "passing_attempts_plus_sacks",
    "RB": "total_opportunities",
    "WR": "targets",
    "TE": "targets",
}


def calculate_role_trends(players):
    """Calculate non-overlapping historical role trends."""

    players = players.sort_values(
        [
            "player_id",
            "season",
            "game_order_timestamp",
            "game_id",
        ]
    ).reset_index(drop=True)

    missing = [
        metric for metric in ROLE_METRICS
        if metric not in players.columns
    ]

    if missing:
        raise ValueError(
            f"Missing role metrics: {missing}"
        )

    grouping = [
        players["player_id"],
        players["season"],
    ]

    numeric = players[ROLE_METRICS].apply(
        pd.to_numeric,
        errors="coerce",
    ).astype("float64")

    numeric = numeric.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    def align(frame):
        return frame.reset_index(
            level=[0, 1],
            drop=True,
        ).reindex(players.index)

    # Recent window: previous three games.
    recent_source = numeric.groupby(
        grouping,
        sort=False,
    ).shift(1)

    # Earlier baseline: games four through eight
    # before the current game.
    baseline_source = numeric.groupby(
        grouping,
        sort=False,
    ).shift(RECENT_WINDOW + 1)

    recent = recent_source.groupby(
        grouping,
        sort=False,
    ).rolling(
        RECENT_WINDOW,
        min_periods=1,
    )

    baseline = baseline_source.groupby(
        grouping,
        sort=False,
    ).rolling(
        BASELINE_WINDOW,
        min_periods=1,
    )

    recent_means = align(recent.mean())

    baseline_means = align(baseline.mean())

    recent_counts = align(
        recent.count()
    ).fillna(0).astype("int64")

    baseline_counts = align(
        baseline.count()
    ).fillna(0).astype("int64")

    features = {}

    for metric in ROLE_METRICS:

        prefix = f"role_{metric}"

        recent_mean = recent_means[metric]
        baseline_mean = baseline_means[metric]

        recent_count = recent_counts[metric]
        baseline_count = baseline_counts[metric]

        # Require complete non-overlapping windows
        # for direct role-change comparisons.
        comparable = (
            recent_count.eq(RECENT_WINDOW)
            & baseline_count.eq(BASELINE_WINDOW)
        )

        difference = (
            recent_mean - baseline_mean
        ).where(comparable)

        # Relative changes are not meaningful for
        # zero or negative baseline values.
        relative_change = difference.div(
            baseline_mean.where(
                comparable
                & baseline_mean.gt(0)
                & recent_mean.ge(0)
            )
        ).replace(
            [np.inf, -np.inf],
            np.nan,
        )

        features[
            f"{prefix}_recent_mean"
        ] = recent_mean

        features[
            f"{prefix}_baseline_mean"
        ] = baseline_mean

        features[
            f"{prefix}_recent_sample_count"
        ] = recent_count

        features[
            f"{prefix}_baseline_sample_count"
        ] = baseline_count

        features[
            f"{prefix}_comparable"
        ] = comparable

        features[
            f"{prefix}_absolute_change"
        ] = difference

        features[
            f"{prefix}_relative_change"
        ] = relative_change

    # Previous recorded game context.
    groups = players.groupby(
        ["player_id", "season"],
        sort=False,
    )

    previous_team = groups[
        "team_normalized"
    ].shift(1)

    previous_game = groups[
        "game_order_timestamp"
    ].shift(1)

    team_known = (
        previous_team.notna()
        & players["team_normalized"].notna()
    )

    features["role_previous_recorded_team"] = (
        previous_team
    )

    features["role_team_changed"] = (
        players["team_normalized"]
        .ne(previous_team)
        .astype("boolean")
        .mask(~team_known)
    )

    features["role_days_since_previous_game"] = (
        (
            players["game_order_timestamp"]
            - previous_game
        ).dt.total_seconds() / 86400
    )

    # Position-specific primary workload indicator.
    primary_metric = players[
        "model_position"
    ].map(POSITION_ROLE_METRICS)

    features["role_primary_metric"] = primary_metric

    primary_recent = pd.Series(
        np.nan,
        index=players.index,
        dtype="float64",
    )

    primary_baseline = primary_recent.copy()
    primary_change = primary_recent.copy()
    primary_relative = primary_recent.copy()

    primary_comparable = pd.Series(
        False,
        index=players.index,
        dtype="bool",
    )

    for position, metric in POSITION_ROLE_METRICS.items():

        mask = players["model_position"].eq(
            position
        )

        prefix = f"role_{metric}"

        primary_recent.loc[mask] = features[
            f"{prefix}_recent_mean"
        ].loc[mask]

        primary_baseline.loc[mask] = features[
            f"{prefix}_baseline_mean"
        ].loc[mask]

        primary_change.loc[mask] = features[
            f"{prefix}_absolute_change"
        ].loc[mask]

        primary_relative.loc[mask] = features[
            f"{prefix}_relative_change"
        ].loc[mask]

        primary_comparable.loc[mask] = features[
            f"{prefix}_comparable"
        ].loc[mask]

    features["role_primary_recent_mean"] = (
        primary_recent
    )

    features["role_primary_baseline_mean"] = (
        primary_baseline
    )

    features["role_primary_absolute_change"] = (
        primary_change
    )

    features["role_primary_relative_change"] = (
        primary_relative
    )

    features["role_primary_comparable"] = (
        primary_comparable
    )

    role_frame = pd.DataFrame(
        features,
        index=players.index,
    )

    players = pd.concat(
        [players, role_frame],
        axis=1,
    )

    if players.columns.duplicated().any():
        raise ValueError(
            "Duplicate role feature names"
        )

    players["role_trend_schema_version"] = (
        ROLE_TREND_SCHEMA_VERSION
    )

    players["role_trend_scope"] = (
        "same_season_nonoverlapping_prior_games"
    )

    players["pregame_feature_eligible"] = False

    return players


def build_player_role_trends(
    start_season=2016,
    end_season=2026,
):
    """Build historical player role trend features."""

    players, diagnostics = (
        build_player_variability(
            start_season=start_season,
            end_season=end_season,
        )
    )

    original_count = len(players)
    original_columns = len(players.columns)

    players = calculate_role_trends(players)

    if len(players) != original_count:
        raise ValueError(
            "Role trends changed player row count"
        )

    diagnostics["role_trend_records"] = len(players)

    diagnostics["role_trend_metrics"] = len(
        ROLE_METRICS
    )

    diagnostics["role_trend_columns_added"] = (
        len(players.columns) - original_columns
    )

    diagnostics["role_primary_comparable_records"] = (
        int(players["role_primary_comparable"].sum())
    )

    return players, diagnostics
