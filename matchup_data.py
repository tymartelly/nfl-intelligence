"""Swappable, cached data providers for 2026 matchup research."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Protocol

import nflreadpy as nfl
import pandas as pd
import polars as pl
import streamlit as st

from data_freshness import (
    get_dataset_freshness,
    record_dataset_freshness,
)
from database import DB_PATH, get_connection
from database import get_read_connection
from dataset_registry import record_dataset_observation
from efficiency_provider import load_historical_plays
from matchup_calculations import (
    build_matchup_efficiency_data,
    build_team_rankings,
    filter_2026_completed_records,
)
from team_aliases import normalize_team, normalized_team_sql

_INJURY_REQUIRED_COLUMNS = {
    "season",
    "season_type",
    "game_type",
    "team",
    "week",
    "gsis_id",
    "position",
    "full_name",
    "report_primary_injury",
    "report_status",
    "practice_status",
}
_DEPTH_REQUIRED_COLUMNS = {
    "dt",
    "team",
    "gsis_id",
    "player_name",
    "pos_abb",
    "pos_rank",
}


@dataclass(frozen=True)
class MatchupSnapshot:
    """Verified data for one selected 2026 matchup and its prior games."""

    game: dict[str, Any]
    teams: pd.DataFrame
    schedule_history: pd.DataFrame
    team_stats: pd.DataFrame
    player_stats: pd.DataFrame
    plays: pl.DataFrame
    injuries: pd.DataFrame
    depth_chart: pd.DataFrame
    retrieval_timestamps: dict[str, str | None]
    source_errors: dict[str, str]
    rankings: pd.DataFrame
    efficiency_data: dict[str, Any]


class MatchupDataProvider(Protocol):
    """Interface implemented by replaceable matchup data sources."""

    def load_matchup(self, game_id: str) -> MatchupSnapshot:
        """Return source-validated data for a 2026 game identifier."""
        ...


def _utc_timestamp() -> str:
    """Return the actual local retrieval time in UTC."""

    return datetime.now(timezone.utc).isoformat()


def _cache_token() -> str:
    """Invalidate local query results after source tables are synchronized."""

    with get_read_connection() as connection:
        rows = connection.execute("""
            SELECT table_name, CAST(updated_at AS VARCHAR)
            FROM data_registry
            WHERE table_name IN (
                'schedules', 'team_stats', 'player_stats', 'teams'
            )
            ORDER BY table_name
        """).fetchall()
    return f"{DB_PATH}|{rows!r}"


def _load_selected_game(game_id: str) -> dict[str, Any]:
    """Read one regular-season schedule record and reject invalid IDs."""

    if not isinstance(game_id, str) or not game_id.strip():
        raise ValueError("A valid selected game ID is required.")
    with get_read_connection() as connection:
        result = connection.execute("""
            SELECT *
            FROM schedules
            WHERE game_id = ?
              AND season = 2026
              AND game_type = 'REG'
            LIMIT 2
        """, [game_id]).df()
    if len(result) != 1:
        raise ValueError(
            "The selected game is not a unique 2026 regular-season schedule record."
        )
    return result.iloc[0].to_dict()


@st.cache_data(ttl=900, show_spinner=False)
def _load_local_records(
    cache_token: str,
    before_week: int,
) -> tuple[
    pd.DataFrame,
    pd.DataFrame,
    pd.DataFrame,
    pd.DataFrame,
    dict[str, str | None],
]:
    """Read completed 2026 team/player records strictly before a game week."""

    del cache_token
    with get_read_connection() as connection:
        schedule = connection.execute("""
            SELECT
                game_id, season, week, gameday, weekday, gametime,
                away_team, home_team, away_score, home_score,
                away_qb_id, away_qb_name, home_qb_id, home_qb_name,
                spread_line, total_line
            FROM schedules
            WHERE season = 2026
              AND game_type = 'REG'
              AND week < ?
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
            ORDER BY week, game_id
        """, [before_week]).df()

        team_stats = connection.execute(f"""
            SELECT ts.*
            FROM team_stats ts
            JOIN schedules s ON s.game_id = ts.game_id
            WHERE ts.season = 2026
              AND ts.season_type = 'REG'
              AND ts.week < ?
              AND s.season = 2026
              AND s.game_type = 'REG'
              AND s.week < ?
              AND s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
              AND {normalized_team_sql("ts.team")}
                  IN (
                      {normalized_team_sql("s.home_team")},
                      {normalized_team_sql("s.away_team")}
                  )
        """, [before_week, before_week]).df()

        player_stats = connection.execute(f"""
            SELECT ps.*
            FROM player_stats ps
            JOIN schedules s ON s.game_id = ps.game_id
            WHERE ps.season = 2026
              AND ps.season_type = 'REG'
              AND ps.week < ?
              AND s.season = 2026
              AND s.game_type = 'REG'
              AND s.week < ?
              AND s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
              AND ps.player_id IS NOT NULL
              AND {normalized_team_sql("ps.team")}
                  IN (
                      {normalized_team_sql("s.home_team")},
                      {normalized_team_sql("s.away_team")}
                  )
        """, [before_week, before_week]).df()

        teams = connection.execute("""
            SELECT
                team_abbr, team_name, team_nick,
                team_color, team_color2,
                team_logo_espn, team_logo_wikipedia
            FROM teams
            ORDER BY team_abbr
        """).df()
        registry_rows = connection.execute("""
            SELECT table_name, CAST(updated_at AS VARCHAR)
            FROM data_registry
            WHERE table_name IN (
                'schedules', 'team_stats', 'player_stats', 'teams'
            )
        """).fetchall()

    teams["source_team_abbr"] = teams["team_abbr"].astype(str)
    teams["team_abbr"] = teams["team_abbr"].map(normalize_team)
    teams["_canonical_row"] = (
        teams["source_team_abbr"] == teams["team_abbr"]
    )
    teams = (
        teams.sort_values(
            ["_canonical_row", "source_team_abbr"],
            ascending=[False, True],
            kind="stable",
        )
        .drop_duplicates("team_abbr", keep="first")
        .drop(columns=["source_team_abbr", "_canonical_row"])
        .reset_index(drop=True)
    )
    timestamps = {
        str(table_name): str(updated_at) if updated_at is not None else None
        for table_name, updated_at in registry_rows
    }
    return schedule, team_stats, player_stats, teams, timestamps


@st.cache_data(ttl=900, max_entries=1, show_spinner=False)
def _load_pregame_plays_cached(
    cache_token: str,
    before_week: int,
    completed_game_ids: tuple[str, ...],
) -> pl.DataFrame:
    """Cache one narrow, completed-game PBP window for the selected week."""

    del cache_token
    return filter_2026_completed_records(
        load_historical_plays(2026),
        completed_game_ids=completed_game_ids,
        before_week=before_week,
    )


@st.cache_data(ttl=900, max_entries=18, show_spinner=False)
def _load_processed_matchup_tables(
    cache_token: str,
    before_week: int,
    completed_game_ids: tuple[str, ...],
    team_list: tuple[str, ...],
    away_team: str,
    home_team: str,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Cache compact rankings and comparisons for a pre-game data window."""

    schedule, team_stats, _, _, _ = _load_local_records(
        cache_token,
        before_week,
    )
    plays = _load_pregame_plays_cached(
        cache_token,
        before_week,
        completed_game_ids,
    )
    rankings = build_team_rankings(
        team_stats,
        plays,
        team_list,
    )
    efficiency_data = build_matchup_efficiency_data(
        plays,
        team_list,
        away_team,
        home_team,
        before_week,
    )
    return rankings, efficiency_data


