"""Tests for the shared, leakage-aware PBP feature builder."""

import duckdb
import pandas as pd
import pytest

from prediction_backtest import EloConfig, run_archived_team_backtest
from prediction_features import (
    TeamFeatureConfig,
    build_historical_feature_rows,
    build_team_game_table,
)
from prediction_pbp_archive import feature_filter_version


def _connection(include_same_week_outlier=True):
    connection = duckdb.connect(":memory:")
    connection.execute("""
        CREATE TABLE schedules (
            game_id VARCHAR, season INTEGER, week INTEGER,
            game_type VARCHAR, gameday VARCHAR, gametime VARCHAR,
            home_team VARCHAR, away_team VARCHAR,
            home_score INTEGER, away_score INTEGER,
            home_rest INTEGER, away_rest INTEGER, location VARCHAR
        )
    """)
    connection.execute("""
        CREATE TABLE prediction_pbp_archive_manifest (
            season INTEGER, source_file_sha256 VARCHAR,
            retrieved_at_utc VARCHAR
        )
    """)
    connection.execute("""
        CREATE TABLE prediction_pbp_archive (
            season INTEGER, season_type VARCHAR, week INTEGER,
            game_id VARCHAR, posteam VARCHAR, defteam VARCHAR,
            posteam_type VARCHAR, play_type VARCHAR, qtr INTEGER,
            wp DOUBLE, epa DOUBLE, success DOUBLE,
            interception DOUBLE, fumble_lost DOUBLE,
            qb_kneel DOUBLE, qb_spike DOUBLE,
            two_point_attempt DOUBLE, play_deleted DOUBLE,
            play DOUBLE, penalty DOUBLE, source_file_sha256 VARCHAR
        )
    """)
    schedules = []
    plays = []
    pairings = {
        1: (("AAA", "BBB"), ("CCC", "DDD")),
        2: (("AAA", "CCC"), ("BBB", "DDD")),
        3: (("AAA", "DDD"), ("BBB", "CCC")),
    }
    for season in range(2016, 2027):
        source_hash = f"sha-{season}"
        connection.execute(
            "INSERT INTO prediction_pbp_archive_manifest VALUES (?, ?, ?)",
            [season, source_hash, "2026-12-15T00:00:00+00:00"],
        )
        for week, games in pairings.items():
            for game_number, (home, away) in enumerate(games):
                game_id = f"{season}_{week}_{home}_{away}"
                home_wins = (season + week + game_number) % 2 == 0
                schedules.append((
                    game_id,
                    season,
                    week,
                    "REG",
                    f"{season}-09-{week * 7:02d}",
                    "13:00",
                    home,
                    away,
                    24 if home_wins else 17,
                    17 if home_wins else 24,
                    7,
                    7,
                    "Home",
                ))
                for offense, defense, side in (
                    (home, away, "home"),
                    (away, home, "away"),
                ):
                    for play_number in range(4):
                        plays.append((
                            season,
                            "REG",
                            week,
                            game_id,
                            offense,
                            defense,
                            side,
                            "pass" if play_number % 2 == 0 else "run",
                            1,
                            0.5,
                            float((ord(offense[-1]) - ord("A")) / 10),
                            float(play_number % 2),
                            0.0,
                            0.0,
                            0.0,
                            0.0,
                            0.0,
                            0.0,
                            1.0,
                            1.0 if play_number == 3 else 0.0,
                            source_hash,
                        ))
        future_id = f"{season}_04_AAA_BBB"
        schedules.append((
            future_id, season, 4, "REG", f"{season}-10-01", "13:00",
            "AAA", "BBB", None, None, 7, 7, "Home",
        ))
        plays.append((
            season, "REG", 4, future_id, "AAA", "BBB", "home", "pass",
            1, 0.5, 999.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0,
            0.0, source_hash,
        ))

    connection.executemany(
        "INSERT INTO schedules VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        schedules,
    )
    connection.executemany(
        """
        INSERT INTO prediction_pbp_archive VALUES
        (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        plays,
    )
    if include_same_week_outlier:
        connection.execute("""
            INSERT INTO prediction_pbp_archive
            SELECT
                season, season_type, week, game_id, posteam, defteam,
                posteam_type, play_type, qtr, wp, 500.0, success,
                interception, fumble_lost, qb_kneel, qb_spike,
                two_point_attempt, play_deleted, play, penalty,
                source_file_sha256
            FROM prediction_pbp_archive
            WHERE season = 2021 AND week = 2 AND posteam = 'AAA'
        """)
    connection.execute("""
        INSERT INTO schedules VALUES
        ('2021_04_INCOMPLETE', 2021, 4, 'REG', '2021-10-01', '13:00',
         'AAA', 'BBB', NULL, NULL, 7, 7, 'Home')
    """)
    connection.execute("""
        INSERT INTO prediction_pbp_archive VALUES
        (2021, 'REG', 4, '2021_04_INCOMPLETE', 'AAA', 'BBB', 'home',
         'pass', 1, 0.5, 300.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
         1.0, 0.0, 'sha-2021')
    """)
    return connection


def test_shared_filter_excludes_invalid_and_garbage_time_plays_but_keeps_null_wp():
    connection = _connection()
    try:
        connection.execute("""
            INSERT INTO prediction_pbp_archive VALUES
            (2021, 'REG', 1, '2021_1_AAA_BBB', 'AAA', 'BBB', 'home',
             'run', 1, NULL, 0.5, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
             1.0, 1.0, 'sha-2021'),
            (2021, 'REG', 1, '2021_1_AAA_BBB', 'AAA', 'BBB', 'home',
             'run', 4, 0.95, 50.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
             1.0, 0.0, 'sha-2021'),
            (2021, 'REG', 1, '2021_1_AAA_BBB', 'AAA', 'BBB', 'home',
             'run', 1, 0.5, 50.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0,
             1.0, 0.0, 'sha-2021'),
            (2021, 'REG', 1, '2021_1_AAA_BBB', 'AAA', 'BBB', 'home',
             'run', 1, 0.5, 50.0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
             1.0, 0.0, 'sha-2021'),
            (2021, 'REG', 1, '2021_1_AAA_BBB', 'AAA', 'BBB', 'home',
             'run', 1, 0.5, 50.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0,
             1.0, 0.0, 'sha-2021'),
            (2021, 'REG', 1, '2021_1_AAA_BBB', 'AAA', 'BBB', 'home',
             'run', 1, 0.5, 50.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0,
             1.0, 0.0, 'sha-2021'),
            (2021, 'REG', 1, '2021_1_AAA_BBB', 'AAA', 'BBB', 'home',
             'run', 1, 0.5, 50.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
             0.0, 0.0, 'sha-2021'),
            (2021, 'REG', 1, '2021_1_AAA_BBB', 'AAA', 'BBB', 'home',
             'run', 1, 0.5, NULL, NULL, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
             1.0, 0.0, 'sha-2021')
        """)
        team_games, diagnostics = build_team_game_table(
            connection,
            start_season=2021,
            end_season=2021,
        )
        row = team_games.loc[
            team_games["game_id"].eq("2021_1_AAA_BBB")
            & team_games["posteam"].eq("AAA")
        ].iloc[0]
        assert row["offensive_plays"] == 6
        assert row["epa_plays"] == 5
        assert row["success_plays"] == 5
        assert row["epa_mean"] > 0
        assert row["success_rate"] == pytest.approx(0.6)
        assert row["null_wp_plays"] == 1
        assert diagnostics.garbage_time_plays_excluded[2021] == 1
        assert diagnostics.penalty_marked_plays[2021] >= 2
        assert feature_filter_version() == "q3-q4-wp-outside-0.10-0.90-v1"
    finally:
        connection.close()


def test_completed_game_and_season_filters_and_missing_values():
    connection = _connection()
    try:
        team_games, _ = build_team_game_table(
            connection,
            start_season=2021,
            end_season=2021,
        )
        assert set(team_games["season"]) == {2021}
        assert "2021_04_INCOMPLETE" not in set(team_games["game_id"])
        assert team_games.loc[
            team_games["game_id"].eq("2021_1_AAA_BBB"),
            "epa_plays",
        ].min() > 0
        current, _ = build_team_game_table(
            connection,
            start_season=2026,
            end_season=2026,
        )
        assert set(current["season"]) == {2026}
    finally:
        connection.close()


def test_same_week_results_do_not_change_as_of_feature_values():
    before = _connection(include_same_week_outlier=False)
    after = _connection(include_same_week_outlier=True)
    try:
        config = TeamFeatureConfig(3.0, 6.0, 5.0)
        rows_before, _ = build_historical_feature_rows(
            before,
            config,
            start_season=2016,
            end_season=2021,
        )
        rows_after, _ = build_historical_feature_rows(
            after,
            config,
            start_season=2016,
            end_season=2021,
        )
        game_id = "2021_2_AAA_CCC"
        selected_before = rows_before.loc[
            rows_before["game_id"].eq(game_id)
        ].iloc[0]
        selected_after = rows_after.loc[
            rows_after["game_id"].eq(game_id)
        ].iloc[0]
        assert selected_before["offense_adj_epa_per_play_diff"] == pytest.approx(
            selected_after["offense_adj_epa_per_play_diff"]
        )
        assert selected_before["target_home_win"] == (
            selected_after["target_home_win"]
        )
        assert not bool(selected_before["source_vintage_verified"])
    finally:
        before.close()
        after.close()


def test_archived_backtest_is_reproducible_and_evaluates_fixture_holdout():
    connection = _connection()
    try:
        config = TeamFeatureConfig(3.0, 3.0, 5.0)
        elo = EloConfig(24.0, 40.0, 0.25)
        first = run_archived_team_backtest(
            connection,
            start_season=2016,
            final_season=2021,
            config_grid=[config],
            elo_config_grid=[elo],
        )
        second = run_archived_team_backtest(
            connection,
            start_season=2016,
            final_season=2021,
            config_grid=[config],
            elo_config_grid=[elo],
        )
        assert first["final_season"] == 2021
        assert first["status"] == "preliminary_source_vintage_unverified"
        assert first["final_metrics"] == second["final_metrics"]
        assert first["final_predictions"] == second["final_predictions"]
        assert first["final_metrics"]["market_brier_skill"] is None
        assert first["source"]["feature_filter_version"] == (
            feature_filter_version()
        )
    finally:
        connection.close()


def test_unapproved_prior_season_carryover_is_rejected():
    with pytest.raises(ValueError, match="Only zero prior-season carryover"):
        TeamFeatureConfig(3.0, 3.0, 5.0, prior_season_carryover=0.5)
