"""Tests for the supplemental PBP archive (local files only, no network)."""

from __future__ import annotations

from types import SimpleNamespace

import duckdb
import pandas as pd
import pytest

import pbp_supplement_archive as sup
import pbp_supplement_rearchive as rearchive


def _write_source(path, season=2025, drop=(), rows=3):
    frame = pd.DataFrame({
        "season": [season] * rows,
        "game_id": [f"g{i}" for i in range(rows)],
        "play_id": [float(i + 1) for i in range(rows)],
        "week": [1] * rows,
        "down": [1.0, None, 3.0][:rows],
        "ydstogo": [10.0] * rows, "yardline_100": [75.0] * rows,
        "goal_to_go": [0.0] * rows, "qb_hit": [0.0, 1.0, 0.0][:rows],
        "shotgun": [1.0] * rows, "no_huddle": [0.0] * rows,
        "xpass": [0.5] * rows, "pass_oe": [1.0] * rows,
    }).drop(columns=list(drop))
    frame.to_parquet(path)
    return path


def _archive(path, tmp_path, season=2025):
    return sup.archive_supplement_file(
        path, season, source_version="v", retrieved_at_utc="2026-01-01T00:00:00+00:00",
        database_path=tmp_path / "db.duckdb", temp_directory=tmp_path / "tmp",
    )


def test_archive_is_unfiltered_idempotent_and_keeps_nulls(tmp_path):
    source = _write_source(tmp_path / "s.parquet")
    first = _archive(source, tmp_path)
    second = _archive(source, tmp_path)

    assert first.created and not second.created
    assert first.archived_row_count == 3
    with duckdb.connect(str(tmp_path / "db.duckdb"), read_only=True) as con:
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement").fetchone()[0] == 3
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement WHERE down IS NULL").fetchone()[0] == 1
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement_manifest").fetchone()[0] == 1
    assert sup.season_already_archived(tmp_path / "db.duckdb", 2025)
    assert not sup.season_already_archived(tmp_path / "db.duckdb", 2024)


def test_missing_required_field_stops_before_any_insert(tmp_path):
    source = _write_source(tmp_path / "s.parquet", drop=("qb_hit",))
    with pytest.raises(sup.SupplementSchemaError, match="qb_hit"):
        _archive(source, tmp_path)
    with duckdb.connect(str(tmp_path / "db.duckdb"), read_only=True) as con:
        tables = {r[0] for r in con.execute("SELECT table_name FROM information_schema.tables").fetchall()}
    assert "prediction_pbp_supplement" not in tables


def test_optional_fields_may_be_absent(tmp_path):
    source = _write_source(tmp_path / "s.parquet", drop=("xpass", "pass_oe"))
    result = _archive(source, tmp_path)
    assert "xpass" not in result.columns and result.created


def test_wrong_season_rows_are_rejected(tmp_path):
    source = _write_source(tmp_path / "s.parquet", season=2024)
    with pytest.raises(ValueError, match="other or missing seasons"):
        _archive(source, tmp_path, season=2025)


def test_memory_guard_blocks_at_ceiling():
    with pytest.raises(sup.MemoryCeilingError):
        sup.check_memory(60.0, lambda: 60.0)
    assert sup.check_memory(60.0, lambda: 59.0) == 59.0


def test_run_season_skips_archived_season_without_request(tmp_path):
    source = _write_source(tmp_path / "s.parquet")
    _archive(source, tmp_path)

    def boom(*args, **kwargs):
        raise AssertionError("no request expected")

    assert sup.run_season(
        2025, staging_directory=tmp_path / "stage",
        database_path=tmp_path / "db.duckdb", temp_directory=tmp_path / "tmp",
        downloader=boom,
    ) is None


def test_run_season_checks_memory_before_requesting(tmp_path):
    def boom(*args, **kwargs):
        raise AssertionError("no request expected")

    with pytest.raises(sup.MemoryCeilingError):
        sup.run_season(
            2025, staging_directory=tmp_path / "stage",
            database_path=tmp_path / "db.duckdb", temp_directory=tmp_path / "tmp",
            memory_reader=lambda: 75.0, downloader=boom,
        )