@st.cache_data(ttl=3600, show_spinner=False)
def _load_2026_injuries() -> tuple[pd.DataFrame, str]:
    """Load and validate nflreadpy 2026 regular-season injury reports."""

    source = nfl.load_injuries(seasons=[2026])
    missing = _INJURY_REQUIRED_COLUMNS - set(source.columns)
    if missing:
        raise ValueError(
            f"2026 injury reports are missing columns: {sorted(missing)}"
        )
    if not source.schema["season"].is_numeric() or not source.schema[
        "week"
    ].is_numeric():
        raise ValueError("2026 injury season and week fields must be numeric.")

    reports = source.filter(
        (pl.col("season") == 2026)
        & (pl.col("season_type") == "REG")
        & (pl.col("game_type") == "REG")
    )
    retrieved_at = _utc_timestamp()
    latest_week = (
        int(reports["week"].max())
        if not reports.is_empty()
        else None
    )
    details = (
        "Retrieved with nflreadpy load_injuries(seasons=[2026]); "
        "the provider response does not expose a source publication timestamp."
    )
    record_dataset_freshness(
        "injuries",
        retrieved_at,
        workflow_status="unverified",
        latest_season=2026,
        latest_week=latest_week,
        row_count=reports.height,
        details=details,
    )
    record_dataset_observation(
        "injuries",
        retrieved_at=retrieved_at,
        latest_season=2026,
        latest_week=latest_week,
        row_count=reports.height,
        workflow_status="nflreadpy retrieval; provider workflow not checked",
    )
    return reports.to_pandas(), retrieved_at


