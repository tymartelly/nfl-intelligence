"""Historical teammate and offensive line context."""

import numpy as np
import pandas as pd

from player_availability import (
    build_historical_availability,
)

from player_opportunity import (
    build_player_opportunity,
)

from team_identity import normalize_team

VERSION = "1.0.0"

TEAM_KEYS = [
    "season",
    "game_id",
    "team_normalized",
]

PLAYER_KEYS = TEAM_KEYS + ["player_id"]

OL_POSITIONS = {
    "OL", "OT", "OG", "C", "G", "T",
    "LT", "LG", "RG", "RT",
}

POSITION_MAP = {
    "QB": "QB",
    "RB": "RB",
    "FB": "RB",
    "HB": "RB",
    "WR": "WR",
    "TE": "TE",
}


def build_teammate_context(availability):

    print(
        "Building teammate availability...",
        flush=True,
    )

    frame = availability.copy()

    frame["model_position"] = (
        frame["position"]
        .astype("string")
        .str.upper()
        .str.strip()
        .map(POSITION_MAP)
    )

    frame = frame.loc[
        frame["model_position"].notna()
    ].copy()

    frame["_played"] = (
        frame["availability_played"]
        .fillna(False)
        .astype(int)
    )

    frame["_unknown"] = (
        frame["availability_played"]
        .isna()
        .astype(int)
    )

    frame["_reported_out"] = (
        frame["availability_out_without_play_evidence"]
        .fillna(False)
        .astype(int)
    )

    frame["_record"] = 1

    metrics = {
        "_record": "roster_teammates",
        "_played": "participating_teammates",
        "_unknown": "unknown_teammates",
        "_reported_out": "reported_out_teammates",
    }

    team = frame.groupby(
        TEAM_KEYS,
        sort=False,
    )

    position = frame.groupby(
        TEAM_KEYS + ["model_position"],
        sort=False,
    )

    for source, label in metrics.items():

        frame[f"ctx_{label}"] = (
            team[source].transform("sum")
            - frame[source]
        )

        frame[f"ctx_same_position_{label}"] = (
            position[source].transform("sum")
            - frame[source]
        )

    columns = PLAYER_KEYS + [
        column for column in frame.columns
        if column.startswith("ctx_")
    ]

    return frame[columns]


def build_opportunity_context(
    opportunity,
    availability,
):

    print(
        "Building opportunity redistribution...",
        flush=True,
    )

    metrics = [
        "targets",
        "carries",
        "total_touches",
        "total_opportunities",
        "calculated_target_share",
        "carry_share",
    ]

    columns = PLAYER_KEYS + metrics

    frame = availability[
        PLAYER_KEYS + [
            "game_order_timestamp",
            "team_game_number",
            "availability_played",
            "availability_out_without_play_evidence",
        ]
    ].merge(
        opportunity[columns],
        on=PLAYER_KEYS,
        how="left",
        validate="one_to_one",
    )

    frame = frame.sort_values([
        "player_id",
        "season",
        "team_normalized",
        "game_order_timestamp",
        "game_id",
    ]).reset_index(drop=True)

    groups = [
        "player_id",
        "season",
        "team_normalized",
    ]

    grouped = frame.groupby(
        groups,
        sort=False,
    )

    previous_game = grouped[
        "team_game_number"
    ].shift(1)

    consecutive = (
        frame["team_game_number"]
        .sub(previous_game)
        .eq(1)
    )

    for metric in metrics:

        previous = grouped[metric].shift(1)

        frame[f"ctx_previous_{metric}"] = (
            previous.where(consecutive)
        )

        frame[f"ctx_change_{metric}"] = (
            frame[metric]
            - frame[f"ctx_previous_{metric}"]
        )

    out = frame[
        "availability_out_without_play_evidence"
    ].fillna(False)

    for metric in (
        "targets",
        "carries",
        "total_touches",
        "total_opportunities",
    ):

        previous = frame[
            f"ctx_previous_{metric}"
        ]

        known_out = out & previous.notna()

        frame["_vacated"] = (
            previous.where(known_out, 0)
        )

        frame["_missing"] = (
            out & previous.isna()
        ).astype(int)

        frame["_known"] = known_out.astype(int)

        grouped_team = frame.groupby(
            TEAM_KEYS,
            sort=False,
        )

        known = (
            grouped_team["_known"].transform("sum")
            - frame["_known"]
        )

        missing = (
            grouped_team["_missing"].transform("sum")
            - frame["_missing"]
        )

        total = (
            grouped_team["_vacated"].transform("sum")
            - frame["_vacated"]
        )

        frame[
            f"ctx_teammate_reported_out_prior_{metric}"
        ] = total.where(known.gt(0) | missing.eq(0))

        frame[
            f"ctx_teammate_{metric}_missing_history"
        ] = missing

        frame[
            f"ctx_teammate_{metric}_known_history"
        ] = known

    columns = PLAYER_KEYS + [
        column for column in frame.columns
        if column.startswith("ctx_")
    ]

    return frame[columns]


