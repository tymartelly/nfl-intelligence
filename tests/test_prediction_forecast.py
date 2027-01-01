"""Tests for explicitly generated, preliminary frozen-Elo forecasts."""

from __future__ import annotations

import json
from dataclasses import replace
from types import SimpleNamespace

import duckdb
import pandas as pd
import pytest

import database
import prediction_forecast
import run_forecasts
from prediction_backtest import ELO_MODEL_VERSION, FROZEN_ELO_CONFIG
from prediction_pipeline import (
    ForecastingDisabledError,
    _create_prediction_tables,
    logged_forecast_game_ids,
    record_manual_forecasts,
)


ISSUED_AT = "2026-12-14T21:23:18.989-05:00"
SCHEDULE_RETRIEVED_AT = "2026-12-14T20:00:00-05:00"
PBP_VERSIONS = {
    2026: {
        "sha256": "pbp-2026-sha",
        "source_version": "nflverse-pbp-v1",
        "retrieved_at_utc": "2026-12-14T20:00:00-05:00",
    },
}


def _game(
    game_id: str,
    season: int,
    week: int,
    gameday: str,
    gametime: str,
    home_team: str,
    away_team: str,
    home_score: int | float | None,
    away_score: int | float | None,
    *,
    game_type: str = "REG",
    location: str = "Home",
) -> dict[str, object]:
    return {
        "game_id": game_id,
        "season": season,
        "week": week,
        "game_type": game_type,
        "gameday": gameday,
        "gametime": gametime,
        "home_team": home_team,
        "away_team": away_team,
        "home_score": home_score,
        "away_score": away_score,
        "location": location,
    }


def _schedules(*, add_same_week_result: bool = False):
    rows = [
        _game(
            f"{season}_01_HOU_JAX",
            season,
            1,
            f"{season}-09-10",
            "13:00",
            "HOU",
            "JAX",
            24,
            10,
        )
        for season in range(2016, 2026)
    ]
    rows.append(_game(
        "2026_14_HOU_JAX",
        2026,
        14,
        "2026-12-13",
        "13:00",
        "HOU",
        "JAX",
        21,
        17,
    ))
    if add_same_week_result:
        rows.append(_game(
            "2026_15_EARLY",
            2026,
            15,
            "2026-12-14",
            "19:00",
            "HOU",
            "JAX",
            45,
            0,
        ))
    rows.extend([
        _game(
            "2026_15_HOU_JAX",
            2026,
            15,
            "2026-12-17",
            "20:15",
            "JAX",
            "HOU",
            float("nan"),
            float("nan"),
        ),
        _game(
            "2026_16_HOU_JAX",
            2026,
            16,
            "2026-12-24",
            "20:15",
            "JAX",
            "HOU",
            float("nan"),
            float("nan"),
        ),
        _game(
            "2026_15_POST",
            2026,
            15,
            "2026-12-18",
            "20:15",
            "JAX",
            "HOU",
            float("nan"),
            float("nan"),
            game_type="POST",
        ),
    ])
    return rows


def _build(rows=None):
    return prediction_forecast.build_upcoming_week_forecasts(
        _schedules() if rows is None else rows,
        issued_at_utc=ISSUED_AT,
        snapshot_id="snapshot-2026-W51",
        snapshot_source_hash="snapshot-source-sha",
        schedule_retrieved_at_utc=SCHEDULE_RETRIEVED_AT,
        pbp_archive_versions=PBP_VERSIONS,
    )


def test_frozen_elo_forecasts_only_the_next_future_regular_week():
    batch = _build()

    assert batch.season == 2026
    assert batch.week == 15
    assert len(batch.forecasts) == 1
    forecast = batch.forecasts[0]
    assert forecast["game_id"] == "2026_15_HOU_JAX"
    assert forecast["kickoff_et"] == "2026-12-17 08:15 PM ET"
    assert forecast["model_version"] == ELO_MODEL_VERSION
    assert forecast["payload"]["preliminary"] is True
    assert forecast["latest_completed_week_used"] == 14
    assert forecast["payload"]["data"]["latest_completed_week_used"] == 14
    assert forecast["payload"]["model"]["parameters"] == {
        "k_factor": 24.0,
        "home_advantage": 0.0,
        "season_reversion": 0.5,
        "base_rating": 1500.0,
        "scale": 400.0,
    }
    assert FROZEN_ELO_CONFIG.k_factor == 24.0
    assert forecast["data_version"] == batch.data_version


