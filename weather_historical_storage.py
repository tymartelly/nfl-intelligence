
"""Storage for archived historical weather model runs."""

import hashlib
import json

from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

from weather_historical_provider import (
    WEATHER_VARIABLES,
    parse_historical_forecast_response,
)

from weather_historical_features import (
    aggregate_historical_forecast,
    HISTORICAL_DATA_TYPE,
)


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

STORAGE_SCHEMA_VERSION = "1.0.0"

MANIFEST_TABLE = (
    "weather_historical_forecast_manifest"
)

HOURLY_TABLE = (
    "game_weather_historical_forecast_hourly"
)

FEATURE_TABLE = (
    "game_weather_historical_forecasts"
)


def serialize_json(value):

    return json.dumps(
        value,
        default=str,
        sort_keys=True,
        allow_nan=False,
    )


def create_forecast_id(game, forecast):

    identity = {
        "game_id": str(game["game_id"]),
        "physical_venue_id": game[
            "physical_venue_id"
        ],
        "provider": forecast["provider"],
        "model": forecast["requested_model"],
        "model_run": str(
            forecast[
                "requested_model_run_time_utc"
            ]
        ),
        "response_sha256": forecast[
            "response_sha256"
        ],
        "storage_schema_version":
            STORAGE_SCHEMA_VERSION,
    }

    return hashlib.sha256(
        serialize_json(identity).encode()
    ).hexdigest()


