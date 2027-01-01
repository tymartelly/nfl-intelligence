"""Completed-game defensive context."""

import duckdb
import pandas as pd

from team_identity import normalize_team

DATABASE_PATH = "data/nfl_intelligence.duckdb"

KEYS = [
    "season",
    "game_id",
    "defense_team",
]


def load_defensive_game_context():

    with duckdb.connect(
        DATABASE_PATH,
        read_only=True,
    ) as db:

        games = db.execute("""
            SELECT
                season,
                game_id,
                week,
                game_type,
                gameday,
                gametime,
                home_team,
                away_team,
                home_score,
                away_score
            FROM schedules
            WHERE home_score IS NOT NULL
              AND away_score IS NOT NULL
        """).fetchdf()

    games["home_team"] = (
        games["home_team"].map(normalize_team)
    )

    games["away_team"] = (
        games["away_team"].map(normalize_team)
    )

    home = games.assign(
        defense_team=games["home_team"],
        opponent_team=games["away_team"],
        defense_home=True,
        points_allowed=games["away_score"],
    )

    away = games.assign(
        defense_team=games["away_team"],
        opponent_team=games["home_team"],
        defense_home=False,
        points_allowed=games["home_score"],
    )

    context = pd.concat(
        [home, away],
        ignore_index=True,
    )

    context["game_order_timestamp"] = pd.to_datetime(
        context["gameday"].astype(str)
        + " "
        + context["gametime"].astype(str),
        errors="coerce",
    )

    if context[KEYS].isna().any().any():
        raise ValueError("Missing defensive game keys")

    if context.duplicated(KEYS).any():
        raise ValueError("Duplicate defensive game keys")

    if context["game_order_timestamp"].isna().any():
        raise ValueError("Missing game chronology")

    context = context.sort_values(
        [
            "season",
            "defense_team",
            "game_order_timestamp",
            "game_id",
        ]
    )

    context["defense_game_number"] = (
        context.groupby(
            ["season", "defense_team"]
        ).cumcount() + 1
    )

    return context.reset_index(drop=True)


def align_position_defense(position_defense):

    context = load_defensive_game_context()

    result = position_defense.merge(
        context,
        on=KEYS,
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    if not result["_merge"].eq("both").all():
        raise ValueError("Unmatched defensive games")

    if not result["offense_team"].eq(
        result["opponent_team"]
    ).all():
        raise ValueError("Defensive opponent mismatch")

    return result.drop(columns="_merge")