def test_same_week_results_do_not_change_foreweek_elo_probability():
    baseline = _build().forecasts[0]["p_home_win"]
    with_same_week_result = _build(
        _schedules(add_same_week_result=True)
    ).forecasts[0]["p_home_win"]

    assert with_same_week_result == baseline


def test_forecast_versions_are_reproducible_and_change_with_source_hash():
    first = _build()
    repeated = _build()
    changed_source = prediction_forecast.build_upcoming_week_forecasts(
        _schedules(),
        issued_at_utc=ISSUED_AT,
        snapshot_id="snapshot-2026-W51",
        snapshot_source_hash="updated-snapshot-source-sha",
        schedule_retrieved_at_utc=SCHEDULE_RETRIEVED_AT,
        pbp_archive_versions=PBP_VERSIONS,
    )

    assert first.data_version == repeated.data_version
    assert first.forecasts[0]["forecast_id"] == (
        repeated.forecasts[0]["forecast_id"]
    )
    assert changed_source.data_version != first.data_version
    assert changed_source.forecasts[0]["forecast_id"] != (
        first.forecasts[0]["forecast_id"]
    )


def test_game_within_sixty_minute_cutoff_is_not_forecast():
    rows = _schedules()
    target_game = next(
        row for row in rows if row["game_id"] == "2026_15_HOU_JAX"
    )
    target_game["gameday"] = "2026-12-14"
    target_game["gametime"] = "22:00"

    with pytest.raises(ValueError, match="60-minute feature cutoff"):
        _build(rows)


def test_missing_historical_season_is_rejected():
    rows = [
        row for row in _schedules()
        if row["season"] != 2019
    ]

    with pytest.raises(ValueError, match="missing seasons: \\[2019\\]"):
        _build(rows)


def test_manual_forecast_storage_requires_opt_in_and_keeps_provenance(
    monkeypatch,
    tmp_path,
):
    database_path = tmp_path / "forecasts.duckdb"
    monkeypatch.setattr(database, "DB_PATH", database_path)
    with duckdb.connect(str(database_path)) as connection:
        connection.execute("""
            CREATE TABLE prediction_snapshot_manifest (
                snapshot_id VARCHAR PRIMARY KEY,
                snapshot_week VARCHAR NOT NULL,
                captured_at_utc VARCHAR NOT NULL,
                schema_version VARCHAR NOT NULL,
                source_hash VARCHAR NOT NULL,
                source_metadata_json VARCHAR NOT NULL,
                row_counts_json VARCHAR NOT NULL,
                feature_row_count INTEGER NOT NULL
            )
        """)
        connection.execute("""
            INSERT INTO prediction_snapshot_manifest VALUES
            ('snapshot-2026-W51', '2026-W51', ?, 'v1', 'source-hash',
             '{}', '{}', 0)
        """, ["2026-12-14T20:30:00-05:00"])

    forecast = dict(_build().forecasts[0])
    with pytest.raises(
        ForecastingDisabledError,
        match="explicit local-generation flag",
    ):
        record_manual_forecasts([forecast])

    assert record_manual_forecasts(
        [forecast],
        explicit_opt_in=True,
    ) == 1
    with duckdb.connect(str(database_path), read_only=True) as connection:
        row = connection.execute("""
            SELECT issued_at_utc, model_version, data_version,
                   p_home_win, decision, payload_json
            FROM prediction_forecast_log
        """).fetchone()
        assert row[0] == forecast["issued_at_utc"]
        assert row[1] == ELO_MODEL_VERSION
        assert row[2] == forecast["data_version"]
        assert row[3] == forecast["p_home_win"]
        assert row[4] == "preliminary_only"
        assert json.loads(row[5])["preliminary"] is True

    # A later run issues a new forecast_id but must not duplicate the game.
    later = dict(forecast, forecast_id="later-run-id")
    assert record_manual_forecasts([forecast], explicit_opt_in=True) == 0
    assert record_manual_forecasts([later], explicit_opt_in=True) == 0
    assert logged_forecast_game_ids([later]) == {forecast["game_id"]}
    with duckdb.connect(str(database_path), read_only=True) as connection:
        assert connection.execute(
            "SELECT COUNT(*) FROM prediction_forecast_log"
        ).fetchone()[0] == 1


