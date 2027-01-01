"""Memory-bounded, versioned archive of projected nflverse play-by-play."""

from __future__ import annotations

import hashlib
import argparse
import json
import math
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb
import requests

PBP_ARCHIVE_SCHEMA_VERSION = "nflverse-pbp-projection-v1"
PBP_RELEASE_TAG = "pbp"
PBP_DOWNLOAD_URL = (
    "https://github.com/nflverse/nflverse-data/releases/download/"
    f"{PBP_RELEASE_TAG}/play_by_play_{{season}}.parquet"
)

PBP_PROJECTION_COLUMNS: tuple[str, ...] = (
    "season",
    "season_type",
    "week",
    "game_id",
    "play_id",
    "game_date",
    "home_team",
    "away_team",
    "posteam",
    "defteam",
    "posteam_type",
    "qtr",
    "quarter_seconds_remaining",
    "half_seconds_remaining",
    "game_seconds_remaining",
    "score_differential",
    "wp",
    "def_wp",
    "home_wp",
    "play_type",
    "epa",
    "success",
    "yards_gained",
    "pass_attempt",
    "rush_attempt",
    "qb_dropback",
    "qb_kneel",
    "qb_spike",
    "qb_scramble",
    "sack",
    "interception",
    "fumble_lost",
    "two_point_attempt",
    "play_deleted",
    "play",
    "penalty",
    "passer_player_id",
    "receiver_player_id",
    "rusher_player_id",
    "passing_yards",
    "receiving_yards",
    "rushing_yards",
    "complete_pass",
    "pass_touchdown",
    "rush_touchdown",
    "qb_epa",
    "cp",
    "cpoe",
    "air_yards",
    "pass_location",
    "yards_after_catch",
)

_VARCHAR_COLUMNS = {
    "season_type",
    "game_id",
    "game_date",
    "home_team",
    "away_team",
    "posteam",
    "defteam",
    "posteam_type",
    "play_type",
    "passer_player_id",
    "receiver_player_id",
    "rusher_player_id",
    "pass_location",
}
_INTEGER_COLUMNS = {"season", "week", "qtr"}
_COLUMN_TYPES = {
    column: (
        "VARCHAR"
        if column in _VARCHAR_COLUMNS
        else "INTEGER"
        if column in _INTEGER_COLUMNS
        else "DOUBLE"
    )
    for column in PBP_PROJECTION_COLUMNS
}
_SOURCE_METADATA_COLUMNS = (
    "source_file_sha256",
    "source_version",
    "retrieved_at_utc",
)
_ALL_ARCHIVE_COLUMNS = PBP_PROJECTION_COLUMNS + _SOURCE_METADATA_COLUMNS


class RequiredPbpSchemaError(ValueError):
    """Raised when a source Parquet file lacks an agreed projected field."""


@dataclass(frozen=True)
class PbpDownload:
    """Completed source download details retained for a resumable import."""

    path: Path
    season: int
    source_file_sha256: str
    source_version: str
    retrieved_at_utc: str
    size_bytes: int


@dataclass(frozen=True)
class PbpArchiveResult:
    """Verified per-season archive result."""

    season: int
    source_file_sha256: str
    source_version: str
    source_row_count: int
    archived_row_count: int
    created: bool
    physical_schema: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class PbpSeasonRunResult:
    """Download, archive, and verified database-size details."""

    archive: PbpArchiveResult
    source_size_bytes: int
    database_size_before_bytes: int
    database_size_after_bytes: int

    @property
    def database_growth_bytes(self) -> int:
        """Return the observed DuckDB file-size increase."""

        return self.database_size_after_bytes - self.database_size_before_bytes


def _utc_timestamp(value: str) -> str:
    """Validate an aware ISO timestamp and normalize it to UTC."""

    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("retrieved_at_utc must include a timezone.")
    return parsed.astimezone(timezone.utc).isoformat()


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> tuple[str, int]:
    """Hash a local source file without reading it all into memory."""

    digest = hashlib.sha256()
    size_bytes = 0
    with path.open("rb") as source:
        while True:
            chunk = source.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
            size_bytes += len(chunk)
    return digest.hexdigest(), size_bytes


