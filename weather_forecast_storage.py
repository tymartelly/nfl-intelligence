
"""Database storage for upcoming NFL weather forecasts."""

from pathlib import Path

import duckdb


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)


def initialize_forecast_storage(
    database_path=DEFAULT_DB_PATH,
):
    con = duckdb.connect(str(database_path))

    try:
        con.execute("BEGIN TRANSACTION")

        con.execute("""
            CREATE TABLE IF NOT EXISTS
            weather_forecast_manifest (
                forecast_id VARCHAR PRIMARY KEY,
                game_id VARCHAR NOT NULL,
                physical_venue_id VARCHAR NOT NULL,
                provider VARCHAR NOT NULL,
                model_selection VARCHAR NOT NULL,
                model_run_time_utc TIMESTAMPTZ,
                source_url VARCHAR NOT NULL,
                requested_at_utc TIMESTAMPTZ NOT NULL,
                retrieved_at_utc TIMESTAMPTZ NOT NULL,
                requested_latitude DOUBLE,
                requested_longitude DOUBLE,
                returned_latitude DOUBLE,
                returned_longitude DOUBLE,
                returned_elevation_m DOUBLE,
                forecast_start_utc TIMESTAMPTZ,
                forecast_end_utc TIMESTAMPTZ,
                prediction_cutoff_utc TIMESTAMPTZ,
                hourly_records INTEGER,
                response_sha256 VARCHAR NOT NULL,
                data_type VARCHAR NOT NULL,
                retrieval_status VARCHAR NOT NULL,
                metadata_verification_status VARCHAR,
                metadata_snapshot_sha256 VARCHAR,
                pregame_forecast_eligible BOOLEAN
                    DEFAULT FALSE
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS
            game_weather_forecast_hourly (
                game_id VARCHAR NOT NULL,
                forecast_id VARCHAR NOT NULL,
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
                    forecast_id,
                    weather_time_utc
                )
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS
            game_weather_forecasts (
                game_id VARCHAR NOT NULL,
                forecast_id VARCHAR NOT NULL,
                season INTEGER,
                week INTEGER,
                physical_venue_id VARCHAR,
                stadium VARCHAR,
                weather_exposure VARCHAR,
                kickoff_utc TIMESTAMPTZ,
                prediction_cutoff_utc TIMESTAMPTZ,
                retrieved_at_utc TIMESTAMPTZ,
                window_start_utc TIMESTAMPTZ,
                window_end_utc TIMESTAMPTZ,
                forecast_lead_hours DOUBLE,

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

                eligibility_reason VARCHAR,
                updated_at_utc TIMESTAMPTZ,

                PRIMARY KEY (
                    game_id,
                    forecast_id
                )
            )
        """)

        con.execute("COMMIT")

    except Exception:
        con.execute("ROLLBACK")
        raise

    finally:
        con.close()


def get_forecast_storage_summary(
    database_path=DEFAULT_DB_PATH,
):
    tables = (
        "weather_forecast_manifest",
        "game_weather_forecast_hourly",
        "game_weather_forecasts",
    )

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:
        return {
            table: con.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            for table in tables
        }

    finally:
        con.close()


if __name__ == "__main__":
    initialize_forecast_storage()

    print("FORECAST STORAGE INITIALIZED")

    for table, count in (
        get_forecast_storage_summary().items()
    ):
        print(f"{table}: {count:,}")

import hashlib
import json

import pandas as pd

from weather_forecast_features import (
    aggregate_forecast_weather,
)


