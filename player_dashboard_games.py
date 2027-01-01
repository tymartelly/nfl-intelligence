"""Read-only dashboard schedule and matchup selection."""

import duckdb
import pandas as pd

from player_dashboard_config import (
    DB_PATH,
    SUPPORTED_SEASONS,
    DASHBOARD_MODES,
    CUTOFF_MINUTES,
)

VERSION = "1.0.0"


def load_dashboard_games(
    season,
    mode="Historical Research",
    database_path=None,
):

    if database_path is None:
        if mode == "Upcoming Matchups":
            from database import CURRENT_DB_PATH
            database_path = CURRENT_DB_PATH
        else:
            database_path = DB_PATH


    if (
        type(season) is not int
        or season not in SUPPORTED_SEASONS
    ):

        raise ValueError("Unsupported season")

    if mode not in DASHBOARD_MODES:

        raise ValueError("Unsupported dashboard mode")

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        games = connection.execute(
            """
            SELECT
                season,
                week,
                game_id,
                game_type,
                gameday,
                gametime,
                away_team,
                home_team,
                away_score,
                home_score
            FROM schedules
            WHERE season = ?
            ORDER BY week, gameday, gametime, game_id
            """,
            [season],
        ).df()

    if games["game_id"].duplicated().any():

        raise ValueError(
            "Duplicate schedule game identifiers"
        )

    games = games.copy()

    dates = pd.to_datetime(
        games["gameday"],
        errors="coerce",
    ).dt.strftime("%Y-%m-%d")

    local_time = pd.to_datetime(
        dates + " " + games["gametime"].astype(str),
        errors="coerce",
    )

    games["kickoff_utc"] = (
        local_time.dt.tz_localize(
            "America/New_York",
            ambiguous="NaT",
            nonexistent="NaT",
        ).dt.tz_convert("UTC")
    )

    games["cutoff_utc"] = (
        games["kickoff_utc"]
        - pd.Timedelta(minutes=CUTOFF_MINUTES)
    )

    games["completed"] = (
        games["away_score"].notna()
        & games["home_score"].notna()
    )

    games["unscored"] = (
        games["away_score"].isna()
        & games["home_score"].isna()
    )

    if mode == "Historical Research":

        games = games.loc[
            games["completed"]
        ].copy()

    else:

        now = pd.Timestamp.now(tz="UTC")

        games = games.loc[
            games["unscored"]
            & games["kickoff_utc"].notna()
            & (games["kickoff_utc"] > now)
        ].copy()

    games["matchup_label"] = (
        games["away_team"].astype(str)
        + " @ "
        + games["home_team"].astype(str)
        + " | "
        + games["gameday"].astype(str)
    )

    games["schedule_publication_verified"] = False

    games["pregame_eligible"] = games["cutoff_utc"] > pd.Timestamp.now(tz="UTC")

    games["prediction_authorized"] = False

    return games.reset_index(drop=True)


def get_available_weeks(games):

    return sorted(
        int(week)
        for week in games["week"].dropna().unique()
    )


def select_week_games(games, week):

    if type(week) is not int:

        raise ValueError("Invalid week")

    return games.loc[
        games["week"] == week
    ].copy().reset_index(drop=True)


def select_dashboard_game(games, game_id):

    selected = games.loc[
        games["game_id"] == game_id
    ]

    if len(selected) != 1:

        raise ValueError(
            "Exactly one matching game required"
        )

    return selected.iloc[0].to_dict()
