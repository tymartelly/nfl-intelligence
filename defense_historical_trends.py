"""Vectorized historical defensive trends."""

import numpy as np
import pandas as pd

from defense_game_context import load_defensive_game_context

WINDOWS = (3, 5, 8)

KEYS = [
    "season",
    "game_id",
    "defense_team",
]

EXTRA_KEYS = {
    "position": ["model_position"],
    "explosive": ["explosive_definition"],
    "coverage": [
        "coverage_category",
        "coverage_label",
    ],
    "front": ["box_category"],
    "situational": [
        "situation",
        "play_category",
    ],
}

EXCLUDED_COLUMNS = {
    "season",
    "week",
    "game_id",
    "defense_team",
    "offense_team",
    "opponent_team",
    "home_team",
    "away_team",
    "home_score",
    "away_score",
    "defense_home",
    "defense_game_number",
    "game_order_timestamp",
    "research_only",
    "publication_time_verified",
    "pregame_feature_eligible",
    "model_training_eligible",
}


def select_metrics(frame):

    return [
        column
        for column in frame.columns
        if column not in EXCLUDED_COLUMNS
        and pd.api.types.is_numeric_dtype(
            frame[column]
        )
        and not pd.api.types.is_bool_dtype(
            frame[column]
        )
        and not column.endswith(
            (
                "_sample_count",
                "_known_records",
                "_complete",
            )
        )
    ]

VERSION = "1.2.0"

EXTRA_KEYS = {
    **EXTRA_KEYS,
    "adjusted": ["model_position"],
}


def grouped_window(frame, groups, window, operation):

    grouped = frame.groupby(
        groups,
        sort=False,
        dropna=False,
    )

    minimum = 2 if operation == "std" else 1

    if window is None:

        rolling = grouped.expanding(
            min_periods=minimum
        )

    else:

        rolling = grouped.rolling(
            window,
            min_periods=minimum,
        )

    result = getattr(rolling, operation)()

    result.index = result.index.droplevel(
        list(range(len(groups)))
    )

    return result.reindex(frame.index)


