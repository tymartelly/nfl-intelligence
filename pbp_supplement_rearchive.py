"""Task-specific, checkpointed supplemental PBP re-archive.

The settings in config/pbp_supplement_rearchive.json apply only to this
runner. The normal supplemental archive's 60% guard is unchanged.
Committed chunks and their offsets are recorded together; a pause retains
them, while the hard stop removes the incomplete season's rows and progress.
Staged source files and their metadata are never removed by this runner.
"""

from __future__ import annotations

import ctypes
import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import duckdb

import pbp_supplement_archive as sup
from prediction_pbp_archive import (
    _utc_timestamp,
    _validate_source_rows,
    download_pbp_season,
    sha256_file,
)

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config" / "pbp_supplement_rearchive.json"


@dataclass(frozen=True)
class RearchiveConfig:
    ram_ceiling_percent: float
    ram_hard_stop_percent: float
    duckdb_memory_limit: str
    duckdb_threads: int
    chunk_rows: int

    def __post_init__(self) -> None:
        if not (0 < self.ram_ceiling_percent < self.ram_hard_stop_percent <= 100):
            raise ValueError("Invalid memory guard thresholds.")
        if self.duckdb_memory_limit != "64MiB" or self.duckdb_threads != 1:
            raise ValueError("This re-archive requires one thread and 64MiB.")
        if not 1 <= self.chunk_rows <= 2048:
            raise ValueError("Chunk size must be between 1 and 2048 rows.")


def load_config(path: Path = CONFIG_PATH) -> RearchiveConfig:
    with path.open(encoding="utf-8") as file:
        return RearchiveConfig(**json.load(file))


def physical_memory_percent() -> float:
    class Status(ctypes.Structure):
        _fields_ = [
            ("length", ctypes.c_ulong), ("load", ctypes.c_ulong),
            ("total", ctypes.c_ulonglong), ("available", ctypes.c_ulonglong),
            ("total_page", ctypes.c_ulonglong), ("available_page", ctypes.c_ulonglong),
            ("total_virtual", ctypes.c_ulonglong),
            ("available_virtual", ctypes.c_ulonglong),
            ("available_extended", ctypes.c_ulonglong),
        ]

    status = Status()
    status.length = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise ctypes.WinError()
    return 100.0 * (1.0 - status.available / status.total)


class RearchivePaused(RuntimeError):
    """The soft memory ceiling was exceeded; committed chunks are preserved."""


class RearchiveHardStop(RuntimeError):
    """The hard memory limit was reached; the incomplete season was rolled back."""


class MemoryGuard:
    def __init__(self, config: RearchiveConfig, reader: Callable[[], float]):
        self.config = config
        self.reader = reader
        self.peak = 0.0

    def check(self) -> None:
        used = self.reader()
        if not 0 <= used <= 100:
            raise ValueError(f"Invalid memory reading: {used}")
        self.peak = max(self.peak, used)
        if used >= self.config.ram_hard_stop_percent:
            raise RearchiveHardStop(f"RAM {used:.2f}% reached the hard stop.")
        if used > self.config.ram_ceiling_percent:
            raise RearchivePaused(f"RAM {used:.2f}% exceeded the ceiling.")


def _rollback_partial(connection: Any, season: int, source_hash: str) -> None:
    connection.execute("BEGIN TRANSACTION")
    try:
        connection.execute(
            "DELETE FROM prediction_pbp_supplement "
            "WHERE season = ? AND source_file_sha256 = ?", [season, source_hash]
        )
        connection.execute(
            "DELETE FROM prediction_pbp_supplement_rearchive_progress "
            "WHERE season = ? AND source_file_sha256 = ?", [season, source_hash]
        )
        connection.execute("COMMIT")
    except Exception:
        connection.execute("ROLLBACK")
        raise
    connection.execute("CHECKPOINT")


def _rollback_saved_partial(
    database_path: Path, temp_directory: Path, config: RearchiveConfig, season: int
) -> None:
    if not database_path.exists():
        return
    with duckdb.connect(str(database_path), config={
        "memory_limit": config.duckdb_memory_limit,
        "threads": str(config.duckdb_threads),
        "temp_directory": str(temp_directory),
    }) as connection:
        tables = {row[0] for row in connection.execute(
            "SELECT table_name FROM information_schema.tables"
        ).fetchall()}
        if "prediction_pbp_supplement_rearchive_progress" not in tables:
            return
        progress = connection.execute(
            "SELECT source_file_sha256 FROM prediction_pbp_supplement_rearchive_progress "
            "WHERE season = ?", [season],
        ).fetchone()
        if progress is not None:
            _rollback_partial(connection, season, progress[0])


