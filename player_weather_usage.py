
"""Historical weather usage and efficiency research."""

import numpy as np
import pandas as pd

from player_usage import build_player_game_usage

from player_weather_sensitivity import (
    DEFAULT_DB_PATH,
    SUPPORTED_POSITIONS,
    SUPPORTED_WEATHER_DIMENSIONS,
    WEATHER_REFERENCE_CONDITIONS,
    load_player_weather_dataset,
    classify_sample_size,
    classify_player_weather_sample,
)

WEATHER_USAGE_VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

USAGE_METRICS = {
    "QB": (
        "attempts",
        "completions",
        "passing_attempts_plus_sacks",
        "carries",
    ),
    "RB": (
        "carries",
        "targets",
        "receptions",
        "total_touches",
        "total_opportunities",
    ),
    "WR": (
        "targets",
        "receptions",
    ),
    "TE": (
        "targets",
        "receptions",
    ),
}

# Numerator, denominator, scaling factor.
# Aggregate ratios use pooled opportunities.

EFFICIENCY_METRICS = {
    "completion_pct": (
        "completions", "attempts", 100
    ),
    "passing_yards_per_attempt": (
        "passing_yards", "attempts", 1
    ),
    "passing_td_rate": (
        "passing_tds", "attempts", 100
    ),
    "sack_rate": (
        "sacks_suffered",
        "passing_attempts_plus_sacks",
        100,
    ),
    "yards_per_carry": (
        "rushing_yards", "carries", 1
    ),
    "catch_rate": (
        "receptions", "targets", 100
    ),
    "yards_per_target": (
        "receiving_yards", "targets", 1
    ),
    "yards_per_reception": (
        "receiving_yards", "receptions", 1
    ),
    "yards_per_touch": (
        "scrimmage_yards", "total_touches", 1
    ),
    "average_depth_of_target": (
        "receiving_air_yards", "targets", 1
    ),
}

POSITION_EFFICIENCY = {
    "QB": (
        "completion_pct",
        "passing_yards_per_attempt",
        "passing_td_rate",
        "sack_rate",
        "yards_per_carry",
    ),
    "RB": (
        "yards_per_carry",
        "catch_rate",
        "yards_per_target",
        "yards_per_reception",
        "yards_per_touch",
        "average_depth_of_target",
    ),
    "WR": (
        "catch_rate",
        "yards_per_target",
        "yards_per_reception",
        "average_depth_of_target",
    ),
    "TE": (
        "catch_rate",
        "yards_per_target",
        "yards_per_reception",
        "average_depth_of_target",
    ),
}


def load_player_weather_usage(
    *,
    start_season=2016,
    end_season=2026,
    database_path=DEFAULT_DB_PATH,
):

    weather = load_player_weather_dataset(
        start_season=start_season,
        end_season=end_season,
        database_path=database_path,
    )

    usage = build_player_game_usage(
        start_season=start_season,
        end_season=end_season,
        database_path=database_path,
    )
# Align team identifiers with the weather dataset.
    from team_identity import normalize_team

    usage = usage.copy()

    if "team_normalized" not in usage.columns:

        if "team" not in usage.columns:
            raise ValueError(
                "Player usage dataset has no team identifier"
            )

        usage["team_normalized"] = (
            usage["team"].map(normalize_team)
        )

    if usage["team_normalized"].isna().any():
        raise ValueError(
            "Missing normalized team identifiers"
        )

    required = set(KEYS)

    for metrics in USAGE_METRICS.values():
        required.update(metrics)

    for numerator, denominator, _ in (
        EFFICIENCY_METRICS.values()
    ):
        required.update([numerator, denominator])

    missing = required - set(usage.columns)

    if missing:
        raise ValueError(
            f"Missing usage columns: {sorted(missing)}"
        )

    additional = sorted(
        required - set(weather.columns)
    )

    merged = weather.merge(
        usage[KEYS + additional],
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator="usage_merge_status",
    )

    merged["usage_matched"] = merged[
        "usage_merge_status"
    ].eq("both")

    merged = merged.drop(
        columns="usage_merge_status"
    )

    merged["weather_usage_version"] = (
        WEATHER_USAGE_VERSION
    )

    merged["research_only"] = True
    merged["pregame_feature_eligible"] = False
    merged["model_training_eligible"] = False

    return merged