def calculate_defensive_history(
    frame,
    family,
    metrics=None,
    context=None,
):

    extra_keys = EXTRA_KEYS.get(family, [])

    keys = KEYS + extra_keys

    if frame.duplicated(keys).any():
        raise ValueError(
            f"Duplicate records: {family}"
        )

    if frame[keys].isna().any().any():
        raise ValueError(
            f"Missing identifiers: {family}"
        )

    if context is None:
        context = load_defensive_game_context()

    context = context.copy()

    context = context.loc[
        context["season"].isin(
            frame["season"].unique()
        )
    ]

    if family not in ("position", "adjusted"):

        context = context.loc[
            context["game_type"].eq("REG")
        ]

    context = context[
        KEYS + [
            "game_order_timestamp",
            "defense_game_number",
        ]
    ]

    metrics = (
        select_metrics(frame)
        if metrics is None
        else list(metrics)
    )

    if family == "adjusted":

        metrics = [
            metric for metric in metrics
            if metric.startswith("adj_")
        ]

    if not metrics:
        raise ValueError(
            f"No metrics selected: {family}"
        )

    missing = set(metrics) - set(frame.columns)

    if missing:
        raise ValueError(
            f"Missing metrics: {sorted(missing)}"
        )

    sample_columns = [
        f"{metric}_sample_count"
        for metric in metrics
        if f"{metric}_sample_count" in frame.columns
    ]

    observations = frame[
        list(dict.fromkeys(
            keys + metrics + sample_columns
        ))
    ].copy()

    if extra_keys:

        category_keys = [
            "season", "defense_team"
        ] + extra_keys

        dated = observations[keys].merge(
            context[
                KEYS + ["game_order_timestamp"]
            ],
            on=KEYS,
            how="left",
            validate="many_to_one",
        )

        if dated["game_order_timestamp"].isna().any():
            raise ValueError(
                f"Unmatched category chronology: {family}"
            )

        categories = (
            dated.groupby(
                category_keys,
                dropna=False,
                as_index=False,
            )["game_order_timestamp"]
            .min()
            .rename(columns={
                "game_order_timestamp":
                    "category_first_observed"
            })
        )

        timeline = context.merge(
            categories,
            on=["season", "defense_team"],
            how="inner",
        )

    else:

        timeline = context.copy()

    data = timeline.merge(
        observations,
        on=keys,
        how="left",
        validate="one_to_one",
    )

    group_keys = [
        "season",
        "defense_team",
    ] + extra_keys

    data = data.sort_values(
        group_keys
        + ["game_order_timestamp", "game_id"]
    ).reset_index(drop=True)

    if data.duplicated(
        group_keys + ["game_order_timestamp"]
    ).any():

        raise ValueError(
            f"Ambiguous chronology: {family}"
        )

    groups = [
        data[column]
        for column in group_keys
    ]

    values = data[metrics].apply(
        pd.to_numeric,
        errors="coerce",
    ).astype(float)

    values = values.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    prior = values.groupby(
        groups,
        sort=False,
        dropna=False,
    ).shift(1)

    prior_games = data.groupby(
        group_keys,
        sort=False,
        dropna=False,
    ).cumcount()

    blocks = [
        data[keys].copy(),
        prior_games.rename("def_prior_games"),
    ]

    for window in (*WINDOWS, None):

        prefix = (
            "def_season"
            if window is None
            else f"def_last_{window}"
        )

        for operation, suffix in [
            ("mean", "mean"),
            ("std", "std"),
            ("count", "sample_count"),
        ]:

            result = grouped_window(
                prior,
                groups,
                window,
                operation,
            )

            if operation == "count":

                result = result.fillna(0).astype(
                    "int32"
                )

            result.columns = [
                f"{prefix}_{metric}_{suffix}"
                for metric in metrics
            ]

            blocks.append(result)

    weighted_metrics = [
        metric for metric in metrics
        if f"{metric}_sample_count" in data.columns
    ]

    if weighted_metrics:

        weights = data[
            [
                f"{metric}_sample_count"
                for metric in weighted_metrics
            ]
        ].apply(
            pd.to_numeric,
            errors="coerce",
        ).astype(float)

        weights.columns = weighted_metrics

        weights = weights.where(
            weights.gt(0)
            & values[weighted_metrics].notna()
        )

        weighted_values = (
            values[weighted_metrics] * weights
        )

        prior_weighted = weighted_values.groupby(
            groups,
            sort=False,
            dropna=False,
        ).shift(1)

        prior_weights = weights.groupby(
            groups,
            sort=False,
            dropna=False,
        ).shift(1)

        for window in (*WINDOWS, None):

            prefix = (
                "def_season"
                if window is None
                else f"def_last_{window}"
            )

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

            blocks.append(pooled)

            blocks.append(
                denominator.fillna(0)
            )

    output = pd.concat(
        blocks,
        axis=1,
    )

    if extra_keys:

        if family in ("position", "adjusted"):

            known_position = data[
                "model_position"
            ].isin(["QB", "RB", "WR", "TE"])

            output = output.loc[
                known_position
            ].copy()

        else:

            previously_observed = (
                data["game_order_timestamp"]
                > data["category_first_observed"]
            )

            output = output.loc[
                previously_observed
            ].copy()

    output["defense_feature_family"] = family

    output["defense_history_version"] = VERSION

    output["defense_data_type"] = (
        "lagged_historical_research"
    )

    output["research_only"] = True
    output["publication_time_verified"] = False
    output["pregame_feature_eligible"] = False
    output["model_training_eligible"] = False

    return output


def build_defensive_historical_trends(datasets):

    context = load_defensive_game_context()

    results = {}

    for family, frame in datasets.items():

        if frame.empty:
            continue

        print(
            f"Building optimized history: {family}",
            flush=True,
        )

        results[family] = (
            calculate_defensive_history(
                frame,
                family,
                context=context,
            )
        )

    return results