@st.cache_data(ttl=3600, show_spinner=False)
def _load_2026_depth_chart() -> tuple[pd.DataFrame, str]:
    """Load 2026 depth-chart snapshots using the documented nflreadpy loader."""

    source = nfl.load_depth_charts(seasons=[2026])
    missing = _DEPTH_REQUIRED_COLUMNS - set(source.columns)
    if missing:
        raise ValueError(
            f"2026 depth charts are missing columns: {sorted(missing)}"
        )
    if not source.schema["pos_rank"].is_numeric():
        raise ValueError("Depth-chart position ranks must be numeric.")

    charts = source.filter(
        pl.col("dt").cast(pl.String).str.starts_with("2026")
        | pl.col("dt").cast(pl.String).str.starts_with("2027")
    ).select(sorted(_DEPTH_REQUIRED_COLUMNS))
    retrieved_at = _utc_timestamp()
    retrieved_date = (
        str(charts["dt"].max())
        if not charts.is_empty()
        else None
    )
    details = (
        "Retrieved with nflreadpy load_depth_charts(seasons=[2026]); "
        "dt is the provider's recorded depth-chart timestamp. "
        "The loader response does not expose a separate publication timestamp."
    )
    record_dataset_freshness(
        "depth_charts",
        retrieved_at,
        workflow_status="unverified",
        latest_season=2026,
        latest_week=None,
        row_count=charts.height,
        details=f"{details} Latest chart timestamp: {retrieved_date or 'MISSING'}.",
    )
    record_dataset_observation(
        "depth_charts",
        retrieved_at=retrieved_at,
        latest_season=2026,
        latest_week=None,
        row_count=charts.height,
        workflow_status="nflreadpy retrieval; provider workflow not checked",
    )
    return charts.to_pandas(), retrieved_at


class NflVerseMatchupProvider:
    """Provide completed-game 2026 matchup records from nflverse sources."""

    def load_matchup(self, game_id: str) -> MatchupSnapshot:
        """Load a 2026 scheduled matchup and only earlier completed data."""

        game = _load_selected_game(game_id)
        week = int(game["week"])
        if not 1 <= week <= 22:
            raise ValueError("The selected game has an invalid NFL week.")
        if not game.get("away_team") or not game.get("home_team"):
            raise ValueError("The selected schedule record has missing teams.")
        if pd.isna(game.get("home_score")) or pd.isna(game.get("away_score")):
            raise ValueError(
                "Matchup Breakdown is available for completed games only."
            )

        cache_token = _cache_token()
        schedule, team_stats, player_stats, teams, timestamps = (
            _load_local_records(cache_token, week)
        )
        if teams.empty:
            raise ValueError("The 32-team NFL catalog is unavailable.")
        if len(teams) != 32 or teams["team_abbr"].nunique() != 32:
            raise ValueError(
                "The local team catalog does not contain 32 unique NFL teams."
            )

        source_errors: dict[str, str] = {}
        team_list = tuple(teams["team_abbr"].astype(str).tolist())
        if team_stats.empty:
            source_errors["team_stats"] = (
                "No completed 2026 team statistics exist before this week."
            )
        if player_stats.empty:
            source_errors["player_stats"] = (
                "No completed 2026 player statistics exist before this week."
            )

        plays = pl.DataFrame()
        rankings = build_team_rankings(
            team_stats,
            pl.DataFrame(),
            team_list,
        )
        efficiency_data: dict[str, Any] = {}
        if not schedule.empty:
            try:
                completed_game_ids = tuple(
                    schedule["game_id"].astype(str).tolist()
                )
                plays = _load_pregame_plays_cached(
                    cache_token,
                    week,
                    completed_game_ids,
                )
                rankings, efficiency_data = _load_processed_matchup_tables(
                    cache_token,
                    week,
                    completed_game_ids,
                    team_list,
                    normalize_team(game["away_team"]),
                    normalize_team(game["home_team"]),
                )
                freshness = get_dataset_freshness("play_by_play")
                timestamps["play_by_play"] = (
                    freshness.get("retrieved_at")
                    if freshness
                    else None
                )
            except Exception as error:
                source_errors["play_by_play"] = str(error)

        injuries = pd.DataFrame()
        try:
            injuries, timestamps["injuries"] = _load_2026_injuries()
        except Exception as error:
            source_errors["injuries"] = str(error)

        depth_chart = pd.DataFrame()
        try:
            depth_chart, timestamps["depth_charts"] = (
                _load_2026_depth_chart()
            )
        except Exception as error:
            source_errors["depth_charts"] = str(error)

        return MatchupSnapshot(
            game=game,
            teams=teams,
            schedule_history=schedule,
            team_stats=team_stats,
            player_stats=player_stats,
            plays=plays,
            injuries=injuries,
            depth_chart=depth_chart,
            retrieval_timestamps=timestamps,
            source_errors=source_errors,
            rankings=rankings,
            efficiency_data=efficiency_data,
        )
