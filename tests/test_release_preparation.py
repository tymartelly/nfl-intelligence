import pandas as pd
import polars as pl
from pathlib import Path
from streamlit.testing.v1 import AppTest

import bootstrap
import database
import data_loader
import efficiency_provider
from simulation.box_score import box_score_to_json
from simulation.engine import SimulationEngine
from version import VERSION


def test_central_version_is_release_2():
    assert VERSION == "2.0.0"


def test_isolated_fresh_database_initializes_metadata_tables(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "fresh.duckdb",
    )

    database.initialize_database()

    with database.get_connection() as conn:
        tables = {
            row[0]
            for row in conn.execute("SHOW TABLES").fetchall()
        }

    assert "data_registry" in tables
    assert "dataset_freshness" in tables


def test_schedule_sync_version_tracks_registry_updates(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "sync-version.duckdb",
    )
    database.initialize_database()
    with database.get_connection() as conn:
        conn.execute("""
            INSERT INTO data_registry
            VALUES ('schedules', 1, TIMESTAMP '2026-12-01 00:00:00')
        """)
    first_version = efficiency_provider.get_schedule_sync_version()

    with database.get_connection() as conn:
        conn.execute("""
            UPDATE data_registry
            SET updated_at = TIMESTAMP '2026-12-02 00:00:00'
            WHERE table_name = 'schedules'
        """)
    second_version = efficiency_provider.get_schedule_sync_version()

    assert first_version == "2026-12-01 00:00:00"
    assert second_version == "2026-12-02 00:00:00"
    assert first_version != second_version


