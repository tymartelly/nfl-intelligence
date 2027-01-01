
"""Controlled historical player weather research."""

import numpy as np
import pandas as pd

from player_weather_sensitivity import (
    SUPPORTED_POSITIONS,
    SUPPORTED_WEATHER_DIMENSIONS,
    WEATHER_REFERENCE_CONDITIONS,
    POSITION_PERFORMANCE_METRICS,
)

from player_weather_usage import (
    USAGE_METRICS,
    load_player_weather_usage,
)

WEATHER_CONTROLS_VERSION = "1.0.0"

MIN_MATCHED_GROUPS = 10
MIN_CONDITION_GAMES = 20
MIN_REFERENCE_GAMES = 20

CONTROL_KEYS = [
    "player_id",
    "season",
]


def classify_controlled_reliability(
    matched_groups,
    condition_games,
    reference_games,
):

    minimum_games = min(
        condition_games,
        reference_games,
    )

    if matched_groups >= 100 and minimum_games >= 100:
        return "large_sample"

    if matched_groups >= 30 and minimum_games >= 50:
        return "moderate_sample"

    if (
        matched_groups >= MIN_MATCHED_GROUPS
        and condition_games >= MIN_CONDITION_GAMES
        and reference_games >= MIN_REFERENCE_GAMES
    ):
        return "limited_sample"

    return "insufficient_sample"


def prepare_controlled_sample(
    frame,
    position,
    weather_dimension,
    metric,
    condition,
    *,
    additional_controls=(),
):

    reference = WEATHER_REFERENCE_CONDITIONS[
        weather_dimension
    ]

    keys = list(dict.fromkeys(
        CONTROL_KEYS + list(additional_controls)
    ))

    columns = list(dict.fromkeys(
        keys + [
            "game_id",
            "model_position",
            weather_dimension,
            metric,
        ]
    ))

    selected = frame.loc[
        frame["model_position"].eq(position)
        & frame[weather_dimension].isin([
            condition,
            reference,
        ]),
        columns,
    ].copy()

    selected[metric] = pd.to_numeric(
        selected[metric],
        errors="coerce",
    )

    selected = selected.loc[
        selected[metric].notna()
        & np.isfinite(selected[metric])
    ]

    selected = selected.dropna(subset=keys)

    selected["condition_indicator"] = (
        selected[weather_dimension]
        .eq(condition)
        .astype(int)
    )

    counts = selected.groupby(
        keys,
        observed=True,
    )["condition_indicator"].transform("nunique")

    # Retain only groups observed under both
    # the selected and reference conditions.

    selected = selected.loc[counts.eq(2)].copy()

    return selected, keys


def calculate_clustered_difference(
    sample,
    metric,
    keys,
):

    if sample.empty:
        return None

    grouped = sample.groupby(
        keys,
        observed=True,
    )

    x = (
        sample["condition_indicator"]
        - grouped["condition_indicator"].transform("mean")
    ).to_numpy(dtype=float)

    y = (
        sample[metric]
        - grouped[metric].transform("mean")
    ).to_numpy(dtype=float)

    denominator = float(np.dot(x, x))

    if denominator <= 0:
        return None

    coefficient = float(
        np.dot(x, y) / denominator
    )

    residual = y - coefficient * x

    cluster_scores = pd.DataFrame({
        "game_id": sample["game_id"].to_numpy(),
        "score": x * residual,
    }).groupby("game_id")["score"].sum()

    clusters = len(cluster_scores)

    groups = sample[keys].drop_duplicates().shape[0]

    n = len(sample)

    standard_error = np.nan

    if clusters > 1 and n > groups + 1:

        correction = (
            clusters / (clusters - 1)
            * (n - 1) / (n - groups - 1)
        )

        variance = (
            correction
            * np.square(cluster_scores).sum()
            / denominator ** 2
        )

        standard_error = float(
            np.sqrt(max(variance, 0))
        )

    return {
        "adjusted_difference": coefficient,
        "clustered_standard_error": standard_error,
        "confidence_interval_lower": (
            coefficient - 1.96 * standard_error
        ),
        "confidence_interval_upper": (
            coefficient + 1.96 * standard_error
        ),
        "game_clusters": clusters,
        "matched_groups": groups,
    }


