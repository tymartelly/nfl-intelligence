from datetime import datetime, timezone
from database import get_connection
from database import get_read_connection
import nflreadpy as nfl
import polars as pl
import streamlit as st
from data_freshness import record_dataset_freshness
from dataset_registry import record_dataset_observation
from team_aliases import normalize_team, TEAM_ALIASES

HISTORICAL_SEASON = 2026
PBP_RETRIEVAL_TIMESTAMP: str | None = None
PBP_RETRIEVAL_TIMESTAMPS: dict[int, str] = {}

REQUIRED_PBP_COLUMNS: set[str] = {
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
    "qb_kneel",
    "qb_spike",
}

OPTIONAL_PBP_COLUMNS: set[str] = {
    "air_yards",
    "pass_attempt",
    "pass_location",
    "passer_player_id",
    "receiver_player_id",
    "rusher_player_id",
    "sack",
    "qb_dropback",
    "score_differential",
    "yardline_100",
    "xpass",
}


def get_schedule_sync_version() -> str:
    """Return the schedule and local archive cache version."""

    with get_read_connection() as conn:
        row = conn.execute("""
            SELECT updated_at
            FROM data_registry
            WHERE table_name = 'schedules'
        """).fetchone()

    if row and row[0] is not None:
        return str(row[0])

    return "schedule-not-synced"


def get_completed_games(
    season: int = HISTORICAL_SEASON,
) -> dict[str, tuple[str, str]]:
    """Return normalized team pairs for completed regular-season games."""

    with get_read_connection() as conn:
        rows = conn.execute("""
            SELECT game_id, home_team, away_team
            FROM schedules
            WHERE season = ?
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
            ORDER BY game_id
        """, [season]).fetchall()

    games: dict[str, tuple[str, str]] = {}
    for game_id, home_team, away_team in rows:
        if not isinstance(game_id, str) or not game_id.strip():
            raise ValueError("Completed schedule contains an invalid game ID.")
        if game_id in games:
            raise ValueError(f"Duplicate completed game ID: {game_id}")

        normalized_home = normalize_team(home_team)
        normalized_away = normalize_team(away_team)
        if (
            not isinstance(normalized_home, str)
            or not normalized_home
            or not isinstance(normalized_away, str)
            or not normalized_away
            or normalized_home == normalized_away
        ):
            raise ValueError(
                f"Completed game {game_id} has invalid team identifiers."
            )
        games[game_id] = (normalized_home, normalized_away)

    return games

def get_completed_game_ids(
    season: int = HISTORICAL_SEASON,
) -> list[str]:
    """Return completed regular-season game identifiers for one season."""

    return list(get_completed_games(season))


