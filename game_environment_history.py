"""Vectorized historical game environment features."""

import numpy as np
import pandas as pd

from game_environment_source import KEYS

from game_environment_metrics import (
    build_game_environment,
)

from game_environment_external import (
    build_external_environment,
)

VERSION = "1.0.0"

WINDOWS = (3, 5, 8)

GROUP_KEYS = [
    "season",
    "offense_team",
]

REGULAR_ONLY = {
    "volume",
    "pace",
    "tendencies",
    "script",
    "efficiency",
}

EXCLUDED = {
    "season",
    "week",
    "offense_game_number",
    "research_only",
    "publication_time_verified",
    "pregame_feature_eligible",
    "model_training_eligible",
}

OPPONENT_METRICS = {
    "volume": [
        "full_game_offensive_plays",
        "full_game_dropbacks",
        "full_game_designed_rushes",
    ],
    "pace": [
        "same_team_clock_gap_seconds_proxy",
        "neutral_clock_gap_seconds_proxy",
    ],
    "tendencies": [
        "dropback_rate",
        "designed_rush_rate",
        "neutral_dropback_rate",
        "no_huddle_rate",
    ],
    "script": [
        "leading_play_share",
        "trailing_play_share",
        "leading_dropback_rate",
        "trailing_dropback_rate",
    ],
    "efficiency": [
        "offensive_epa_per_play",
        "offensive_success_rate",
        "offensive_yards_per_play",
        "red_zone_epa_per_play",
        "turnover_per_play_rate",
    ],
    "scoring": [
        "team_points",
        "opponent_points",
        "game_total_points",
    ],
}


def add_flags(frame, family):

    frame = frame.copy()

    frame["environment_family"] = family
    frame["environment_history_version"] = VERSION
    frame["environment_data_type"] = (
        "lagged_historical_research"
    )

    frame["research_only"] = True
    frame["publication_time_verified"] = False
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return frame


def select_metrics(frame):

    metrics = []

    for column in frame.columns:

        if column in EXCLUDED or column in KEYS:
            continue

        if column.endswith(
            (
                "_sample_count",
                "_known_records",
                "_complete",
            )
        ):
            continue

        if pd.api.types.is_numeric_dtype(
            frame[column]
        ):

            metrics.append(column)

    return metrics


def grouped_window(
    values,
    groups,
    window,
    operation,
):

    grouped = values.groupby(
        groups,
        sort=False,
        dropna=False,
    )

    minimum = 2 if operation == "std" else 1

    if window is None:

        calculation = grouped.expanding(
            min_periods=minimum
        )

    else:

        calculation = grouped.rolling(
            window,
            min_periods=minimum,
        )

    result = getattr(
        calculation,
        operation,
    )()

    result.index = result.index.droplevel(
        list(range(len(groups)))
    )

    return result.reindex(values.index)


