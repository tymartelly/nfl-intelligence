"""Tests for as-of prediction features and immutable local snapshots."""

from datetime import datetime, timezone

import duckdb
import json
import pandas as pd
import pytest

import database
from prediction_backtest import (
    EloConfig,
    calibration_error_upper_bound,
    calibration_table,
    elo_walk_forward_predictions,
    run_walk_forward_backtest,
)
from prediction_pipeline import (
    FEATURE_COLUMNS,
    ForecastingDisabledError,
    assert_feature_timestamps_before_cutoff,
    build_game_feature_row,
    capture_weekly_prediction_snapshot,
    home_win_target,
    record_forecast,
)


def _game(game_id, day, *, home_score=None, away_score=None, location="Home"):
    return {
        "game_id": game_id,
        "season": 2026,
        "week": 2 if day.endswith("13") else 1,
        "game_type": "REG",
        "gameday": day,
        "gametime": "13:00",
        "home_team": "JAX",
        "away_team": "PIT",
        "home_score": home_score,
        "away_score": away_score,
        "home_rest": 7,
        "away_rest": 6,
        "location": location,
    }


def _feature_inputs():
    schedules = pd.DataFrame([
        _game(
            "2026_01_PIT_JAX",
            "2026-09-06",
            home_score=20,
            away_score=17,
        ),
    ])
    team_stats = pd.DataFrame([
        {
            "season": 2026,
            "season_type": "REG",
            "game_id": "2026_01_PIT_JAX",
            "team": "JAX",
            "passing_interceptions": 1,
            "fumbles_lost_total": 0,
        },
        {
            "season": 2026,
            "season_type": "REG",
            "game_id": "2026_01_PIT_JAX",
            "team": "PIT",
            "passing_interceptions": 0,
            "fumbles_lost_total": 0,
        },
    ])
    target_game = _game(
        "2026_02_PIT_JAX",
        "2026-09-13",
        location="Neutral",
    )
    source_timestamps = {
        "schedules": "2026-09-10T12:00:00+00:00",
        "team_stats": "2026-09-10T12:00:00+00:00",
    }
    return target_game, schedules, team_stats, source_timestamps


def test_as_of_feature_values_and_timestamps_respect_cutoff():
    game, schedules, team_stats, source_timestamps = _feature_inputs()
    row = build_game_feature_row(
        game,
        schedules,
        team_stats,
        source_timestamps,
        captured_at_utc="2026-09-10T13:00:00+00:00",
    )

    assert row["feature_cutoff_utc"] == "2026-09-13T16:00:00+00:00"
    assert row["features"]["home_field"] == 0
    assert row["features"]["rest_days_diff"] == 1
    assert row["features"]["turnovers_per_game_diff"] == 1
    assert row["support"]["home_games_played"] == 1
    assert row["support"]["away_games_played"] == 1
    assert row["features"]["offense_adj_epa_per_play_diff"] is None
    assert_feature_timestamps_before_cutoff(
        row["feature_available_at"],
        row["feature_cutoff_utc"],
    )
    assert all(
        datetime.fromisoformat(timestamp).astimezone(timezone.utc)
        <= datetime.fromisoformat(row["feature_cutoff_utc"])
        for timestamp in row["feature_available_at"].values()
    )


def test_feature_timestamp_after_cutoff_is_rejected():
    with pytest.raises(ValueError, match="not available by its cutoff"):
        assert_feature_timestamps_before_cutoff(
            {"team_stats": "2026-09-13T16:00:01+00:00"},
            "2026-09-13T16:00:00+00:00",
        )


def test_late_source_and_missing_stats_remain_unavailable():
    game, schedules, team_stats, source_timestamps = _feature_inputs()
    source_timestamps["team_stats"] = "2026-09-13T16:00:01+00:00"
    team_stats = team_stats.drop(columns=["fumbles_lost_total"])
    row = build_game_feature_row(
        game,
        schedules,
        team_stats,
        source_timestamps,
        captured_at_utc="2026-09-10T13:00:00+00:00",
    )

    assert row["features"]["turnovers_per_game_diff"] is None
    assert row["availability"]["turnovers_per_game_diff"]["available"] is False
    assert row["availability"]["rest_days_diff"]["available"] is True
    assert row["availability"]["home_field"]["available"] is True