def download_pbp_season(
    season: int,
    destination: Path,
    *,
    expected_size_bytes: int | None = None,
    timeout_seconds: float = 60.0,
) -> PbpDownload:
    """Stream one official season file to disk and save resumable metadata.

    This function makes one request to the authorized nflverse release URL.
    It never materializes the compressed file or its decoded table in memory.
    """

    if isinstance(season, bool) or not isinstance(season, int):
        raise TypeError("season must be an integer.")
    if season < 2016 or season > 2026:
        raise ValueError("Only the approved 2016-2026 seasons are supported.")
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive.")

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    metadata_path = destination.with_suffix(destination.suffix + ".json")
    partial_path = destination.with_suffix(destination.suffix + ".part")

    if destination.exists() and metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        digest, size_bytes = sha256_file(destination)
        if (
            digest != metadata.get("source_file_sha256")
            or size_bytes != metadata.get("size_bytes")
            or metadata.get("season") != season
        ):
            raise ValueError("Existing staged PBP file failed hash validation.")
        return PbpDownload(
            path=destination,
            season=season,
            source_file_sha256=digest,
            source_version=str(metadata["source_version"]),
            retrieved_at_utc=_utc_timestamp(
                str(metadata["retrieved_at_utc"])
            ),
            size_bytes=size_bytes,
        )
    if destination.exists():
        raise ValueError(
            "Staged PBP file has no sidecar metadata; refusing to infer "
            "its retrieval timestamp."
        )
    if partial_path.exists():
        raise ValueError(
            f"Incomplete staged download remains at {partial_path}; "
            "preserve it and inspect before retrying."
        )

    url = PBP_DOWNLOAD_URL.format(season=season)
    digest = hashlib.sha256()
    size_bytes = 0
    with requests.get(
        url,
        stream=True,
        timeout=timeout_seconds,
        headers={"User-Agent": "nfl-intelligence-offline-archive"},
    ) as response:
        response.raise_for_status()
        content_length = response.headers.get("Content-Length")
        with partial_path.open("wb") as output:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                output.write(chunk)
                digest.update(chunk)
                size_bytes += len(chunk)
        if content_length is not None and size_bytes != int(content_length):
            raise IOError(
                f"Downloaded {size_bytes} bytes; source reported "
                f"{content_length}."
            )

    if expected_size_bytes is not None and size_bytes != expected_size_bytes:
        raise IOError(
            f"Downloaded {size_bytes} bytes; expected "
            f"{expected_size_bytes}."
        )

    source_hash = digest.hexdigest()
    retrieved_at = datetime.now(timezone.utc).isoformat()
    source_version = (
        f"nflverse-data release {PBP_RELEASE_TAG}:"
        f"play_by_play_{season}.parquet"
    )
    metadata = {
        "season": season,
        "source_version": source_version,
        "source_file_sha256": source_hash,
        "retrieved_at_utc": retrieved_at,
        "size_bytes": size_bytes,
    }

    os.replace(partial_path, destination)
    metadata_temp = metadata_path.with_suffix(metadata_path.suffix + ".part")
    metadata_temp.write_text(
        json.dumps(metadata, sort_keys=True, separators=(",", ":")),
        encoding="utf-8",
    )
    os.replace(metadata_temp, metadata_path)
    return PbpDownload(
        path=destination,
        season=season,
        source_file_sha256=source_hash,
        source_version=source_version,
        retrieved_at_utc=retrieved_at,
        size_bytes=size_bytes,
    )


def _physical_schema(
    connection: Any,
    source_path: Path,
) -> tuple[tuple[str, str], ...]:
    """Inspect Parquet metadata only, before creating or inserting tables."""

    rows = connection.execute(
        "DESCRIBE SELECT * FROM read_parquet(?)",
        [str(source_path)],
    ).fetchall()
    schema = tuple((str(row[0]), str(row[1])) for row in rows)
    available = {name for name, _ in schema}
    missing = set(PBP_PROJECTION_COLUMNS) - available
    if missing:
        raise RequiredPbpSchemaError(
            "Physical PBP schema is missing required columns: "
            f"{sorted(missing)}"
        )

    schema_types = dict(schema)
    for column in _VARCHAR_COLUMNS:
        if "VARCHAR" not in schema_types[column].upper():
            raise RequiredPbpSchemaError(
                f"Physical PBP column {column!r} must be a string."
            )
    for column in set(PBP_PROJECTION_COLUMNS) - _VARCHAR_COLUMNS:
        if not any(
            kind in schema_types[column].upper()
            for kind in ("INT", "UINT", "FLOAT", "DOUBLE", "DECIMAL")
        ):
            raise RequiredPbpSchemaError(
                f"Physical PBP column {column!r} must be numeric."
            )
    return tuple(
        (column, schema_types[column])
        for column in PBP_PROJECTION_COLUMNS
    )


