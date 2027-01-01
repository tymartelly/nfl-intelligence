"""Verified 2026 Next Gen Stats player records for completed regular-season games."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

import nflreadpy as nfl
import polars as pl
import streamlit as st

from data_freshness import get_dataset_freshness, record_dataset_freshness
from database import get_connection
from database import get_read_connection
from dataset_registry import record_dataset_observation
from efficiency_provider import get_schedule_sync_version
from team_aliases import normalize_team

NgsStatType = Literal["passing", "receiving", "rushing"]

NGS_STAT_COLUMNS: dict[NgsStatType, tuple[str, ...]] = {
    "passing": (
        "avg_time_to_throw",
        "avg_completed_air_yards",
        "avg_intended_air_yards",
        "aggressiveness",
        "expected_completion_percentage",
        "completion_percentage_above_expectation",
    ),
    "receiving": (
        "avg_cushion",
        "avg_separation",
        "percent_share_of_intended_air_yards",
        "catch_percentage",
        "avg_yac",
        "avg_expected_yac",
        "avg_yac_above_expectation",
    ),
    "rushing": (
        "efficiency",
        "percent_attempts_gte_eight_defenders",
        "avg_time_to_los",
        "avg_rush_yards",
        "expected_rush_yards",
        "rush_yards_over_expected",
        "rush_yards_over_expected_per_att",
        "rush_pct_over_expected",
    ),
}

NGS_TYPES_BY_POSITION: dict[str, tuple[NgsStatType, ...]] = {
    "QB": ("passing",),
    "RB": ("rushing", "receiving"),
    "FB": ("rushing", "receiving"),
    "WR": ("receiving", "rushing"),
    "TE": ("receiving", "rushing"),
}

NGS_DISPLAY_LABELS = {
    "week": "Week",
    "game_id": "Game ID",
    "team_abbr": "Team",
    "opponent": "Opponent",
    "home_away": "Venue",
    "avg_time_to_throw": "Average time to throw (seconds)",
    "avg_completed_air_yards": "Average completed air yards",
    "avg_intended_air_yards": "Average intended air yards",
    "aggressiveness": "Aggressiveness (%)",
    "expected_completion_percentage": "Expected completion (%)",
    "completion_percentage_above_expectation": "Completion % above expectation",
    "avg_cushion": "Average cushion (yards)",
    "avg_separation": "Average separation (yards)",
    "percent_share_of_intended_air_yards": "Share of intended air yards (%)",
    "catch_percentage": "Catch percentage (%)",
    "avg_yac": "Average yards after catch",
    "avg_expected_yac": "Average expected yards after catch",
    "avg_yac_above_expectation": "Average YAC above expectation",
    "efficiency": "Rushing efficiency",
    "percent_attempts_gte_eight_defenders": "Attempts vs. 8+ defenders (%)",
    "avg_time_to_los": "Average time to line of scrimmage (seconds)",
    "avg_rush_yards": "Average rushing yards",
    "expected_rush_yards": "Expected rushing yards",
    "rush_yards_over_expected": "Rushing yards over expected",
    "rush_yards_over_expected_per_att": "Rushing yards over expected per attempt",
    "rush_pct_over_expected": "Rushing percentage over expected (%)",
}

NGS_DATA_DICTIONARY_URL = (
    "https://nflreadr.nflverse.com/articles/dictionary_nextgen_stats.html"
)

_REQUIRED_COLUMNS = {
    "season",
    "season_type",
    "week",
    "team_abbr",
    "player_gsis_id",
}


def _schedule_team_weeks(completed_schedule: pl.DataFrame) -> pl.DataFrame:
    """Expand completed games into one verified team/week/player join row."""

    required = {"game_id", "week", "home_team", "away_team"}
    missing = required - set(completed_schedule.columns)
    if missing:
        raise ValueError(
            f"Completed schedule is missing columns: {sorted(missing)}"
        )

    if completed_schedule.is_empty():
        return pl.DataFrame(schema={
            "week": pl.Int64,
            "team_abbr": pl.String,
            "game_id": pl.String,
            "opponent": pl.String,
            "home_away": pl.String,
        })

    if completed_schedule["game_id"].null_count():
        raise ValueError("Completed schedule has missing game identifiers.")
    if completed_schedule.filter(
        pl.col("game_id").cast(pl.String).str.strip_chars() == ""
    ).height:
        raise ValueError("Completed schedule has blank game identifiers.")
    if completed_schedule["week"].null_count():
        raise ValueError("Completed schedule has missing week identifiers.")
    if completed_schedule["game_id"].is_duplicated().sum():
        raise ValueError("Completed schedule has duplicate game identifiers.")

    rows = []
    for game in completed_schedule.iter_rows(named=True):
        home_team = normalize_team(game["home_team"])
        away_team = normalize_team(game["away_team"])
        if (
            not isinstance(home_team, str)
            or not home_team
            or not isinstance(away_team, str)
            or not away_team
            or home_team == away_team
        ):
            raise ValueError(
                f"Completed game {game['game_id']} has invalid team identifiers."
            )
        for team, opponent, venue in (
            (home_team, away_team, "Home"),
            (away_team, home_team, "Away"),
        ):
            rows.append({
                "week": int(game["week"]),
                "team_abbr": team,
                "game_id": str(game["game_id"]),
                "opponent": opponent,
                "home_away": venue,
            })

    team_weeks = pl.DataFrame(rows)
    if team_weeks.select(["week", "team_abbr"]).is_duplicated().sum():
        raise ValueError("A team has multiple completed games in one week.")
    return team_weeks


def prepare_2026_ngs_stats(
    data: pl.DataFrame,
    completed_schedule: pl.DataFrame,
) -> tuple[pl.DataFrame, int]:
    """Keep 2026 regular-season NGS player-week rows tied to completed games.

    NGS week zero is the source's full-season regular-season summary, not a game
    week. The NGS source has no game ID, so eligible weekly rows are joined to a
    completed schedule using the verified team and week identifiers.
    """

    missing = _REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"NGS data is missing columns: {sorted(missing)}")
    if not data.schema["season"].is_numeric():
        raise ValueError("NGS season values must be numeric.")
    if not data.schema["week"].is_numeric():
        raise ValueError("NGS week values must be numeric.")

    season_data = data.filter(
        (pl.col("season") == 2026)
        & (pl.col("season_type") == "REG")
        & (pl.col("week") > 0)
    ).with_columns([
        pl.col("week").cast(pl.Int64),
        pl.col("team_abbr").cast(pl.String).map_elements(
            normalize_team,
            return_dtype=pl.String,
        ),
        pl.col("player_gsis_id").cast(pl.String),
    ])

    missing_player_ids = season_data.filter(
        pl.col("player_gsis_id").is_null()
        | (pl.col("player_gsis_id").str.strip_chars() == "")
    ).height
    season_data = season_data.filter(
        pl.col("player_gsis_id").is_not_null()
        & (pl.col("player_gsis_id").str.strip_chars() != "")
        & pl.col("team_abbr").is_not_null()
    )
    duplicate_keys = [
        "season",
        "season_type",
        "week",
        "team_abbr",
        "player_gsis_id",
    ]
    if season_data.select(duplicate_keys).is_duplicated().sum():
        raise ValueError("Duplicate 2026 NGS player-week records detected.")

    team_weeks = _schedule_team_weeks(completed_schedule)
    prepared = season_data.join(
        team_weeks,
        on=["week", "team_abbr"],
        how="inner",
    )
    if prepared.select(["game_id", "player_gsis_id"]).is_duplicated().sum():
        raise ValueError("Duplicate player records map to a completed game.")
    return prepared.sort(["week", "team_abbr", "player_gsis_id"]), missing_player_ids


def _load_completed_schedule(season: int) -> pl.DataFrame:
    """Read only completed regular-season games for the requested season."""

    with get_read_connection() as conn:
        rows = conn.execute("""
            SELECT game_id, week, home_team, away_team
            FROM schedules
            WHERE season = ?
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
            ORDER BY week, game_id
        """, [season]).fetchall()
    return pl.DataFrame(
        rows,
        schema=["game_id", "week", "home_team", "away_team"],
        orient="row",
    )


@st.cache_data(ttl=3600, show_spinner="Loading 2026 Next Gen Stats...")
def _load_2026_ngs_stats_cached(
    stat_type: NgsStatType,
    schedule_sync_version: str,
) -> tuple[pl.DataFrame, str, int]:
    """Load, validate, and cache one 2026 NGS type until source or schedule updates."""

    if stat_type not in NGS_STAT_COLUMNS:
        raise ValueError(f"Unsupported NGS stat type: {stat_type}")

    raw_data = nfl.load_nextgen_stats(seasons=[2026], stat_type=stat_type)
    required = _REQUIRED_COLUMNS | set(NGS_STAT_COLUMNS[stat_type])
    missing_columns = required - set(raw_data.columns)
    if missing_columns:
        raise ValueError(
            f"NGS {stat_type} data is missing columns: "
            f"{sorted(missing_columns)}"
        )
    retrieved_at = datetime.now(timezone.utc).isoformat()
    prepared, missing_player_ids = prepare_2026_ngs_stats(
        raw_data,
        _load_completed_schedule(2026),
    )
    dataset_name = f"nextgen_stats_{stat_type}"
    latest_week = (
        int(prepared["week"].max())
        if not prepared.is_empty()
        else None
    )
    upstream = get_dataset_freshness("play_by_play")
    workflow_status = (
        upstream.get("workflow_status")
        if upstream
        else "unverified"
    )
    workflow_checked_at = (
        upstream.get("checked_at")
        if upstream
        else None
    )
    details = (
        "Dataset-specific provider update timestamp is not exposed by the "
        "documented loader. Schedule-sync cache version: "
        f"{schedule_sync_version}. Upstream workflow check: "
        f"{workflow_status} at {workflow_checked_at or 'MISSING'}."
    )
    record_dataset_freshness(
        dataset_name,
        retrieved_at,
        workflow_status=workflow_status,
        latest_season=2026,
        latest_week=latest_week,
        row_count=prepared.height,
        details=details,
    )
    if not prepared.is_empty():
        record_dataset_observation(
            dataset_name,
            retrieved_at=retrieved_at,
            latest_season=2026,
            latest_week=latest_week,
            row_count=prepared.height,
            workflow_status=(
                f"nflverse archive workflow: {workflow_status}; "
                "dataset-specific provider timestamp: MISSING"
            ),
        )
    return prepared, retrieved_at, missing_player_ids


def load_2026_ngs_stats(
    stat_type: NgsStatType,
) -> tuple[pl.DataFrame, str, int]:
    """Return one verified 2026 NGS type, invalidated after schedule sync."""

    return _load_2026_ngs_stats_cached(
        stat_type,
        get_schedule_sync_version(),
    )


def get_player_ngs_stats(
    player_id: str,
    stat_type: NgsStatType,
) -> tuple[pl.DataFrame, str, int]:
    """Return one player's NGS records using the stable GSIS identifier."""

    data, retrieved_at, missing_player_ids = load_2026_ngs_stats(stat_type)
    player_data = data.filter(
        pl.col("player_gsis_id") == str(player_id)
    )
    return player_data, retrieved_at, missing_player_ids


def build_ngs_player_export(
    records: pl.DataFrame,
    player_id: str,
    stat_type: NgsStatType,
    retrieved_at: str,
) -> pl.DataFrame:
    """Attach reproducible source metadata to one player's NGS export rows."""

    return records.with_columns([
        pl.lit(str(player_id)).alias("player_id"),
        pl.lit(2026).alias("season"),
        pl.lit(stat_type).alias("stat_type"),
        pl.lit("NFL Next Gen Stats via nflreadpy").alias("source"),
        pl.lit(retrieved_at).alias("retrieval_timestamp"),
    ])


def get_ngs_types_for_position(position: str) -> tuple[NgsStatType, ...]:
    """Return only the NGS datasets relevant to the selected player position."""

    return NGS_TYPES_BY_POSITION.get(position, ())
