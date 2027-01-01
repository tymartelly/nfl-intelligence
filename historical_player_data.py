"""On-demand historical snap-count and participation records."""

from __future__ import annotations

import re
from datetime import datetime, timezone

import polars as pl
import streamlit as st
import nflreadpy as nfl

from database import get_connection
from dataset_registry import record_dataset_observation
from data_freshness import record_dataset_freshness
from efficiency_provider import get_completed_game_ids

SNAP_COUNT_COLUMNS = {
    "season",
    "game_type",
    "week",
    "game_id",
    "pfr_player_id",
    "team",
    "opponent",
    "offense_snaps",
    "offense_pct",
    "defense_snaps",
    "defense_pct",
    "st_snaps",
    "st_pct",
}
PARTICIPATION_COLUMNS = {
    "nflverse_game_id",
    "play_id",
    "season",
    "season_type",
    "offense_players",
    "defense_players",
}


@st.cache_data(ttl=86400, show_spinner="Loading historical rosters...")
def load_historical_rosters(season: int) -> pl.DataFrame:
    """Load one documented roster season for stable player-ID mapping."""

    rosters = nfl.load_rosters(seasons=[season])
    required = {"season", "gsis_id", "pfr_id"}
    missing = required - set(rosters.columns)
    if missing:
        raise ValueError(f"Roster data is missing columns: {sorted(missing)}")
    return rosters.filter(pl.col("season") == season)


@st.cache_data(ttl=86400, show_spinner="Loading historical snap counts...")
def load_historical_snap_counts(season: int) -> pl.DataFrame:
    """Load completed regular-season snap counts for a single season."""

    data = nfl.load_snap_counts(seasons=[season])
    missing = SNAP_COUNT_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(
            f"Snap-count data is missing columns: {sorted(missing)}"
        )
    if data["game_id"].null_count() or data["pfr_player_id"].null_count():
        raise ValueError("Snap-count data has missing game or PFR player IDs.")
    if not data["season"].is_numeric():
        raise ValueError("Snap-count season values must be numeric.")

    games = get_completed_game_ids(season)
    completed = data.filter(
        (pl.col("season") == season)
        & (pl.col("game_type") == "REG")
        & pl.col("game_id").is_in(games)
    )
    duplicate_count = completed.select(
        ["game_id", "pfr_player_id"]
    ).is_duplicated().sum()
    if duplicate_count:
        raise ValueError("Duplicate player snap-count records detected.")

    retrieved_at = datetime.now(timezone.utc).isoformat()
    record_dataset_freshness(
        "snap_counts",
        retrieved_at,
        latest_season=season,
        latest_week=(
            int(completed["week"].max())
            if not completed.is_empty()
            else None
        ),
        row_count=completed.height,
    )
    record_dataset_observation(
        "snap_counts",
        retrieved_at=retrieved_at,
        latest_season=season,
        latest_week=(
            int(completed["week"].max())
            if not completed.is_empty()
            else None
        ),
        row_count=completed.height,
    )
    return completed


def get_player_snap_counts(
    player_id: str,
    season: int,
) -> pl.DataFrame:
    """Join PFR snaps to GSIS player IDs without using player names."""

    snapshots = load_historical_snap_counts(season)
    rosters = load_historical_rosters(season)
    mapping = (
        rosters.filter(
            pl.col("gsis_id").is_not_null()
            & pl.col("pfr_id").is_not_null()
        )
        .select(
            pl.col("gsis_id").cast(pl.String),
            pl.col("pfr_id").cast(pl.String),
        )
        .unique()
    )
    unique_ids = (
        mapping.group_by("pfr_id")
        .agg(pl.col("gsis_id").n_unique().alias("gsis_ids"))
        .filter(pl.col("gsis_ids") == 1)
        .select("pfr_id")
    )
    mapping = mapping.join(unique_ids, on="pfr_id", how="inner")

    return (
        snapshots.join(
            mapping,
            left_on="pfr_player_id",
            right_on="pfr_id",
            how="inner",
        )
        .filter(pl.col("gsis_id") == player_id)
        .select([
            "game_id",
            "week",
            "team",
            "opponent",
            "offense_snaps",
            "offense_pct",
            "defense_snaps",
            "defense_pct",
            "st_snaps",
            "st_pct",
        ])
        .sort("week")
    )


