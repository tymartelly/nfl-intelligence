
"""Game-window aggregation for archived weather forecasts."""

import math
import pandas as pd

from weather_features import aggregate_game_weather

from weather_historical_provider import WEATHER_VARIABLES

from weather_historical_eligibility import (
    get_prediction_cutoff,
    get_game_weather_window,
    parse_utc_timestamp,
    assess_historical_forecast,
)


HISTORICAL_FEATURE_SCHEMA_VERSION = "1.0.0"

HISTORICAL_DATA_TYPE = (
    "archived_model_run_unverified"
)

MAX_GRID_DISTANCE_KM = 15.0


def calculate_grid_distance_km(
    requested_latitude,
    requested_longitude,
    returned_latitude,
    returned_longitude,
):

    coordinates = [
        float(requested_latitude),
        float(requested_longitude),
        float(returned_latitude),
        float(returned_longitude),
    ]

    if not all(map(math.isfinite, coordinates)):
        raise ValueError("Invalid coordinates")

    lat1, lon1, lat2, lon2 = coordinates

    if not (
        -90 <= lat1 <= 90
        and -90 <= lat2 <= 90
        and -180 <= lon1 <= 180
        and -180 <= lon2 <= 180
    ):
        raise ValueError("Coordinates out of range")

    lat1, lon1, lat2, lon2 = map(
        math.radians,
        coordinates,
    )

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    a = min(1.0, max(0.0, a))

    return 6371.0088 * 2 * math.asin(
        math.sqrt(a)
    )


