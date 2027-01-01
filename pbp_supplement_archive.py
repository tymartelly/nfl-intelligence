"""Resumable, idempotent archive of supplemental nflverse play-by-play columns.

The frozen ``prediction_pbp_archive`` is left untouched so forecast data
versions do not change. The extra raw columns are stored, unfiltered, in
``prediction_pbp_supplement`` keyed by ``(season, game_id, play_id)`` with its
own manifest. One season is processed per call, one request per season.
"""

from __future__ import annotations

import argparse
import ctypes
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

from prediction_pbp_archive import (
    _utc_timestamp,
    _validate_source_rows,
    download_pbp_season,
    sha256_file,
)

SUPPLEMENT_SCHEMA_VERSION = "nflverse-pbp-supplement-v1"
SEASONS: tuple[int, ...] = tuple(range(2016, 2027))
REQUIRED_SUPPLEMENT_COLUMNS: tuple[str, ...] = (
    "down", "ydstogo", "yardline_100", "goal_to_go", "qb_hit", "shotgun",
    "no_huddle",
)
OPTIONAL_SUPPLEMENT_COLUMNS: tuple[str, ...] = ("xpass", "pass_oe")
RAM_CEILING_PERCENT = 60.0
_NUMERIC = ("INT", "FLOAT", "DOUBLE", "DECIMAL")


class SupplementSchemaError(ValueError):
    """Raised when a required supplemental source field is absent or invalid."""


class MemoryCeilingError(RuntimeError):
    """Raised when system memory use is at or above the ceiling."""


def memory_used_percent() -> float:
    """Return system physical-memory load (Windows, no extra dependency)."""

    class _Status(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    status = _Status()
    status.dwLength = ctypes.sizeof(_Status)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return float(status.dwMemoryLoad)


def check_memory(
    ceiling: float = RAM_CEILING_PERCENT,
    reader=memory_used_percent,
) -> float:
    """Raise ``MemoryCeilingError`` when memory use is >= ``ceiling`` percent."""

    used = reader()
    if used >= ceiling:
        raise MemoryCeilingError(
            f"Memory use {used:.0f}% is at or above the {ceiling:.0f}% ceiling."
        )
    return used


@dataclass(frozen=True)
class SupplementResult:
    """Outcome of archiving one season."""

    season: int
    source_file_sha256: str
    source_row_count: int
    archived_row_count: int
    columns: tuple[str, ...]
    created: bool


def _create_tables(connection: Any, columns: tuple[str, ...]) -> None:
    ddl = ",\n".join(f'"{c}" DOUBLE' for c in columns)
    connection.execute(f"""
        CREATE TABLE IF NOT EXISTS prediction_pbp_supplement (
            season INTEGER NOT NULL, game_id VARCHAR NOT NULL,
            play_id DOUBLE NOT NULL,
            {ddl},
            source_file_sha256 VARCHAR NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_pbp_supplement_manifest (
            season INTEGER NOT NULL, source_file_sha256 VARCHAR NOT NULL,
            source_version VARCHAR NOT NULL, retrieved_at_utc VARCHAR NOT NULL,
            source_size_bytes BIGINT NOT NULL, source_row_count BIGINT NOT NULL,
            archived_row_count BIGINT NOT NULL, columns_json VARCHAR NOT NULL,
            physical_schema_json VARCHAR NOT NULL,
            schema_version VARCHAR NOT NULL, completed_at_utc VARCHAR NOT NULL,
            PRIMARY KEY (season, source_file_sha256)
        )
    """)


def verify_physical_schema(
    connection: Any, source_path: Path
) -> tuple[tuple[str, str], ...]:
    """Check required fields exist and are numeric before any insert."""

    rows = connection.execute(
        "DESCRIBE SELECT * FROM read_parquet(?)", [str(source_path)]
    ).fetchall()
    types = {str(r[0]): str(r[1]).upper() for r in rows}
    missing = [c for c in REQUIRED_SUPPLEMENT_COLUMNS if c not in types]
    if missing:
        raise SupplementSchemaError(
            f"Required supplemental columns are absent: {missing}"
        )
    present = REQUIRED_SUPPLEMENT_COLUMNS + tuple(
        c for c in OPTIONAL_SUPPLEMENT_COLUMNS if c in types
    )
    bad = [c for c in present if not any(k in types[c] for k in _NUMERIC)]
    if bad:
        raise SupplementSchemaError(f"Columns must be numeric: {bad}")
    for key in ("season", "game_id", "play_id"):
        if key not in types:
            raise SupplementSchemaError(f"Key column {key!r} is absent.")
    return tuple((c, types[c]) for c in present)


def archive_supplement_file(
    source_path: Path,
    season: int,
    *,
    source_version: str,
    retrieved_at_utc: str,
    database_path: Path,
    temp_directory: Path,
    memory_limit: str = "256MB",
) -> SupplementResult:
    """Verify then insert one season's supplemental columns, unfiltered."""

    if season not in SEASONS:
        raise ValueError("Only the approved 2016-2026 seasons are supported.")
    retrieved_at = _utc_timestamp(retrieved_at_utc)
    source_path = Path(source_path)
    source_hash, source_size = sha256_file(source_path)
    Path(temp_directory).mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(
        str(database_path),
        config={
            "memory_limit": memory_limit, "threads": "1",
            "temp_directory": str(temp_directory),
            "preserve_insertion_order": "false",
        },
    )
    try:
        schema = verify_physical_schema(connection, source_path)
        columns = tuple(name for name, _ in schema)
        row_count = _validate_source_rows(connection, source_path, season)
        _create_tables(
            connection, REQUIRED_SUPPLEMENT_COLUMNS + OPTIONAL_SUPPLEMENT_COLUMNS
        )
        existing = connection.execute(
            "SELECT archived_row_count FROM prediction_pbp_supplement_manifest "
            "WHERE season = ? AND source_file_sha256 = ?",
            [season, source_hash],
        ).fetchone()
        if existing is not None:
            return SupplementResult(
                season, source_hash, row_count, int(existing[0]), columns, False
            )
        table_columns = {
            r[0] for r in connection.execute(
                "DESCRIBE prediction_pbp_supplement"
            ).fetchall()
        }
        absent = [c for c in columns if c not in table_columns]
        if absent:
            raise SupplementSchemaError(
                f"Supplement table lacks columns {absent}; seasons must share "
                "one column set."
            )
        select_cols = ", ".join(f'"{c}"' for c in columns)
        connection.execute("BEGIN TRANSACTION")
        try:
            connection.execute(
                "DELETE FROM prediction_pbp_supplement "
                "WHERE season = ? AND source_file_sha256 = ?",
                [season, source_hash],
            )
            connection.execute(
                f"""
                INSERT INTO prediction_pbp_supplement
                    (season, game_id, play_id, {select_cols}, source_file_sha256)
                SELECT season, game_id, CAST(play_id AS DOUBLE), {select_cols}, ?
                FROM read_parquet(?)
                """,
                [source_hash, str(source_path)],
            )
            archived = int(connection.execute(
                "SELECT COUNT(*) FROM prediction_pbp_supplement "
                "WHERE season = ? AND source_file_sha256 = ?",
                [season, source_hash],
            ).fetchone()[0])
            if archived != row_count:
                raise ValueError(
                    f"Archived {archived} rows but the source has {row_count}."
                )
            connection.execute(
                "INSERT INTO prediction_pbp_supplement_manifest "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    season, source_hash, source_version, retrieved_at,
                    source_size, row_count, archived, json.dumps(columns),
                    json.dumps(schema), SUPPLEMENT_SCHEMA_VERSION,
                    datetime.now(timezone.utc).isoformat(),
                ],
            )
            connection.execute("COMMIT")
        except Exception:
            connection.execute("ROLLBACK")
            raise
        return SupplementResult(
            season, source_hash, row_count, archived, columns, True
        )
    finally:
        connection.close()


