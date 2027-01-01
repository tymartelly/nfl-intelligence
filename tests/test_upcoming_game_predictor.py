from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pytest
from streamlit.testing.v1 import AppTest

import bootstrap
import database
from upcoming_game_predictor import next_scheduled_week


def test_next_week_requires_a_future_cutoff_and_excludes_completed(tmp_path):
    path = tmp_path / "schedule.duckdb"
    with duckdb.connect(str(path)) as con:
        con.execute("""
            CREATE TABLE schedules (
                season INTEGER, week INTEGER, gameday VARCHAR, gametime VARCHAR,
                away_team VARCHAR, home_team VARCHAR, game_type VARCHAR,
                away_score INTEGER, home_score INTEGER, game_id VARCHAR
            )
        """)
        con.execute("""
            INSERT INTO schedules VALUES
            (2025, 1, '2025-09-07', '13:00', 'A', 'B', 'REG', NULL, NULL, 'one'),
            (2025, 1, '2025-09-07', '16:00', 'C', 'D', 'REG', NULL, NULL, 'two'),
            (2025, 1, '2025-09-07', '16:00', 'E', 'F', 'REG', 7, 3, 'final'),
            (2025, 2, '2025-09-14', '13:00', 'G', 'H', 'REG', NULL, NULL, 'later')
        """)
    games = next_scheduled_week(
        path, datetime(2025, 9, 7, 16, 0, tzinfo=timezone.utc)
    )
    assert games["away_team"].tolist() == ["C"]
    assert games.iloc[0]["kickoff_et"] == "2025-09-07 04:00 PM ET"
    assert games.iloc[0]["week"] == 1


def test_empty_page_does_not_initialize_or_create_a_database(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "missing.duckdb")

    def forbidden_bootstrap():
        raise AssertionError("The local-only page must not bootstrap.")

    monkeypatch.setattr(bootstrap, "bootstrap_database", forbidden_bootstrap)
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
    )
    app.session_state["app_navigation"] = "Upcoming Game Predictor"
    app.run()
    assert not app.exception
    assert any("Local schedule is unavailable" in item.value for item in app.error)
    assert any("No candidate backtest" in item.value for item in app.error)
    assert not database.DB_PATH.exists()


def test_empty_schedule_reports_no_upcoming_games(monkeypatch, tmp_path):
    path = tmp_path / "empty.duckdb"
    with duckdb.connect(str(path)) as con:
        con.execute("""
            CREATE TABLE schedules (
                season INTEGER, week INTEGER, gameday VARCHAR, gametime VARCHAR,
                away_team VARCHAR, home_team VARCHAR, game_type VARCHAR,
                away_score INTEGER, home_score INTEGER, game_id VARCHAR
            )
        """)
    monkeypatch.setattr(database, "DB_PATH", path)
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
    )
    app.session_state["app_navigation"] = "Upcoming Game Predictor"
    app.run()
    assert not app.exception
    assert any("No eligible upcoming games" in item.value for item in app.info)


def test_wagering_calculator_is_not_exposed():
    import upcoming_game_predictor

    assert not hasattr(upcoming_game_predictor, "manual_contract")
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60
    )
    app.session_state["app_navigation"] = "Upcoming Game Predictor"
    app.run()
    assert not app.exception
    assert not app.number_input
    assert any("disabled" in item.value for item in app.info)
