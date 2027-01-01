"""Lagged historical participation research features."""

import duckdb
import pandas as pd

from player_participation_dataset import (
    KEYS,
    build_consolidated_participation,
)

WINDOWS = (3, 5, 8)

METRICS = (
    "pp_offensive_plays",
    "pp_passing_plays",
    "pp_rushing_plays",
    "pp_recorded_targets",
    "pp_recorded_carries",
    "pp_offensive_participation_share",
    "pp_passing_participation_share",
    "pp_rushing_participation_share",
    "pp_targets_per_on_field_passing_play",
    "pp_carries_per_on_field_rushing_play",
    "pp_personnel_coverage",
    "pp_passing_coverage",
    "pp_rushing_coverage",
    "ctx_participating_teammates",
    "ctx_unknown_teammates",
    "ctx_reported_out_teammates",
    "ctx_same_position_participating_teammates",
    "ctx_same_position_reported_out_teammates",
    "ctx_change_targets",
    "ctx_change_carries",
    "ctx_change_total_touches",
    "ctx_change_total_opportunities",
    "ctx_change_calculated_target_share",
    "ctx_change_carry_share",
    "ctx_teammate_reported_out_prior_targets",
    "ctx_teammate_reported_out_prior_carries",
    "ctx_ol_participating_count",
    "ctx_ol_reported_out_count",
    "ctx_ol_top_five_mean_snap_share",
    "ctx_ol_returning_top_five",
    "ctx_ol_top_five_changes",
    "ctx_ol_top_five_continuity",
)


def load_game_chronology():

    with duckdb.connect(
        "data/nfl_intelligence.duckdb",
        read_only=True,
    ) as db:

        frame = db.execute("""
            SELECT
                season,
                game_id,
                gameday,
                gametime
            FROM schedules
            WHERE home_score IS NOT NULL
              AND away_score IS NOT NULL
        """).fetchdf()

    frame["game_order_timestamp"] = (
        pd.to_datetime(
            frame["gameday"].astype("string")
            + " "
            + frame["gametime"].astype("string"),
            errors="coerce",
        )
    )

    return frame[[
        "season",
        "game_id",
        "game_order_timestamp",
    ]]


def calculate_lagged_participation(frame):

    frame = frame.merge(
        load_game_chronology(),
        on=["season", "game_id"],
        how="left",
        validate="many_to_one",
    )

    if frame["game_order_timestamp"].isna().any():

        raise ValueError("Missing game chronology")

    groups = [
        "player_id",
        "season",
        "team_normalized",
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

        raise ValueError("Ambiguous chronology")

    grouped = frame.groupby(
        groups,
        sort=False,
    )

    groupers = [
        frame[column] for column in groups
    ]

    features = {}

    def restore(values):

        return values.reset_index(
            level=[0, 1, 2],
            drop=True,
        ).reindex(frame.index)

    for metric in METRICS:

        if metric not in frame.columns:

            raise ValueError(
                f"Missing metric: {metric}"
            )

        print(
            f"Building history: {metric}",
            flush=True,
        )

        prior = pd.to_numeric(
            grouped[metric].shift(1),
            errors="raise",
        ).astype("float64")

        history = prior.groupby(
            groupers,
            sort=False,
        )

        for window in WINDOWS:

            rolling = history.rolling(
                window,
                min_periods=1,
            )

            prefix = (
                f"part_last_{window}_{metric}"
            )

            features[prefix + "_mean"] = (
                restore(rolling.mean())
            )

            features[prefix + "_std"] = (
                restore(rolling.std())
            )

            features[prefix + "_sample_count"] = (
                restore(rolling.count())
            )

        expanding = history.expanding(
            min_periods=1
        )

        prefix = f"part_season_{metric}"

        features[prefix + "_mean"] = (
            restore(expanding.mean())
        )

        features[prefix + "_std"] = (
            restore(expanding.std())
        )

        features[prefix + "_sample_count"] = (
            restore(expanding.count())
        )

    result = pd.concat([
        frame[KEYS],
        pd.DataFrame(features),
    ], axis=1)

    result["research_only"] = True
    result["publication_time_verified"] = False
    result["pregame_feature_eligible"] = False
    result["model_training_eligible"] = False

    return result


def build_lagged_participation():

    datasets = build_consolidated_participation()

    datasets["lagged_features"] = (
        calculate_lagged_participation(
            datasets["consolidated"]
        )
    )

    return datasets
