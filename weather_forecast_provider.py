
"""Open-Meteo upcoming NFL game weather forecast provider."""

import json
import math
import hashlib

from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd

from weather_provider import (
    HOURLY_VARIABLES,
    EXPECTED_UNITS,
)

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
FORECAST_PROVIDER = "Open-Meteo"
FORECAST_MODEL = "best_match"
FORECAST_DAYS = 7

FORECAST_VARIABLES = tuple(HOURLY_VARIABLES)


def build_forecast_url(latitude, longitude):
    latitude = float(latitude)
    longitude = float(longitude)

    if not math.isfinite(latitude) or not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude.")

    if not math.isfinite(longitude) or not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude.")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(FORECAST_VARIABLES),
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "mm",
        "timezone": "GMT",
        "forecast_days": FORECAST_DAYS,
        "models": FORECAST_MODEL,
    }

    return f"{FORECAST_URL}?{urlencode(params)}"


def parse_forecast_response(payload):
    if payload.get("error"):
        raise ValueError(
            payload.get("reason", "Forecast API error.")
        )

    if payload.get("utc_offset_seconds") != 0:
        raise ValueError("Forecast timestamps must use UTC.")

    hourly = payload.get("hourly")
    units = payload.get("hourly_units", {})

    if not isinstance(hourly, dict):
        raise ValueError("Missing hourly forecast data.")

    timestamps = hourly.get("time", [])

    if not timestamps:
        raise ValueError("Empty forecast response.")

    frame = pd.DataFrame({
        "weather_time_utc": pd.to_datetime(
            timestamps,
            utc=True,
            errors="raise",
        )
    })

    for variable in FORECAST_VARIABLES:
        if variable not in hourly:
            raise ValueError(
                f"Missing forecast variable: {variable}"
            )

        if len(hourly[variable]) != len(frame):
            raise ValueError(
                f"Invalid array length: {variable}"
            )

        expected = EXPECTED_UNITS[variable]

        if units.get(variable) != expected:
            raise ValueError(
                f"Unexpected unit for {variable}: "
                f"{units.get(variable)}"
            )

        frame[variable] = pd.to_numeric(
            pd.Series(hourly[variable]),
            errors="raise",
        )

    if frame["weather_time_utc"].isna().any():
        raise ValueError("Missing forecast timestamps.")

    if frame["weather_time_utc"].duplicated().any():
        raise ValueError("Duplicate forecast timestamps.")

    frame = frame.sort_values(
        "weather_time_utc"
    ).reset_index(drop=True)

    frame["missing_variable_count"] = (
        frame[list(FORECAST_VARIABLES)]
        .isna()
        .sum(axis=1)
    )

    frame["weather_data_type"] = "live_forecast"
    frame["weather_provider"] = FORECAST_PROVIDER
    frame["weather_model"] = FORECAST_MODEL

    return frame


def fetch_weather_forecast(
    latitude,
    longitude,
    *,
    allow_network=False,
    timeout=30,
):
    if not allow_network:
        raise PermissionError(
            "Forecast network access is disabled."
        )

    url = build_forecast_url(latitude, longitude)

    requested_at = datetime.now(timezone.utc)

    request = Request(
        url,
        headers={"User-Agent": "NFL-Intelligence/1.0"},
    )

    with urlopen(request, timeout=timeout) as response:
        raw_response = response.read()

    retrieved_at = datetime.now(timezone.utc)

    payload = json.loads(raw_response)

    frame = parse_forecast_response(payload)

    provenance = {
        "provider": FORECAST_PROVIDER,
        "source_url": url,
        "data_type": "live_forecast",
        "model_selection": FORECAST_MODEL,
        "model_run_time_utc": None,
        "requested_at_utc": requested_at.isoformat(),
        "retrieved_at_utc": retrieved_at.isoformat(),
        "requested_latitude": float(latitude),
        "requested_longitude": float(longitude),
        "returned_latitude": payload.get("latitude"),
        "returned_longitude": payload.get("longitude"),
        "returned_elevation_m": payload.get("elevation"),
        "hourly_records": len(frame),
        "forecast_start_utc": (
            frame["weather_time_utc"].min().isoformat()
        ),
        "forecast_end_utc": (
            frame["weather_time_utc"].max().isoformat()
        ),
        "response_sha256": hashlib.sha256(
            raw_response
        ).hexdigest(),
        "pregame_forecast_eligible": False,
    }

    return frame, provenance