def _chunked_archive(source, tmp_path, readings):
    digest, size = rearchive.sha256_file(source)
    config = rearchive.RearchiveConfig(95.0, 97.0, "64MiB", 1, 1)
    guard = rearchive.MemoryGuard(config, lambda: next(readings))
    return rearchive.archive_file(
        source, 2025, "v", "2026-01-01T00:00:00+00:00", digest, size,
        tmp_path / "chunked.duckdb", tmp_path / "tmp", config, guard,
    )


def test_chunked_pause_preserves_progress_and_resumes(tmp_path):
    source = _write_source(tmp_path / "source.parquet")
    with pytest.raises(rearchive.RearchivePaused):
        _chunked_archive(source, tmp_path, iter([50, 50, 50, 96]))
    with duckdb.connect(str(tmp_path / "chunked.duckdb"), read_only=True) as con:
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement").fetchone()[0] == 1
        assert con.execute("SELECT next_row FROM prediction_pbp_supplement_rearchive_progress").fetchone()[0] == 1
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement_manifest").fetchone()[0] == 0
    result = _chunked_archive(source, tmp_path, iter([50] * 20))
    assert result.archived_row_count == 3
    with duckdb.connect(str(tmp_path / "chunked.duckdb"), read_only=True) as con:
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement").fetchone()[0] == 3
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement_rearchive_progress").fetchone()[0] == 0


def test_chunked_hard_stop_removes_committed_partial_rows(tmp_path):
    source = _write_source(tmp_path / "source.parquet")
    with pytest.raises(rearchive.RearchiveHardStop):
        _chunked_archive(source, tmp_path, iter([50, 50, 50, 97]))
    with duckdb.connect(str(tmp_path / "chunked.duckdb"), read_only=True) as con:
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement_rearchive_progress").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement_manifest").fetchone()[0] == 0
    assert source.exists()


def test_chunked_hard_stop_at_start_rolls_back_saved_progress(tmp_path):
    source = _write_source(tmp_path / "source.parquet")
    with pytest.raises(rearchive.RearchivePaused):
        _chunked_archive(source, tmp_path, iter([50, 50, 50, 96]))
    config = rearchive.RearchiveConfig(95.0, 97.0, "64MiB", 1, 1)
    with pytest.raises(rearchive.RearchiveHardStop):
        rearchive.run_season(
            2025, tmp_path / "chunked.duckdb", tmp_path, tmp_path / "tmp",
            config, reader=lambda: 97,
        )
    with duckdb.connect(str(tmp_path / "chunked.duckdb"), read_only=True) as con:
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM prediction_pbp_supplement_rearchive_progress").fetchone()[0] == 0


def test_chunked_rejects_bad_hash_before_inserting(tmp_path):
    source = _write_source(tmp_path / "source.parquet")
    config = rearchive.RearchiveConfig(95.0, 97.0, "64MiB", 1, 1)
    with pytest.raises(ValueError, match="hash or size"):
        rearchive.archive_file(
            source, 2025, "v", "2026-01-01T00:00:00+00:00", "bad", 0,
            tmp_path / "db.duckdb", tmp_path / "tmp", config,
            rearchive.MemoryGuard(config, lambda: 50),
        )
    assert not (tmp_path / "db.duckdb").exists()


def test_chunked_missing_required_column_stops_before_inserting(tmp_path):
    source = _write_source(tmp_path / "source.parquet", drop=("qb_hit",))
    with pytest.raises(sup.SupplementSchemaError, match="qb_hit"):
        _chunked_archive(source, tmp_path, iter([50] * 10))
    with duckdb.connect(str(tmp_path / "chunked.duckdb"), read_only=True) as con:
        names = {row[0] for row in con.execute(
            "SELECT table_name FROM information_schema.tables"
        ).fetchall()}
    assert "prediction_pbp_supplement" not in names


def test_task_guard_allows_ceiling_but_stops_at_hard_limit():
    config = rearchive.RearchiveConfig(95.0, 97.0, "64MiB", 1, 2048)
    rearchive.MemoryGuard(config, lambda: 95.0).check()
    with pytest.raises(rearchive.RearchivePaused):
        rearchive.MemoryGuard(config, lambda: 95.01).check()
    with pytest.raises(rearchive.RearchiveHardStop):
        rearchive.MemoryGuard(config, lambda: 97.0).check()
