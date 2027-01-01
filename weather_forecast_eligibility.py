
"""Pregame weather forecast eligibility enforcement."""

from pathlib import Path

import duckdb
import pandas as pd

from weather_forecast import load_upcoming_games


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)


def evaluate_forecast_eligibility(
    database_path=DEFAULT_DB_PATH,
    as_of=None,
):
    as_of = (
        pd.Timestamp.now(tz="UTC")
        if as_of is None
        else pd.Timestamp(as_of)
    )

    if as_of.tzinfo is None:
        raise ValueError(
            "Prediction timestamp must be timezone-aware."
        )

    as_of = as_of.tz_convert("UTC")

    games = load_upcoming_games(
        database_path=database_path,
        now=as_of,
    )

    game_lookup = {
        row["game_id"]: row
        for _, row in games.iterrows()
    }

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:
        forecasts = con.execute("""
            SELECT
                f.*,
                m.retrieval_status,
                m.metadata_verification_status,
                m.data_type AS manifest_data_type,
                m.requested_at_utc,
                m.requested_latitude,
                m.requested_longitude,
                m.response_sha256,
                m.metadata_snapshot_sha256,
                m.retrieved_at_utc AS manifest_retrieved_at,
                m.prediction_cutoff_utc AS manifest_cutoff,
                m.physical_venue_id AS manifest_venue,
                m.hourly_records AS manifest_hourly_records,
                (
                    SELECT COUNT(*)
                    FROM game_weather_forecast_hourly h
                    WHERE h.forecast_id = f.forecast_id
                    AND h.game_id = f.game_id
                ) AS stored_hourly_records
            FROM game_weather_forecasts f
            INNER JOIN weather_forecast_manifest m
                ON f.forecast_id = m.forecast_id
                AND f.game_id = m.game_id
            ORDER BY f.retrieved_at_utc DESC
        """).df()

    finally:
        con.close()

    results = []

    for _, forecast in forecasts.iterrows():

        game = game_lookup.get(
            forecast["game_id"]
        )

        reason = "eligible"

        if game is None:
            reason = "game_not_upcoming"

        elif (
            forecast["weather_data_type"] != "live_forecast"
            or forecast["manifest_data_type"] != "live_forecast"
        ):
            reason = "invalid_data_type"

        elif (
            forecast["weather_provider"] != "Open-Meteo"
            or forecast["weather_model"] != "best_match"
        ):
            reason = "invalid_provider_or_model"

        elif (
            forecast["metadata_verification_status"]
            != "verified"
            or not bool(game["weather_ready"])
        ):
            reason = "stadium_verification_pending"

        elif game["weather_exposure"] not in [
            "exposed",
            "modified",
        ]:
            reason = "invalid_weather_exposure"

        elif (
            forecast["physical_venue_id"]
            != game["physical_venue_id"]
            or forecast["manifest_venue"]
            != game["physical_venue_id"]
        ):
            reason = "venue_changed"

        elif (
            abs(
                forecast["requested_latitude"]
                - game["latitude"]
            ) > 0.000001
            or abs(
                forecast["requested_longitude"]
                - game["longitude"]
            ) > 0.000001
        ):
            reason = "stadium_coordinates_changed"

        elif (
            forecast["kickoff_utc"]
            != game["kickoff_utc"]
        ):
            reason = "kickoff_changed"

        elif (
            forecast["window_start_utc"]
            != game["weather_window_start_utc"]
            or forecast["window_end_utc"]
            != game["weather_window_end_utc"]
        ):
            reason = "game_window_changed"

        elif (
            forecast["prediction_cutoff_utc"]
            != game["prediction_cutoff_utc"]
            or forecast["manifest_cutoff"]
            != game["prediction_cutoff_utc"]
        ):
            reason = "prediction_cutoff_changed"

        elif (
            forecast["retrieved_at_utc"]
            != forecast["manifest_retrieved_at"]
        ):
            reason = "retrieval_timestamp_mismatch"

        elif (
            forecast["requested_at_utc"]
            > forecast["retrieved_at_utc"]
        ):
            reason = "invalid_retrieval_chronology"

        elif (
            forecast["retrieved_at_utc"]
            >= game["prediction_cutoff_utc"]
        ):
            reason = "retrieved_after_cutoff"

        elif forecast["retrieved_at_utc"] > as_of:
            reason = "forecast_not_yet_available"

        elif as_of >= game["prediction_cutoff_utc"]:
            reason = "prediction_cutoff_passed"

        elif forecast["retrieval_status"] != "complete":
            reason = "incomplete_forecast"

        elif forecast["coverage_pct"] != 100.0:
            reason = "missing_weather_variables"

        elif forecast["missing_weather_values"] != 0:
            reason = "missing_weather_values"

        elif not (
            forecast["actual_hourly_records"]
            == forecast["expected_hourly_records"]
            == forecast["stored_hourly_records"]
            == forecast["manifest_hourly_records"]
        ):
            reason = "incomplete_hourly_records"

        elif not forecast["response_sha256"]:
            reason = "missing_response_hash"

        elif not forecast["metadata_snapshot_sha256"]:
            reason = "missing_metadata_hash"

        results.append({
            "game_id": forecast["game_id"],
            "forecast_id": forecast["forecast_id"],
            "retrieved_at_utc": forecast["retrieved_at_utc"],
            "coverage_pct": forecast["coverage_pct"],
            "forecast_lead_hours": forecast["forecast_lead_hours"],
            "pregame_forecast_eligible": reason == "eligible",
            "eligibility_reason": reason,
        })

    return pd.DataFrame(
        results,
        columns=[
            "game_id",
            "forecast_id",
            "retrieved_at_utc",
            "coverage_pct",
            "forecast_lead_hours",
            "pregame_forecast_eligible",
            "eligibility_reason",
        ],
    )


def load_latest_eligible_forecasts(
    database_path=DEFAULT_DB_PATH,
    as_of=None,
):
    forecasts = evaluate_forecast_eligibility(
        database_path=database_path,
        as_of=as_of,
    )

    eligible = forecasts.loc[
        forecasts["pregame_forecast_eligible"]
    ].copy()

    return (
        eligible.sort_values(
            "retrieved_at_utc",
            ascending=False,
        )
        .drop_duplicates(
            subset=["game_id"],
            keep="first",
        )
        .reset_index(drop=True)
    )