def _completed_season(
    database_path: Path, staging_directory: Path, config: RearchiveConfig, season: int
) -> bool:
    if not database_path.exists():
        return False
    with duckdb.connect(str(database_path), read_only=True, config={
        "memory_limit": config.duckdb_memory_limit, "threads": str(config.duckdb_threads),
    }) as connection:
        tables = {row[0] for row in connection.execute(
            "SELECT table_name FROM information_schema.tables"
        ).fetchall()}
        if "prediction_pbp_supplement_manifest" not in tables:
            return False
        entries = connection.execute(
            "SELECT source_file_sha256, source_row_count, archived_row_count "
            "FROM prediction_pbp_supplement_manifest WHERE season = ?", [season],
        ).fetchall()
        for digest, expected, archived in entries:
            actual = connection.execute(
                "SELECT COUNT(*) FROM prediction_pbp_supplement "
                "WHERE season = ? AND source_file_sha256 = ?", [season, digest]
            ).fetchone()[0]
            if expected != archived or actual != expected:
                raise ValueError(f"Season {season} manifest and stored rows disagree.")
            staged = staging_directory / f"play_by_play_{season}.parquet"
            if staged.exists() and sha256_file(staged)[0] != digest:
                raise ValueError(f"Season {season} staged source hash disagrees.")
        return bool(entries)


def archive_file(
    source_path: Path,
    season: int,
    source_version: str,
    retrieved_at_utc: str,
    expected_hash: str,
    expected_size: int,
    database_path: Path,
    temp_directory: Path,
    config: RearchiveConfig,
    guard: MemoryGuard,
) -> sup.SupplementResult:
    """Verify a source and commit each bounded chunk together with its offset."""
    if season not in sup.SEASONS:
        raise ValueError("Only the approved 2016-2026 seasons are supported.")
    retrieved_at = _utc_timestamp(retrieved_at_utc)
    digest, size = sha256_file(source_path)
    if (digest, size) != (expected_hash, expected_size):
        raise ValueError("Staged source hash or size does not match its metadata.")
    guard.check()
    temp_directory.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(database_path), config={
        "memory_limit": config.duckdb_memory_limit,
        "threads": str(config.duckdb_threads),
        "temp_directory": str(temp_directory),
        "preserve_insertion_order": "false",
    })
    progress_ready = False
    try:
        schema = sup.verify_physical_schema(connection, source_path)
        columns = tuple(name for name, _ in schema)
        row_count = _validate_source_rows(connection, source_path, season)
        guard.check()
        sup._create_tables(
            connection, sup.REQUIRED_SUPPLEMENT_COLUMNS + sup.OPTIONAL_SUPPLEMENT_COLUMNS
        )
        connection.execute("""
            CREATE TABLE IF NOT EXISTS prediction_pbp_supplement_rearchive_progress (
                season INTEGER PRIMARY KEY,
                source_file_sha256 VARCHAR NOT NULL,
                next_row BIGINT NOT NULL
            )
        """)
        progress_ready = True
        existing = connection.execute(
            "SELECT source_file_sha256, archived_row_count "
            "FROM prediction_pbp_supplement_manifest WHERE season = ?", [season]
        ).fetchall()
        if existing:
            if len(existing) != 1 or existing[0] != (digest, row_count):
                raise ValueError("Completed season does not match the staged source.")
            actual = connection.execute(
                "SELECT COUNT(*) FROM prediction_pbp_supplement "
                "WHERE season = ? AND source_file_sha256 = ?", [season, digest]
            ).fetchone()[0]
            if actual != row_count:
                raise ValueError("Completed manifest and stored rows disagree.")
            return sup.SupplementResult(season, digest, row_count, actual, columns, False)
        progress = connection.execute(
            "SELECT source_file_sha256, next_row "
            "FROM prediction_pbp_supplement_rearchive_progress WHERE season = ?",
            [season],
        ).fetchone()
        stored = connection.execute(
            "SELECT source_file_sha256, COUNT(*) FROM prediction_pbp_supplement "
            "WHERE season = ? GROUP BY source_file_sha256", [season]
        ).fetchall()
        if progress is None:
            if stored:
                raise ValueError("Untracked partial season; refusing to overwrite it.")
            offset = 0
        else:
            if progress[0] != digest or not 0 <= progress[1] <= row_count:
                raise ValueError("Partial season does not match the staged source.")
            offset = int(progress[1])
            if stored != ([(digest, offset)] if offset else []):
                raise ValueError("Partial season progress and stored rows disagree.")
        select_cols = ", ".join(f'"{c}"' for c in columns)
        while offset < row_count:
            guard.check()
            next_row = min(offset + config.chunk_rows, row_count)
            connection.execute("BEGIN TRANSACTION")
            try:
                connection.execute(f"""
                    INSERT INTO prediction_pbp_supplement
                        (season, game_id, play_id, {select_cols}, source_file_sha256)
                    SELECT season, game_id, CAST(play_id AS DOUBLE), {select_cols}, ?
                    FROM read_parquet(?, file_row_number = true)
                    WHERE file_row_number >= ? AND file_row_number < ?
                """, [digest, str(source_path), offset, next_row])
                connection.execute("""
                    INSERT INTO prediction_pbp_supplement_rearchive_progress
                    VALUES (?, ?, ?)
                    ON CONFLICT (season) DO UPDATE SET
                        source_file_sha256 = excluded.source_file_sha256,
                        next_row = excluded.next_row
                """, [season, digest, next_row])
                connection.execute("COMMIT")
            except Exception:
                connection.execute("ROLLBACK")
                raise
            connection.execute("CHECKPOINT")
            offset = next_row
            guard.check()
        archived = int(connection.execute(
            "SELECT COUNT(*) FROM prediction_pbp_supplement "
            "WHERE season = ? AND source_file_sha256 = ?", [season, digest]
        ).fetchone()[0])
        if archived != row_count:
            raise ValueError(f"Archived {archived} rows but the source has {row_count}.")
        guard.check()
        connection.execute("BEGIN TRANSACTION")
        try:
            connection.execute(
                "INSERT INTO prediction_pbp_supplement_manifest "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [season, digest, source_version, retrieved_at, size, row_count,
                 archived, json.dumps(columns), json.dumps(schema),
                 sup.SUPPLEMENT_SCHEMA_VERSION, datetime.now(timezone.utc).isoformat()],
            )
            connection.execute(
                "DELETE FROM prediction_pbp_supplement_rearchive_progress WHERE season = ?",
                [season],
            )
            connection.execute("COMMIT")
        except Exception:
            connection.execute("ROLLBACK")
            raise
        connection.execute("CHECKPOINT")
        return sup.SupplementResult(season, digest, row_count, archived, columns, True)
    except RearchiveHardStop:
        if progress_ready:
            _rollback_partial(connection, season, digest)
        raise
    finally:
        connection.close()


