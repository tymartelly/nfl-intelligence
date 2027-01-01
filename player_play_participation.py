"""Historical individual play participation research."""

from pathlib import Path

import pandas as pd

from research_pbp import load_filtered_plays
from team_identity import normalize_team

RAW_PATH = Path("data/participation/raw")
VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "team_normalized",
]

PLAY_COLUMNS = [
    "season",
    "game_id",
    "play_id",
    "posteam",
    "pass_attempt",
    "rush_attempt",
    "qb_dropback",
    "receiver_player_id",
    "rusher_player_id",
]

SOURCE_COLUMNS = [
    "nflverse_game_id",
    "play_id",
    "possession_team",
    "offense_players",
    "n_offense",
]


def safe_divide(numerator, denominator):

    return numerator.div(
        denominator.where(denominator.gt(0))
    )


def load_aligned_plays(season):

    path = RAW_PATH / (
        f"participation_{season}.parquet"
    )

    if not path.exists():
        raise FileNotFoundError(path)

    filtered = load_filtered_plays(
        season,
        columns=PLAY_COLUMNS,
    )

    plays = filtered.plays.copy()

    source = pd.read_parquet(
        path,
        columns=SOURCE_COLUMNS,
    ).rename(columns={
        "nflverse_game_id": "game_id",
    })

    for frame in (plays, source):

        frame["game_id"] = (
            frame["game_id"].astype("string")
        )

        frame["play_id"] = pd.to_numeric(
            frame["play_id"],
            errors="raise",
        ).astype("float64")

        if frame.duplicated([
            "game_id",
            "play_id",
        ]).any():

            raise ValueError(
                "Duplicate play identifiers"
            )

    frame = plays.merge(
        source,
        on=["game_id", "play_id"],
        how="left",
        validate="one_to_one",
        indicator="participation_merge",
    )

    frame["team_normalized"] = (
        frame["posteam"].map(normalize_team)
    )

    frame["source_team_normalized"] = (
        frame["possession_team"].map(
            normalize_team
        )
    )

    frame["source_matched"] = (
        frame["participation_merge"].eq("both")
    )

    frame["team_agreement"] = (
        frame["team_normalized"]
        .eq(frame["source_team_normalized"])
        .fillna(False)
    )

    frame["player_list"] = (
        frame["offense_players"]
        .fillna("")
        .astype(str)
        .map(
            lambda value: [
                item.strip()
                for item in value.split(";")
                if item.strip()
            ]
        )
    )

    frame["listed_player_count"] = (
        frame["player_list"].map(len)
    )

    frame["unique_player_count"] = (
        frame["player_list"].map(
            lambda values: len(set(values))
        )
    )

    frame["personnel_valid"] = (
        frame["source_matched"]
        & frame["team_agreement"]
        & frame["listed_player_count"].eq(11)
        & frame["unique_player_count"].eq(11)
        & frame["n_offense"].eq(11)
    ).fillna(False)

    frame["is_passing_play"] = (
        frame["qb_dropback"].eq(1)
        | frame["pass_attempt"].eq(1)
    ).fillna(False)

    frame["is_rushing_play"] = (
        frame["rush_attempt"].eq(1)
    ).fillna(False)

    frame["covered_passing_play"] = (
        frame["personnel_valid"]
        & frame["is_passing_play"]
    )

    frame["covered_rushing_play"] = (
        frame["personnel_valid"]
        & frame["is_rushing_play"]
    )

    return frame


