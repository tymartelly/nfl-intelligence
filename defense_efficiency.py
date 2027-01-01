"""Comprehensive historical defensive efficiency research."""

import pandas as pd

from defense_play_source import load_defensive_plays

VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "defense_team",
]

SITUATIONS = {
    "red_zone": "is_red_zone",
    "inside_10": "is_inside_10",
    "inside_5": "is_inside_5",
    "third_down": "is_third_down",
    "goal_to_go": "is_goal_to_go",
    "short_yardage": "is_short_yardage",
}


def add_flags(frame, family):

    frame["defense_feature_family"] = family
    frame["defense_schema_version"] = VERSION

    frame["defense_data_type"] = (
        "historical_filtered_actual"
    )

    frame["research_only"] = True
    frame["publication_time_verified"] = False
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return frame


def summarize_plays(frame, extra_keys=None):

    keys = KEYS + (extra_keys or [])

    grouped = frame.groupby(
        keys, dropna=False, sort=False
    )

    result = grouped.size().rename(
        "eligible_plays"
    ).to_frame()

    metrics = {
        "epa": "epa_allowed",
        "success": "success_rate_allowed",
        "yards_gained": "yards_per_play_allowed",
    }

    for source, destination in metrics.items():

        result[destination] = grouped[source].mean()

        result[f"{destination}_sample_count"] = (
            grouped[source].count()
        )

    return result.reset_index()


def summarize_metric(frame, source, name, keys):

    grouped = frame.groupby(
        keys, dropna=False, sort=False
    )[source]

    return pd.concat(
        [
            grouped.mean().rename(name),
            grouped.count().rename(
                f"{name}_sample_count"
            ),
        ],
        axis=1,
    ).reset_index()


def attach_metric(result, frame, source, name, keys):

    metric = summarize_metric(
        frame, source, name, keys
    )

    return result.merge(
        metric,
        on=keys,
        how="left",
        validate="one_to_one",
    )


def build_passing_defense(plays):

    dropbacks = plays.loc[
        plays["is_dropback"]
    ].copy()

    attempts = plays.loc[
        plays["is_pass_attempt"]
    ].copy()

    result = summarize_plays(dropbacks)

    dropback_metrics = {
        "sack": "sack_rate",
        "qb_hit": "qb_hit_rate",
        "pressure_recorded": "pressure_rate",
        "number_of_pass_rushers": "mean_pass_rushers",
        "time_to_throw": "mean_time_to_throw",
    }

    attempt_metrics = {
        "complete_pass": "completion_rate_allowed",
        "passing_yards": "passing_yards_per_attempt",
        "pass_touchdown": "passing_td_rate_allowed",
        "interception": "interception_rate",
        "cpoe": "cpoe_allowed",
        "air_yards": "adot_allowed",
    }

    for source, name in dropback_metrics.items():

        result = attach_metric(
            result, dropbacks, source, name, KEYS
        )

    for source, name in attempt_metrics.items():

        result = attach_metric(
            result, attempts, source, name, KEYS
        )

    completions = attempts.loc[
        attempts["complete_pass"].eq(1)
    ]

    result = attach_metric(
        result,
        completions,
        "yards_after_catch",
        "yac_per_completion_allowed",
        KEYS,
    )

    return add_flags(result, "passing_defense")


def build_rushing_defense(plays):

    rushes = plays.loc[
        plays["is_designed_rush"]
    ].copy()

    result = summarize_plays(rushes)

    metrics = {
        "rushing_yards": "rushing_yards_per_carry",
        "rush_touchdown": "rushing_td_rate_allowed",
        "defenders_in_box": "mean_defenders_in_box",
    }

    for source, name in metrics.items():

        result = attach_metric(
            result, rushes, source, name, KEYS
        )

    return add_flags(result, "rushing_defense")


def build_explosive_defense(plays):

    definitions = [
        (
            "passing_20_plus",
            "is_pass_attempt",
            "passing_yards",
            20,
        ),
        (
            "passing_40_plus",
            "is_pass_attempt",
            "passing_yards",
            40,
        ),
        (
            "rushing_10_plus",
            "is_designed_rush",
            "rushing_yards",
            10,
        ),
        (
            "rushing_20_plus",
            "is_designed_rush",
            "rushing_yards",
            20,
        ),
    ]

    outputs = []

    for name, selector, metric, threshold in definitions:

        subset = plays.loc[plays[selector]].copy()

        subset["explosive_event"] = (
            subset[metric].ge(threshold)
            .astype("Float64")
            .where(subset[metric].notna())
        )

        grouped = subset.groupby(KEYS)

        result = grouped.agg(
            eligible_plays=("play_id", "size"),
            observed_plays=("explosive_event", "count"),
            explosive_plays=(
                "explosive_event",
                lambda x: x.sum(min_count=1),
            ),
            explosive_rate=("explosive_event", "mean"),
        ).reset_index()

        result["explosive_definition"] = name

        outputs.append(result)

    return add_flags(
        pd.concat(outputs, ignore_index=True),
        "explosive_defense",
    )


