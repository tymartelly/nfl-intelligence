"""Chronological historical research dataset partitions."""

from dataclasses import dataclass, asdict

import pandas as pd

from player_dataset_config import (
    DATASET_KEYS,
    START_SEASON,
    END_SEASON,
    get_season_partition,
    validate_partitions,
)

VERSION = "1.0.0"

KEYS = list(DATASET_KEYS)

FIRST_EVALUATION_SEASON = 2020
LAST_EVALUATION_SEASON = 2024

HOLDOUT_SEASONS = (2025, 2026)


@dataclass(frozen=True)
class ChronologicalFold:

    fold_id: str
    development_seasons: tuple
    evaluation_seasons: tuple
    research_only: bool = True
    training_authorized: bool = False
    prediction_authorized: bool = False


def build_expanding_window_folds():

    folds = []

    for season in range(
        FIRST_EVALUATION_SEASON,
        LAST_EVALUATION_SEASON + 1,
    ):

        folds.append(
            ChronologicalFold(
                fold_id=f"expanding_{season}",
                development_seasons=tuple(
                    range(START_SEASON, season)
                ),
                evaluation_seasons=(season,),
            )
        )

    return tuple(folds)


def validate_fold(fold):

    development = set(
        fold.development_seasons
    )

    evaluation = set(
        fold.evaluation_seasons
    )

    if not development or not evaluation:

        raise ValueError(
            "Empty chronological fold"
        )

    if development & evaluation:

        raise ValueError(
            "Season overlap detected"
        )

    if max(development) >= min(evaluation):

        raise ValueError(
            "Chronological ordering violation"
        )

    if (
        development | evaluation
    ) & set(HOLDOUT_SEASONS):

        raise PermissionError(
            "Holdout season included in development"
        )

    if min(development) < START_SEASON:

        raise ValueError(
            "Unsupported historical season"
        )

    if max(evaluation) > LAST_EVALUATION_SEASON:

        raise ValueError(
            "Unsupported evaluation season"
        )

    if (
        fold.training_authorized
        or fold.prediction_authorized
        or not fold.research_only
    ):

        raise PermissionError(
            "Unauthorized fold configuration"
        )

    return True


def validate_partition_context(context):

    required = set(KEYS) | {
        "reference_kickoff_utc",
    }

    missing = required - set(context.columns)

    if missing:

        raise ValueError(
            f"Missing context columns: {sorted(missing)}"
        )

    if context.empty:

        raise ValueError(
            "Empty partition context"
        )

    if context[KEYS].isna().any().any():

        raise ValueError(
            "Missing player-game identifiers"
        )

    if context.duplicated(KEYS).any():

        raise ValueError(
            "Duplicate player-game identifiers"
        )

    if not context["season"].between(
        START_SEASON,
        END_SEASON,
    ).all():

        raise ValueError(
            "Unsupported season"
        )

    timestamps = pd.to_datetime(
        context["reference_kickoff_utc"],
        utc=True,
        errors="coerce",
    )

    if timestamps.isna().any():

        raise ValueError(
            "Missing reference kickoff timestamps"
        )

    checks = context[
        ["game_id", "season"]
    ].copy()

    checks["kickoff"] = timestamps

    if checks.groupby("game_id")[
        "season"
    ].nunique().gt(1).any():

        raise ValueError(
            "Game assigned to multiple seasons"
        )

    if checks.groupby("game_id")[
        "kickoff"
    ].nunique().gt(1).any():

        raise ValueError(
            "Inconsistent game kickoff timestamps"
        )

    return True


def validate_chronological_boundary(
    earlier,
    later,
):

    if earlier.empty or later.empty:

        raise ValueError(
            "Empty chronological partition"
        )

    if set(earlier["game_id"]) & set(
        later["game_id"]
    ):

        raise ValueError(
            "Game overlap across partitions"
        )

    earlier_times = pd.to_datetime(
        earlier["reference_kickoff_utc"],
        utc=True,
        errors="raise",
    )

    later_times = pd.to_datetime(
        later["reference_kickoff_utc"],
        utc=True,
        errors="raise",
    )

    if earlier_times.max() >= later_times.min():

        raise ValueError(
            "Chronological boundary violation"
        )

    return True


def build_fixed_partition_index(context):

    validate_partitions()
    validate_partition_context(context)

    index = context[
        KEYS + ["reference_kickoff_utc"]
    ].copy()

    index["dataset_partition"] = (
        index["season"].map(
            get_season_partition
        )
    )

    if index.groupby("game_id")[
        "dataset_partition"
    ].nunique().gt(1).any():

        raise ValueError(
            "Game partition isolation failure"
        )

    partitions = [
        index.loc[
            index["dataset_partition"].eq(name)
        ]
        for name in (
            "development",
            "validation",
            "holdout",
        )
    ]

    for earlier, later in zip(
        partitions,
        partitions[1:],
    ):

        if not earlier.empty and not later.empty:

            validate_chronological_boundary(
                earlier,
                later,
            )

    index["research_only"] = True
    index["training_authorized"] = False
    index["prediction_authorized"] = False
    index["partition_version"] = VERSION

    return index


def build_fold_index(context, fold):

    validate_fold(fold)
    validate_partition_context(context)

    development = context.loc[
        context["season"].isin(
            fold.development_seasons
        ),
        KEYS + ["reference_kickoff_utc"],
    ].copy()

    evaluation = context.loc[
        context["season"].isin(
            fold.evaluation_seasons
        ),
        KEYS + ["reference_kickoff_utc"],
    ].copy()

    validate_chronological_boundary(
        development,
        evaluation,
    )

    development["fold_role"] = "development"
    evaluation["fold_role"] = "evaluation"

    index = pd.concat(
        [development, evaluation],
        ignore_index=True,
    )

    index["fold_id"] = fold.fold_id
    index["research_only"] = True
    index["training_authorized"] = False
    index["prediction_authorized"] = False

    return index


def summarize_fixed_partitions(index):

    return (
        index.groupby("dataset_partition")
        .agg(
            records=("game_id", "size"),
            unique_games=("game_id", "nunique"),
            unique_players=("player_id", "nunique"),
            first_season=("season", "min"),
            last_season=("season", "max"),
        )
        .reset_index()
    )


def export_fold_definitions():

    return pd.DataFrame([
        asdict(fold)
        for fold in build_expanding_window_folds()
    ])
