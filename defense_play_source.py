"""Shared defensive play-by-play research loader."""

from pathlib import Path

import pandas as pd

from research_pbp import load_filtered_plays
from team_identity import normalize_team

RAW_PATH = Path("data/participation/raw")

VERSION = "1.0.0"

PLAY_COLUMNS = [
    "season",
    "game_id",
    "play_id",
    "posteam",
    "defteam",
    "qtr",
    "wp",
    "epa",
    "success",
    "yards_gained",
    "pass_attempt",
    "rush_attempt",
    "qb_dropback",
    "qb_scramble",
    "sack",
    "interception",
    "complete_pass",
    "pass_touchdown",
    "rush_touchdown",
    "passing_yards",
    "rushing_yards",
    "air_yards",
    "yards_after_catch",
    "cpoe",
    "down",
    "ydstogo",
    "yardline_100",
    "goal_to_go",
    "qb_hit",
]

ADVANCED_COLUMNS = [
    "defense_personnel",
    "defenders_in_box",
    "number_of_pass_rushers",
    "was_pressure",
    "time_to_throw",
    "defense_man_zone_type",
    "defense_coverage_type",
]


def load_defensive_plays(season):

    source = load_filtered_plays(
        season,
        columns=PLAY_COLUMNS,
    )

    plays = source.plays.copy()

    plays["game_id"] = plays["game_id"].astype(str)

    plays["play_id"] = pd.to_numeric(
        plays["play_id"], errors="raise"
    )

    plays["defense_team"] = (
        plays["defteam"].map(normalize_team)
    )

    plays["offense_team"] = (
        plays["posteam"].map(normalize_team)
    )

    keys = ["game_id", "play_id"]

    if plays.duplicated(keys).any():
        raise ValueError("Duplicate archived plays")

    path = RAW_PATH / f"participation_{season}.parquet"

    if path.exists():

        advanced = pd.read_parquet(path)

        columns = [
            "nflverse_game_id",
            "play_id",
            "possession_team",
        ] + [
            col for col in ADVANCED_COLUMNS
            if col in advanced.columns
        ]

        advanced = advanced[columns].rename(
            columns={
                "nflverse_game_id": "game_id",
                "possession_team": "advanced_offense_team",
            }
        )

        advanced["game_id"] = (
            advanced["game_id"].astype(str)
        )

        advanced["play_id"] = pd.to_numeric(
            advanced["play_id"], errors="raise"
        )

        if advanced.duplicated(keys).any():
            raise ValueError("Duplicate advanced plays")

        plays = plays.merge(
            advanced,
            on=keys,
            how="left",
            validate="one_to_one",
            indicator=True,
        )

        plays["advanced_source_matched"] = (
            plays["_merge"].eq("both")
        )

        plays["advanced_team_agreement"] = (
            plays["advanced_offense_team"]
            .map(normalize_team)
            .eq(plays["offense_team"])
        )

        valid = (
            plays["advanced_source_matched"]
            & plays["advanced_team_agreement"]
        )

        plays = plays.drop(columns="_merge")

    else:

        plays["advanced_source_matched"] = False
        plays["advanced_team_agreement"] = False

        valid = pd.Series(False, index=plays.index)

    for column in ADVANCED_COLUMNS:

        if column not in plays.columns:
            plays[column] = pd.NA

        plays[column] = plays[column].where(valid)

    for column in [
        "defense_personnel",
        "defense_man_zone_type",
        "defense_coverage_type",
    ]:

        plays[column] = (
            plays[column].astype("string")
            .str.strip().str.upper()
            .replace({
                "": pd.NA,
                "UNKNOWN": pd.NA,
                "N/A": pd.NA,
                "NA": pd.NA,
            })
        )

    bounds = {
        "defenders_in_box": (0, 11),
        "number_of_pass_rushers": (0, 11),
        "time_to_throw": (0, 20),
    }

    for column, (low, high) in bounds.items():

        values = pd.to_numeric(
            plays[column], errors="coerce"
        )

        valid_values = values.between(low, high)

        if column != "time_to_throw":
            valid_values &= values.mod(1).eq(0)
        else:
            valid_values &= values.gt(0)

        plays[column] = values.where(valid_values)

    pressure = (
        plays["was_pressure"]
        .astype("string").str.strip().str.lower()
        .map({
            "true": 1.0,
            "false": 0.0,
            "1": 1.0,
            "0": 0.0,
            "1.0": 1.0,
            "0.0": 0.0,
        })
    )

    plays["pressure_recorded"] = pressure

    plays["is_dropback"] = (
        plays["qb_dropback"].eq(1)
        | plays["pass_attempt"].eq(1)
        | plays["sack"].eq(1)
    ).fillna(False)

    plays["is_pass_attempt"] = (
        plays["pass_attempt"].eq(1).fillna(False)
    )

    plays["is_designed_rush"] = (
        plays["rush_attempt"].eq(1)
        & plays["qb_scramble"].eq(0)
    ).fillna(False)

    plays["is_scramble"] = (
        plays["qb_scramble"].eq(1).fillna(False)
    )

    yardline = pd.to_numeric(
        plays["yardline_100"], errors="coerce"
    )

    yardline = yardline.where(
        yardline.between(1, 99)
    )

    plays["is_red_zone"] = (
        yardline.le(20).astype("boolean")
        .where(yardline.notna())
    )

    plays["is_inside_10"] = (
        yardline.le(10).astype("boolean")
        .where(yardline.notna())
    )

    plays["is_inside_5"] = (
        yardline.le(5).astype("boolean")
        .where(yardline.notna())
    )

    plays["is_third_down"] = (
        plays["down"].eq(3).astype("boolean")
        .where(plays["down"].notna())
    )

    plays["is_goal_to_go"] = (
        plays["goal_to_go"].eq(1).astype("boolean")
        .where(plays["goal_to_go"].notna())
    )

    plays["is_short_yardage"] = (
        plays["ydstogo"].between(1, 2)
        .astype("boolean")
        .where(plays["ydstogo"].notna())
    )

    return plays