def build_offensive_line_context(availability):

    print(
        "Building offensive line context...",
        flush=True,
    )

    frame = availability.copy()

    frame["position"] = (
        frame["position"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    line = frame.loc[
        frame["position"].isin(OL_POSITIONS)
    ].copy()

    line["_positive_snaps"] = (
        line["offense_snaps"]
        .gt(0)
        .fillna(False)
    )

    line["_unknown_snaps"] = (
        line["offense_snaps"].isna()
    )

    line["_reported_out"] = (
        line["availability_out_without_play_evidence"]
        .fillna(False)
    )

    summary = line.groupby(
        TEAM_KEYS,
        as_index=False,
    ).agg(
        ctx_ol_roster_count=(
            "player_id", "size"
        ),
        ctx_ol_participating_count=(
            "_positive_snaps", "sum"
        ),
        ctx_ol_unknown_snap_count=(
            "_unknown_snaps", "sum"
        ),
        ctx_ol_reported_out_count=(
            "_reported_out", "sum"
        ),
        ctx_ol_mean_offense_pct=(
            "offense_pct", "mean"
        ),
        game_order_timestamp=(
            "game_order_timestamp", "first"
        ),
        team_game_number=(
            "team_game_number", "first"
        ),
    )

    played = line.loc[
        line["_positive_snaps"]
    ].sort_values(
        TEAM_KEYS + [
            "offense_snaps",
            "player_id",
        ],
        ascending=[
            True, True, True,
            False, True,
        ],
    )

    top = played.groupby(
        TEAM_KEYS,
        sort=False,
    ).head(5)

    units = top.groupby(
        TEAM_KEYS,
        as_index=False,
    ).agg(
        _unit=("player_id", tuple),
        ctx_ol_top_five_count=(
            "player_id", "size"
        ),
        ctx_ol_top_five_mean_snap_share=(
            "offense_pct", "mean"
        ),
    )

    summary = summary.merge(
        units,
        on=TEAM_KEYS,
        how="left",
        validate="one_to_one",
    )

    summary = summary.sort_values([
        "season",
        "team_normalized",
        "game_order_timestamp",
        "game_id",
    ]).reset_index(drop=True)

    groups = [
        "season",
        "team_normalized",
    ]

    grouped = summary.groupby(
        groups,
        sort=False,
    )

    previous = grouped["_unit"].shift(1)

    consecutive = (
        summary["team_game_number"]
        .sub(
            grouped["team_game_number"].shift(1)
        )
        .eq(1)
    )

    returning = []

    for current, prior, adjacent in zip(
        summary["_unit"],
        previous,
        consecutive,
    ):

        if (
            adjacent
            and isinstance(current, (tuple, list))
            and isinstance(prior, (tuple, list))
            and len(current) == 5
            and len(prior) == 5
        ):

            returning.append(
                len(set(current) & set(prior))
            )

        else:

            returning.append(np.nan)

    summary["ctx_ol_returning_top_five"] = (
        returning
    )

    summary["ctx_ol_top_five_changes"] = (
        5 - summary["ctx_ol_returning_top_five"]
    )

    summary["ctx_ol_top_five_continuity"] = (
        summary["ctx_ol_returning_top_five"] / 5
    )

    return summary.drop(columns=[
        "_unit",
        "game_order_timestamp",
        "team_game_number",
    ])


def build_advanced_player_context():

    availability = build_historical_availability()

    opportunity = build_player_opportunity()

    teammates = build_teammate_context(
        availability
    )

    redistribution = build_opportunity_context(
        opportunity,
        availability,
    )

    offensive_line = build_offensive_line_context(
        availability
    )

    frame = opportunity[
        PLAYER_KEYS
    ].merge(
        teammates,
        on=PLAYER_KEYS,
        how="left",
        validate="one_to_one",
    )

    frame = frame.merge(
        redistribution,
        on=PLAYER_KEYS,
        how="left",
        validate="one_to_one",
    )

    frame = frame.merge(
        offensive_line,
        on=TEAM_KEYS,
        how="left",
        validate="many_to_one",
    )

    frame["ctx_schema_version"] = VERSION
    frame["research_only"] = True
    frame["publication_time_verified"] = False
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return {
        "player_context": frame,
        "teammates": teammates,
        "redistribution": redistribution,
        "offensive_line": offensive_line,
    }


def build_advanced_context_catalog(frame):

    columns = [
        column for column in frame.columns
        if column.startswith("ctx_")
        and column != "ctx_schema_version"
    ]

    return pd.DataFrame([
        {
            "feature_name": column,
            "feature_family": "advanced_participation",
            "schema_version": VERSION,
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        }
        for column in columns
    ])