def create_storage_tables(con):

    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {MANIFEST_TABLE} (
            forecast_id VARCHAR PRIMARY KEY,
            game_id VARCHAR NOT NULL,
            season INTEGER NOT NULL,
            week INTEGER NOT NULL,
            physical_venue_id VARCHAR NOT NULL,
            provider VARCHAR NOT NULL,
            requested_model VARCHAR NOT NULL,
            requested_model_run_time_utc TIMESTAMPTZ,
            verified_model_run_time_utc TIMESTAMPTZ,
            requested_at_utc TIMESTAMPTZ,
            retrieved_at_utc TIMESTAMPTZ,
            stored_at_utc TIMESTAMPTZ,
            source_url VARCHAR NOT NULL,
            response_sha256 VARCHAR NOT NULL,
            response_bytes INTEGER NOT NULL,
            raw_response BLOB NOT NULL,
            requested_latitude DOUBLE,
            requested_longitude DOUBLE,
            returned_latitude DOUBLE,
            returned_longitude DOUBLE,
            returned_elevation_m DOUBLE,
            forecast_start_utc TIMESTAMPTZ,
            forecast_end_utc TIMESTAMPTZ,
            source_hourly_records INTEGER,
            game_window_hourly_records INTEGER,
            weather_data_type VARCHAR NOT NULL,
            storage_schema_version VARCHAR,
            source_metadata_json VARCHAR,
            publication_evidence_verified BOOLEAN
                CHECK (
                    publication_evidence_verified = FALSE
                ),
            pregame_forecast_eligible BOOLEAN
                CHECK (
                    pregame_forecast_eligible = FALSE
                ),
            model_training_eligible BOOLEAN
                CHECK (
                    model_training_eligible = FALSE
                )
        )
    """)

    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {HOURLY_TABLE} (
            forecast_id VARCHAR NOT NULL,
            game_id VARCHAR NOT NULL,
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
            pregame_forecast_eligible BOOLEAN
                CHECK (
                    pregame_forecast_eligible = FALSE
                ),
            model_training_eligible BOOLEAN
                CHECK (
                    model_training_eligible = FALSE
                ),
            PRIMARY KEY (
                forecast_id,
                weather_time_utc
            )
        )
    """)

    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {FEATURE_TABLE} (
            forecast_id VARCHAR PRIMARY KEY,
            game_id VARCHAR NOT NULL,
            season INTEGER NOT NULL,
            week INTEGER NOT NULL,
            physical_venue_id VARCHAR NOT NULL,
            stadium VARCHAR,
            weather_exposure VARCHAR,
            kickoff_utc TIMESTAMPTZ,
            prediction_cutoff_utc TIMESTAMPTZ,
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
            grid_distance_km DOUBLE,
            grid_distance_limit_km DOUBLE,
            grid_distance_valid BOOLEAN,
            complete_hourly_window BOOLEAN,
            complete_weather_variables BOOLEAN,
            metadata_verified BOOLEAN,
            model_run_lead_hours DOUBLE,
            estimated_publication_utc TIMESTAMPTZ,
            availability_classification VARCHAR,
            eligibility_blockers_json VARCHAR,
            feature_schema_version VARCHAR,
            weather_data_type VARCHAR NOT NULL,
            weather_provider VARCHAR,
            weather_model VARCHAR,
            response_sha256 VARCHAR,
            publication_evidence_verified BOOLEAN
                CHECK (
                    publication_evidence_verified = FALSE
                ),
            pregame_forecast_eligible BOOLEAN
                CHECK (
                    pregame_forecast_eligible = FALSE
                ),
            model_training_eligible BOOLEAN
                CHECK (
                    model_training_eligible = FALSE
                )
        )
    """)


def insert_frame(con, table, frame):

    con.register(
        "_historical_weather_insert",
        frame,
    )

    try:

        columns = ", ".join(
            f'"{column}"'
            for column in frame.columns
        )

        con.execute(f"""
            INSERT INTO {table} ({columns})
            SELECT {columns}
            FROM _historical_weather_insert
        """)

    finally:

        con.unregister(
            "_historical_weather_insert"
        )


def insert_historical_forecast(
    game,
    request_details,
    raw_response,
    retrieval_provenance,
    *,
    database_path=DEFAULT_DB_PATH,
    metadata_verified=False,
    allow_write=False,
):

    if allow_write is not True:

        raise PermissionError(
            "Historical forecast storage requires "
            "explicit write authorization"
        )

    if not isinstance(raw_response, bytes):

        raise TypeError(
            "Original response bytes are required"
        )

    actual_hash = hashlib.sha256(
        raw_response
    ).hexdigest()

    expected_hash = retrieval_provenance.get(
        "response_sha256"
    )

    if actual_hash != expected_hash:

        raise ValueError(
            "Raw response SHA-256 mismatch"
        )

    # Reparse original bytes instead of trusting
    # caller-supplied hourly rows or summaries.

    forecast = (
        parse_historical_forecast_response(
            raw_response,
            request_details,
        )
    )

    forecast["requested_at_utc"] = (
        retrieval_provenance[
            "requested_at_utc"
        ]
    )

    forecast["retrieved_at_utc"] = (
        retrieval_provenance[
            "retrieved_at_utc"
        ]
    )

    if forecast["weather_data_type"] != (
        HISTORICAL_DATA_TYPE
    ):

        raise ValueError(
            "Invalid historical forecast data type"
        )

    window, summary = (
        aggregate_historical_forecast(
            game,
            forecast,
            metadata_verified=metadata_verified,
        )
    )

    forecast_id = create_forecast_id(
        game,
        forecast,
    )

    manifest = {
        "forecast_id": forecast_id,
        "game_id": str(game["game_id"]),
        "season": int(game["season"]),
        "week": int(game["week"]),
        "physical_venue_id": game[
            "physical_venue_id"
        ],
        "provider": forecast["provider"],
        "requested_model": forecast[
            "requested_model"
        ],
        "requested_model_run_time_utc": summary[
            "requested_model_run_time_utc"
        ],
        "verified_model_run_time_utc": None,
        "requested_at_utc": summary[
            "requested_at_utc"
        ],
        "retrieved_at_utc": summary[
            "retrieved_at_utc"
        ],
        "stored_at_utc": datetime.now(
            timezone.utc
        ),
        "source_url": forecast["source_url"],
        "response_sha256": actual_hash,
        "response_bytes": len(raw_response),
        "raw_response": raw_response,
        "requested_latitude": forecast[
            "requested_latitude"
        ],
        "requested_longitude": forecast[
            "requested_longitude"
        ],
        "returned_latitude": forecast[
            "returned_latitude"
        ],
        "returned_longitude": forecast[
            "returned_longitude"
        ],
        "returned_elevation_m": forecast[
            "returned_elevation_m"
        ],
        "forecast_start_utc": forecast[
            "forecast_start_utc"
        ],
        "forecast_end_utc": forecast[
            "forecast_end_utc"
        ],
        "source_hourly_records": forecast[
            "hourly_records"
        ],
        "game_window_hourly_records": len(
            window
        ),
        "weather_data_type":
            HISTORICAL_DATA_TYPE,
        "storage_schema_version":
            STORAGE_SCHEMA_VERSION,
        "source_metadata_json": serialize_json({
            "request": request_details,
            "retrieval": retrieval_provenance,
            "hourly_units": forecast[
                "hourly_units"
            ],
            "missing_variables": forecast[
                "missing_variables"
            ],
        }),
        "publication_evidence_verified": False,
        "pregame_forecast_eligible": False,
        "model_training_eligible": False,
    }

    hourly = window.copy()

    hourly["forecast_id"] = forecast_id

    hourly = hourly[[
        "forecast_id",
        "game_id",
        "weather_time_utc",
        *WEATHER_VARIABLES,
        "missing_variable_count",
        "weather_data_type",
        "pregame_forecast_eligible",
        "model_training_eligible",
    ]]

    feature_columns = [
        "game_id",
        "season",
        "week",
        "physical_venue_id",
        "stadium",
        "weather_exposure",
        "kickoff_utc",
        "prediction_cutoff_utc",
        "window_start_utc",
        "window_end_utc",
        "average_temperature_f",
        "minimum_temperature_f",
        "maximum_temperature_f",
        "average_apparent_temperature_f",
        "average_humidity_pct",
        "average_wind_mph",
        "maximum_wind_mph",
        "maximum_gust_mph",
        "total_precipitation_mm",
        "total_rain_mm",
        "total_snowfall_cm",
        "average_surface_pressure_hpa",
        "expected_hourly_records",
        "actual_hourly_records",
        "missing_weather_values",
        "coverage_pct",
        "grid_distance_km",
        "grid_distance_limit_km",
        "grid_distance_valid",
        "complete_hourly_window",
        "complete_weather_variables",
        "metadata_verified",
        "model_run_lead_hours",
        "estimated_publication_utc",
        "availability_classification",
        "feature_schema_version",
        "weather_data_type",
        "weather_provider",
        "weather_model",
        "response_sha256",
        "publication_evidence_verified",
        "pregame_forecast_eligible",
        "model_training_eligible",
    ]

    features = {
        column: summary[column]
        for column in feature_columns
    }

    features["forecast_id"] = forecast_id

    features["eligibility_blockers_json"] = (
        serialize_json(
            summary["eligibility_blockers"]
        )
    )

    con = duckdb.connect(
        str(database_path)
    )

    try:

        con.execute("BEGIN TRANSACTION")

        create_storage_tables(con)

        existing = con.execute(f"""
            SELECT COUNT(*)
            FROM {MANIFEST_TABLE}
            WHERE forecast_id = ?
        """, [forecast_id]).fetchall()[0][0]

        if existing:

            hourly_count = con.execute(f"""
                SELECT COUNT(*)
                FROM {HOURLY_TABLE}
                WHERE forecast_id = ?
            """, [forecast_id]).fetchall()[0][0]

            feature_count = con.execute(f"""
                SELECT COUNT(*)
                FROM {FEATURE_TABLE}
                WHERE forecast_id = ?
            """, [forecast_id]).fetchall()[0][0]

            if (
                hourly_count != len(hourly)
                or feature_count != 1
            ):

                raise RuntimeError(
                    "Existing forecast storage "
                    "is incomplete"
                )

            con.execute("COMMIT")

            return {
                "status": "already_exists",
                "forecast_id": forecast_id,
                "hourly_records": hourly_count,
                "records_inserted": 0,
                "pregame_forecast_eligible": False,
                "model_training_eligible": False,
            }

        insert_frame(
            con,
            MANIFEST_TABLE,
            pd.DataFrame([manifest]),
        )

        insert_frame(
            con,
            HOURLY_TABLE,
            hourly,
        )

        insert_frame(
            con,
            FEATURE_TABLE,
            pd.DataFrame([features]),
        )

        con.execute("COMMIT")

        return {
            "status": "inserted",
            "forecast_id": forecast_id,
            "hourly_records": len(hourly),
            "records_inserted": len(hourly) + 2,
            "coverage_pct": summary["coverage_pct"],
            "pregame_forecast_eligible": False,
            "model_training_eligible": False,
        }

    except Exception:

        con.execute("ROLLBACK")
        raise

    finally:

        con.close()


def get_historical_storage_summary(
    database_path=DEFAULT_DB_PATH,
):

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        available = {
            row[0]
            for row in con.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        counts = {}

        for table in [
            MANIFEST_TABLE,
            HOURLY_TABLE,
            FEATURE_TABLE,
        ]:

            if table not in available:

                counts[table] = 0
                continue

            counts[table] = con.execute(f"""
                SELECT COUNT(*)
                FROM {table}
            """).fetchall()[0][0]

        return counts

    finally:

        con.close()
