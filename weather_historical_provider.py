
import hashlib
import json
import math

from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from weather_historical_eligibility import (
    parse_utc_timestamp,
    get_game_weather_window,
    assess_historical_forecast,
)


PROVIDER_SCHEMA_VERSION = "1.0.0"

PROVIDER_NAME = "open_meteo"

SINGLE_RUNS_ENDPOINT = (
    "https://single-runs-api.open-meteo.com/v1/forecast"
)

WEATHER_VARIABLES = (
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

MAX_RESPONSE_BYTES = 10 * 1024 * 1024


def utc_now():

    return datetime.now(timezone.utc)


def validate_coordinates(latitude, longitude):

    latitude = float(latitude)
    longitude = float(longitude)

    if not math.isfinite(latitude):
        raise ValueError("Invalid latitude")

    if not math.isfinite(longitude):
        raise ValueError("Invalid longitude")

    if not -90 <= latitude <= 90:
        raise ValueError("Latitude outside valid range")

    if not -180 <= longitude <= 180:
        raise ValueError("Longitude outside valid range")

    return latitude, longitude


def build_historical_forecast_request(
    *,
    latitude,
    longitude,
    model,
    model_run_time_utc,
    kickoff_utc,
):

    latitude, longitude = validate_coordinates(
        latitude,
        longitude,
    )

    if not isinstance(model, str) or not model.strip():
        raise ValueError("Explicit weather model required")

    model = model.strip()

    model_run = parse_utc_timestamp(
        model_run_time_utc
    )

    if model_run is None:
        raise ValueError("Model run timestamp required")

    kickoff = parse_utc_timestamp(
        kickoff_utc
    )

    window_start, window_end = (
        get_game_weather_window(kickoff)
    )

    if model_run >= kickoff:
        raise ValueError(
            "Model initialization must precede kickoff"
        )

    if (
        model_run.minute != 0
        or model_run.second != 0
        or model_run.microsecond != 0
    ):
        raise ValueError(
            "Model initialization must use a whole hour"
        )

    parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "models": model,
        "run": model_run.strftime(
            "%Y-%m-%dT%H:%M"
        ),
        "hourly": ",".join(WEATHER_VARIABLES),
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "mm",
        "timezone": "GMT",
        "timeformat": "iso8601",
    }

    url = (
        SINGLE_RUNS_ENDPOINT
        + "?"
        + urlencode(parameters)
    )

    return {
        "provider_schema_version":
            PROVIDER_SCHEMA_VERSION,
        "provider": PROVIDER_NAME,
        "source_url": url,
        "requested_latitude": latitude,
        "requested_longitude": longitude,
        "requested_model": model,
        "requested_model_run_time_utc": model_run,
        "kickoff_utc": kickoff,
        "window_start_utc": window_start,
        "window_end_utc": window_end,
        "requested_variables":
            list(WEATHER_VARIABLES),
        "network_requested": False,
        "pregame_forecast_eligible": False,
        "model_training_eligible": False,
    }


def parse_provider_timestamp(value):

    if not isinstance(value, str):
        raise ValueError(
            "Provider timestamp must be a string"
        )

    parsed = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    # The request explicitly specifies GMT.
    if parsed.tzinfo is None:

        parsed = parsed.replace(
            tzinfo=timezone.utc
        )

    return parsed.astimezone(timezone.utc)