def run_season(
    season: int, database_path: Path, staging_directory: Path, temp_directory: Path,
    config: RearchiveConfig, reader: Callable[[], float] = physical_memory_percent,
) -> dict[str, Any]:
    guard = MemoryGuard(config, reader)
    started = time.monotonic()
    try:
        guard.check()
        if _completed_season(database_path, staging_directory, config, season):
            return {"season": season, "already_completed": True,
                    "peak_sampled_ram_percent": guard.peak}
        guard.check()
        download = download_pbp_season(
            season, staging_directory / f"play_by_play_{season}.parquet"
        )
        guard.check()
        result = archive_file(
            download.path, season, download.source_version, download.retrieved_at_utc,
            download.source_file_sha256, download.size_bytes, database_path, temp_directory,
            config, guard,
        )
    except RearchiveHardStop as exc:
        _rollback_saved_partial(database_path, temp_directory, config, season)
        raise RearchiveHardStop(
            f"{exc} Incomplete season rolled back; peak sampled RAM {guard.peak:.2f}%."
        ) from exc
    except RearchivePaused as exc:
        raise RearchivePaused(
            f"{exc} Progress retained; peak sampled RAM {guard.peak:.2f}%."
        ) from exc
    elapsed = time.monotonic() - started
    return {
        "season": season, "rows": result.archived_row_count, "sha256": result.source_file_sha256,
        "elapsed_seconds": elapsed, "rows_per_second": result.archived_row_count / elapsed,
        "peak_sampled_ram_percent": guard.peak,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--season", type=int, required=True)
    args = parser.parse_args()
    data = ROOT / "data"
    print(json.dumps(run_season(
        args.season, data / "nfl_intelligence.duckdb",
        data / "prediction_pbp_staging", data / "prediction_pbp_duckdb_tmp",
        load_config(),
    ), sort_keys=True))