def prepare_historical_plays(
    data: pl.DataFrame,
    season: int = HISTORICAL_SEASON,
) -> pl.DataFrame:
    """Return narrow eligible regular-season plays from completed games only."""

    missing = REQUIRED_PBP_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if not data.schema["season"].is_numeric():
        raise ValueError("Season values must be numeric.")
    for flag_column in ("qb_kneel", "qb_spike"):
        flag_dtype = data.schema[flag_column]
        if flag_dtype != pl.Boolean and not flag_dtype.is_numeric():
            raise ValueError(f"{flag_column} values must be boolean or numeric.")

    selected_columns = sorted(
        REQUIRED_PBP_COLUMNS
        | (OPTIONAL_PBP_COLUMNS & set(data.columns))
    )
    season_plays = (
        data.select(selected_columns)
        .filter(pl.col("season") == season)
        .with_columns(pl.col("game_id").cast(pl.String))
    )
    if season_plays.is_empty():
        raise ValueError(f"No {season} play-by-play records found.")

    if season_plays["game_id"].null_count():
        raise ValueError("Missing game identifiers.")
    if season_plays.filter(
        pl.col("game_id").str.strip_chars() == ""
    ).height:
        raise ValueError("Blank game identifiers detected.")
    if season_plays["play_id"].null_count():
        raise ValueError("Missing play identifiers.")

    duplicate_count = (
        season_plays.select(["game_id", "play_id"])
        .is_duplicated()
        .sum()
    )
    if duplicate_count:
        raise ValueError("Duplicate play identifiers detected.")

    completed_games = (
        get_completed_games()
        if season == HISTORICAL_SEASON
        else get_completed_games(season)
    )
    if not completed_games:
        raise ValueError(f"No completed {season} regular-season games found.")
    completed_game_ids = pl.Series(
        "game_id",
        list(completed_games),
        dtype=pl.String,
    ).implode()

    plays = season_plays.filter(
        (pl.col("season_type") == "REG")
        & pl.col("play_type").is_in(["pass", "run"])
        & pl.col("posteam").is_not_null()
        & pl.col("defteam").is_not_null()
        & ~pl.col("qb_kneel").cast(pl.Boolean).fill_null(False)
        & ~pl.col("qb_spike").cast(pl.Boolean).fill_null(False)
        & pl.col("game_id").is_in(completed_game_ids)
    )

    if plays.is_empty():
        raise ValueError("No eligible completed 2026 regular-season plays found.")
    if plays["week"].null_count():
        raise ValueError("Eligible completed-game records have missing weeks.")

    normalized = plays.with_columns([
        pl.col("posteam").replace(TEAM_ALIASES),
        pl.col("defteam").replace(TEAM_ALIASES),
    ])

    schedule_teams = pl.DataFrame({
        "game_id": list(completed_games),
        "home_team": [teams[0] for teams in completed_games.values()],
        "away_team": [teams[1] for teams in completed_games.values()],
    })
    normalized = (
        normalized.join(schedule_teams, on="game_id", how="inner")
        .filter(
            (pl.col("posteam") != pl.col("defteam"))
            & (
                (
                    (pl.col("posteam") == pl.col("home_team"))
                    & (pl.col("defteam") == pl.col("away_team"))
                )
                | (
                    (pl.col("posteam") == pl.col("away_team"))
                    & (pl.col("defteam") == pl.col("home_team"))
                )
            )
        )
    )

    if normalized.is_empty():
        raise ValueError("No valid team-identified plays found.")

    return normalized.select(selected_columns)


@st.cache_data(ttl=3600, show_spinner="Reading local NFL play-by-play...")
def _load_season_pbp_data_cached(
    season: int,
    schedule_sync_version: str,
) -> pl.DataFrame:
    """Read the latest local PBP archive without ingestion or writes."""

    if isinstance(season, bool) or not isinstance(season, int):
        raise TypeError("Season must be an integer.")

    global PBP_RETRIEVAL_TIMESTAMP

    with get_read_connection() as conn:

        manifest = conn.execute("""
            SELECT
                source_file_sha256,
                retrieved_at_utc,
                archived_row_count
            FROM prediction_pbp_archive_manifest
            WHERE season = ?
            ORDER BY retrieved_at_utc DESC,
                     source_file_sha256 DESC
            LIMIT 1
        """, [season]).fetchone()

        if manifest is None:
            raise ValueError(
                f"No local play-by-play archive for {season}."
            )

        source_hash, retrieved_at, expected_rows = manifest

        supplement = conn.execute("""
            SELECT source_file_sha256
            FROM prediction_pbp_supplement_manifest
            WHERE season = ?
              AND source_file_sha256 = ?
            ORDER BY retrieved_at_utc DESC
            LIMIT 1
        """, [season, source_hash]).fetchone()

        if supplement is not None:

            frame = conn.execute("""
                SELECT
                    p.*,
                    s.yardline_100,
                    s.xpass
                FROM prediction_pbp_archive p
                LEFT JOIN prediction_pbp_supplement s
                  ON p.season = s.season
                 AND p.game_id = s.game_id
                 AND p.play_id = s.play_id
                 AND p.source_file_sha256 =
                     s.source_file_sha256
                WHERE p.season = ?
                  AND p.source_file_sha256 = ?
                ORDER BY p.game_id, p.play_id
            """, [season, source_hash]).df()

        else:

            frame = conn.execute("""
                SELECT *
                FROM prediction_pbp_archive
                WHERE season = ?
                  AND source_file_sha256 = ?
                ORDER BY game_id, play_id
            """, [season, source_hash]).df()

    # Use the verified DuckDB-compatible conversion.

    data = pl.from_pandas(frame)

    if data.height != len(frame):
        raise ValueError("Conversion changed the row count.")

    if data.columns != list(frame.columns):
        raise ValueError("Conversion changed the column names.")

    for column in frame.columns:

        if (
            data[column].null_count()
            != int(frame[column].isna().sum())
        ):
            raise ValueError(
                f"Conversion changed missing values: {column}"
            )

    if data.is_empty():
        raise ValueError(
            f"Local archive contains no {season} plays."
        )

    if data.height != expected_rows:
        raise ValueError(
            "Archive row count differs from its manifest."
        )

    missing = set(REQUIRED_PBP_COLUMNS) - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing archived PBP columns: {sorted(missing)}"
        )

    if (
        data["game_id"].null_count()
        or data["play_id"].null_count()
    ):
        raise ValueError("Missing archived play identifiers.")

    if data.select(
        ["game_id", "play_id"]
    ).is_duplicated().any():
        raise ValueError("Duplicate archived play identifiers.")

    PBP_RETRIEVAL_TIMESTAMPS[season] = str(retrieved_at)

    if season == HISTORICAL_SEASON:
        PBP_RETRIEVAL_TIMESTAMP = str(retrieved_at)

    return data


