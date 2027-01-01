"""Consolidated Phase 5 historical participation dataset."""

import pandas as pd

from player_participation import (
    build_player_participation,
    align_player_participation,
)

from player_role_features import (
    build_player_role_features,
)

from player_injuries import (
    build_player_injury_features,
)

from player_play_participation import (
    build_play_participation,
)

from player_advanced_context import (
    build_advanced_player_context,
)

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

VERSION = "1.0.0"


def select_family(frame, prefix):

    columns = [
        column for column in frame.columns
        if column.startswith(prefix)
    ]

    result = frame[KEYS + columns].copy()

    if result.duplicated(KEYS).any():

        raise ValueError(
            f"Duplicate keys in {prefix} family"
        )

    return result


def build_consolidated_participation():

    print("\n1/5 - Snap participation", flush=True)

    snaps = align_player_participation(
        build_player_participation()
    )

    context = snaps[
        KEYS + ["model_position"]
    ].copy()

    families = {
        "snap_history": select_family(
            snaps, "snap_"
        ),
    }

    print("\n2/5 - Depth chart roles", flush=True)

    roles = build_player_role_features()

    families["depth_roles"] = select_family(
        roles, "role_"
    )

    print("\n3/5 - Injury reports", flush=True)

    injuries = build_player_injury_features()

    families["injury_reports"] = select_family(
        injuries["player_features"],
        "injury_",
    )

    print("\n4/5 - Play participation", flush=True)

    plays = build_play_participation()

    families["play_participation"] = (
        select_family(
            plays["player_participation"],
            "pp_",
        )
    )

    print("\n5/5 - Advanced context", flush=True)

    advanced = build_advanced_player_context()

    families["advanced_context"] = (
        select_family(
            advanced["player_context"],
            "ctx_",
        )
    )

    frame = context.copy()

    for name, family in families.items():

        print(
            f"Aligning {name}: "
            f"{len(family):,} records",
            flush=True,
        )

        frame = frame.merge(
            family,
            on=KEYS,
            how="left",
            validate="one_to_one",
        )

    frame["participation_schema_version"] = VERSION
    frame["research_only"] = True
    frame["publication_time_verified"] = False
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return {
        "player_context": context,
        "families": families,
        "consolidated": frame,
    }
