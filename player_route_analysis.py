"""Historical primary receiver route research."""

import pandas as pd

from player_play_participation import (
    RAW_PATH,
    KEYS,
    load_aligned_plays,
)

VERSION = "1.0.0"


def build_season_route_analysis(season):

    plays = load_aligned_plays(season)

    source = pd.read_parquet(
        RAW_PATH / f"participation_{season}.parquet",
        columns=[
            "nflverse_game_id",
            "play_id",
            "route",
        ],
    ).rename(columns={
        "nflverse_game_id": "game_id",
    })

    source["game_id"] = (
        source["game_id"].astype("string")
    )

    source["play_id"] = (
        source["play_id"].astype("float64")
    )

    frame = plays.merge(
        source,
        on=["game_id", "play_id"],
        how="left",
        validate="one_to_one",
    )

    frame["player_id"] = (
        frame["receiver_player_id"]
        .astype("string")
        .str.strip()
    )

    frame = frame.loc[
        frame["pass_attempt"].eq(1)
        & frame["player_id"].notna()
        & frame["player_id"].ne("")
    ].copy()

    frame["route_type"] = (
        frame["route"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    frame["route_type"] = (
        frame["route_type"].replace({
            "": pd.NA,
            "UNKNOWN": pd.NA,
            "N/A": pd.NA,
        })
    )

    frame["receiver_on_field"] = [
        player_id in players
        for player_id, players in zip(
            frame["player_id"],
            frame["player_list"],
        )
    ]

    frame["route_recorded"] = (
        frame["route_type"].notna()
        & frame["personnel_valid"]
        & frame["receiver_on_field"]
    )

    keys = KEYS + ["player_id"]

    coverage = frame.groupby(
        keys,
        as_index=False,
    ).agg(
        route_attributed_targets=(
            "play_id", "size"
        ),
        route_recorded_targets=(
            "route_recorded", "sum"
        ),
    )

    coverage["route_missing_targets"] = (
        coverage["route_attributed_targets"]
        - coverage["route_recorded_targets"]
    )

    coverage["route_target_coverage"] = (
        coverage["route_recorded_targets"]
        / coverage["route_attributed_targets"]
    )

    recorded = frame.loc[
        frame["route_recorded"]
    ]

    distribution = recorded.groupby(
        keys + ["route_type"],
        as_index=False,
    ).agg(
        route_target_count=(
            "play_id", "size"
        ),
    )

    distribution = distribution.merge(
        coverage,
        on=keys,
        how="left",
        validate="many_to_one",
    )

    distribution["route_target_share"] = (
        distribution["route_target_count"]
        / distribution["route_recorded_targets"]
    )

    for dataset in (coverage, distribution):

        dataset["route_provider"] = (
            "NGS" if season <= 2022 else "FTN"
        )

        dataset["route_schema_version"] = VERSION

        dataset["route_data_type"] = (
            "historical_primary_route_proxy"
        )

        dataset["publication_time_verified"] = False
        dataset["pregame_feature_eligible"] = False
        dataset["model_training_eligible"] = False

    return coverage, distribution


def build_player_route_analysis(
    start_season=2016,
    end_season=2025,
):

    coverage = []
    distributions = []

    for season in range(
        start_season,
        end_season + 1,
    ):

        print(
            f"Analyzing receiver routes: {season}",
            flush=True,
        )

        counts, routes = (
            build_season_route_analysis(season)
        )

        coverage.append(counts)
        distributions.append(routes)

    return {
        "coverage": pd.concat(
            coverage,
            ignore_index=True,
        ),
        "distribution": pd.concat(
            distributions,
            ignore_index=True,
        ),
    }
