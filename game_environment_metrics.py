"""Historical game environment statistics."""

import numpy as np
import pandas as pd

from game_environment_source import (
    KEYS,
    load_environment_context,
    load_environment_plays,
)

VERSION = "1.0.0"


def safe_ratio(numerator, denominator):

    return numerator.div(
        denominator.where(denominator.gt(0))
    )


def summarize_plays(frame):

    grouped = frame.groupby(
        KEYS,
        dropna=False,
        sort=False,
    )

    return grouped.size().rename(
        "eligible_plays"
    ).reset_index()


def attach_mean(
    result,
    frame,
    source,
    metric,
):

    summary = frame.groupby(
        KEYS,
        sort=False,
        dropna=False,
    )[source].agg(
        ["mean", "count"]
    ).reset_index()

    summary = summary.rename(
        columns={
            "mean": metric,
            "count": f"{metric}_sample_count",
        }
    )

    result = result.merge(
        summary,
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    count = f"{metric}_sample_count"

    result[count] = (
        result[count].fillna(0).astype("Int64")
    )

    return result


def attach_count(
    result,
    frame,
    source,
    metric,
):

    grouped = frame.groupby(
        KEYS,
        sort=False,
        dropna=False,
    )[source]

    summary = grouped.agg(
        ["sum", "count", "size"]
    ).reset_index()

    summary[metric] = summary["sum"].where(
        summary["count"].eq(summary["size"])
    )

    summary = summary.rename(
        columns={
            "count": f"{metric}_sample_count",
        }
    )

    return result.merge(
        summary[
            KEYS + [
                metric,
                f"{metric}_sample_count",
            ]
        ],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )


def add_flags(frame, family):

    frame = frame.copy()

    frame["environment_family"] = family
    frame["environment_schema_version"] = VERSION
    frame["research_only"] = True
    frame["publication_time_verified"] = False
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return frame


def build_offensive_volume(full, filtered):

    result = summarize_plays(full).rename(
        columns={
            "eligible_plays":
                "full_game_offensive_plays"
        }
    )

    for source, metric in (
        ("is_dropback", "full_game_dropbacks"),
        ("is_pass_attempt", "full_game_pass_attempts"),
        ("is_designed_rush", "full_game_designed_rushes"),
        ("is_scramble", "full_game_scrambles"),
        ("sack", "full_game_sacks"),
    ):

        result = attach_count(
            result,
            full,
            source,
            metric,
        )

    competitive = summarize_plays(
        filtered
    ).rename(
        columns={
            "eligible_plays":
                "competitive_offensive_plays"
        }
    )

    result = result.merge(
        competitive,
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    result["competitive_play_share"] = safe_ratio(
        result["competitive_offensive_plays"],
        result["full_game_offensive_plays"],
    )

    result["full_game_dropback_rate"] = safe_ratio(
        result["full_game_dropbacks"],
        result["full_game_offensive_plays"],
    )

    result["full_game_designed_rush_rate"] = safe_ratio(
        result["full_game_designed_rushes"],
        result["full_game_offensive_plays"],
    )

    return add_flags(result, "volume")


def build_offensive_pace(full):

    frame = full.sort_values(
        ["season", "game_id", "play_id"]
    ).copy()

    grouped = frame.groupby(
        ["season", "game_id"],
        sort=False,
    )

    previous_team = grouped[
        "offense_team"
    ].shift(1)

    previous_quarter = grouped[
        "qtr"
    ].shift(1)

    previous_clock = grouped[
        "quarter_seconds_remaining"
    ].shift(1)

    elapsed = (
        previous_clock
        - frame["quarter_seconds_remaining"]
    )

    comparable = (
        frame["offense_team"].eq(previous_team)
        & frame["qtr"].eq(previous_quarter)
        & elapsed.ge(0)
        & elapsed.le(60)
    )

    frame["clock_gap_seconds"] = elapsed.where(
        comparable
    )

    result = summarize_plays(frame)

    result = attach_mean(
        result,
        frame,
        "clock_gap_seconds",
        "same_team_clock_gap_seconds_proxy",
    )

    neutral = frame.loc[
        frame["score_differential"].abs().le(7)
        & frame["qtr"].le(4)
    ]

    result = attach_mean(
        result,
        neutral,
        "clock_gap_seconds",
        "neutral_clock_gap_seconds_proxy",
    )

    result["pace_measurement_type"] = (
        "adjacent_same_team_play_clock_gap_proxy"
    )

    return add_flags(result, "pace")


def build_offensive_tendencies(filtered):

    result = summarize_plays(filtered)

    for source, metric in (
        ("is_dropback", "dropback_rate"),
        ("is_pass_attempt", "pass_attempt_rate"),
        ("is_designed_rush", "designed_rush_rate"),
        ("is_scramble", "scramble_rate"),
        ("shotgun", "shotgun_rate"),
        ("no_huddle", "no_huddle_rate"),
        ("xpass", "expected_pass_probability"),
        ("pass_oe", "pass_rate_over_expected_raw"),
    ):

        result = attach_mean(
            result,
            filtered,
            source,
            metric,
        )

    neutral = filtered.loc[
        filtered["score_differential"].abs().le(7)
        & filtered["qtr"].le(4)
    ]

    early_down = filtered.loc[
        filtered["down"].isin([1, 2])
    ]

    red_zone = filtered.loc[
        filtered["yardline_100"].between(1, 20)
    ]

    for subset, prefix in (
        (neutral, "neutral"),
        (early_down, "early_down"),
        (red_zone, "red_zone"),
    ):

        for source, metric in (
            ("is_dropback", "dropback_rate"),
            ("is_designed_rush", "designed_rush_rate"),
        ):

            result = attach_mean(
                result,
                subset,
                source,
                f"{prefix}_{metric}",
            )

    return add_flags(result, "tendencies")


def build_game_script(full):

    frame = full.copy()

    differential = frame[
        "score_differential"
    ]

    frame["leading_play"] = differential.gt(0)
    frame["trailing_play"] = differential.lt(0)
    frame["tied_play"] = differential.eq(0)

    frame["one_score_play"] = (
        differential.abs().le(8)
    )

    frame["leading_multiple_scores"] = (
        differential.gt(8)
    )

    frame["trailing_multiple_scores"] = (
        differential.lt(-8)
    )

    result = summarize_plays(frame)

    for source, metric in (
        ("score_differential", "mean_play_score_differential"),
        ("leading_play", "leading_play_share"),
        ("trailing_play", "trailing_play_share"),
        ("tied_play", "tied_play_share"),
        ("one_score_play", "one_score_play_share"),
        ("leading_multiple_scores", "large_lead_play_share"),
        ("trailing_multiple_scores", "large_deficit_play_share"),
    ):

        result = attach_mean(
            result,
            frame,
            source,
            metric,
        )

    for mask, prefix in (
        (differential.gt(0), "leading"),
        (differential.lt(0), "trailing"),
        (differential.eq(0), "tied"),
    ):

        subset = frame.loc[mask]

        for source, metric in (
            ("is_dropback", "dropback_rate"),
            ("is_designed_rush", "designed_rush_rate"),
        ):

            result = attach_mean(
                result,
                subset,
                source,
                f"{prefix}_{metric}",
            )

    return add_flags(result, "script")


def build_offensive_efficiency(filtered):

    frame = filtered.copy()

    frame["offensive_touchdown"] = (
        frame["pass_touchdown"].eq(1)
        | frame["rush_touchdown"].eq(1)
    )

    frame["offensive_turnover"] = (
        frame["interception"].eq(1)
        | frame["fumble_lost"].eq(1)
    )

    result = summarize_plays(frame)

    for source, metric in (
        ("epa", "offensive_epa_per_play"),
        ("success", "offensive_success_rate"),
        ("yards_gained", "offensive_yards_per_play"),
        ("offensive_touchdown", "touchdown_per_play_rate"),
        ("offensive_turnover", "turnover_per_play_rate"),
    ):

        result = attach_mean(
            result,
            frame,
            source,
            metric,
        )

    subsets = {
        "passing": frame.loc[
            frame["is_dropback"]
        ],
        "rushing": frame.loc[
            frame["is_designed_rush"]
        ],
        "early_down": frame.loc[
            frame["down"].isin([1, 2])
        ],
        "third_down": frame.loc[
            frame["down"].eq(3)
        ],
        "red_zone": frame.loc[
            frame["yardline_100"].between(1, 20)
        ],
        "inside_10": frame.loc[
            frame["yardline_100"].between(1, 10)
        ],
        "goal_to_go": frame.loc[
            frame["goal_to_go"].eq(1)
        ],
    }

    for prefix, subset in subsets.items():

        for source, metric in (
            ("epa", "epa_per_play"),
            ("success", "success_rate"),
            ("yards_gained", "yards_per_play"),
            ("offensive_touchdown", "touchdown_per_play_rate"),
        ):

            result = attach_mean(
                result,
                subset,
                source,
                f"{prefix}_{metric}",
            )

    return add_flags(result, "efficiency")


def build_scoring_environment(context):

    columns = KEYS + [
        "team_points",
        "opponent_points",
        "game_total_points",
        "final_score_differential",
    ]

    result = context[columns].copy()

    result["team_win"] = (
        result["final_score_differential"].gt(0)
    )

    result["team_loss"] = (
        result["final_score_differential"].lt(0)
    )

    result["team_tie"] = (
        result["final_score_differential"].eq(0)
    )

    result["scoring_measurement_type"] = (
        "final_team_score_all_scoring_units"
    )

    return add_flags(result, "scoring")


def build_game_environment(season):

    context = load_environment_context(
        season
    )

    plays = load_environment_plays(
        season
    )

    full = plays["full"]
    filtered = plays["filtered"]

    families = {
        "volume": build_offensive_volume(
            full, filtered
        ),
        "pace": build_offensive_pace(full),
        "tendencies": build_offensive_tendencies(
            filtered
        ),
        "script": build_game_script(full),
        "efficiency": build_offensive_efficiency(
            filtered
        ),
        "scoring": build_scoring_environment(
            context
        ),
    }

    return {
        "season": season,
        "context": context,
        "families": families,
        "source": plays["source"],
        "diagnostics": plays["diagnostics"],
        "full_play_count": len(full),
        "filtered_play_count": len(filtered),
    }