def calculate_environment_history(
    actuals,
    context,
    family,
):

    if actuals.duplicated(KEYS).any():
        raise ValueError(
            f"Duplicate actual records: {family}"
        )

    timeline = context.copy()

    if family in REGULAR_ONLY:

        timeline = timeline.loc[
            timeline["game_type"].eq("REG")
        ].copy()

    metrics = select_metrics(actuals)

    sample_columns = [
        f"{metric}_sample_count"
        for metric in metrics
        if f"{metric}_sample_count"
        in actuals.columns
    ]

    frame = timeline[
        KEYS + ["game_order_timestamp"]
    ].merge(
        actuals[
            KEYS + metrics + sample_columns
        ],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    frame = frame.sort_values(
        GROUP_KEYS
        + ["game_order_timestamp", "game_id"]
    ).reset_index(drop=True)

    if frame["game_order_timestamp"].isna().any():
        raise ValueError("Missing game timestamp")

    if frame.duplicated(
        GROUP_KEYS + ["game_order_timestamp"]
    ).any():

        raise ValueError(
            "Ambiguous chronological ordering"
        )

    groups = [
        frame[column]
        for column in GROUP_KEYS
    ]

    numeric = frame[metrics].astype(
        "float64"
    ).replace(
        [np.inf, -np.inf],
        np.nan,
    )

    prior = numeric.groupby(
        groups,
        sort=False,
    ).shift(1)

    result = frame[KEYS].copy()

    result["env_prior_games"] = (
        frame.groupby(
            GROUP_KEYS,
            sort=False,
        ).cumcount()
    )

    blocks = [result]

    weighted_metrics = [
        metric for metric in metrics
        if f"{metric}_sample_count"
        in sample_columns
        and not metric.endswith(
            "_count"
        )
        and not metric.startswith(
            ("full_game_", "env_")
        )
    ]

    if weighted_metrics:

        weights = pd.DataFrame({
            metric: pd.to_numeric(
                frame[f"{metric}_sample_count"],
                errors="coerce",
            ).astype(float)
            for metric in weighted_metrics
        })

        weights = weights.where(
            weights.gt(0)
            & numeric[weighted_metrics].notna()
        )

        weighted_values = (
            numeric[weighted_metrics]
            * weights
        )

        prior_weights = weights.groupby(
            groups,
            sort=False,
        ).shift(1)

        prior_weighted = weighted_values.groupby(
            groups,
            sort=False,
        ).shift(1)

    for window in (*WINDOWS, None):

        prefix = (
            f"env_last_{window}"
            if window is not None
            else "env_season"
        )

        for operation in (
            "mean",
            "std",
            "count",
        ):

            values = grouped_window(
                prior,
                groups,
                window,
                operation,
            )

            suffix = operation

            if operation == "count":

                values = values.fillna(
                    0
                ).astype("int32")

                suffix = "sample_count"

            values.columns = [
                f"{prefix}_{metric}_{suffix}"
                for metric in values.columns
            ]

            blocks.append(values)

        if weighted_metrics:

            numerator = grouped_window(
                prior_weighted,
                groups,
                window,
                "sum",
            )

            denominator = grouped_window(
                prior_weights,
                groups,
                window,
                "sum",
            )

            pooled = numerator.div(
                denominator.where(
                    denominator.gt(0)
                )
            )

            pooled.columns = [
                f"{prefix}_{metric}_weighted_mean"
                for metric in weighted_metrics
            ]

            denominator.columns = [
                f"{prefix}_{metric}_observed_plays"
                for metric in weighted_metrics
            ]

            blocks.extend([
                pooled,
                denominator.fillna(0),
            ])

    result = pd.concat(
        blocks,
        axis=1,
    )

    return add_flags(
        result,
        family,
    )


def build_opponent_environment(
    context,
    history,
):

    result = context[
        KEYS + ["opponent_team"]
    ].copy()

    for family, metrics in (
        OPPONENT_METRICS.items()
    ):

        source = history[family]

        selected = []

        for metric in metrics:

            for prefix in (
                "env_last_3",
                "env_last_5",
                "env_last_8",
                "env_season",
            ):

                for suffix in (
                    "mean",
                    "std",
                    "sample_count",
                ):

                    column = (
                        f"{prefix}_{metric}_{suffix}"
                    )

                    if column in source.columns:

                        selected.append(column)

        opponent = source[
            KEYS + selected
        ].copy()

        opponent = opponent.rename(
            columns={
                "offense_team": "opponent_team",
                **{
                    column:
                    f"opp_{family}_{column}"
                    for column in selected
                },
            }
        )

        result = result.merge(
            opponent,
            on=[
                "season",
                "game_id",
                "opponent_team",
            ],
            how="left",
            validate="one_to_one",
        )

    return add_flags(
        result,
        "opponent",
    )


def build_environment_registry(history):

    records = []

    for family, frame in history.items():

        for column in frame.columns:

            if not column.startswith(
                (
                    "env_last_",
                    "env_season_",
                    "opp_",
                )
            ):

                continue

            records.append({
                "feature_family": family,
                "feature_name": column,
                "feature_dtype": str(
                    frame[column].dtype
                ),
                "registry_version": VERSION,
                "current_game_excluded": True,
                "research_only": True,
                "publication_time_verified": False,
                "pregame_feature_eligible": False,
                "model_training_eligible": False,
            })

    registry = pd.DataFrame(records)

    if registry.duplicated(
        ["feature_family", "feature_name"]
    ).any():

        raise ValueError(
            "Duplicate environment features"
        )

    return registry


def get_approved_environment_features():

    return []


def build_environment_datasets(season):

    core = build_game_environment(season)

    context = core["context"]

    actuals = {
        **core["families"],
        **build_external_environment(season),
    }

    history = {}

    for family, frame in actuals.items():

        history[family] = (
            calculate_environment_history(
                frame,
                context,
                family,
            )
        )

    history["opponent"] = (
        build_opponent_environment(
            context,
            history,
        )
    )

    registry = build_environment_registry(
        history
    )

    return {
        "season": season,
        "context": context,
        "actuals": actuals,
        "history": history,
        "registry": registry,
        "source": core["source"],
        "diagnostics": core["diagnostics"],
    }
