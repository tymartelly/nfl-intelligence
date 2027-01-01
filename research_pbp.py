"""Filtered play loader for the Research Tools, read from the local PBP archive.

Every team and player research metric starts from :func:`load_filtered_plays`,
which applies the one shared scrimmage-play and garbage-time predicates used by
the prediction feature pipeline. Nothing here touches the network, and no
Vegas-derived column (``vegas_wp``, spreads, totals, moneylines) is selected.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

import database
from prediction_features import _feature_play_base_sql, _garbage_time_keep_sql
from prediction_pbp_archive import feature_filter_version

SOURCE_NAME = "nflverse play-by-play (local DuckDB archive)"

REQUIRED_COLUMNS: tuple[str, ...] = (
    "season", "week", "game_id", "posteam", "defteam", "qtr", "wp",
    "play_type", "epa", "success", "yards_gained", "qb_dropback",
    "qb_scramble", "sack", "interception", "fumble_lost", "pass_attempt",
    "rush_attempt", "passer_player_id", "receiver_player_id",
    "rusher_player_id", "passing_yards", "receiving_yards", "rushing_yards",
    "complete_pass", "cpoe", "air_yards", "pass_location",
    "game_seconds_remaining", "score_differential",
)
# Needed for PROE and the QB-hit pressure proxy; stored in the supplemental
# archive (pbp_supplement_archive.py), not in the frozen projection.
OPTIONAL_COLUMNS: tuple[str, ...] = (
    "down", "ydstogo", "qb_hit", "yardline_100", "goal_to_go", "shotgun",
    "no_huddle", "xpass", "pass_oe",
)


@dataclass(frozen=True)
class SourceInfo:
    """Provenance shown beside every research number."""

    source: str
    season: int
    data_version: str
    source_version: str
    retrieved_at_utc: str
    filter_version: str


@dataclass(frozen=True)
class FilterDiagnostics:
    """Play counts around the shared garbage-time filter."""

    base_plays: int
    garbage_time_excluded: int
    null_wp_kept: int


@dataclass(frozen=True)
class FilteredPlays:
    """Filtered plays for one season with filter counts and provenance."""

    plays: pd.DataFrame
    diagnostics: FilterDiagnostics
    source: SourceInfo
    missing_optional_columns: tuple[str, ...]
    supplement_data_version: str | None = None


def _supplement_info(
    connection: Any, season: int
) -> tuple[str, tuple[str, ...]] | None:
    """Latest supplemental-archive hash and columns for ``season``, if any."""

    tables = {str(r[0]) for r in connection.execute(
        "SELECT table_name FROM information_schema.tables"
    ).fetchall()}
    if "prediction_pbp_supplement_manifest" not in tables:
        return None
    row = connection.execute("""
        SELECT source_file_sha256, columns_json
        FROM prediction_pbp_supplement_manifest
        WHERE season = ?
        ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC
        LIMIT 1
    """, [season]).fetchone()
    if row is None:
        return None
    return str(row[0]), tuple(json.loads(row[1]))


def _archive_columns(connection: Any) -> set[str]:
    rows = connection.execute("""
        SELECT column_name FROM information_schema.columns
        WHERE table_name = 'prediction_pbp_archive'
    """).fetchall()
    return {str(row[0]) for row in rows}


def get_source_info(connection: Any, season: int) -> SourceInfo:
    """Return the latest archived source version for ``season``."""

    row = connection.execute("""
        SELECT source_file_sha256, source_version, retrieved_at_utc
        FROM prediction_pbp_archive_manifest
        WHERE season = ?
        ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC
        LIMIT 1
    """, [season]).fetchone()
    if row is None:
        raise LookupError(f"No archived play-by-play exists for {season}.")
    return SourceInfo(
        source=SOURCE_NAME,
        season=int(season),
        data_version=str(row[0])[:12],
        source_version=str(row[1]),
        retrieved_at_utc=str(row[2]),
        filter_version=feature_filter_version(),
    )


def load_filtered_plays(
    season: int,
    *,
    columns: tuple[str, ...] | None = None,
    database_path: str | Path | None = None,
) -> FilteredPlays:
    """Load one season's completed regular-season scrimmage plays.

    Applies the shared kneel/spike/two-point/deleted-play predicate and the
    shared garbage-time rule (Q3-Q4 with win probability outside 0.10-0.90;
    overtime kept; null win probability kept and counted). Only the latest
    archived source version for the season is read, and only needed columns.
    """

    if database_path is None and int(season) == 2026:
        database_path = database.CURRENT_DB_PATH

    connection_context = (
        database.get_read_connection()
        if database_path is None
        else duckdb.connect(str(database_path), read_only=True)
    )
    with connection_context as connection:
        info = get_source_info(connection, season)
        available = _archive_columns(connection)
        missing_required = [c for c in REQUIRED_COLUMNS if c not in available]
        if missing_required:
            raise ValueError(
                f"Archive is missing required columns: {missing_required}"
            )
        wanted = columns or (REQUIRED_COLUMNS + OPTIONAL_COLUMNS)
        wanted = tuple(dict.fromkeys(("qtr", "wp", "play_type") + tuple(wanted)))
        supplement = _supplement_info(connection, season)
        supp_columns = set(supplement[1]) if supplement else set()
        selected = [
            c for c in wanted if c in available or c in supp_columns
        ]
        missing_optional = tuple(
            c for c in OPTIONAL_COLUMNS
            if c not in available and c not in supp_columns
        )
        select_list = ", ".join(
            f"p.{c}" if c in available else f"x.{c}" for c in selected
        )
        supplement_join = ""
        if supplement:
            supplement_join = f"""
                LEFT JOIN prediction_pbp_supplement x
                  ON x.season = p.season AND x.game_id = p.game_id
                 AND x.play_id = p.play_id
                 AND x.source_file_sha256 = '{supplement[0]}'"""
        base_cte = f"""
            WITH base AS (
                SELECT {select_list},
                       p.qb_kneel, p.qb_spike, p.two_point_attempt,
                       p.play_deleted, p.play
                FROM prediction_pbp_archive p{supplement_join}
                JOIN schedules s
                  ON s.season = p.season AND s.game_id = p.game_id
                WHERE p.season = ?
                  AND p.season_type = 'REG'
                  AND p.source_file_sha256 = (
                      SELECT source_file_sha256
                      FROM prediction_pbp_archive_manifest
                      WHERE season = ?
                      ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC
                      LIMIT 1
                  )
                  AND s.game_type = 'REG'
                  AND s.home_score IS NOT NULL
                  AND s.away_score IS NOT NULL
                  AND p.posteam IS NOT NULL AND TRIM(p.posteam) <> ''
                  AND p.defteam IS NOT NULL AND TRIM(p.defteam) <> ''
            ),
            valid AS (
                SELECT * FROM base
                WHERE {_feature_play_base_sql()}
            )
        """
        counts = connection.execute(f"""
            {base_cte}
            SELECT
                COUNT(*),
                COUNT(*) FILTER (WHERE NOT ({_garbage_time_keep_sql()})),
                COUNT(*) FILTER (
                    WHERE ({_garbage_time_keep_sql()}) AND wp IS NULL
                )
            FROM valid
        """, [season, season]).fetchone()
        frame = connection.execute(f"""
            {base_cte}
            SELECT {", ".join(selected)} FROM valid
            WHERE {_garbage_time_keep_sql()}
        """, [season, season]).df()

    return FilteredPlays(
        plays=frame,
        diagnostics=FilterDiagnostics(
            base_plays=int(counts[0]),
            garbage_time_excluded=int(counts[1]),
            null_wp_kept=int(counts[2]),
        ),
        source=info,
        missing_optional_columns=missing_optional,
        supplement_data_version=supplement[0][:12] if supplement else None,
    )