def test_new_snapshot_for_same_game_is_skipped_within_same_snapshot_id(
    monkeypatch,
    tmp_path,
):
    database_path = tmp_path / "versions.duckdb"
    monkeypatch.setattr(database, "DB_PATH", database_path)
    with duckdb.connect(str(database_path)) as connection:
        connection.execute("""
            CREATE TABLE prediction_snapshot_manifest (
                snapshot_id VARCHAR PRIMARY KEY,
                snapshot_week VARCHAR NOT NULL,
                captured_at_utc VARCHAR NOT NULL,
                schema_version VARCHAR NOT NULL,
                source_hash VARCHAR NOT NULL,
                source_metadata_json VARCHAR NOT NULL,
                row_counts_json VARCHAR NOT NULL,
                feature_row_count INTEGER NOT NULL
            )
        """)
        connection.execute("""
            INSERT INTO prediction_snapshot_manifest VALUES
            ('snapshot-2026-W51', '2026-W51', ?, 'v1', 'source-hash',
             '{}', '{}', 0)
        """, ["2026-12-14T20:30:00-05:00"])
    first = _build().forecasts[0]
    changed = prediction_forecast.build_upcoming_week_forecasts(
        _schedules(),
        issued_at_utc=ISSUED_AT,
        snapshot_id="snapshot-2026-W51",
        snapshot_source_hash="updated-snapshot-source-sha",
        schedule_retrieved_at_utc=SCHEDULE_RETRIEVED_AT,
        pbp_archive_versions=PBP_VERSIONS,
    ).forecasts[0]

    assert record_manual_forecasts([first], explicit_opt_in=True) == 1
    # Same snapshot_id is treated as the same snapshot, so it is skipped.
    assert record_manual_forecasts([changed], explicit_opt_in=True) == 0


def _seed_generator_database(database_path) -> None:
    schedule = pd.DataFrame(_schedules())[[
        "game_id", "season", "week", "game_type", "gameday", "gametime",
        "home_team", "away_team", "home_score", "away_score", "location",
    ]]
    with duckdb.connect(str(database_path)) as connection:
        _create_prediction_tables(connection)
        connection.register("schedule_frame", schedule)
        connection.execute("CREATE TABLE schedules AS SELECT * FROM schedule_frame")
        connection.execute(
            "CREATE TABLE dataset_freshness "
            "(dataset_name VARCHAR, retrieved_at VARCHAR)"
        )
        connection.execute(
            "INSERT INTO dataset_freshness VALUES ('schedules', ?)",
            [SCHEDULE_RETRIEVED_AT],
        )
        connection.execute("""
            CREATE TABLE prediction_pbp_archive_manifest (
                season INTEGER, source_file_sha256 VARCHAR,
                source_version VARCHAR, retrieved_at_utc VARCHAR
            )
        """)
        connection.execute(
            "INSERT INTO prediction_pbp_archive_manifest VALUES "
            "(2026, 'pbp-2026-sha', 'nflverse-pbp-v1', ?)",
            ["2026-12-14T20:00:00-05:00"],
        )
        connection.execute("""
            INSERT INTO prediction_snapshot_manifest VALUES
            ('snapshot-2026-W51', '2026-W51', ?, 'v1', 'source-hash',
             '{}', '{}', 0)
        """, ["2026-12-14T20:30:00-05:00"])


def _fake_snapshot(captured_at_utc, *, persist=True):
    return SimpleNamespace(
        snapshot_id="snapshot-2026-W51",
        source_hash="source-hash",
    )


