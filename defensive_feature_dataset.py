"""Consolidated defensive research datasets."""

import pandas as pd

from defense_position import build_position_defense

from defense_game_context import (
    align_position_defense,
    load_defensive_game_context,
)

from defense_efficiency import (
    build_defensive_efficiency,
)

from defense_opponent_adjustment import (
    calculate_opponent_adjustments,
)

from defense_historical_trends import (
    calculate_defensive_history,
    KEYS,
    EXTRA_KEYS,
)

VERSION = "1.0.0"

FAMILIES = (
    "position",
    "passing",
    "rushing",
    "explosive",
    "coverage",
    "front",
    "situational",
    "source_coverage",
    "adjusted",
)


def build_defensive_datasets(season):

    season = int(season)

    context = load_defensive_game_context()

    context = context.loc[
        context["season"].eq(season)
    ].copy()

    if context.empty:
        raise ValueError(
            f"No completed games for {season}"
        )

    position = align_position_defense(
        build_position_defense()
    )

    position = position.loc[
        position["season"].eq(season)
    ].copy()

    actuals = build_defensive_efficiency(
        start_season=season,
        end_season=season,
    )

    actuals["position"] = position

    actuals["adjusted"] = (
        calculate_opponent_adjustments(
            position
        )
    )

    history = {}

    for family in FAMILIES:

        frame = actuals[family]

        if frame.empty:
            continue

        print(
            f"Historical features: {family}",
            flush=True,
        )

        history[family] = (
            calculate_defensive_history(
                frame,
                family,
                context=context,
            )
        )

    return {
        "season": season,
        "context": context,
        "actuals": actuals,
        "history": history,
        "registry": build_defensive_registry(
            history
        ),
    }


def build_defensive_registry(history):

    records = []

    for family, frame in history.items():

        for column in frame.columns:

            if not column.startswith(
                ("def_last_", "def_season_")
            ):
                continue

            if column.startswith("def_last_"):

                window = int(
                    column.split("_")[2]
                )

            else:
                window = None

            records.append({
                "feature_family": family,
                "feature_name": column,
                "feature_dtype": str(
                    frame[column].dtype
                ),
                "rolling_window": window,
                "source_type":
                    "lagged_historical_research",
                "registry_version": VERSION,
                "current_game_excluded": True,
                "publication_time_verified": False,
                "pregame_feature_eligible": False,
                "model_training_eligible": False,
                "research_only": True,
            })

    registry = pd.DataFrame(records)

    if registry.empty:
        raise ValueError(
            "Empty defensive registry"
        )

    if registry.duplicated([
        "feature_family",
        "feature_name",
    ]).any():

        raise ValueError(
            "Duplicate registered features"
        )

    return registry


def get_approved_defensive_features():

    return []


def validate_defensive_datasets(datasets):

    season = datasets["season"]

    context = datasets["context"]

    if context.duplicated(KEYS).any():
        raise ValueError(
            "Duplicate defensive context"
        )

    for layer in ("actuals", "history"):

        for family, frame in datasets[layer].items():

            if frame.empty:
                continue

            keys = KEYS + EXTRA_KEYS.get(
                family, []
            )

            assert not frame.duplicated(
                keys
            ).any(), (layer, family)

            assert not frame[
                keys
            ].isna().any().any()

            assert frame["season"].eq(
                season
            ).all()

            assert frame[
                "pregame_feature_eligible"
            ].eq(False).all()

            assert frame[
                "model_training_eligible"
            ].eq(False).all()

    registry = datasets["registry"]

    assert not registry[
        "model_training_eligible"
    ].any()

    assert not registry[
        "pregame_feature_eligible"
    ].any()

    return True
