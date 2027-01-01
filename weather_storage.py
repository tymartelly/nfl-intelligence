"""Persistent historical weather storage."""

from pathlib import Path
import hashlib
import json

import duckdb


DEFAULT_DB_PATH = Path("data/nfl_intelligence.duckdb")


WEATHER_TABLES = (
    "weather_archive_manifest",
    "game_weather_hourly",
    "game_weather_history",
)


def initialize_weather_storage(
    database_path: str | Path = DEFAULT_DB_PATH,
) -> None:
    """Create historical weather tables."""

    con = duckdb.connect(str(database_path))

    try:
        con.execute("BEGIN TRANSACTION")

        con.execute("""
            CREATE TABLE IF NOT EXISTS weather_archive_manifest (
                archive_id VARCHAR PRIMARY KEY,
                game_id VARCHAR NOT NULL,
                physical_venue_id VARCHAR NOT NULL,
                provider VARCHAR NOT NULL,
                weather_model VARCHAR NOT NULL,
                source_url VARCHAR NOT NULL,
                retrieved_at_utc TIMESTAMPTZ NOT NULL,
                requested_latitude DOUBLE,
                requested_longitude DOUBLE,
                returned_latitude DOUBLE,
                returned_longitude DOUBLE,
                returned_elevation_m DOUBLE,
                archive_start_date DATE,
                archive_end_date DATE,
                hourly_records INTEGER,
                data_type VARCHAR NOT NULL,
                pregame_forecast_eligible BOOLEAN
                    DEFAULT FALSE,
                retrieval_status VARCHAR NOT NULL
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS game_weather_hourly (
                game_id VARCHAR NOT NULL,
                archive_id VARCHAR NOT NULL,
                weather_time_utc TIMESTAMPTZ NOT NULL,
                temperature_2m DOUBLE,
                apparent_temperature DOUBLE,
                relative_humidity_2m DOUBLE,
                precipitation DOUBLE,
                rain DOUBLE,
                snowfall DOUBLE,
                surface_pressure DOUBLE,
                wind_speed_10m DOUBLE,
                wind_direction_10m DOUBLE,
                wind_gusts_10m DOUBLE,
                missing_variable_count INTEGER,
                weather_data_type VARCHAR NOT NULL,
                weather_provider VARCHAR NOT NULL,
                weather_model VARCHAR NOT NULL,
                PRIMARY KEY (
                    game_id,
                    archive_id,
                    weather_time_utc
                )
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS game_weather_history (
                game_id VARCHAR NOT NULL,
                archive_id VARCHAR NOT NULL,
                season INTEGER,
                week INTEGER,
                physical_venue_id VARCHAR,
                stadium VARCHAR,
                weather_exposure VARCHAR,
                kickoff_utc TIMESTAMPTZ,
                window_start_utc TIMESTAMPTZ,
                window_end_utc TIMESTAMPTZ,
                average_temperature_f DOUBLE,
                minimum_temperature_f DOUBLE,
                maximum_temperature_f DOUBLE,
                average_apparent_temperature_f DOUBLE,
                average_humidity_pct DOUBLE,
                average_wind_mph DOUBLE,
                maximum_wind_mph DOUBLE,
                maximum_gust_mph DOUBLE,
                total_precipitation_mm DOUBLE,
                total_rain_mm DOUBLE,
                total_snowfall_cm DOUBLE,
                average_surface_pressure_hpa DOUBLE,
                expected_hourly_records INTEGER,
                actual_hourly_records INTEGER,
                missing_weather_values INTEGER,
                coverage_pct DOUBLE,
                weather_data_type VARCHAR NOT NULL,
                weather_provider VARCHAR NOT NULL,
                weather_model VARCHAR NOT NULL,
                pregame_forecast_eligible BOOLEAN
                    DEFAULT FALSE,
                updated_at_utc TIMESTAMPTZ,
                PRIMARY KEY (game_id, archive_id)
            )
        """)

        con.execute("COMMIT")

    except Exception:
        con.execute("ROLLBACK")
        raise

    finally:
        con.close()


def get_weather_storage_summary(
    database_path: str | Path = DEFAULT_DB_PATH,
) -> dict:
    """Return weather table record counts."""

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:
        return {
            table: con.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            for table in WEATHER_TABLES
        }

    finally:
        con.close()
        import hashlib
import json

import pandas as pd

from weather_features import aggregate_game_weather
from weather_provider import HOURLY_VARIABLES