def _create_archive_tables(connection: Any) -> None:
    """Create the versioned raw-projection archive and its manifest."""

    columns_ddl = ",\n".join(
        f'"{column}" {_COLUMN_TYPES[column]}'
        for column in PBP_PROJECTION_COLUMNS
    )
    connection.execute(f"""
        CREATE TABLE IF NOT EXISTS prediction_pbp_archive (
            {columns_ddl},
            source_file_sha256 VARCHAR NOT NULL,
            source_version VARCHAR NOT NULL,
            retrieved_at_utc VARCHAR NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_pbp_archive_manifest (
            season INTEGER NOT NULL,
            source_file_sha256 VARCHAR NOT NULL,
            source_version VARCHAR NOT NULL,
            source_filename VARCHAR NOT NULL,
            retrieved_at_utc VARCHAR NOT NULL,
            source_size_bytes BIGINT NOT NULL,
            source_row_count BIGINT NOT NULL,
            archived_row_count BIGINT NOT NULL,
            archive_schema_version VARCHAR NOT NULL,
            projected_columns_json VARCHAR NOT NULL,
            physical_schema_json VARCHAR NOT NULL,
            completed_at_utc VARCHAR NOT NULL,
            PRIMARY KEY (season, source_file_sha256)
        )
    """)


def _validate_source_rows(
    connection: Any,
    source_path: Path,
    season: int,
) -> int:
    """Check season scope and record identifiers without materializing rows."""

    row_count = int(
        connection.execute(
            "SELECT COUNT(*) FROM read_parquet(?)",
            [str(source_path)],
        ).fetchone()[0]
    )
    if row_count == 0:
        raise ValueError(f"The {season} PBP source file is empty.")

    wrong_seasons = int(
        connection.execute(
            """
            SELECT COUNT(*)
            FROM read_parquet(?)
            WHERE season IS DISTINCT FROM ?
            """,
            [str(source_path), season],
        ).fetchone()[0]
    )
    if wrong_seasons:
        raise ValueError(
            f"The {season} source contains {wrong_seasons} rows from "
            "other or missing seasons."
        )

    invalid_ids = int(
        connection.execute(
            """
            SELECT COUNT(*)
            FROM read_parquet(?)
            WHERE game_id IS NULL
               OR trim(CAST(game_id AS VARCHAR)) = ''
               OR play_id IS NULL
               OR NOT isfinite(CAST(play_id AS DOUBLE))
            """,
            [str(source_path)],
        ).fetchone()[0]
    )
    if invalid_ids:
        raise ValueError(
            f"The {season} source has {invalid_ids} invalid play identifiers."
        )

    duplicate_ids = int(
        connection.execute(
            """
            SELECT COUNT(*)
            FROM (
                SELECT game_id, play_id
                FROM read_parquet(?)
                GROUP BY game_id, play_id
                HAVING COUNT(*) > 1
            )
            """,
            [str(source_path)],
        ).fetchone()[0]
    )
    if duplicate_ids:
        raise ValueError(
            f"The {season} source has {duplicate_ids} duplicate "
            "(game_id, play_id) keys."
        )
    return row_count