def parse_historical_forecast_response(
    raw_response,
    request_details,
):

    if not isinstance(raw_response, bytes):
        raise TypeError(
            "Raw response must contain bytes"
        )

    if len(raw_response) > MAX_RESPONSE_BYTES:
        raise ValueError(
            "Response exceeds configured size limit"
        )

    response_sha256 = hashlib.sha256(
        raw_response
    ).hexdigest()

    payload = json.loads(raw_response)

    if not isinstance(payload, dict):
        raise ValueError(
            "Unexpected provider response structure"
        )

    if payload.get("error"):

        raise ValueError(
            payload.get(
                "reason",
                "Weather provider returned an error",
            )
        )

    if payload.get("utc_offset_seconds") != 0:
        raise ValueError(
            "Provider response must use UTC"
        )

    hourly = payload.get("hourly")

    if not isinstance(hourly, dict):
        raise ValueError(
            "Missing hourly weather response"
        )

    times = hourly.get("time")

    if not isinstance(times, list) or not times:
        raise ValueError(
            "Missing hourly timestamps"
        )

    timestamps = [
        parse_provider_timestamp(value)
        for value in times
    ]

    if len(timestamps) != len(set(timestamps)):
        raise ValueError(
            "Duplicate hourly timestamps"
        )

    if timestamps != sorted(timestamps):
        raise ValueError(
            "Hourly timestamps are not ordered"
        )

    units = payload.get("hourly_units", {})

    missing_variables = []
    variable_values = {}

    for variable in WEATHER_VARIABLES:

        values = hourly.get(variable)

        if values is None:

            missing_variables.append(variable)

            variable_values[variable] = (
                [None] * len(timestamps)
            )

            continue

        if not isinstance(values, list):
            raise ValueError(
                f"Invalid variable array: {variable}"
            )

        if len(values) != len(timestamps):
            raise ValueError(
                f"Array length mismatch: {variable}"
            )

        if units.get(variable) != EXPECTED_UNITS[variable]:

            raise ValueError(
                f"Unexpected units for {variable}: "
                f"{units.get(variable)}"
            )

        variable_values[variable] = values

    rows = []

    for index, timestamp in enumerate(timestamps):

        row = {
            "weather_time_utc": timestamp,
        }

        missing_count = 0

        for variable in WEATHER_VARIABLES:

            value = variable_values[variable][index]

            if value is not None:

                if (
                    isinstance(value, bool)
                    or not isinstance(
                        value,
                        (int, float),
                    )
                    or not math.isfinite(value)
                ):

                    raise ValueError(
                        f"Invalid weather value: {variable}"
                    )

                value = float(value)

            else:

                missing_count += 1

            row[variable] = value

        row["missing_variable_count"] = (
            missing_count
        )

        rows.append(row)

    returned_latitude, returned_longitude = (
        validate_coordinates(
            payload.get("latitude"),
            payload.get("longitude"),
        )
    )

    # A requested model run is not independently
    # verified merely because the API returned data.

    eligibility = assess_historical_forecast(
        kickoff_utc=request_details["kickoff_utc"],
        model_run_time_utc=request_details[
            "requested_model_run_time_utc"
        ],
        publication_time_utc=None,
        publication_evidence_verified=False,
        forecast_start_utc=min(timestamps),
        forecast_end_utc=max(timestamps),
        data_type="unknown",
        metadata_verified=False,
    )

    return {
        "provider_schema_version":
            PROVIDER_SCHEMA_VERSION,
        "provider": PROVIDER_NAME,
        "source_url":
            request_details["source_url"],
        "requested_model":
            request_details["requested_model"],
        "requested_model_run_time_utc":
            request_details[
                "requested_model_run_time_utc"
            ],
        "verified_model_run_time_utc": None,
        "requested_latitude":
            request_details["requested_latitude"],
        "requested_longitude":
            request_details["requested_longitude"],
        "returned_latitude": returned_latitude,
        "returned_longitude": returned_longitude,
        "returned_elevation_m":
            payload.get("elevation"),
        "response_sha256": response_sha256,
        "response_bytes": len(raw_response),
        "forecast_start_utc": min(timestamps),
        "forecast_end_utc": max(timestamps),
        "hourly_records": len(rows),
        "missing_variables": missing_variables,
        "hourly_units": units,
        "hourly_rows": rows,
        "weather_data_type":
            "archived_model_run_unverified",
        "eligibility": eligibility,
        "pregame_forecast_eligible": False,
        "model_training_eligible": False,
    }


def retrieve_historical_forecast(
    *,
    latitude,
    longitude,
    model,
    model_run_time_utc,
    kickoff_utc,
    allow_network=False,
    timeout_seconds=30,
):

    if allow_network is not True:

        raise PermissionError(
            "Historical forecast network access "
            "requires explicit authorization"
        )

    request_details = (
        build_historical_forecast_request(
            latitude=latitude,
            longitude=longitude,
            model=model,
            model_run_time_utc=model_run_time_utc,
            kickoff_utc=kickoff_utc,
        )
    )

    requested_at = utc_now()

    request = Request(
        request_details["source_url"],
        headers={
            "Accept": "application/json",
            "User-Agent":
                "NFL-Intelligence-Weather-Research/1.0",
        },
    )

    with urlopen(
        request,
        timeout=timeout_seconds,
    ) as response:

        raw_response = response.read(
            MAX_RESPONSE_BYTES + 1
        )

    retrieved_at = utc_now()

    result = parse_historical_forecast_response(
        raw_response,
        request_details,
    )

    result["requested_at_utc"] = requested_at
    result["retrieved_at_utc"] = retrieved_at
    result["network_requested"] = True

    result["raw_response"] = raw_response
    result["request_details"] = request_details

    return result