def summarize_controlled_weather(
    frame,
    position,
    weather_dimension,
    metric,
    *,
    additional_controls=(),
):

    if position not in SUPPORTED_POSITIONS:
        raise ValueError("Unsupported position")

    if weather_dimension not in SUPPORTED_WEATHER_DIMENSIONS:
        raise ValueError("Unsupported weather dimension")

    reference = WEATHER_REFERENCE_CONDITIONS[
        weather_dimension
    ]

    position_frame = frame.loc[
        frame["model_position"].eq(position)
    ]

    conditions = (
        position_frame[weather_dimension]
        .dropna()
        .unique()
    )

    records = []

    for condition in conditions:

        if condition == reference:
            continue

        sample, keys = prepare_controlled_sample(
            frame,
            position,
            weather_dimension,
            metric,
            condition,
            additional_controls=additional_controls,
        )

        exposed = sample.loc[
            sample["condition_indicator"].eq(1)
        ]

        baseline = sample.loc[
            sample["condition_indicator"].eq(0)
        ]

        condition_games = exposed["game_id"].nunique()
        reference_games = baseline["game_id"].nunique()

        matched_groups = (
            sample[keys].drop_duplicates().shape[0]
        )

        reliability = classify_controlled_reliability(
            matched_groups,
            condition_games,
            reference_games,
        )

        available = (
            reliability != "insufficient_sample"
        )

        result = None

        if available:

            result = calculate_clustered_difference(
                sample,
                metric,
                keys,
            )

        available = (
            available and result is not None
        )

        condition_mean = (
            float(exposed[metric].mean())
            if len(exposed) else np.nan
        )

        reference_mean = (
            float(baseline[metric].mean())
            if len(baseline) else np.nan
        )

        adjusted = (
            result["adjusted_difference"]
            if available else np.nan
        )

        lower = (
            result["confidence_interval_lower"]
            if available else np.nan
        )

        upper = (
            result["confidence_interval_upper"]
            if available else np.nan
        )

        records.append({
            "position": position,
            "weather_dimension": weather_dimension,
            "condition": str(condition),
            "reference_condition": str(reference),
            "metric": metric,
            "control_method": "+".join(keys),
            "matched_groups": matched_groups,
            "unique_players": sample[
                "player_id"
            ].nunique(),
            "condition_records": len(exposed),
            "reference_records": len(baseline),
            "condition_games": condition_games,
            "reference_games": reference_games,
            "condition_mean": condition_mean,
            "reference_mean": reference_mean,
            "unadjusted_difference": (
                condition_mean - reference_mean
                if available else np.nan
            ),
            "adjusted_difference": adjusted,
            "adjusted_percentage_difference": (
                100 * adjusted / reference_mean
                if available and reference_mean > 0
                else np.nan
            ),
            "clustered_standard_error": (
                result["clustered_standard_error"]
                if available else np.nan
            ),
            "confidence_interval_lower": lower,
            "confidence_interval_upper": upper,
            "game_clusters": (
                result["game_clusters"]
                if available else sample["game_id"].nunique()
            ),
            "interval_excludes_zero": (
                bool(lower > 0 or upper < 0)
                if available
                and np.isfinite(lower)
                and np.isfinite(upper)
                else pd.NA
            ),
            "sample_reliability": reliability,
            "comparison_available": available,
            "analysis_type":
                "controlled_historical_association",
            "schema_version": WEATHER_CONTROLS_VERSION,
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        })

    return pd.DataFrame(records)


def build_controlled_weather_analysis(
    frame,
    *,
    positions=None,
    dimensions=None,
    additional_controls=(),
):

    positions = (
        SUPPORTED_POSITIONS
        if positions is None else positions
    )

    dimensions = (
        SUPPORTED_WEATHER_DIMENSIONS
        if dimensions is None else dimensions
    )

    results = []

    for position in positions:

        metrics = tuple(dict.fromkeys(
            POSITION_PERFORMANCE_METRICS[position]
            + USAGE_METRICS[position]
        ))

        for dimension in dimensions:

            for metric in metrics:

                summary = summarize_controlled_weather(
                    frame,
                    position,
                    dimension,
                    metric,
                    additional_controls=additional_controls,
                )

                if not summary.empty:
                    results.append(summary)

    if not results:
        return pd.DataFrame()

    return pd.concat(
        results,
        ignore_index=True,
    )

WEATHER_CONTROL_CONFIGURATIONS = {
    "player_season": (),
    "opponent_adjusted": (
        "opponent_team",
    ),
    "venue_adjusted": (
        "physical_venue_id",
    ),
    "opponent_venue_adjusted": (
        "opponent_team",
        "physical_venue_id",
    ),
}


def build_extended_weather_controls(
    frame,
    *,
    positions=None,
    dimensions=None,
    configurations=None,
):

    configurations = (
        tuple(WEATHER_CONTROL_CONFIGURATIONS)
        if configurations is None
        else tuple(configurations)
    )

    results = []

    for configuration in configurations:

        if configuration not in WEATHER_CONTROL_CONFIGURATIONS:
            raise ValueError(
                f"Unknown configuration: {configuration}"
            )

        controls = WEATHER_CONTROL_CONFIGURATIONS[
            configuration
        ]

        missing = set(controls) - set(frame.columns)

        if missing:
            raise ValueError(
                f"Missing control columns: {sorted(missing)}"
            )

        analysis = build_controlled_weather_analysis(
            frame,
            positions=positions,
            dimensions=dimensions,
            additional_controls=controls,
        )

        if analysis.empty:
            continue

        analysis["control_configuration"] = configuration

        analysis["opponent_controlled"] = (
            "opponent_team" in controls
        )

        analysis["venue_controlled"] = (
            "physical_venue_id" in controls
        )

        analysis["causal_interpretation_supported"] = False

        results.append(analysis)

    if not results:
        return pd.DataFrame()

    return pd.concat(
        results,
        ignore_index=True,
    )


def summarize_control_coverage(analysis):

    return (
        analysis.groupby(
            "control_configuration",
            as_index=False,
        )
        .agg(
            total_comparisons=(
                "comparison_available", "size"
            ),
            available_comparisons=(
                "comparison_available", "sum"
            ),
            median_matched_groups=(
                "matched_groups", "median"
            ),
            median_game_clusters=(
                "game_clusters", "median"
            ),
        )
        .assign(
            unavailable_comparisons=lambda x: (
                x["total_comparisons"]
                - x["available_comparisons"]
            ),
            availability_pct=lambda x: (
                100 * x["available_comparisons"]
                / x["total_comparisons"]
            ),
        )
    )