def build_coverage_defense(plays):

    dropbacks = plays.loc[
        plays["is_dropback"]
    ].copy()

    outputs = []

    for column in [
        "defense_man_zone_type",
        "defense_coverage_type",
    ]:

        subset = dropbacks.loc[
            dropbacks[column].notna()
        ].copy()

        if subset.empty:
            continue

        subset["coverage_label"] = subset[column]

        keys = KEYS + ["coverage_label"]

        result = summarize_plays(
            subset, ["coverage_label"]
        )

        attempts = subset.loc[
            subset["is_pass_attempt"]
        ]

        for source, name in {
            "complete_pass": "completion_rate_allowed",
            "passing_yards": "passing_yards_per_attempt",
            "pass_touchdown": "passing_td_rate_allowed",
            "cpoe": "cpoe_allowed",
        }.items():

            result = attach_metric(
                result, attempts, source, name, keys
            )

        result["coverage_category"] = column

        outputs.append(result)

    if not outputs:
        return pd.DataFrame()

    return add_flags(
        pd.concat(outputs, ignore_index=True),
        "coverage_defense",
    )


def build_front_defense(plays):

    rushes = plays.loc[
        plays["is_designed_rush"]
        & plays["defenders_in_box"].notna()
    ].copy()

    if rushes.empty:
        return pd.DataFrame()

    box = rushes["defenders_in_box"]

    rushes["box_category"] = "standard_7"

    rushes.loc[
        box.lt(7), "box_category"
    ] = "light_6_or_fewer"

    rushes.loc[
        box.gt(7), "box_category"
    ] = "heavy_8_or_more"

    result = summarize_plays(
        rushes, ["box_category"]
    )

    return add_flags(result, "front_defense")


def build_situational_defense(plays):

    outputs = []

    play_types = {
        "all": pd.Series(True, index=plays.index),
        "dropback": plays["is_dropback"],
        "designed_rush": plays["is_designed_rush"],
    }

    for situation, column in SITUATIONS.items():

        for play_type, selector in play_types.items():

            subset = plays.loc[
                plays[column].fillna(False)
                & selector
            ]

            if subset.empty:
                continue

            result = summarize_plays(subset)

            result["situation"] = situation
            result["play_category"] = play_type

            outputs.append(result)

    if not outputs:
        return pd.DataFrame()

    return add_flags(
        pd.concat(outputs, ignore_index=True),
        "situational_defense",
    )


def build_defensive_source_coverage(plays):

    dropbacks = plays.loc[
        plays["is_dropback"]
    ]

    rushes = plays.loc[
        plays["is_designed_rush"]
    ]

    result = plays.groupby(KEYS).agg(
        filtered_plays=("play_id", "size"),
        advanced_matched=(
            "advanced_source_matched", "sum"
        ),
        advanced_team_agreement=(
            "advanced_team_agreement", "sum"
        ),
    ).reset_index()

    definitions = [
        (dropbacks, "pressure_recorded", "pressure"),
        (dropbacks, "defense_coverage_type", "coverage"),
        (dropbacks, "defense_man_zone_type", "man_zone"),
        (dropbacks, "time_to_throw", "time_to_throw"),
        (
            dropbacks,
            "number_of_pass_rushers",
            "pass_rushers",
        ),
        (rushes, "defenders_in_box", "box"),
    ]

    for subset, source, name in definitions:

        grouped = subset.groupby(KEYS)[source]

        coverage = pd.concat(
            [
                grouped.size().rename(
                    f"{name}_eligible_plays"
                ),
                grouped.count().rename(
                    f"{name}_observed_plays"
                ),
            ],
            axis=1,
        ).reset_index()

        result = result.merge(
            coverage,
            on=KEYS,
            how="left",
            validate="one_to_one",
        )

        denominator = result[
            f"{name}_eligible_plays"
        ]

        result[f"{name}_coverage"] = (
            result[f"{name}_observed_plays"]
            .div(denominator.where(denominator.gt(0)))
        )

    return add_flags(result, "source_coverage")


def build_defensive_efficiency(
    start_season=2016,
    end_season=2026,
):

    builders = {
        "passing": build_passing_defense,
        "rushing": build_rushing_defense,
        "explosive": build_explosive_defense,
        "coverage": build_coverage_defense,
        "front": build_front_defense,
        "situational": build_situational_defense,
        "source_coverage": build_defensive_source_coverage,
    }

    results = {name: [] for name in builders}

    for season in range(start_season, end_season + 1):

        plays = load_defensive_plays(season)

        print(
            f"Season {season}: "
            f"{len(plays):,} filtered plays",
            flush=True,
        )

        for name, builder in builders.items():

            frame = builder(plays)

            if not frame.empty:
                results[name].append(frame)

    return {
        name: pd.concat(frames, ignore_index=True)
        if frames else pd.DataFrame()
        for name, frames in results.items()
    }