def load_season_pbp_data(season: int) -> pl.DataFrame:
    """Load one season of PBP keyed to the latest successful schedule update."""

    return _load_season_pbp_data_cached(
        season,
        get_schedule_sync_version(),
    )


@st.cache_data(ttl=3600, show_spinner=False)
def _load_historical_plays_cached(
    season: int,
    schedule_sync_version: str,
) -> pl.DataFrame:
    """Load validated plays for one season without cross-season fallback."""

    return prepare_historical_plays(
        _load_season_pbp_data_cached(season, schedule_sync_version),
        season,
    )


def load_historical_plays(
    season: int = HISTORICAL_SEASON,
) -> pl.DataFrame:
    """Return eligible plays, refreshing the cache after a schedule sync."""

    return _load_historical_plays_cached(
        season,
        get_schedule_sync_version(),
    )


def clear_efficiency_cache() -> None:
    """Clear cached source and derived efficiency records."""
    _load_historical_plays_cached.clear()
    source_clear = getattr(
        _load_season_pbp_data_cached,
        "clear",
        None,
    )
    if source_clear is not None:
        source_clear()


def get_data_summary(
    plays: pl.DataFrame | None = None,
) -> dict[str, int | str | None]:
    """Return coverage information for the loaded historical play-by-play."""

    plays = plays if plays is not None else load_historical_plays()
    season = int(plays["season"].max()) if not plays.is_empty() else None

    return {
        "season": season,
        "records": plays.height,
        "games": plays["game_id"].n_unique(),
        "offensive_teams": plays["posteam"].n_unique(),
        "defensive_teams": plays["defteam"].n_unique(),
        "missing_epa": plays["epa"].null_count(),
        "missing_success": plays["success"].null_count(),
        "loaded_at": (
            PBP_RETRIEVAL_TIMESTAMPS.get(season)
            if season is not None
            else None
        ),
        "source": "nflverse local DuckDB archive",
    }

def validate_historical_plays(
    season: int = HISTORICAL_SEASON,
) -> dict[str, int]:
    """Validate recorded play-by-play data integrity."""

    plays = load_historical_plays(season)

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


def validate_game_coverage(
    season: int = HISTORICAL_SEASON,
) -> dict[str, int | list[str] | None]:
    """Compare recorded plays against completed games."""

    plays = load_historical_plays(season)

    expected = set(get_completed_game_ids(season))
    observed = set(plays["game_id"].unique().to_list())

    return {
        "season": season,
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