import duckdb
import pandas as pd
import polars as pl

import database
import efficiency_provider
import efficiency_stats
from advanced_stats import (
    get_advanced_statistics,
    get_yards_allowed,
)
from player_stats import get_player_game_logs, get_player_season_stats
from team_stats import get_team_statistics


def create_verification_database(monkeypatch, tmp_path):
    db_path = tmp_path / "verification.duckdb"
    monkeypatch.setattr(database, "DB_PATH", db_path)

    with duckdb.connect(str(db_path)) as conn:
        conn.execute("""
            CREATE TABLE schedules (
                season INTEGER,
                week INTEGER,
                game_id VARCHAR,
                game_type VARCHAR,
                gameday DATE,
                home_team VARCHAR,
                away_team VARCHAR,
                home_score INTEGER,
                away_score INTEGER
            )
        """)
        conn.execute("""
            INSERT INTO schedules VALUES
            (2026, 1, 'completed', 'REG', DATE '2026-09-10',
             'WAS', 'KC', 20, 17),
            (2026, 2, 'incomplete', 'REG', DATE '2026-09-17',
             'WAS', 'BUF', NULL, NULL)
        """)

        conn.execute("""
            CREATE TABLE team_stats (
                season INTEGER,
                season_type VARCHAR,
                week INTEGER,
                game_id VARCHAR,
                team VARCHAR,
                opponent_team VARCHAR,
                completions INTEGER,
                attempts INTEGER,
                passing_yards INTEGER,
                rushing_yards INTEGER,
                carries INTEGER,
                passing_tds INTEGER,
                rushing_tds INTEGER,
                def_sacks DOUBLE,
                def_interceptions INTEGER,
                def_fumbles_forced INTEGER,
                def_tackles_for_loss INTEGER,
                def_qb_hits INTEGER
            )
        """)
        conn.execute("""
            INSERT INTO team_stats VALUES
            (2026, 'REG', 1, 'completed', 'WSH', 'KC',
             20, 25, 250, 80, 20, 2, 1, 2.0, 1, 1, 3, 4),
            (2026, 'REG', 1, 'completed', 'KC', 'WAS',
             18, 30, 210, 100, 25, 1, 1, 1.0, 0, 0, 2, 3),
            (2026, 'REG', 2, 'incomplete', 'WAS', 'BUF',
             100, 100, 9999, 9999, 100, 99, 99,
             99.0, 99, 99, 99, 99)
        """)

        conn.execute("""
            CREATE TABLE player_stats (
                season INTEGER,
                season_type VARCHAR,
                week INTEGER,
                game_id VARCHAR,
                team VARCHAR,
                opponent_team VARCHAR,
                player_id VARCHAR,
                player_display_name VARCHAR,
                headshot_url VARCHAR,
                position VARCHAR,
                completions INTEGER,
                attempts INTEGER,
                passing_yards INTEGER,
                passing_tds INTEGER,
                passing_interceptions INTEGER,
                carries INTEGER,
                rushing_yards INTEGER,
                rushing_tds INTEGER,
                targets INTEGER,
                receptions INTEGER,
                receiving_yards INTEGER,
                receiving_tds INTEGER,
                def_sacks DOUBLE,
                def_interceptions INTEGER,
                def_tackles_solo INTEGER,
                def_tackle_assists INTEGER
            )
        """)
        conn.execute("""
            INSERT INTO player_stats VALUES
            (2026, 'REG', 1, 'completed', 'WSH', 'KC',
             'qb1', 'Test Quarterback', NULL, 'QB',
             20, 25, 250, 2, 0, 2, 80, 1, 8, 7, 90, 1,
             0.0, 0, 0, 0),
            (2026, 'REG', 2, 'incomplete', 'WAS', 'BUF',
             'qb1', 'Test Quarterback', NULL, 'QB',
             100, 100, 9999, 99, 99, 99, 9999, 99, 99, 99, 9999, 99,
             99.0, 99, 99, 99)
        """)


