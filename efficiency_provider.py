from datetime import datetime, timezone
from database import get_connection
import nflreadpy as nfl
import polars as pl
import streamlit as st
from data_freshness import record_dataset_freshness
from team_aliases import normalize_team

HISTORICAL_SEASON = 2026
PBP_RETRIEVAL_TIMESTAMP = None
TEAM_ALIASES = {
    "SD": "LAC",
    "OAK": "LV",
    "STL": "LA",
    "LAR": "LA",
    "WSH": "WAS",
}


def get_completed_games() -> dict[str, tuple[str, str]]:
    """Return normalized team pairs for completed regular-season games."""

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT DISTINCT game_id, home_team, away_team
            FROM schedules
            WHERE season = ?
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
        """, [HISTORICAL_SEASON]).fetchall()

    return {
        game_id: (
            normalize_team(home_team),
            normalize_team(away_team),
        )
        for game_id, home_team, away_team
        in rows
    }

def get_completed_game_ids() -> list[str]:
    """Retrieve recorded completed regular-season game IDs."""
    return list(get_completed_games())


def prepare_historical_plays(data: pl.DataFrame) -> pl.DataFrame:
    """Validate and restrict PBP records to completed regular-season games."""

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

    if data["play_id"].null_count():
        raise ValueError("Missing play identifiers.")

    duplicate_count = (
        data.select(["game_id", "play_id"])
        .is_duplicated()
        .sum()
    )
    if duplicate_count:
        raise ValueError("Duplicate play identifiers detected.")

    plays = data.filter(
        (pl.col("season_type") == "REG")
        & pl.col("play_type").is_in(["pass", "run"])
        & pl.col("posteam").is_not_null()
        & pl.col("defteam").is_not_null()
    )

    completed_games = get_completed_games()
    if not completed_games:
        raise ValueError("No completed games found.")

    plays = plays.filter(
        pl.col("game_id").is_in(list(completed_games))
    )

    if plays.is_empty():
        raise ValueError("No eligible plays found.")

    normalized = plays.with_columns([
        pl.col("posteam").replace(TEAM_ALIASES),
        pl.col("defteam").replace(TEAM_ALIASES),
    ])

    valid_game_rows = []
    for game_id in completed_games:
        home_team, away_team = completed_games[game_id]
        valid_game_rows.append(
            normalized.filter(
                (pl.col("game_id") == game_id)
                & pl.col("posteam").is_in([home_team, away_team])
                & pl.col("defteam").is_in([home_team, away_team])
                & (pl.col("posteam") != pl.col("defteam"))
            )
        )

    if valid_game_rows:
        normalized = pl.concat(valid_game_rows)
    else:
        normalized = normalized.head(0)

    if normalized.is_empty():
        raise ValueError("No valid team-identified plays found.")

    return normalized.select(sorted(required_columns))


@st.cache_data(ttl=3600, show_spinner=False)
def load_historical_plays() -> pl.DataFrame:
    """Load recorded regular-season offensive plays."""
    global PBP_RETRIEVAL_TIMESTAMP

    data = nfl.load_pbp(
        seasons=[HISTORICAL_SEASON]
    )
    plays = prepare_historical_plays(data)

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