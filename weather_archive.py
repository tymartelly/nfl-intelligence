"""Historical NFL game weather archive."""

from pathlib import Path

import duckdb
import pandas as pd

from stadium_registry import (
    load_research_stadium_metadata,
    resolve_field_exposure,
)


DEFAULT_DB_PATH = Path("data/nfl_intelligence.duckdb")

GAME_WINDOW_HOURS = 4
ARCHIVE_DELAY_DAYS = 7
SCHEDULE_TIMEZONE = "America/New_York"


def load_historical_games(
    database_path: str | Path = DEFAULT_DB_PATH,
    start_season: int = 2016,
    end_season: int = 2026,
    weather_ready_only: bool = True,
) -> pd.DataFrame:
    """Select completed games and attach stadium metadata."""

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:
        games = con.execute(
            """
            SELECT
                game_id,
                season,
                week,
                game_type,
                gameday,
                gametime,
                away_team,
                home_team,
                away_score,
                home_score,
                stadium_id,
                stadium,
                roof,
                surface,
                temp AS schedule_temperature,
                wind AS schedule_wind
            FROM schedules
            WHERE season BETWEEN ? AND ?
                AND away_score IS NOT NULL
                AND home_score IS NOT NULL
            ORDER BY gameday, gametime, game_id
            """,
            [start_season, end_season],
        ).df()

    finally:
        con.close()

    if games["game_id"].duplicated().any():
        raise ValueError("Duplicate historical game IDs")

    games["venue_key"] = (
        games["stadium_id"].astype("string")
        + "|"
        + games["stadium"].astype("string")
    )

    metadata = load_research_stadium_metadata()

    columns = [
    "venue_key",
    "physical_venue_id",
    "latitude",
    "longitude",
    "timezone",
    "verified_roof_type",
    "field_exposure",
    "verification_status",
    "weather_ready",
]

    games = games.merge(
        metadata[columns],
        on="venue_key",
        how="left",
        validate="many_to_one",
    )

    games["weather_ready"] = (
        games["weather_ready"].eq(True).fillna(False)
    )

    games["weather_exposure"] = [
        resolve_field_exposure(exposure, game_roof)
        for exposure, game_roof in zip(
            games["field_exposure"],
            games["roof"],
        )
    ]

    recorded_roof = (
        games["roof"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    games["weather_ready"] = (
        games["weather_ready"]
        & recorded_roof.isin(["outdoors", "open"])
    ).fillna(False)

    if weather_ready_only:
        games = games.loc[
            games["weather_ready"]
        ].copy()

    return games.reset_index(drop=True)


def add_game_weather_windows(
    games: pd.DataFrame,
) -> pd.DataFrame:
    """Convert schedule kickoff times into UTC windows."""

    games = games.copy()

    game_dates = pd.to_datetime(
        games["gameday"],
        errors="coerce",
    ).dt.strftime("%Y-%m-%d")

    kickoff_text = (
        game_dates.astype("string")
        + " "
        + games["gametime"].astype("string")
    )

    kickoff_eastern = pd.to_datetime(
        kickoff_text,
        format="%Y-%m-%d %H:%M",
        errors="coerce",
    ).dt.tz_localize(
        SCHEDULE_TIMEZONE,
        ambiguous="NaT",
        nonexistent="NaT",
    )

    games["kickoff_utc"] = (
        kickoff_eastern.dt.tz_convert("UTC")
    )

    games["weather_window_start_utc"] = (
        games["kickoff_utc"]
    )

    games["weather_window_end_utc"] = (
        games["kickoff_utc"]
        + pd.Timedelta(hours=GAME_WINDOW_HOURS)
    )

    games["kickoff_valid"] = (
        games["kickoff_utc"].notna()
    )

    games["archive_start_date"] = (
        games["weather_window_start_utc"]
        .dt.floor("h")
        .dt.strftime("%Y-%m-%d")
    )

    games["archive_end_date"] = (
        games["weather_window_end_utc"]
        .dt.ceil("h")
        .dt.strftime("%Y-%m-%d")
    )

    games["archive_eligible"] = (
        games["weather_ready"]
        & games["kickoff_valid"]
        & games["weather_exposure"].isin(
            ["exposed", "modified"]
        )
        & (
            games["weather_window_end_utc"]
            < (
    pd.Timestamp.now(tz="UTC")
    - pd.Timedelta(days=ARCHIVE_DELAY_DAYS)
).normalize()
        )
    )

    return games


def prepare_historical_weather_games(
    database_path: str | Path = DEFAULT_DB_PATH,
    start_season: int = 2016,
    end_season: int = 2026,
    weather_ready_only: bool = True,
) -> pd.DataFrame:
    """Prepare historical games for weather retrieval."""

    games = load_historical_games(
        database_path=database_path,
        start_season=start_season,
        end_season=end_season,
        weather_ready_only=weather_ready_only,
    )

    return add_game_weather_windows(games)
