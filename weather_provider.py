"""Historical weather provider for NFL Intelligence."""

import json
import math

from datetime import date, datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd


PROVIDER_NAME = "Open-Meteo"

ARCHIVE_URL = (
    "https://archive-api.open-meteo.com/v1/archive"
)

HOURLY_VARIABLES = (
    "temperature_2m",
    "apparent_temperature",
    "relative_humidity_2m",
    "precipitation",
    "rain",
    "snowfall",
    "surface_pressure",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
)
ERA5_REQUEST_VARIABLES = tuple(
    variable
    for variable in HOURLY_VARIABLES
    if variable != "wind_gusts_10m"
)
EXPECTED_UNITS = {
    "temperature_2m": "°F",
    "apparent_temperature": "°F",
    "relative_humidity_2m": "%",
    "precipitation": "mm",
    "rain": "mm",
    "snowfall": "cm",
    "surface_pressure": "hPa",
    "wind_speed_10m": "mp/h",
    "wind_direction_10m": "°",
    "wind_gusts_10m": "mp/h",
}


def build_archive_url(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
) -> str:
    """Construct a historical weather request."""

    if not math.isfinite(latitude) or not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude")

    if not math.isfinite(longitude) or not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:
        raise ValueError("Invalid date range")

    if end >= datetime.now(timezone.utc).date():
        raise ValueError("Historical dates must be in the past")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "hourly": ",".join(ERA5_REQUEST_VARIABLES),
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "mm",
        "timezone": "GMT",
        "models": "era5",
    }

    return f"{ARCHIVE_URL}?{urlencode(params)}"


def parse_archive_response(
    payload: dict,
) -> pd.DataFrame:
    """Validate and normalize historical weather data."""

    if payload.get("error"):
        raise ValueError(
            payload.get("reason", "Weather API error")
        )

    hourly = payload.get("hourly")
    units = payload.get("hourly_units", {})

    if not isinstance(hourly, dict):
        raise ValueError("Missing hourly weather data")

    if payload.get("utc_offset_seconds") != 0:
        raise ValueError("Expected UTC weather timestamps")

    if not hourly.get("time"):
        raise ValueError("Missing hourly timestamps")

    expected_length = len(hourly["time"])

    for variable in ERA5_REQUEST_VARIABLES:

        if variable not in hourly:
            raise ValueError(
                f"Missing weather variable: {variable}"
            )

        if len(hourly[variable]) != expected_length:
            raise ValueError(
                f"Invalid array length: {variable}"
            )

        if units.get(variable) != EXPECTED_UNITS[variable]:
            raise ValueError(
                f"Unexpected units for {variable}: "
                f"{units.get(variable)}"
            )

    frame = pd.DataFrame({
        "weather_time_utc": pd.to_datetime(
            hourly["time"],
            utc=True,
            errors="raise",
        )
    })

    for variable in ERA5_REQUEST_VARIABLES:
        frame[variable] = pd.to_numeric(
            pd.Series(hourly[variable]),
            errors="raise",
        )

    frame["wind_gusts_10m"] = float("nan")

    if frame["weather_time_utc"].duplicated().any():
        raise ValueError("Duplicate weather timestamps")

    frame = frame.sort_values(
        "weather_time_utc"
    ).reset_index(drop=True)

    frame["missing_variable_count"] = (
        frame[list(HOURLY_VARIABLES)]
        .isna()
        .sum(axis=1)
    )

    frame["weather_data_type"] = "historical_reanalysis"
    frame["weather_provider"] = PROVIDER_NAME
    frame["weather_model"] = "era5"

    return frame


def fetch_historical_weather(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
    *,
    allow_network: bool = False,
    timeout: int = 30,
) -> tuple[pd.DataFrame, dict]:
    """Retrieve historical weather with explicit permission."""

    if not allow_network:
        raise PermissionError(
            "Weather network access is disabled."
        )

    url = build_archive_url(
        latitude,
        longitude,
        start_date,
        end_date,
    )

    request = Request(
        url,
        headers={
            "User-Agent": "NFL-Intelligence/1.0"
        },
    )

    with urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read())

    retrieved_at = datetime.now(
        timezone.utc
    ).isoformat()

    frame = parse_archive_response(payload)

    provenance = {
        "provider": PROVIDER_NAME,
        "source_url": url,
        "retrieved_at_utc": retrieved_at,
        "data_type": "historical_reanalysis",
        "model": "era5",
        "requested_latitude": latitude,
        "requested_longitude": longitude,
        "returned_latitude": payload.get("latitude"),
        "returned_longitude": payload.get("longitude"),
        "returned_elevation_m": payload.get("elevation"),
        "start_date": start_date,
        "end_date": end_date,
        "hourly_records": len(frame),
        "pregame_forecast_eligible": False,
    }

    return frame, provenance