def test_generator_run_twice_logs_once_and_dry_run_writes_nothing(
    monkeypatch,
    tmp_path,
):
    database_path = tmp_path / "generator.duckdb"
    monkeypatch.setattr(database, "DB_PATH", database_path)
    _seed_generator_database(database_path)
    monkeypatch.setattr(
        prediction_forecast,
        "capture_weekly_prediction_snapshot",
        _fake_snapshot,
    )

    def count() -> int:
        with duckdb.connect(str(database_path), read_only=True) as connection:
            return connection.execute(
                "SELECT COUNT(*) FROM prediction_forecast_log"
            ).fetchone()[0]

    dry = prediction_forecast.generate_upcoming_week_forecasts(
        "2026-12-14T21:30:00-05:00",
        dry_run=True,
    )
    assert dry.dry_run and dry.skipped == 0
    assert count() == 0

    first = prediction_forecast.generate_upcoming_week_forecasts(
        "2026-12-14T21:30:00-05:00"
    )
    second = prediction_forecast.generate_upcoming_week_forecasts(
        "2026-12-14T21:45:00-05:00"
    )
    assert (first.inserted, first.skipped) == (1, 0)
    assert (second.inserted, second.skipped) == (0, 1)
    assert count() == 1
    assert prediction_forecast.generate_upcoming_week_forecasts(
        "2026-12-14T21:50:00-05:00",
        dry_run=True,
    ).skipped == 1
    assert count() == 1


def test_cli_requires_one_mode_and_saves_csv_only_when_requested(
    monkeypatch,
    tmp_path,
    capsys,
):
    batch = _build()
    calls = []

    def fake_generate(*, dry_run=False):
        calls.append(dry_run)
        return replace(batch, dry_run=dry_run, inserted=0 if dry_run else 1)

    monkeypatch.setattr(
        prediction_forecast,
        "generate_upcoming_week_forecasts",
        fake_generate,
    )
    csv_path = tmp_path / "forecasts.csv"
    with pytest.raises(SystemExit):
        prediction_forecast.main(["--save-csv", str(csv_path)])
    with pytest.raises(SystemExit):
        prediction_forecast.main(["--generate", "--dry-run"])
    assert calls == []
    assert not csv_path.exists()

    assert prediction_forecast.main(["--dry-run"]) == 0
    assert calls == [True]
    assert "DRY RUN: nothing written" in capsys.readouterr().out
    calls.clear()

    assert prediction_forecast.main([
        "--generate",
        "--save-csv",
        str(csv_path),
    ]) == 0
    assert calls == [False]
    assert "PRELIMINARY" in capsys.readouterr().out
    assert csv_path.read_text(encoding="utf-8").splitlines()[0] == (
        "forecast_id,game_id,season,week,away_team,home_team,kickoff_et,"
        "kickoff_utc,p_home_win,latest_completed_week_used,issued_at_utc,"
        "model_version,data_version,snapshot_id,status"
    )
    with pytest.raises(FileExistsError):
        prediction_forecast.main([
            "--generate",
            "--save-csv",
            str(csv_path),
        ])


def test_wrapper_logs_success_failure_and_no_games(monkeypatch, tmp_path):
    batch = replace(_build(), inserted=1, skipped=0)
    log_path = tmp_path / "runs.log"
    monkeypatch.setattr(run_forecasts, "_schedule_age_warning", lambda now: None)
    monkeypatch.setattr(
        prediction_forecast,
        "generate_upcoming_week_forecasts",
        lambda *, dry_run=False: batch,
    )
    assert run_forecasts.run(log_path=log_path) == 0
    text = log_path.read_text(encoding="utf-8")
    assert "status=ok" in text
    assert "latest_completed_week=14" in text
    assert "games_forecast=1" in text
    assert "preliminary=true" in text

    def fail(*, dry_run=False):
        raise RuntimeError("boom")

    monkeypatch.setattr(prediction_forecast, "generate_upcoming_week_forecasts", fail)
    assert run_forecasts.run(log_path=log_path) == 1
    assert "status=FAILED" in log_path.read_text(encoding="utf-8")

    def none_left(*, dry_run=False):
        raise prediction_forecast.NoUpcomingGamesError("nothing to forecast")

    monkeypatch.setattr(
        prediction_forecast,
        "generate_upcoming_week_forecasts",
        none_left,
    )
    assert run_forecasts.run(log_path=log_path) == 0
    assert "nothing to forecast" in log_path.read_text(encoding="utf-8")