def archive_pbp_file(
    source_path: Path,
    season: int,
    *,
    source_version: str,
    retrieved_at_utc: str,
    database_path: Path,
    memory_limit: str = "128MB",
    temp_directory: Path,
) -> PbpArchiveResult:
    """Validate and archive one unfiltered season in bounded week batches.

    The input is retained by the caller until this function returns a verified
    result. Rows are archived exactly as present in the source; feature-time
    kneel, spike, play-validity, and garbage-time rules are not applied here.
    """

    if isinstance(season, bool) or not isinstance(season, int):
        raise TypeError("season must be an integer.")
    if not 2016 <= season <= 2026:
        raise ValueError("Only the approved 2016-2026 seasons are supported.")
    if not source_version.strip():
        raise ValueError("source_version cannot be empty.")
    retrieved_at = _utc_timestamp(retrieved_at_utc)
    source_path = Path(source_path)
    database_path = Path(database_path)
    temp_directory = Path(temp_directory)
    if not source_path.is_file():
        raise FileNotFoundError(source_path)

    source_hash, source_size = sha256_file(source_path)
    temp_directory.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(
        str(database_path),
        config={
            "memory_limit": memory_limit,
            "threads": "1",
            "temp_directory": str(temp_directory),
            "preserve_insertion_order": "false",
        },
    )
    try:
        physical_schema = _physical_schema(connection, source_path)
        source_row_count = _validate_source_rows(
            connection,
            source_path,
            season,
        )

        _create_archive_tables(connection)
        existing = connection.execute(
            """
            SELECT source_row_count, archived_row_count
            FROM prediction_pbp_archive_manifest
            WHERE season = ? AND source_file_sha256 = ?
            """,
            [season, source_hash],
        ).fetchone()
        if existing is not None:
            archived_count = int(
                connection.execute(
                    """
                    SELECT COUNT(*)
                    FROM prediction_pbp_archive
                    WHERE season = ? AND source_file_sha256 = ?
                    """,
                    [season, source_hash],
                ).fetchone()[0]
            )
            if (
                int(existing[0]) != source_row_count
                or int(existing[1]) != archived_count
                or archived_count != source_row_count
            ):
                raise ValueError(
                    "Existing archive manifest and stored rows disagree."
                )
            return PbpArchiveResult(
                season=season,
                source_file_sha256=source_hash,
                source_version=source_version,
                source_row_count=source_row_count,
                archived_row_count=archived_count,
                created=False,
                physical_schema=physical_schema,
            )

        weeks = connection.execute(
            """
            SELECT DISTINCT week
            FROM read_parquet(?)
            ORDER BY week
            """,
            [str(source_path)],
        ).fetchall()
        insert_columns = ", ".join(
            f'"{column}"' for column in _ALL_ARCHIVE_COLUMNS
        )
        select_columns = ", ".join(
            f'"{column}"' for column in PBP_PROJECTION_COLUMNS
        )

        connection.execute("BEGIN TRANSACTION")
        try:
            for (week,) in weeks:
                if week is None:
                    week_filter = "week IS NULL"
                    parameters = [
                        source_hash,
                        source_version,
                        retrieved_at,
                        str(source_path),
                    ]
                else:
                    week_filter = "week = ?"
                    parameters = [
                        source_hash,
                        source_version,
                        retrieved_at,
                        str(source_path),
                        week,
                    ]
                connection.execute(
                    f"""
                    INSERT INTO prediction_pbp_archive ({insert_columns})
                    SELECT {select_columns}, ?, ?, ?
                    FROM read_parquet(?)
                    WHERE {week_filter}
                    """,
                    parameters,
                )

            archived_count = int(
                connection.execute(
                    """
                    SELECT COUNT(*)
                    FROM prediction_pbp_archive
                    WHERE season = ? AND source_file_sha256 = ?
                    """,
                    [season, source_hash],
                ).fetchone()[0]
            )
            if archived_count != source_row_count:
                raise ValueError(
                    f"Archived {archived_count} rows but the source has "
                    f"{source_row_count}."
                )

            connection.execute(
                """
                INSERT INTO prediction_pbp_archive_manifest
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    season,
                    source_hash,
                    source_version,
                    source_path.name,
                    retrieved_at,
                    source_size,
                    source_row_count,
                    archived_count,
                    PBP_ARCHIVE_SCHEMA_VERSION,
                    json.dumps(PBP_PROJECTION_COLUMNS),
                    json.dumps(physical_schema),
                    datetime.now(timezone.utc).isoformat(),
                ],
            )
            connection.execute("COMMIT")
        except Exception:
            connection.execute("ROLLBACK")
            raise

        return PbpArchiveResult(
            season=season,
            source_file_sha256=source_hash,
            source_version=source_version,
            source_row_count=source_row_count,
            archived_row_count=archived_count,
            created=True,
            physical_schema=physical_schema,
        )
    finally:
        connection.close()


def run_pbp_season_archive(
    season: int,
    *,
    expected_size_bytes: int,
    staging_directory: Path,
    database_path: Path,
    temp_directory: Path,
    memory_limit: str = "128MB",
) -> PbpSeasonRunResult:
    """Download, verify, archive, and clean one season's staging files."""

    staging_directory = Path(staging_directory)
    database_path = Path(database_path)
    staging_directory.mkdir(parents=True, exist_ok=True)
    source_path = staging_directory / f"play_by_play_{season}.parquet"
    database_size_before = (
        database_path.stat().st_size if database_path.exists() else 0
    )
    download = download_pbp_season(
        season,
        source_path,
        expected_size_bytes=expected_size_bytes,
    )
    archive = archive_pbp_file(
        source_path,
        season,
        source_version=download.source_version,
        retrieved_at_utc=download.retrieved_at_utc,
        database_path=database_path,
        memory_limit=memory_limit,
        temp_directory=temp_directory,
    )
    file_hash_after, size_after = sha256_file(source_path)
    if (
        file_hash_after != download.source_file_sha256
        or size_after != download.size_bytes
        or archive.source_file_sha256 != download.source_file_sha256
        or archive.archived_row_count != archive.source_row_count
    ):
        raise ValueError(
            "Source hash or row-count verification failed; staged source "
            "files have been preserved."
        )

    with duckdb.connect(str(database_path), read_only=True) as connection:
        manifest = connection.execute(
            """
            SELECT source_row_count, archived_row_count
            FROM prediction_pbp_archive_manifest
            WHERE season = ? AND source_file_sha256 = ?
            """,
            [season, download.source_file_sha256],
        ).fetchone()
        if manifest is None or tuple(map(int, manifest)) != (
            archive.source_row_count,
            archive.archived_row_count,
        ):
            raise ValueError(
                "The committed archive manifest did not match verification."
            )

    metadata_path = source_path.with_suffix(source_path.suffix + ".json")
    source_path.unlink()
    metadata_path.unlink()
    database_size_after = database_path.stat().st_size
    return PbpSeasonRunResult(
        archive=archive,
        source_size_bytes=download.size_bytes,
        database_size_before_bytes=database_size_before,
        database_size_after_bytes=database_size_after,
    )


def is_garbage_time_play(qtr: object, wp: object) -> bool:
    """Apply the agreed pre-play non-Vegas win-probability rule."""

    try:
        quarter = int(qtr)
        probability = float(wp)
    except (TypeError, ValueError):
        return False
    if not math.isfinite(probability):
        return False
    return quarter in {3, 4} and (probability < 0.10 or probability > 0.90)


def feature_filter_version() -> str:
    """Return the version recorded with feature snapshots using this rule."""

    return "q3-q4-wp-outside-0.10-0.90-v1"


def _main() -> None:
    """Run a bounded, single-season archive operation from the command line."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--season", type=int, required=True)
    parser.add_argument("--expected-size-bytes", type=int, required=True)
    parser.add_argument("--memory-limit", default="128MB")
    parser.add_argument(
        "--database",
        type=Path,
        default=Path(__file__).resolve().parent
        / "data"
        / "nfl_intelligence.duckdb",
    )
    parser.add_argument(
        "--staging-directory",
        type=Path,
        default=Path(__file__).resolve().parent
        / "data"
        / "prediction_pbp_staging",
    )
    parser.add_argument(
        "--temp-directory",
        type=Path,
        default=Path(__file__).resolve().parent
        / "data"
        / "prediction_pbp_duckdb_tmp",
    )
    args = parser.parse_args()
    result = run_pbp_season_archive(
        args.season,
        expected_size_bytes=args.expected_size_bytes,
        staging_directory=args.staging_directory,
        database_path=args.database,
        temp_directory=args.temp_directory,
        memory_limit=args.memory_limit,
    )
    print(json.dumps({
        "season": result.archive.season,
        "source_version": result.archive.source_version,
        "source_file_sha256": result.archive.source_file_sha256,
        "source_size_bytes": result.source_size_bytes,
        "source_row_count": result.archive.source_row_count,
        "archived_row_count": result.archive.archived_row_count,
        "created": result.archive.created,
        "database_size_before_bytes": result.database_size_before_bytes,
        "database_size_after_bytes": result.database_size_after_bytes,
        "database_growth_bytes": result.database_growth_bytes,
        "projected_columns": list(PBP_PROJECTION_COLUMNS),
        "physical_schema": list(result.archive.physical_schema),
        "garbage_time_filter_version": feature_filter_version(),
    }, sort_keys=True))


if __name__ == "__main__":
    _main()
