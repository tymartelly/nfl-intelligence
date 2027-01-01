
"""Game-window aggregation for upcoming NFL weather forecasts."""

import pandas as pd

from weather_features import aggregate_game_weather


def aggregate_forecast_weather(
    game,
    hourly,
    provenance,
):
    if provenance.get("data_type") != "live_forecast":
        raise ValueError(
            "Only live forecast data is accepted."
        )

    if hourly.empty:
        raise ValueError("Empty forecast dataset.")

    if not hourly["weather_data_type"].eq(
        "live_forecast"
    ).all():
        raise ValueError(
            "Invalid hourly forecast data type."
        )

    kickoff = pd.Timestamp(game["kickoff_utc"])
    cutoff = pd.Timestamp(game["prediction_cutoff_utc"])

    window_start = pd.Timestamp(
        game["weather_window_start_utc"]
    )

    window_end = pd.Timestamp(
        game["weather_window_end_utc"]
    )

    retrieved_at = pd.Timestamp(
        provenance["retrieved_at_utc"]
    )

    requested_at = pd.Timestamp(
        provenance["requested_at_utc"]
    )

    timestamps = [
        kickoff,
        cutoff,
        window_start,
        window_end,
        requested_at,
        retrieved_at,
    ]

    if any(
        timestamp.tzinfo is None
        for timestamp in timestamps
    ):
        raise ValueError(
            "All timestamps must be timezone-aware."
        )

    if requested_at > retrieved_at:
        raise ValueError(
            "Invalid forecast retrieval chronology."
        )

    if cutoff != kickoff - pd.Timedelta(minutes=60):
        raise ValueError("Invalid prediction cutoff.")

    if window_start != kickoff:
        raise ValueError("Invalid game window start.")

    if window_end != kickoff + pd.Timedelta(hours=4):
        raise ValueError("Invalid game window end.")

    forecast_hourly = hourly.copy()

    forecast_hourly["weather_time_utc"] = (
        pd.to_datetime(
            forecast_hourly["weather_time_utc"],
            utc=True,
            errors="raise",
        )
    )

    forecast_hourly = forecast_hourly.loc[
        forecast_hourly["weather_time_utc"].ge(
            window_start.floor("h")
        )
        & forecast_hourly["weather_time_utc"].le(
            window_end.ceil("h")
        )
    ].copy()

    if forecast_hourly.empty:
        raise ValueError(
            "Forecast does not cover the game window."
        )

    summary = aggregate_game_weather(
        forecast_hourly,
        window_start,
        window_end,
    )

    summary["weather_data_type"] = "live_forecast"
    summary["weather_provider"] = provenance["provider"]

    summary["weather_model"] = provenance[
        "model_selection"
    ]

    summary["forecast_lead_hours"] = (
        kickoff - retrieved_at
    ).total_seconds() / 3600

    summary["retrieved_at_utc"] = retrieved_at
    summary["prediction_cutoff_utc"] = cutoff

    complete_window = (
        summary["actual_hourly_records"]
        == summary["expected_hourly_records"]
    )

    complete_variables = (
        summary["coverage_pct"] == 100.0
    )

    if retrieved_at >= cutoff:
        eligibility_reason = "retrieved_after_cutoff"

    elif not bool(game["forecast_request_eligible"]):
        eligibility_reason = "game_not_request_eligible"

    elif not complete_window:
        eligibility_reason = "incomplete_forecast_window"

    elif not complete_variables:
        eligibility_reason = "missing_forecast_variables"

    else:
        eligibility_reason = "pending_final_validation"

    summary["pregame_forecast_eligible"] = False
    summary["eligibility_reason"] = eligibility_reason

    return forecast_hourly, summary