def test_home_win_target_excludes_incomplete_games_and_ties():
    assert home_win_target(None, 21) is None
    assert home_win_target(17, 17) is None
    assert home_win_target(24, 21) == 1
    assert home_win_target(17, 20) == 0


def test_snapshot_capture_is_repeatable_append_only_and_writes_no_forecasts(
    monkeypatch,
    tmp_path,
):
    database_path = tmp_path / "prediction.duckdb"
    monkeypatch.setattr(database, "DB_PATH", database_path)
    with duckdb.connect(str(database_path)) as connection:
        connection.execute("""
            CREATE TABLE schedules (
                season INTEGER, game_id VARCHAR, game_type VARCHAR,
                week INTEGER, gameday VARCHAR, weekday VARCHAR,
                gametime VARCHAR,
                away_team VARCHAR, away_score INTEGER,
                home_team VARCHAR, home_score INTEGER,
                home_rest INTEGER, away_rest INTEGER, location VARCHAR
            )
        """)
        connection.execute("""
            INSERT INTO schedules VALUES
            (2026, 'prior', 'REG', 1, '2026-09-06', 'Sunday', '13:00',
             'PIT', 17, 'JAX', 20, 7, 6, 'Home'),
            (2026, 'future', 'REG', 2, '2026-09-13', 'Sunday', '13:00',
             'PIT', NULL, 'JAX', NULL, 7, 6, 'Neutral')
        """)
        connection.execute("""
            CREATE TABLE team_stats (
                season INTEGER, season_type VARCHAR, game_id VARCHAR,
                team VARCHAR, passing_interceptions INTEGER,
                fumbles_lost_total INTEGER
            )
        """)
        connection.execute("""
            INSERT INTO team_stats VALUES
            (2026, 'REG', 'prior', 'JAX', 1, 0),
            (2026, 'REG', 'prior', 'PIT', 0, 0)
        """)
        connection.execute("""
            CREATE TABLE player_stats (
                season INTEGER, season_type VARCHAR, game_id VARCHAR,
                player_id VARCHAR, team VARCHAR
            )
        """)
        connection.execute("""
            CREATE TABLE rosters (
                season INTEGER, gsis_id VARCHAR, team VARCHAR, position VARCHAR
            )
        """)
        connection.execute("""
            CREATE TABLE dataset_freshness (
                dataset_name VARCHAR, retrieved_at VARCHAR
            )
        """)
        connection.execute("""
            INSERT INTO dataset_freshness VALUES
            ('schedules', '2026-09-10T12:00:00+00:00'),
            ('team_stats', '2026-09-10T12:00:00+00:00'),
            ('player_stats', '2026-09-10T12:00:00+00:00')
        """)
        connection.execute("""
            CREATE TABLE prediction_pbp_archive_manifest (
                season INTEGER, source_file_sha256 VARCHAR,
                source_version VARCHAR, source_filename VARCHAR,
                retrieved_at_utc VARCHAR, source_size_bytes BIGINT,
                source_row_count BIGINT, archived_row_count BIGINT,
                archive_schema_version VARCHAR, projected_columns_json VARCHAR
            )
        """)
        connection.execute("""
            INSERT INTO prediction_pbp_archive_manifest VALUES
            (2026, 'pbp-hash', 'nflverse-pbp-v1', 'pbp-2026.parquet',
             '2026-09-10T12:00:00+00:00', 100, 1, 1, 'schema-v1', '[]')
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
        connection.execute("""
            INSERT INTO prediction_pbp_archive VALUES
            (2026, 'REG', 1, 'prior', 'JAX', 'PIT', 'home', 'pass',
             1, NULL, 0.4, 1, 0, 0, 0, 0, 0, 0, 1, 0, 'pbp-hash')
        """)

    first = capture_weekly_prediction_snapshot(
        "2026-09-10T13:00:00+00:00"
    )
    repeated = capture_weekly_prediction_snapshot(
        "2026-09-10T14:00:00+00:00"
    )

    assert first.created is True
    assert repeated.created is False
    assert first.snapshot_id == repeated.snapshot_id
    assert first.feature_rows == 1
    assert first.row_counts["schedules"] == 2
    assert first.row_counts["pbp_archive_manifest"] == 1
    with duckdb.connect(str(database_path), read_only=True) as connection:
        assert connection.execute(
            "SELECT COUNT(*) FROM prediction_snapshot_manifest"
        ).fetchone()[0] == 1
        assert connection.execute(
            "SELECT COUNT(*) FROM prediction_feature_snapshots"
        ).fetchone()[0] == 1
        assert connection.execute(
            "SELECT COUNT(*) FROM prediction_forecast_log"
        ).fetchone()[0] == 0
        feature_json = connection.execute(
            "SELECT feature_row_json FROM prediction_feature_snapshots"
        ).fetchone()[0]
        feature = json.loads(feature_json)
        assert feature["pbp_filter_version"] == (
            "q3-q4-wp-outside-0.10-0.90-v1"
        )
        assert feature["pbp_feature_diagnostics"] == {
            "source_sha256": "pbp-hash",
            "source_retrieved_at_utc": "2026-09-10T12:00:00+00:00",
            "eligible_plays_before_game": 1,
            "null_wp_plays_retained": 1,
        }


def test_generic_forecast_writer_remains_disabled():
    assert len(FEATURE_COLUMNS) == 25
    with pytest.raises(ForecastingDisabledError, match="disabled"):
        record_forecast({"game_id": "game"})


def _backtest_games(season_count=5):
    rows = []
    start_season = 2016
    for season_offset in range(season_count):
        season = start_season + season_offset
        for game_number in range(40):
            kickoff = pd.Timestamp(
                year=season,
                month=9,
                day=1,
                tz="UTC",
            ) + pd.Timedelta(days=game_number)
            team_signal = 1.0 if game_number % 2 else -1.0
            home_win = int(team_signal > 0)
            rows.append({
                "game_id": f"{season}-{game_number}",
                "season": season,
                "kickoff_utc": kickoff.isoformat(),
                "feature_cutoff_utc": (
                    kickoff - pd.Timedelta(minutes=60)
                ).isoformat(),
                "feature_available_at": {
                    "team_signal": (
                        kickoff - pd.Timedelta(hours=2)
                    ).isoformat(),
                    "player_signal": (
                        kickoff - pd.Timedelta(hours=2)
                    ).isoformat(),
                    "home_field": (
                        kickoff - pd.Timedelta(hours=2)
                    ).isoformat(),
                },
                "home_team": f"HOME{game_number % 4}",
                "away_team": f"AWAY{game_number % 4}",
                "home_field": float(game_number % 2),
                "team_signal": team_signal,
                "player_signal": float((game_number % 5) - 2),
                "target_home_win": home_win,
            })
    return pd.DataFrame(rows)


def test_walk_forward_backtest_is_reproducible_and_holds_out_latest_season():
    games = _backtest_games()
    feature_groups = {
        "team": ["team_signal"],
        "player": ["player_signal"],
    }
    elo_config = EloConfig(
        k_factor=20,
        home_advantage=60,
        season_reversion=0.25,
    )

    first = run_walk_forward_backtest(games, feature_groups, elo_config)
    second = run_walk_forward_backtest(games, feature_groups, elo_config)

    assert first.status == "evaluated_latest_season_once"
    assert first.final_season == 2020
    assert first.training_seasons == (2016, 2017, 2018, 2019)
    assert first.tuning_seasons == (2019,)
    assert first.final_metrics == second.final_metrics
    assert first.final_predictions == second.final_predictions
    assert "logistic_regression" in first.final_metrics
    assert "elo" in first.final_metrics
    assert len(first.final_metrics["logistic_regression"]["calibration"]) == 5


def test_two_seasons_are_reported_preliminary_without_final_metrics():
    result = run_walk_forward_backtest(
        _backtest_games(season_count=2),
        {"team": ["team_signal"]},
        EloConfig(
            k_factor=20,
            home_advantage=60,
            season_reversion=0.25,
        ),
    )

    assert result.status == "preliminary_insufficient_seasons"
    assert result.final_metrics == {}
    assert result.final_predictions == ()


def test_walk_forward_rejects_features_available_after_cutoff():
    games = _backtest_games()
    games.at[0, "feature_available_at"] = {
        "team_signal": "2016-09-01T00:30:00+00:00",
        "player_signal": "2016-08-31T22:00:00+00:00",
        "home_field": "2016-08-31T22:00:00+00:00",
    }

    with pytest.raises(ValueError, match="after its cutoff"):
        run_walk_forward_backtest(
            games,
            {"team": ["team_signal"]},
            EloConfig(
                k_factor=20,
                home_advantage=60,
                season_reversion=0.25,
            ),
        )


def test_walk_forward_rejects_mixed_pbp_filter_versions():
    games = _backtest_games()
    games["pbp_filter_version"] = "q3-q4-wp-outside-0.10-0.90-v1"
    games.loc[games.index[0], "pbp_filter_version"] = "different-filter"

    with pytest.raises(ValueError, match="filter versions must match"):
        run_walk_forward_backtest(
            games,
            {"team": ["team_signal"]},
            EloConfig(
                k_factor=20,
                home_advantage=60,
                season_reversion=0.25,
            ),
        )


def test_elo_does_not_use_same_week_results():
    games = pd.DataFrame([
        {
            "game_id": "w1-a",
            "season": 2020,
            "week": 1,
            "kickoff_utc": "2020-09-10T17:00:00+00:00",
            "home_team": "A",
            "away_team": "B",
            "home_field": 1,
            "target_home_win": 1,
        },
        {
            "game_id": "w1-b",
            "season": 2020,
            "week": 1,
            "kickoff_utc": "2020-09-10T20:00:00+00:00",
            "home_team": "C",
            "away_team": "D",
            "home_field": 1,
            "target_home_win": 0,
        },
        {
            "game_id": "w2-a",
            "season": 2020,
            "week": 2,
            "kickoff_utc": "2020-09-17T17:00:00+00:00",
            "home_team": "A",
            "away_team": "C",
            "home_field": 1,
            "target_home_win": 1,
        },
        {
            "game_id": "w2-b",
            "season": 2020,
            "week": 2,
            "kickoff_utc": "2020-09-17T20:00:00+00:00",
            "home_team": "B",
            "away_team": "D",
            "home_field": 1,
            "target_home_win": 0,
        },
    ])
    changed = games.copy()
    changed.loc[changed["game_id"].eq("w2-a"), "target_home_win"] = 0
    config = EloConfig(24, 60, 0.25)

    original_predictions = elo_walk_forward_predictions(
        games,
        2020,
        config,
    )
    changed_predictions = elo_walk_forward_predictions(
        changed,
        2020,
        config,
    )
    original = next(row for row in original_predictions if row["game_id"] == "w2-b")
    modified = next(row for row in changed_predictions if row["game_id"] == "w2-b")
    assert original["p_home_win"] == modified["p_home_win"]


def test_calibration_minimum_bin_size_and_bound_are_reproducible():
    predictions = [
        {
            "season": 2024,
            "week": (index // 16) + 1,
            "target_home_win": index % 2,
            "p_home_win": 0.2 + 0.6 * ((index % 10) / 10),
        }
        for index in range(120)
    ]
    bins = calibration_table(
        [row["target_home_win"] for row in predictions],
        [row["p_home_win"] for row in predictions],
        minimum_bin_size=20,
    )
    first = calibration_error_upper_bound(
        predictions,
        bootstrap_samples=200,
        seed=7,
    )
    second = calibration_error_upper_bound(
        predictions,
        bootstrap_samples=200,
        seed=7,
    )

    assert all(row["count"] >= 20 for row in bins)
    assert first == second
    assert first["effective_bound"] >= 0.03
    assert first["bootstrap_samples"] == 200