def season_already_archived(database_path: Path, season: int) -> bool:
    """True when the season has a completed manifest row (no request needed)."""

    if not Path(database_path).exists():
        return False
    with duckdb.connect(str(database_path), read_only=True) as connection:
        tables = {r[0] for r in connection.execute(
            "SELECT table_name FROM information_schema.tables"
        ).fetchall()}
        if "prediction_pbp_supplement_manifest" not in tables:
            return False
        return connection.execute(
            "SELECT COUNT(*) FROM prediction_pbp_supplement_manifest "
            "WHERE season = ?", [season],
        ).fetchone()[0] > 0


def run_season(
    season: int,
    *,
    staging_directory: Path,
    database_path: Path,
    temp_directory: Path,
    ceiling: float = RAM_CEILING_PERCENT,
    memory_reader=memory_used_percent,
    downloader=download_pbp_season,
) -> SupplementResult | None:
    """Archive one season; return ``None`` when already archived (no request)."""

    if season_already_archived(database_path, season):
        return None
    check_memory(ceiling, memory_reader)
    staging_directory = Path(staging_directory)
    source_path = staging_directory / f"play_by_play_{season}.parquet"
    download = downloader(season, source_path)
    check_memory(ceiling, memory_reader)
    result = archive_supplement_file(
        source_path, season,
        source_version=download.source_version,
        retrieved_at_utc=download.retrieved_at_utc,
        database_path=database_path, temp_directory=temp_directory,
    )
    digest, size = sha256_file(source_path)
    if digest != download.source_file_sha256 or size != download.size_bytes:
        raise ValueError("Staged file changed during archiving; preserved.")
    # Staged files are removed only after verified insertion.
    source_path.unlink()
    source_path.with_suffix(source_path.suffix + ".json").unlink(missing_ok=True)
    return result


def _main() -> None:
    root = Path(__file__).resolve().parent / "data"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--season", type=int, required=True)
    parser.add_argument("--database", type=Path,
                        default=root / "nfl_intelligence.duckdb")
    parser.add_argument("--staging-directory", type=Path,
                        default=root / "prediction_pbp_staging")
    parser.add_argument("--temp-directory", type=Path,
                        default=root / "prediction_pbp_duckdb_tmp")
    args = parser.parse_args()
    result = run_season(
        args.season, staging_directory=args.staging_directory,
        database_path=args.database, temp_directory=args.temp_directory,
    )
    print(json.dumps(
        {"season": args.season, "skipped_already_archived": result is None}
        if result is None else {
            "season": result.season, "created": result.created,
            "source_file_sha256": result.source_file_sha256,
            "source_row_count": result.source_row_count,
            "archived_row_count": result.archived_row_count,
            "columns": list(result.columns),
        }, sort_keys=True))


if __name__ == "__main__":
    _main()
