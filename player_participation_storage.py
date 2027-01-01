"""Prepare Phase 5 partitioned research storage."""

from player_participation_dataset import KEYS

from player_participation_registry import (
    TABLE_MAP,
    build_participation_registry,
)

from player_participation_history import (
    build_lagged_participation,
)

from player_route_analysis import (
    build_player_route_analysis,
)

from player_availability import (
    build_historical_availability,
)

VERSION = "1.0.0"

ROUTE_KEYS = KEYS + ["route_type"]


def prepare_participation_storage():

    datasets = build_lagged_participation()

    registry = build_participation_registry(
        datasets
    )

    tables = {}

    for family, frame in datasets["families"].items():

        tables[TABLE_MAP[family]] = frame.copy()

    tables[
        "participation_lagged_features"
    ] = datasets["lagged_features"].copy()

    print(
        "Preparing receiver route storage...",
        flush=True,
    )

    routes = build_player_route_analysis()

    tables[
        "participation_route_coverage"
    ] = routes["coverage"]

    tables[
        "participation_route_distribution"
    ] = routes["distribution"]

    print(
        "Preparing availability storage...",
        flush=True,
    )

    tables[
        "participation_availability"
    ] = build_historical_availability()

    for name, frame in tables.items():

        keys = (
            ROUTE_KEYS
            if name == "participation_route_distribution"
            else KEYS
        )

        if frame[keys].isna().any().any():

            raise ValueError(
                f"Missing identifiers: {name}"
            )

        if frame.duplicated(keys).any():

            raise ValueError(
                f"Duplicate identifiers: {name}"
            )

        frame["research_only"] = True
        frame["publication_time_verified"] = False
        frame["pregame_feature_eligible"] = False
        frame["model_training_eligible"] = False

    tables[
        "participation_feature_registry"
    ] = registry

    return tables