def insert_weather_archive(
    game,
    hourly: pd.DataFrame,
    provenance: dict,
    database_path: str | Path = DEFAULT_DB_PATH,
) -> dict:
    """Store one historical game weather archive."""

    if not bool(game["archive_eligible"]):
        raise ValueError("Game is not archive eligible")

    if provenance["data_type"] != "historical_reanalysis":
        raise ValueError("Invalid historical weather type")

    if provenance["pregame_forecast_eligible"] is not False:
        raise ValueError("Historical weather cannot be pregame data")

    if provenance["provider"] != "Open-Meteo":
        raise ValueError("Unexpected weather provider")

    if provenance["model"] != "era5":
        raise ValueError("Unexpected weather model")

    if hourly.empty:
        raise ValueError("Empty weather archive")

    if provenance["hourly_records"] != len(hourly):
        raise ValueError("Hourly record count mismatch")

    game_id = str(game["game_id"])

    hourly = hourly.copy()

    hourly["weather_time_utc"] = pd.to_datetime(
        hourly["weather_time_utc"],
        utc=True,
        errors="raise",
    )

    hourly = hourly.sort_values(
        "weather_time_utc"
    ).reset_index(drop=True)

    archive_identity = {
        "game_id": game_id,
        "physical_venue_id": str(
            game["physical_venue_id"]
        ),
        "source_url": provenance["source_url"],
        "model": provenance["model"],
        "weather_values": hourly[
            ["weather_time_utc", *HOURLY_VARIABLES]
        ].to_json(
            orient="records",
            date_format="iso",
            double_precision=15,
        ),
    }

    archive_id = hashlib.sha256(
        json.dumps(
            archive_identity,
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()

    summary = aggregate_game_weather(
        hourly,
        game["weather_window_start_utc"],
        game["weather_window_end_utc"],
    )

    if summary["actual_hourly_records"] == 0:
        raise ValueError("No weather records overlap game window")

    manifest = pd.DataFrame([{
        "archive_id": archive_id,
        "game_id": game_id,
        "physical_venue_id": game["physical_venue_id"],
        "provider": provenance["provider"],
        "weather_model": provenance["model"],
        "source_url": provenance["source_url"],
        "retrieved_at_utc": pd.Timestamp(
            provenance["retrieved_at_utc"]
        ),
        "requested_latitude": provenance["requested_latitude"],
        "requested_longitude": provenance["requested_longitude"],
        "returned_latitude": provenance["returned_latitude"],
        "returned_longitude": provenance["returned_longitude"],
        "returned_elevation_m": provenance["returned_elevation_m"],
        "archive_start_date": provenance["start_date"],
        "archive_end_date": provenance["end_date"],
        "hourly_records": len(hourly),
        "data_type": "historical_reanalysis",
        "pregame_forecast_eligible": False,
        "retrieval_status": (
    "complete"
    if summary["coverage_pct"] == 100
    else "complete_supported_variables"
    if (
        summary["coverage_pct"] == 90
        and hourly["wind_gusts_10m"].isna().all()
        and summary["actual_hourly_records"]
        == summary["expected_hourly_records"]
    )
    else "partial"
),
    }])

    hourly["game_id"] = game_id
    hourly["archive_id"] = archive_id

    hourly["missing_variable_count"] = (
        hourly[list(HOURLY_VARIABLES)]
        .isna()
        .sum(axis=1)
    )

    hourly["weather_data_type"] = "historical_reanalysis"
    hourly["weather_provider"] = provenance["provider"]
    hourly["weather_model"] = provenance["model"]

    hourly_records = hourly[[
        "game_id",
        "archive_id",
        "weather_time_utc",
        *HOURLY_VARIABLES,
        "missing_variable_count",
        "weather_data_type",
        "weather_provider",
        "weather_model",
    ]].copy()

    history = pd.DataFrame([{
        "game_id": game_id,
        "archive_id": archive_id,
        "season": int(game["season"]),
        "week": int(game["week"]),
        "physical_venue_id": game["physical_venue_id"],
        "stadium": game["stadium"],
        "weather_exposure": game["weather_exposure"],
        "kickoff_utc": game["kickoff_utc"],
        "window_start_utc": game["weather_window_start_utc"],
        "window_end_utc": game["weather_window_end_utc"],
        **summary,
        "updated_at_utc": pd.Timestamp.now(tz="UTC"),
    }])

    con = duckdb.connect(str(database_path))
    transaction_started = False

    try:
        # Register DataFrames before executing SQL.
        con.register("incoming_manifest", manifest)
        con.register("incoming_hourly", hourly_records)
        con.register("incoming_history", history)

        con.execute("BEGIN TRANSACTION")
        transaction_started = True

        existing = con.execute(
            """
            SELECT COUNT(*)
            FROM weather_archive_manifest
            WHERE archive_id = ?
            """,
            [archive_id],
        ).fetchall()[0][0]

        if existing:
            con.execute("ROLLBACK")
            transaction_started = False

            return {
                "game_id": game_id,
                "archive_id": archive_id,
                "status": "already_exists",
                "hourly_records": 0,
            }

        con.execute("""
            INSERT INTO weather_archive_manifest BY NAME
            SELECT * FROM incoming_manifest
        """)

        con.execute("""
            INSERT INTO game_weather_hourly BY NAME
            SELECT * FROM incoming_hourly
        """)

        con.execute("""
            INSERT INTO game_weather_history BY NAME
            SELECT * FROM incoming_history
        """)

        con.execute("COMMIT")
        transaction_started = False

        return {
            "game_id": game_id,
            "archive_id": archive_id,
            "status": "inserted",
            "hourly_records": len(hourly_records),
            "coverage_pct": summary["coverage_pct"],
        }

    except Exception:
        if transaction_started:
            con.execute("ROLLBACK")
        raise

    finally:
        con.close()