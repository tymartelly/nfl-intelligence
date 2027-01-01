"""Tests for read-only forecast table formatting."""

import json

import pandas as pd
import duckdb

import database
import prediction_pipeline
from forecast_dashboard import (
    PRELIMINARY_BANNER,
    graded_past_forecasts,
    latest_upcoming_forecasts,
    load_forecast_data,
)


def _forecast(
    forecast_id: str,
    *,
    issue: str,
    kickoff: str,
    p_home_win: float,
) -> dict[str, object]:
    return {
        "forecast_id": forecast_id,
        "game_id": forecast_id,
        "issued_at_utc": issue,
        "kickoff_utc": kickoff,
        "feature_cutoff_utc": "2026-12-17T00:15:00+00:00",
        "snapshot_id": "snapshot",
        "data_version": f"data-{forecast_id}",
        "model_version": "nfl-team-elo-v1",
        "p_home_win": p_home_win,
        "payload_json": json.dumps({
            "preliminary": True,
            "game": {
                "away_team": "PIT",
                "home_team": "JAX",
            },
            "data": {
                "latest_completed_season_used": 2026,
                "latest_completed_week_used": 14,
            },
        }),
    }


def test_latest_upcoming_table_has_probabilities_provenance_and_status():
    forecasts = pd.DataFrame([
        _forecast(
            "earlier",
            issue="2026-12-14T20:00:00+00:00",
            kickoff="2026-12-17T01:15:00+00:00",
            p_home_win=0.25,
        ),
        _forecast(
            "latest",
            issue="2026-12-14T21:00:00+00:00",
            kickoff="2026-12-17T01:15:00+00:00",
            p_home_win=0.62,
        ),
    ])

    table = latest_upcoming_forecasts(
        forecasts,
        now_utc=pd.Timestamp("2026-12-14T22:00:00+00:00").to_pydatetime(),
    )

    assert len(table) == 1
    row = table.iloc[0]
    assert row["Game"] == "PIT @ JAX"
    assert row["Home win probability"] == "62.0%"
    assert row["Away win probability"] == "38.0%"
    assert row["Latest completed week used"] == "2026 Week 14"
    assert row["Status"] == "Preliminary"
    assert PRELIMINARY_BANNER.startswith("Preliminary:")


def test_latest_table_returns_empty_when_issued_week_has_no_upcoming_games():
    forecasts = pd.DataFrame([
        _forecast(
            "past",
            issue="2026-12-14T21:00:00+00:00",
            kickoff="2026-12-14T20:00:00+00:00",
            p_home_win=0.62,
        ),
    ])

    table = latest_upcoming_forecasts(
        forecasts,
        now_utc=pd.Timestamp("2026-12-14T22:00:00+00:00").to_pydatetime(),
    )

    assert table.empty


def test_past_view_includes_only_graded_games_already_played():
    forecasts = pd.DataFrame([
        _forecast(
            "played",
            issue="2026-12-13T20:00:00+00:00",
            kickoff="2026-12-14T19:00:00+00:00",
            p_home_win=0.7,
        ),
        _forecast(
            "future",
            issue="2026-12-14T21:00:00+00:00",
            kickoff="2026-12-17T01:15:00+00:00",
            p_home_win=0.62,
        ),
    ])
    grades = pd.DataFrame([
        {
            "forecast_id": "played",
            "graded_at_utc": "2026-12-14T20:00:00+00:00",
            "home_win": 1,
            "brier_score": 0.09,
            "log_loss": 0.36,
            "calibration_bin": "0.6-1.0",
        },
        {
            "forecast_id": "future",
            "graded_at_utc": "2026-12-14T20:00:00+00:00",
            "home_win": 1,
            "brier_score": 0.14,
            "log_loss": 0.48,
            "calibration_bin": "0.6-1.0",
        },
    ])

    table = graded_past_forecasts(
        forecasts,
        grades,
        now_utc=pd.Timestamp("2026-12-14T21:00:00+00:00").to_pydatetime(),
    )

    assert len(table) == 1
    assert table.iloc[0]["Result"] == "Correct"
    assert table.iloc[0]["Outcome"] == "Home win"


def test_missing_forecast_tables_load_as_empty(monkeypatch, tmp_path):
    database_path = tmp_path / "empty.duckdb"
    monkeypatch.setattr(database, "DB_PATH", database_path)
    with duckdb.connect(str(database_path)):
        pass

    forecasts, grades = load_forecast_data()

    assert forecasts.empty
    assert grades.empty


def _insert_production_rows(connection) -> None:
    row = _forecast(
        "f1",
        issue="2026-12-14T21:00:00+00:00",
        kickoff="2026-12-17T01:15:00+00:00",
        p_home_win=0.62,
    )
    connection.execute("""
        INSERT INTO prediction_forecast_log (
            forecast_id, game_id, issued_at_utc, kickoff_utc,
            feature_cutoff_utc, snapshot_id, model_version, p_home_win,
            decision, payload_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'preliminary_only', ?)
    """, [
        row["forecast_id"], row["game_id"], row["issued_at_utc"],
        row["kickoff_utc"], row["feature_cutoff_utc"], row["snapshot_id"],
        row["model_version"], row["p_home_win"], row["payload_json"],
    ])
    connection.execute("""
        INSERT INTO prediction_forecast_grades (
            forecast_id, graded_at_utc, home_win, brier_score, log_loss,
            payload_json
        ) VALUES ('f1', '2026-12-18T12:00:00+00:00', 1, 0.14, 0.48, '{}')
    """)


def test_loads_production_schema_with_forecast_and_grade_rows(
    monkeypatch, tmp_path
):
    database_path = tmp_path / "production.duckdb"
    monkeypatch.setattr(database, "DB_PATH", database_path)
    with duckdb.connect(str(database_path)) as connection:
        prediction_pipeline._create_prediction_tables(connection)
        _insert_production_rows(connection)

    forecasts, grades = load_forecast_data()

    assert list(forecasts["forecast_id"]) == ["f1"]
    assert list(grades["forecast_id"]) == ["f1"]
    table = latest_upcoming_forecasts(
        forecasts,
        now_utc=pd.Timestamp("2026-12-14T22:00:00+00:00").to_pydatetime(),
    )
    assert table.iloc[0]["Data version"] == "n/a"


def test_legacy_schema_without_data_version_shows_na(monkeypatch, tmp_path):
    database_path = tmp_path / "legacy.duckdb"
    monkeypatch.setattr(database, "DB_PATH", database_path)
    with duckdb.connect(str(database_path)) as connection:
        prediction_pipeline._create_prediction_tables(connection)
        _insert_production_rows(connection)
        connection.execute(
            "ALTER TABLE prediction_forecast_log DROP COLUMN data_version"
        )

    forecasts, _ = load_forecast_data()
    table = latest_upcoming_forecasts(
        forecasts,
        now_utc=pd.Timestamp("2026-12-14T22:00:00+00:00").to_pydatetime(),
    )

    assert table.iloc[0]["Data version"] == "n/a"