def calculate_team_coverage(plays):

    team = plays.groupby(
        KEYS,
        as_index=False,
    ).agg(
        pp_team_eligible_plays=(
            "play_id", "size"
        ),
        pp_team_matched_plays=(
            "source_matched", "sum"
        ),
        pp_team_covered_plays=(
            "personnel_valid", "sum"
        ),
        pp_team_passing_plays=(
            "is_passing_play", "sum"
        ),
        pp_team_rushing_plays=(
            "is_rushing_play", "sum"
        ),
        pp_team_covered_passing_plays=(
            "covered_passing_play", "sum"
        ),
        pp_team_covered_rushing_plays=(
            "covered_rushing_play", "sum"
        ),
    )

    team["pp_personnel_coverage"] = safe_divide(
        team["pp_team_covered_plays"],
        team["pp_team_eligible_plays"],
    )

    team["pp_passing_coverage"] = safe_divide(
        team["pp_team_covered_passing_plays"],
        team["pp_team_passing_plays"],
    )

    team["pp_rushing_coverage"] = safe_divide(
        team["pp_team_covered_rushing_plays"],
        team["pp_team_rushing_plays"],
    )

    return team


def calculate_player_participation(plays):

    team = calculate_team_coverage(plays)

    valid = plays.loc[
        plays["personnel_valid"]
    ].copy()

    valid = valid.explode(
        "player_list",
        ignore_index=True,
    ).rename(columns={
        "player_list": "player_id",
    })

    valid["player_id"] = (
        valid["player_id"].astype("string")
    )

    valid["targeted"] = (
        valid["player_id"]
        .eq(
            valid["receiver_player_id"]
            .astype("string")
        )
        & valid["pass_attempt"].eq(1)
    ).fillna(False)

    valid["carried"] = (
        valid["player_id"]
        .eq(
            valid["rusher_player_id"]
            .astype("string")
        )
        & valid["is_rushing_play"]
    ).fillna(False)

    player = valid.groupby(
        KEYS + ["player_id"],
        as_index=False,
    ).agg(
        pp_offensive_plays=(
            "play_id", "size"
        ),
        pp_passing_plays=(
            "is_passing_play", "sum"
        ),
        pp_rushing_plays=(
            "is_rushing_play", "sum"
        ),
        pp_recorded_targets=(
            "targeted", "sum"
        ),
        pp_recorded_carries=(
            "carried", "sum"
        ),
    )

    player = player.merge(
        team,
        on=KEYS,
        how="left",
        validate="many_to_one",
    )

    ratios = {
        "pp_offensive_participation_share": (
            "pp_offensive_plays",
            "pp_team_covered_plays",
        ),
        "pp_passing_participation_share": (
            "pp_passing_plays",
            "pp_team_covered_passing_plays",
        ),
        "pp_rushing_participation_share": (
            "pp_rushing_plays",
            "pp_team_covered_rushing_plays",
        ),
        "pp_targets_per_on_field_passing_play": (
            "pp_recorded_targets",
            "pp_passing_plays",
        ),
        "pp_carries_per_on_field_rushing_play": (
            "pp_recorded_carries",
            "pp_rushing_plays",
        ),
    }

    for name, columns in ratios.items():

        numerator, denominator = columns

        player[name] = safe_divide(
            player[numerator],
            player[denominator],
        )

    player["pp_actual_routes_run"] = pd.NA
    player["pp_route_participation_rate"] = pd.NA
    player["pp_targets_per_route_run"] = pd.NA
    player["pp_yards_per_route_run"] = pd.NA

    player["pp_schema_version"] = VERSION

    player["pp_data_type"] = (
        "historical_filtered_actual"
    )

    player["publication_time_verified"] = False
    player["pregame_feature_eligible"] = False
    player["model_training_eligible"] = False

    return player, team


def build_play_participation(
    start_season=2016,
    end_season=2025,
):

    players = []
    teams = []

    for season in range(
        start_season,
        end_season + 1,
    ):

        print(
            f"Processing participation: {season}",
            flush=True,
        )

        plays = load_aligned_plays(season)

        player, team = (
            calculate_player_participation(plays)
        )

        print(
            "Eligible plays:", len(plays),
            "| Valid personnel:",
            int(plays["personnel_valid"].sum()),
            "| Player records:", len(player),
            flush=True,
        )

        players.append(player)
        teams.append(team)

    return {
        "player_participation": pd.concat(
            players,
            ignore_index=True,
        ),
        "team_coverage": pd.concat(
            teams,
            ignore_index=True,
        ),
    }