def insert_weather_forecast(
    game,
    hourly,
    provenance,
    database_path=DEFAULT_DB_PATH,
):
    if not bool(game["forecast_request_eligible"]):
        raise ValueError("Game is not forecast-ready.")

    if provenance.get("data_type") != "live_forecast":
        raise ValueError("Invalid forecast data type.")

    if provenance.get("provider") != "Open-Meteo":
        raise ValueError("Unexpected forecast provider.")

    if provenance.get("model_selection") != "best_match":
        raise ValueError("Unexpected model selection.")

    if len(hourly) != provenance["hourly_records"]:
        raise ValueError("Forecast record count mismatch.")

    selected, summary = aggregate_forecast_weather(
        game,
        hourly,
        provenance,
    )

    game_id = str(game["game_id"])

    metadata_snapshot = {
        key: str(game.get(key))
        for key in [
            "venue_key",
            "physical_venue_id",
            "stadium",
            "latitude",
            "longitude",
            "timezone",
            "verified_roof_type",
            "field_exposure",
            "weather_exposure",
            "verification_status",
        ]
    }

    metadata_hash = hashlib.sha256(
        json.dumps(
            metadata_snapshot,
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()

    identity = {
        "game_id": game_id,
        "retrieved_at_utc": provenance["retrieved_at_utc"],
        "response_sha256": provenance["response_sha256"],
        "metadata_sha256": metadata_hash,
        "kickoff_utc": str(game["kickoff_utc"]),
        "window_end_utc": str(
            game["weather_window_end_utc"]
        ),
    }

    forecast_id = hashlib.sha256(
        json.dumps(
            identity,
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()

    complete = (
        summary["coverage_pct"] == 100.0
        and summary["actual_hourly_records"]
        == summary["expected_hourly_records"]
    )

    retrieval_status = (
        "complete" if complete else "partial"
    )

    manifest = {
        "forecast_id": forecast_id,
        "game_id": game_id,
        "physical_venue_id": game["physical_venue_id"],
        "provider": provenance["provider"],
        "model_selection": provenance["model_selection"],
        "model_run_time_utc": provenance.get(
            "model_run_time_utc"
        ),
        "source_url": provenance["source_url"],
        "requested_at_utc": provenance["requested_at_utc"],
        "retrieved_at_utc": provenance["retrieved_at_utc"],
        "requested_latitude": provenance[
            "requested_latitude"
        ],
        "requested_longitude": provenance[
            "requested_longitude"
        ],
        "returned_latitude": provenance.get(
            "returned_latitude"
        ),
        "returned_longitude": provenance.get(
            "returned_longitude"
        ),
        "returned_elevation_m": provenance.get(
            "returned_elevation_m"
        ),
        "forecast_start_utc": provenance[
            "forecast_start_utc"
        ],
        "forecast_end_utc": provenance[
            "forecast_end_utc"
        ],
        "prediction_cutoff_utc": game[
            "prediction_cutoff_utc"
        ],
        "hourly_records": len(selected),
        "response_sha256": provenance["response_sha256"],
        "data_type": "live_forecast",
        "retrieval_status": retrieval_status,
        "metadata_verification_status": game[
            "verification_status"
        ],
        "metadata_snapshot_sha256": metadata_hash,
        "pregame_forecast_eligible": False,
    }

    hourly_records = selected.copy()

    hourly_records["game_id"] = game_id
    hourly_records["forecast_id"] = forecast_id

    history = {
        "game_id": game_id,
        "forecast_id": forecast_id,
        "season": int(game["season"]),
        "week": int(game["week"]),
        "physical_venue_id": game["physical_venue_id"],
        "stadium": game["stadium"],
        "weather_exposure": game["weather_exposure"],
        "kickoff_utc": game["kickoff_utc"],
        "window_start_utc": game[
            "weather_window_start_utc"
        ],
        "window_end_utc": game[
            "weather_window_end_utc"
        ],
        **summary,
        "updated_at_utc": pd.Timestamp.now(tz="UTC"),
    }

    manifest_df = pd.DataFrame([manifest])
    history_df = pd.DataFrame([history])

    con = duckdb.connect(str(database_path))

    try:
        con.register(
            "incoming_forecast_manifest",
            manifest_df,
        )

        con.register(
            "incoming_forecast_hourly",
            hourly_records,
        )

        con.register(
            "incoming_forecast_summary",
            history_df,
        )

        con.execute("BEGIN TRANSACTION")

        existing = con.execute("""
            SELECT forecast_id
            FROM weather_forecast_manifest
            WHERE forecast_id = ?
        """, [forecast_id]).fetchall()

        if existing:
            con.execute("ROLLBACK")

            return {
                "inserted": False,
                "forecast_id": forecast_id,
                "reason": "duplicate_snapshot",
            }

        con.execute("""
            INSERT INTO weather_forecast_manifest
            BY NAME
            SELECT *
            FROM incoming_forecast_manifest
        """)

        con.execute("""
            INSERT INTO game_weather_forecast_hourly
            BY NAME
            SELECT *
            FROM incoming_forecast_hourly
        """)

        con.execute("""
            INSERT INTO game_weather_forecasts
            BY NAME
            SELECT *
            FROM incoming_forecast_summary
        """)

        con.execute("COMMIT")

    except Exception:
        con.execute("ROLLBACK")
        raise

    finally:
        con.close()

    return {
        "inserted": True,
        "game_id": game_id,
        "forecast_id": forecast_id,
        "hourly_records": len(selected),
        "coverage_pct": summary["coverage_pct"],
        "retrieval_status": retrieval_status,
        "pregame_forecast_eligible": False,
        "eligibility_reason": summary[
            "eligibility_reason"
        ],
    }