@st.cache_data(ttl=86400, show_spinner="Loading historical participation...")
def load_historical_participation(season: int) -> pl.DataFrame:
    """Load only pre-2023 NGS participation; FTN years stay excluded."""

    if season < 2016:
        raise ValueError("Participation data is documented from the 2016 season.")
    if season > 2022:
        raise ValueError(
            "Post-2022 FTN participation is excluded from default ingestion."
        )

    data = nfl.load_participation(seasons=[season])
    missing = PARTICIPATION_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(
            f"Participation data is missing columns: {sorted(missing)}"
        )
    if data["play_id"].null_count() or data["nflverse_game_id"].null_count():
        raise ValueError(
            "Participation data has missing game or play identifiers."
        )

    game_ids = get_completed_game_ids(season)
    eligible = data.filter(
        (pl.col("season") == season)
        & (pl.col("season_type") == "REG")
        & pl.col("nflverse_game_id").is_in(game_ids)
    )
    duplicate_count = eligible.select(
        ["nflverse_game_id", "play_id"]
    ).is_duplicated().sum()
    if duplicate_count:
        raise ValueError("Duplicate participation play identifiers detected.")

    retrieved_at = datetime.now(timezone.utc).isoformat()
    latest_week = None
    with get_connection() as conn:
        row = conn.execute("""
            SELECT MAX(week)
            FROM schedules
            WHERE season = ?
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
        """, [season]).fetchone()
    if row and row[0] is not None:
        latest_week = int(row[0])

    record_dataset_freshness(
        "participation",
        retrieved_at,
        latest_season=season,
        latest_week=latest_week,
        row_count=eligible.height,
    )
    record_dataset_observation(
        "participation_ngs",
        retrieved_at=retrieved_at,
        latest_season=season,
        latest_week=latest_week,
        row_count=eligible.height,
    )
    return eligible


def _player_ids(value: object) -> set[str]:
    """Parse documented GSIS ID lists into exact tokens."""

    if not isinstance(value, str) or not value.strip():
        return set()
    tokens = re.split(r"[,;|\s]+", value.strip("[]{}()'\" "))
    return {token.strip("'\" ") for token in tokens if token.strip("'\" ")}


def get_player_participation(
    player_id: str,
    season: int,
) -> pl.DataFrame:
    """Count recorded offensive and defensive snaps by completed game."""

    participation = load_historical_participation(season)
    counts: dict[str, dict[str, int]] = {}
    for row in participation.select([
        "nflverse_game_id",
        "offense_players",
        "defense_players",
    ]).iter_rows(named=True):
        game_id = str(row["nflverse_game_id"])
        game_counts = counts.setdefault(
            game_id,
            {"offensive_participation_plays": 0, "defensive_participation_plays": 0},
        )
        if player_id in _player_ids(row["offense_players"]):
            game_counts["offensive_participation_plays"] += 1
        if player_id in _player_ids(row["defense_players"]):
            game_counts["defensive_participation_plays"] += 1

    records = [
        {"game_id": game_id, **values}
        for game_id, values in counts.items()
        if values["offensive_participation_plays"]
        or values["defensive_participation_plays"]
    ]
    return pl.DataFrame(records) if records else pl.DataFrame({
        "game_id": pl.Series([], dtype=pl.String),
        "offensive_participation_plays": pl.Series([], dtype=pl.Int64),
        "defensive_participation_plays": pl.Series([], dtype=pl.Int64),
    })
