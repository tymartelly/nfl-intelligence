from datetime import datetime, timezone
from database import get_connection
import nflreadpy as nfl
import polars as pl
import streamlit as st
from data_freshness import record_dataset_freshness

HISTORICAL_SEASON = 2026
PBP_RETRIEVAL_TIMESTAMP = None

def get_completed_game_ids() -> list[str]:
    """Retrieve recorded completed regular-season game IDs."""

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT DISTINCT game_id
            FROM schedules
            WHERE season = ?
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
              AND CAST(gameday AS DATE) < CURRENT_DATE
        """, [HISTORICAL_SEASON]).fetchall()

    return [row[0] for row in rows]


@st.cache_data(ttl=3600, show_spinner=False)
def load_historical_plays() -> pl.DataFrame:
    """Load recorded regular-season offensive plays."""
    global PBP_RETRIEVAL_TIMESTAMP

    data = nfl.load_pbp(
        seasons=[HISTORICAL_SEASON]
    )

    required_columns = {
        "season",
        "season_type",
        "game_id",
        "play_id",
        "week",
        "posteam",
        "defteam",
        "play_type",
        "yards_gained",
        "epa",
        "success",
    }

    missing = required_columns - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    plays = data.filter(
        (pl.col("season_type") == "REG")
        & pl.col("play_type").is_in(["pass", "run"])
        & pl.col("posteam").is_not_null()
        & pl.col("defteam").is_not_null()
    ).select(sorted(required_columns))
    completed_games = get_completed_game_ids()

    if not completed_games:
        raise ValueError("No completed games found.")

    plays = plays.filter(
        pl.col("game_id").is_in(completed_games)
    )
    if plays.is_empty():
        raise ValueError("No eligible plays found.")

    PBP_RETRIEVAL_TIMESTAMP = datetime.now(timezone.utc).isoformat()
    record_dataset_freshness(
        "play_by_play",
        PBP_RETRIEVAL_TIMESTAMP,
        latest_season=int(plays["season"].max()),
        latest_week=int(plays["week"].max()),
        row_count=plays.height,
    )
    return plays


def get_data_summary() -> dict:
    """Return historical dataset coverage information."""

    plays = load_historical_plays()

    return {
        "season": HISTORICAL_SEASON,
        "records": plays.height,
        "games": plays["game_id"].n_unique(),
        "offensive_teams": plays["posteam"].n_unique(),
        "defensive_teams": plays["defteam"].n_unique(),
        "missing_epa": plays["epa"].null_count(),
        "missing_success": plays["success"].null_count(),
        "loaded_at": PBP_RETRIEVAL_TIMESTAMP,
        "source": "nflverse",
    }

def validate_historical_plays() -> dict:
    """Validate recorded play-by-play data integrity."""

    plays = load_historical_plays()

    return {
        "duplicate_plays": int(
            plays.select(["game_id", "play_id"])
            .is_duplicated()
            .sum()
        ),
        "missing_play_ids": plays["play_id"].null_count(),
        "missing_game_ids": plays["game_id"].null_count(),
        "missing_yards": plays["yards_gained"].null_count(),
        "missing_epa": plays["epa"].null_count(),
        "missing_success": plays["success"].null_count(),
        "invalid_success": plays.filter(
    ~pl.col("success").is_in([0.0, 1.0])
).height,
        "nonfinite_epa": plays.filter(
            ~pl.col("epa").is_finite()
        ).height,
        "same_team_errors": plays.filter(
            pl.col("posteam") == pl.col("defteam")
        ).height,
    }
def validate_game_coverage() -> dict:
    """Compare recorded plays against completed games."""

    plays = load_historical_plays()

    expected = set(get_completed_game_ids())
    observed = set(plays["game_id"].unique().to_list())

    return {
        "season": HISTORICAL_SEASON,
        "expected_games": len(expected),
        "observed_games": len(observed),
        "missing_games": sorted(expected - observed),
        "unexpected_games": sorted(observed - expected),
        "eligible_plays": plays.height,
        "offensive_teams": plays["posteam"].n_unique(),
        "defensive_teams": plays["defteam"].n_unique(),
        "latest_week": plays["week"].max(),
    }
if __name__ == "__main__":
    for key, value in get_data_summary().items():
        print(f"{key}: {value}")