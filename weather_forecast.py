
"""Upcoming NFL game weather selection engine."""

from pathlib import Path

import duckdb
import pandas as pd

from stadium_registry import (
    load_stadium_metadata,
    resolve_field_exposure,
)

from weather_archive import (
    add_game_weather_windows,
)

from weather_forecast_provider import (
    FORECAST_DAYS,
)

DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

PREDICTION_CUTOFF_MINUTES = 60


def load_upcoming_games(
    database_path=DEFAULT_DB_PATH,
    now=None,
):
    now = (
        pd.Timestamp.now(tz="UTC")
        if now is None
        else pd.Timestamp(now)
    )

    if now.tzinfo is None:
        raise ValueError(
            "Current timestamp must be timezone-aware."
        )

    now = now.tz_convert("UTC")

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:
        games = con.execute("""
            SELECT
                game_id,
                season,
                week,
                game_type,
                gameday,
                gametime,
                away_team,
                home_team,
                stadium_id,
                stadium,
                roof,
                surface
            FROM schedules
            WHERE away_score IS NULL
                AND home_score IS NULL
            ORDER BY gameday, gametime, game_id
        """).df()

    finally:
        con.close()

    if games["game_id"].duplicated().any():
        raise ValueError(
            "Duplicate upcoming game IDs."
        )

    games["venue_key"] = (
        games["stadium_id"].astype("string")
        + "|"
        + games["stadium"].astype("string")
    )

    metadata = load_stadium_metadata()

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
        games["weather_ready"]
        .eq(True)
        .fillna(False)
    )

    games["weather_exposure"] = [
        resolve_field_exposure(exposure, roof)
        for exposure, roof in zip(
            games["field_exposure"],
            games["roof"],
        )
    ]

    games = add_game_weather_windows(games)

    # Historical archive eligibility is irrelevant
    # for upcoming games.
    games = games.drop(
        columns=["archive_eligible"],
        errors="ignore",
    )

    games = games.loc[
        games["kickoff_valid"]
        & games["kickoff_utc"].gt(now)
    ].copy()

    games["prediction_cutoff_utc"] = (
        games["kickoff_utc"]
        - pd.Timedelta(
            minutes=PREDICTION_CUTOFF_MINUTES
        )
    )

    games["before_prediction_cutoff"] = (
        games["prediction_cutoff_utc"].gt(now)
    )

    forecast_end = (
        now.normalize()
        + pd.Timedelta(days=FORECAST_DAYS)
        - pd.Timedelta(hours=1)
    )

    games["within_forecast_horizon"] = (
        games["weather_window_end_utc"]
        .dt.ceil("h")
        .le(forecast_end)
    )

    games["forecast_request_eligible"] = (
        games["weather_ready"]
        & games["before_prediction_cutoff"]
        & games["within_forecast_horizon"]
        & games["weather_exposure"].isin(
            ["exposed", "modified"]
        )
    ).fillna(False)

    # Actual forecast eligibility requires
    # a successfully retrieved forecast.
    games["pregame_forecast_eligible"] = False

    games["forecast_status"] = [
        determine_forecast_status(row)
        for _, row in games.iterrows()
    ]

    return games.reset_index(drop=True)


def determine_forecast_status(game):

    if not game["before_prediction_cutoff"]:
        return "prediction_cutoff_passed"

    if not game["within_forecast_horizon"]:
        return "outside_forecast_horizon"

    if not game["weather_ready"]:
        return "stadium_verification_pending"

    if game["weather_exposure"] == "sheltered":
        return "sheltered_venue"

    if game["weather_exposure"] == "unknown":
        return "field_exposure_unknown"

    if game["forecast_request_eligible"]:
        return "ready_for_forecast"

    return "unavailable"


def load_forecast_ready_games(
    database_path=DEFAULT_DB_PATH,
    now=None,
):
    games = load_upcoming_games(
        database_path=database_path,
        now=now,
    )

    return games.loc[
        games["forecast_request_eligible"]
    ].reset_index(drop=True)