def summarize_metric(group, metric, metric_type):

    if metric_type == "usage":

        values = pd.to_numeric(
            group[metric],
            errors="coerce",
        )

        valid = (
            values.notna()
            & np.isfinite(values)
            & values.ge(0)
        )

        selected = group.loc[valid]
        values = values.loc[valid]

        return {
            "value": (
                float(values.mean())
                if len(values) else np.nan
            ),
            "median": (
                float(values.median())
                if len(values) else np.nan
            ),
            "player_records": len(selected),
            "unique_games": selected[
                "game_id"
            ].nunique(),
            "unique_players": selected[
                "player_id"
            ].nunique(),
            "total_opportunities": np.nan,
            "missing_metric_records": int(
                values.size == 0
            ) * len(group) if group.empty else (
                len(group) - len(selected)
            ),
            "aggregation_method": (
                "mean_per_recorded_player_game"
            ),
        }

    numerator, denominator, scale = (
        EFFICIENCY_METRICS[metric]
    )

    num = pd.to_numeric(
        group[numerator],
        errors="coerce",
    )

    den = pd.to_numeric(
        group[denominator],
        errors="coerce",
    )

    valid = (
        num.notna()
        & den.notna()
        & np.isfinite(num)
        & np.isfinite(den)
        & den.gt(0)
    )

    selected = group.loc[valid]

    total_num = num.loc[valid].sum()
    total_den = den.loc[valid].sum()

    return {
        "value": (
            float(scale * total_num / total_den)
            if total_den > 0 else np.nan
        ),
        "median": np.nan,
        "player_records": len(selected),
        "unique_games": selected[
            "game_id"
        ].nunique(),
        "unique_players": selected[
            "player_id"
        ].nunique(),
        "total_opportunities": float(total_den),
        "missing_metric_records": int(
            (num.isna() | den.isna()).sum()
        ),
        "aggregation_method": (
            "pooled_opportunity_weighted_ratio"
        ),
    }


def get_sample_label(summary, individual):

    if individual:
        return classify_player_weather_sample(
            summary["unique_games"]
        )

    return classify_sample_size(
        summary["player_records"],
        summary["unique_games"],
        summary["unique_players"],
    )


def summarize_weather_usage(
    frame,
    position,
    weather_dimension,
    *,
    player_id=None,
):

    position = str(position).upper()

    if position not in SUPPORTED_POSITIONS:
        raise ValueError("Unsupported position")

    if weather_dimension not in (
        SUPPORTED_WEATHER_DIMENSIONS
    ):
        raise ValueError(
            "Unsupported weather dimension"
        )

    selected = frame.loc[
        frame["model_position"].eq(position)
        & frame["usage_matched"]
        & frame[weather_dimension].notna()
    ].copy()

    if player_id is not None:

        selected = selected.loc[
            selected["player_id"].eq(player_id)
        ]

    reference_condition = (
        WEATHER_REFERENCE_CONDITIONS[
            weather_dimension
        ]
    )

    reference = selected.loc[
        selected[weather_dimension].eq(
            reference_condition
        )
    ]

    metrics = [
        (metric, "usage")
        for metric in USAGE_METRICS[position]
    ]

    metrics += [
        (metric, "efficiency")
        for metric in POSITION_EFFICIENCY[position]
    ]

    records = []

    for condition, group in selected.groupby(
        weather_dimension,
        observed=True,
        dropna=True,
    ):

        for metric, metric_type in metrics:

            current = summarize_metric(
                group, metric, metric_type
            )

            baseline = summarize_metric(
                reference, metric, metric_type
            )

            individual = player_id is not None

            sample = get_sample_label(
                current, individual
            )

            reference_sample = get_sample_label(
                baseline, individual
            )

            comparable = (
                sample != "insufficient_sample"
                and reference_sample
                    != "insufficient_sample"
                and pd.notna(current["value"])
                and pd.notna(baseline["value"])
            )

            difference = (
                current["value"] - baseline["value"]
                if comparable else np.nan
            )

            percentage = (
                100 * difference / baseline["value"]
                if comparable
                and baseline["value"] > 0
                else np.nan
            )

            records.append({
                "player_id": player_id,
                "position": position,
                "weather_dimension": weather_dimension,
                "condition": str(condition),
                "metric": metric,
                "metric_type": metric_type,
                **current,
                "reference_condition": str(
                    reference_condition
                ),
                "reference_value": baseline["value"],
                "reference_games": baseline[
                    "unique_games"
                ],
                "reference_opportunities": baseline[
                    "total_opportunities"
                ],
                "absolute_difference": difference,
                "percentage_difference": percentage,
                "sample_size": sample,
                "reference_sample_size": reference_sample,
                "comparison_available": comparable,
                "analysis_type":
                    "unadjusted_historical_association",
                "research_only": True,
                "pregame_feature_eligible": False,
                "model_training_eligible": False,
            })

    return pd.DataFrame(records)


def build_weather_usage_analysis(
    frame,
    *,
    position=None,
    player_id=None,
):

    positions = (
        SUPPORTED_POSITIONS
        if position is None
        else (str(position).upper(),)
    )

    results = []

    for selected_position in positions:

        for dimension in (
            SUPPORTED_WEATHER_DIMENSIONS
        ):

            summary = summarize_weather_usage(
                frame,
                selected_position,
                dimension,
                player_id=player_id,
            )

            if not summary.empty:
                results.append(summary)

    if not results:
        return pd.DataFrame()

    return pd.concat(
        results,
        ignore_index=True,
    )