def test_team_alias_and_completed_game_scoring(monkeypatch, tmp_path):
    create_verification_database(monkeypatch, tmp_path)

    teams = get_team_statistics(2026)
    washington = teams.loc[teams["team"] == "WAS"].iloc[0]

    assert washington["games"] == 1
    assert washington["wins"] == 1
    assert washington["total_points_for"] == 20
    assert washington["total_points_against"] == 17
    assert "WSH" not in teams["team"].tolist()


def test_advanced_team_denominators_exclude_incomplete_game(
    monkeypatch,
    tmp_path,
):
    create_verification_database(monkeypatch, tmp_path)

    teams = get_advanced_statistics(2026)
    washington = teams.loc[teams["team"] == "WAS"].iloc[0]
    allowed = get_yards_allowed(2026)
    washington_allowed = allowed.loc[allowed["team"] == "WAS"].iloc[0]

    assert washington["games"] == 1
    assert washington["passing_yards"] == 250
    assert washington["rushing_yards"] == 80
    assert washington["passing_yards_per_game"] == 250.0
    assert washington["yards_per_carry"] == 4.0
    assert washington_allowed["passing_yards_allowed"] == 210


def test_player_totals_exclude_incomplete_game(monkeypatch, tmp_path):
    create_verification_database(monkeypatch, tmp_path)

    logs = get_player_game_logs("qb1", 2026)
    summary = get_player_season_stats("qb1", 2026)

    assert len(logs) == 1
    assert logs.iloc[0]["passing_yards"] == 250
    assert pd.isna(logs.iloc[0]["def_tackles_for_loss"])
    assert pd.isna(summary.iloc[0]["def_tackles_for_loss"])


def test_efficiency_rejects_duplicate_and_missing_play_ids(monkeypatch):
    completed = {
        "game1": ("WAS", "KC"),
    }
    monkeypatch.setattr(
        efficiency_provider,
        "get_completed_games",
        lambda: completed,
    )

    base = {
        "season": [2026, 2026],
        "season_type": ["REG", "REG"],
        "game_id": ["game1", "game1"],
        "play_id": [1, 1],
        "week": [1, 1],
        "posteam": ["WAS", "WAS"],
        "defteam": ["KC", "KC"],
        "play_type": ["pass", "pass"],
        "yards_gained": [10.0, 10.0],
        "epa": [0.1, 0.1],
        "success": [1.0, 1.0],
        "qb_kneel": [False, False],
        "qb_spike": [False, False],
    }

    import pytest

    with pytest.raises(ValueError, match="Duplicate play"):
        efficiency_provider.prepare_historical_plays(
            pl.DataFrame(base)
        )

    missing = dict(base)
    missing["play_id"] = [1, None]
    with pytest.raises(ValueError, match="Missing play"):
        efficiency_provider.prepare_historical_plays(
            pl.DataFrame(missing)
        )


def test_efficiency_denominators_ignore_missing_and_invalid_values(
    monkeypatch,
):
    plays = pl.DataFrame({
        "season": [2026, 2026, 2026],
        "season_type": ["REG"] * 3,
        "game_id": ["game1"] * 3,
        "play_id": [1, 2, 3],
        "week": [1] * 3,
        "posteam": ["WAS"] * 3,
        "defteam": ["KC"] * 3,
        "play_type": ["pass", "run", "pass"],
        "yards_gained": [10.0, None, 20.0],
        "epa": [0.2, None, 0.4],
        "success": [1.0, 0.0, 2.0],
    })

    monkeypatch.setattr(
        efficiency_stats,
        "load_historical_plays",
        lambda: plays,
    )

    result = efficiency_stats.get_completed_game_statistics(
        "game1"
    ).to_dicts()[0]

    assert result["total_plays"] == 3
    assert result["yards_per_play"] == 15.0
    assert result["epa_per_play"] == 0.3
    assert result["success_rate"] == 50.0
