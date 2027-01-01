"""Historical game-level weather feature aggregation."""

import pandas as pd

from weather_provider import HOURLY_VARIABLES


def aggregate_game_weather(
    hourly: pd.DataFrame,
    window_start,
    window_end,
) -> dict:
    """Aggregate hourly weather across a game window."""

    start = pd.Timestamp(window_start)
    end = pd.Timestamp(window_end)

    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("Timezone-aware timestamps required")

    start = start.tz_convert("UTC")
    end = end.tz_convert("UTC")

    if end <= start:
        raise ValueError("Invalid game weather window")

    frame = hourly.copy()

    frame["weather_time_utc"] = pd.to_datetime(
        frame["weather_time_utc"],
        utc=True,
        errors="raise",
    )

    if frame["weather_time_utc"].duplicated().any():
        raise ValueError("Duplicate hourly timestamps")

    frame = frame.set_index(
        "weather_time_utc"
    ).sort_index()

    for variable in HOURLY_VARIABLES:
        if variable not in frame.columns:
            raise ValueError(
                f"Missing weather variable: {variable}"
            )

    expected = pd.date_range(
        start=start.floor("h"),
        end=end.ceil("h"),
        freq="h",
        tz="UTC",
    )

    window = frame.reindex(expected)

    # Instantaneous weather observations.
    instant_weights = pd.Series(
        [
            max(
                0.0,
                (
                    min(end, timestamp + pd.Timedelta(hours=1))
                    - max(start, timestamp)
                ).total_seconds() / 3600,
            )
            for timestamp in expected
        ],
        index=expected,
    )

    # Precipitation values describe the preceding hour.
    accumulation_weights = pd.Series(
        [
            max(
                0.0,
                (
                    min(end, timestamp)
                    - max(start, timestamp - pd.Timedelta(hours=1))
                ).total_seconds() / 3600,
            )
            for timestamp in expected
        ],
        index=expected,
    )

    def weighted_mean(column):
        values = window[column]

        valid = (
            values.notna()
            & instant_weights.gt(0)
        )

        if not valid.any():
            return None

        return float(
            (values[valid] * instant_weights[valid]).sum()
            / instant_weights[valid].sum()
        )

    def extreme(column, operation, weights):
        values = window.loc[
            weights.gt(0),
            column,
        ].dropna()

        if values.empty:
            return None

        if operation == "min":
            return float(values.min())

        return float(values.max())

    def accumulated_total(column):
        values = window[column]

        required = accumulation_weights.gt(0)

        if values[required].isna().any():
            return None

        return float(
            (
                values[required]
                * accumulation_weights[required]
            ).sum()
        )

    accumulated_variables = {
        "precipitation",
        "rain",
        "snowfall",
        "wind_gusts_10m",
    }

    expected_values = 0
    missing_values = 0

    for variable in HOURLY_VARIABLES:

        weights = (
            accumulation_weights
            if variable in accumulated_variables
            else instant_weights
        )

        required = weights.gt(0)

        expected_values += int(required.sum())

        missing_values += int(
            window.loc[required, variable].isna().sum()
        )

    coverage = (
        100.0 * (expected_values - missing_values)
        / expected_values
        if expected_values
        else 0.0
    )

    return {
        "average_temperature_f": weighted_mean(
            "temperature_2m"
        ),
        "minimum_temperature_f": extreme(
            "temperature_2m", "min", instant_weights
        ),
        "maximum_temperature_f": extreme(
            "temperature_2m", "max", instant_weights
        ),
        "average_apparent_temperature_f": weighted_mean(
            "apparent_temperature"
        ),
        "average_humidity_pct": weighted_mean(
            "relative_humidity_2m"
        ),
        "average_wind_mph": weighted_mean(
            "wind_speed_10m"
        ),
        "maximum_wind_mph": extreme(
            "wind_speed_10m", "max", instant_weights
        ),
        "maximum_gust_mph": extreme(
            "wind_gusts_10m", "max", accumulation_weights
        ),
        "total_precipitation_mm": accumulated_total(
            "precipitation"
        ),
        "total_rain_mm": accumulated_total(
            "rain"
        ),
        "total_snowfall_cm": accumulated_total(
            "snowfall"
        ),
        "average_surface_pressure_hpa": weighted_mean(
            "surface_pressure"
        ),
        "expected_hourly_records": len(expected),
        "actual_hourly_records": int(
            expected.isin(frame.index).sum()
        ),
        "missing_weather_values": missing_values,
        "coverage_pct": round(coverage, 2),
        "weather_data_type": "historical_reanalysis",
        "weather_provider": "Open-Meteo",
        "weather_model": "era5",
        "pregame_forecast_eligible": False,
    }