def aggregate_historical_forecast(
    game,
    forecast,
    *,
    metadata_verified=False,
    max_grid_distance_km=MAX_GRID_DISTANCE_KM,
):

    if forecast.get("weather_data_type") != (
        HISTORICAL_DATA_TYPE
    ):
        raise ValueError(
            "Only archived model-run data is accepted"
        )

    if not math.isfinite(max_grid_distance_km):
        raise ValueError("Invalid grid distance limit")

    if max_grid_distance_km <= 0:
        raise ValueError("Invalid grid distance limit")

    kickoff = parse_utc_timestamp(
        game["kickoff_utc"]
    )

    cutoff = get_prediction_cutoff(kickoff)

    window_start, window_end = (
        get_game_weather_window(kickoff)
    )

    requested_at = parse_utc_timestamp(
        forecast["requested_at_utc"]
    )

    retrieved_at = parse_utc_timestamp(
        forecast["retrieved_at_utc"]
    )

    model_run = parse_utc_timestamp(
        forecast["requested_model_run_time_utc"]
    )

    if any(
        timestamp is None
        for timestamp in [
            requested_at,
            retrieved_at,
            model_run,
        ]
    ):
        raise ValueError(
            "Required provenance timestamps missing"
        )

    if requested_at > retrieved_at:
        raise ValueError(
            "Invalid retrieval chronology"
        )

    if model_run >= cutoff:
        raise ValueError(
            "Requested model run is not before cutoff"
        )

    hourly = pd.DataFrame(
        forecast["hourly_rows"]
    )

    if hourly.empty:
        raise ValueError(
            "Empty archived forecast"
        )

    required_columns = {
        "weather_time_utc",
        *WEATHER_VARIABLES,
    }

    missing_columns = (
        required_columns - set(hourly.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    hourly["weather_time_utc"] = pd.to_datetime(
        [
            parse_utc_timestamp(value)
            for value in hourly["weather_time_utc"]
        ],
        utc=True,
        errors="raise",
    )

    if hourly["weather_time_utc"].isna().any():
        raise ValueError(
            "Missing hourly timestamps"
        )

    if hourly["weather_time_utc"].duplicated().any():
        raise ValueError(
            "Duplicate forecast timestamps"
        )

    expected = pd.date_range(
        start=pd.Timestamp(window_start).floor("h"),
        end=pd.Timestamp(window_end).ceil("h"),
        freq="h",
        tz="UTC",
    )

    window = hourly.loc[
        hourly["weather_time_utc"].isin(expected)
    ].copy()

    window = window.sort_values(
        "weather_time_utc"
    ).reset_index(drop=True)

    if window.empty:
        raise ValueError(
            "Forecast does not cover game window"
        )

    # Reuse the existing shared weather calculations.
    summary = aggregate_game_weather(
        window,
        window_start,
        window_end,
    )

    distance_km = calculate_grid_distance_km(
        forecast["requested_latitude"],
        forecast["requested_longitude"],
        forecast["returned_latitude"],
        forecast["returned_longitude"],
    )

    grid_distance_valid = (
        distance_km <= max_grid_distance_km
    )

    complete_window = (
        summary["expected_hourly_records"]
        == summary["actual_hourly_records"]
    )

    complete_variables = (
        summary["missing_weather_values"] == 0
        and window[
            list(WEATHER_VARIABLES)
        ].notna().all().all()
    )

    eligibility = assess_historical_forecast(
        kickoff_utc=kickoff,
        model_run_time_utc=model_run,
        publication_time_utc=None,
        publication_evidence_verified=False,
        forecast_start_utc=forecast[
            "forecast_start_utc"
        ],
        forecast_end_utc=forecast[
            "forecast_end_utc"
        ],
        data_type="unknown",
        metadata_verified=metadata_verified,
    )

    blockers = list(
        eligibility["eligibility_blockers"]
    )

    if not complete_window:
        blockers.append(
            "incomplete_hourly_window"
        )

    if not complete_variables:
        blockers.append(
            "missing_forecast_variables"
        )

    if not grid_distance_valid:
        blockers.append(
            "grid_distance_exceeds_limit"
        )

    # Replace the reanalysis labels returned by
    # the shared aggregation function.

    summary.update({
        "game_id": str(game["game_id"]),
        "season": int(game["season"]),
        "week": int(game["week"]),
        "physical_venue_id": game[
            "physical_venue_id"
        ],
        "stadium": game["stadium"],
        "weather_exposure": game[
            "weather_exposure"
        ],
        "feature_schema_version":
            HISTORICAL_FEATURE_SCHEMA_VERSION,
        "weather_data_type":
            HISTORICAL_DATA_TYPE,
        "weather_provider":
            forecast["provider"],
        "weather_model":
            forecast["requested_model"],
        "kickoff_utc": kickoff,
        "prediction_cutoff_utc": cutoff,
        "window_start_utc": window_start,
        "window_end_utc": window_end,
        "requested_at_utc": requested_at,
        "retrieved_at_utc": retrieved_at,
        "requested_model_run_time_utc":
            model_run,
        "verified_model_run_time_utc": None,
        "model_run_lead_hours": (
            kickoff - model_run
        ).total_seconds() / 3600,
        "estimated_publication_utc":
            eligibility[
                "estimated_publication_utc"
            ],
        "response_sha256":
            forecast["response_sha256"],
        "grid_distance_km":
            round(distance_km, 4),
        "grid_distance_limit_km":
            max_grid_distance_km,
        "grid_distance_valid":
            grid_distance_valid,
        "complete_hourly_window":
            complete_window,
        "complete_weather_variables":
            complete_variables,
        "metadata_verified":
            metadata_verified is True,
        "publication_evidence_verified": False,
        "availability_classification":
            eligibility[
                "availability_classification"
            ],
        "eligibility_blockers": blockers,
        "pregame_forecast_eligible": False,
        "model_training_eligible": False,
    })

    window["game_id"] = str(game["game_id"])

    window["weather_data_type"] = (
        HISTORICAL_DATA_TYPE
    )

    window["weather_provider"] = (
        forecast["provider"]
    )

    window["weather_model"] = (
        forecast["requested_model"]
    )

    window["response_sha256"] = (
        forecast["response_sha256"]
    )

    window["missing_variable_count"] = (
        window[list(WEATHER_VARIABLES)]
        .isna()
        .sum(axis=1)
    )

    window["pregame_forecast_eligible"] = False
    window["model_training_eligible"] = False

    return window, summary