def test_bootstrap_preserves_database_when_sync_fails(
    tmp_path,
    monkeypatch,
):
    db_path = tmp_path / "bootstrap.duckdb"
    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(bootstrap, "DB_PATH", db_path)

    def existing_table_sync():
        with database.get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS teams (
                    team VARCHAR
                )
            """)
            conn.execute(
                "INSERT INTO teams VALUES ('Fictional Alpha')"
            )

    monkeypatch.setattr(
        bootstrap,
        "sync_data",
        existing_table_sync,
    )

    def failing_sync():
        raise RuntimeError("simulated source failure")

    monkeypatch.setattr(
        bootstrap,
        "sync_statistics",
        failing_sync,
    )
    monkeypatch.setattr(
        bootstrap,
        "sync_players",
        lambda: None,
    )
    monkeypatch.setattr(
        bootstrap,
        "sync_rosters",
        lambda: None,
    )
    monkeypatch.setattr(
        bootstrap,
        "clean_historical",
        lambda: None,
    )
    monkeypatch.setattr(
        bootstrap,
        "validate_data",
        lambda: None,
    )

    try:
        bootstrap.bootstrap_database()
    except RuntimeError as error:
        assert "simulated source failure" in str(error)

    with database.get_connection() as conn:
        teams = conn.execute(
            "SELECT team FROM teams"
        ).fetchall()

    assert teams == [("Fictional Alpha",)]


def test_efficiency_cache_expires_after_explicit_clear(
    monkeypatch,
):
    efficiency_provider.clear_efficiency_cache()
    calls = {"count": 0}
    monkeypatch.setattr(
        efficiency_provider,
        "get_schedule_sync_version",
        lambda: "same-sync",
    )

    def fake_load_pbp(season, schedule_sync_version):
        calls["count"] += 1
        assert season == 2026
        return pl.DataFrame({
            "season": [2026],
            "season_type": ["REG"],
            "game_id": ["completed-game"],
            "play_id": [1],
            "week": [1],
            "posteam": ["WAS"],
            "defteam": ["KC"],
            "play_type": ["pass"],
            "yards_gained": [10],
            "epa": [0.1],
            "success": [1.0],
            "qb_kneel": [False],
            "qb_spike": [False],
        })

    monkeypatch.setattr(
        efficiency_provider,
        "_load_season_pbp_data_cached",
        fake_load_pbp,
    )
    monkeypatch.setattr(
        efficiency_provider,
        "get_completed_games",
        lambda: {"completed-game": ("WAS", "KC")},
    )
    monkeypatch.setattr(
        efficiency_provider,
        "record_dataset_freshness",
        lambda *args, **kwargs: None,
    )
    monkeypatch.setattr(
        efficiency_provider,
        "record_dataset_observation",
        lambda *args, **kwargs: None,
    )

    first = efficiency_provider.load_historical_plays()
    second = efficiency_provider.load_historical_plays()
    assert calls["count"] == 1
    assert first.equals(second)

    efficiency_provider.clear_efficiency_cache()
    efficiency_provider.load_historical_plays()
    assert calls["count"] == 2
    efficiency_provider.clear_efficiency_cache()


def test_efficiency_cache_refreshes_after_schedule_sync(
    monkeypatch,
):
    efficiency_provider.clear_efficiency_cache()
    calls = {"count": 0}
    sync_version = {"value": "before-sync"}

    def fake_load_pbp(season, schedule_sync_version):
        calls["count"] += 1
        assert season == 2026
        return pl.DataFrame({
            "season": [2026],
            "season_type": ["REG"],
            "game_id": ["completed-game"],
            "play_id": [1],
            "week": [1],
            "posteam": ["WAS"],
            "defteam": ["KC"],
            "play_type": ["pass"],
            "yards_gained": [10],
            "epa": [0.1],
            "success": [1.0],
            "qb_kneel": [False],
            "qb_spike": [False],
        })

    monkeypatch.setattr(
        efficiency_provider,
        "get_schedule_sync_version",
        lambda: sync_version["value"],
    )
    monkeypatch.setattr(
        efficiency_provider,
        "_load_season_pbp_data_cached",
        fake_load_pbp,
    )
    monkeypatch.setattr(
        efficiency_provider,
        "get_completed_games",
        lambda: {"completed-game": ("WAS", "KC")},
    )
    monkeypatch.setattr(
        efficiency_provider,
        "record_dataset_freshness",
        lambda *args, **kwargs: None,
    )
    monkeypatch.setattr(
        efficiency_provider,
        "record_dataset_observation",
        lambda *args, **kwargs: None,
    )

    efficiency_provider.load_historical_plays()
    efficiency_provider.load_historical_plays()
    assert calls["count"] == 1

    sync_version["value"] = "after-sync"
    efficiency_provider.load_historical_plays()
    assert calls["count"] == 2
    efficiency_provider.clear_efficiency_cache()


def test_csv_and_json_export_outputs_are_valid():
    frame = pd.DataFrame({
        "team": ["Fictional Alpha", "Fictional Beta"],
        "score": [21, 14],
    })
    csv_text = frame.to_csv(index=False)

    assert "Fictional Alpha" in csv_text
    assert "Fictional Beta" in csv_text

    game = SimulationEngine(seed=2026).simulate_game()
    json_text = box_score_to_json(game)

    assert '"simulation_type": "synthetic"' in json_text
    assert '"away"' in json_text
    assert '"home"' in json_text


def test_app_starts_with_empty_database_in_isolated_environment(
    tmp_path,
    monkeypatch,
):
    db_path = tmp_path / "app-empty.duckdb"
    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(bootstrap, "DB_PATH", db_path)

    def mock_bootstrap():
        with database.get_connection() as conn:
            conn.execute("""
                CREATE TABLE teams (
                    team_abbr VARCHAR,
                    team_name VARCHAR,
                    team_conf VARCHAR,
                    team_division VARCHAR,
                    team_color VARCHAR,
                    team_color2 VARCHAR,
                    team_logo_espn VARCHAR,
                    team_logo_wikipedia VARCHAR,
                    team_wordmark VARCHAR,
                    team_nick VARCHAR
                )
            """)
            conn.execute("""
                INSERT INTO teams VALUES
                ('FIC', 'Fictional Team', 'FC', 'North',
                 '#000000', '#FFFFFF', NULL, NULL, NULL, 'Fictionals')
            """)
            conn.execute("""
                CREATE TABLE schedules (
                    season INTEGER,
                    week INTEGER,
                    game_id VARCHAR,
                    game_type VARCHAR,
                    gameday DATE,
                    gametime VARCHAR,
                    home_team VARCHAR,
                    away_team VARCHAR,
                    home_score INTEGER,
                    away_score INTEGER
                )
            """)
            conn.execute("""
                CREATE TABLE team_stats (
                    season INTEGER,
                    season_type VARCHAR,
                    week INTEGER,
                    game_id VARCHAR,
                    team VARCHAR
                )
            """)
            conn.execute("""
                CREATE TABLE player_stats (
                    season INTEGER,
                    season_type VARCHAR,
                    week INTEGER,
                    game_id VARCHAR,
                    team VARCHAR,
                    player_id VARCHAR
                )
            """)
            conn.execute("""
                CREATE TABLE rosters (
                    season INTEGER,
                    team VARCHAR,
                    position VARCHAR,
                    full_name VARCHAR,
                    gsis_id VARCHAR
                )
            """)
            conn.execute("""
                CREATE TABLE data_registry (
                    table_name VARCHAR PRIMARY KEY,
                    row_count BIGINT,
                    updated_at TIMESTAMP
                )
            """)

    monkeypatch.setattr(
        bootstrap,
        "bootstrap_database",
        mock_bootstrap,
    )

    loaders = (
        data_loader.load_teams,
        data_loader.load_schedule,
        data_loader.load_seasons,
        data_loader.load_completed_games,
    )
    for loader in loaders:
        loader.clear()
    try:
        app = AppTest.from_file(
            str(Path(__file__).resolve().parents[1] / "app.py"),
            default_timeout=60,
        ).run()
    finally:
        for loader in loaders:
            loader.clear()

    assert not app.exception
