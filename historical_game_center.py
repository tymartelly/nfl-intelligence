"""Completed-game play-by-play summaries and research exports."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd
import polars as pl

from database import get_connection
from database import get_read_connection
from efficiency_provider import load_season_pbp_data

GAME_ID_COLUMNS = {"season", "season_type", "game_id", "play_id"}
DISPLAY_COLUMNS = [
    "play_id",
    "qtr",
    "game_seconds_remaining",
    "drive",
    "posteam",
    "defteam",
    "play_type",
    "desc",
    "yards_gained",
    "epa",
    "success",
    "total_home_score",
    "total_away_score",
]
SCORE_COLUMNS = {"qtr", "total_home_score", "total_away_score"}


def get_completed_game(game_id: str) -> dict[str, Any]:
    """Return one completed regular-season game or raise for invalid IDs."""

    with get_read_connection() as conn:
        rows = conn.execute("""
            SELECT
                game_id,
                season,
                week,
                gameday,
                gametime,
                home_team,
                away_team,
                home_score,
                away_score
            FROM schedules
            WHERE game_id = ?
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
            LIMIT 2
        """, [game_id]).fetchall()
    if not rows:
        raise ValueError("Selected game is not a completed regular-season game.")
    if len(rows) != 1:
        raise ValueError(f"Duplicate completed schedule game ID: {game_id}")

    columns = [
        "game_id",
        "season",
        "week",
        "gameday",
        "gametime",
        "home_team",
        "away_team",
        "home_score",
        "away_score",
    ]
    return dict(zip(columns, rows[0]))


def get_completed_game_plays(
    game_id: str,
    season: int | None = None,
) -> pl.DataFrame:
    """Load one game's regular-season PBP from the requested season only."""

    game = get_completed_game(game_id)
    game_season = int(game["season"])
    if season is not None and season != game_season:
        raise ValueError("Selected game does not belong to the requested season.")

    source = load_season_pbp_data(game_season)
    missing = GAME_ID_COLUMNS - set(source.columns)
    if missing:
        raise ValueError(
            f"Play-by-play data is missing columns: {sorted(missing)}"
        )

    plays = (
        source.filter(
            (pl.col("season") == game_season)
            & (pl.col("season_type") == "REG")
            & (pl.col("game_id").cast(pl.String) == game_id)
        )
        .sort("play_id")
    )
    if plays.is_empty():
        raise ValueError("No play-by-play records are available for this game.")
    if plays["play_id"].null_count():
        raise ValueError("Selected game has missing play identifiers.")
    if plays.select("play_id").is_duplicated().sum():
        raise ValueError("Selected game has duplicate play identifiers.")
    return plays


def get_quarter_scores(
    plays: pl.DataFrame,
    home_score: int,
    away_score: int,
) -> tuple[pd.DataFrame, str]:
    """Derive quarter score increments from recorded cumulative PBP scores."""

    if not SCORE_COLUMNS.issubset(plays.columns):
        missing = SCORE_COLUMNS - set(plays.columns)
        return (
            pd.DataFrame(columns=[
                "quarter",
                "home_points",
                "away_points",
                "status",
            ]),
            f"MISSING: source columns unavailable: {', '.join(sorted(missing))}",
        )

    source = (
        plays.select([
            "qtr",
            "play_id",
            "total_home_score",
            "total_away_score",
        ])
        .drop_nulls(subset=["qtr"])
        .sort(["qtr", "play_id"])
    )
    cumulative: dict[int, tuple[int, int]] = {}
    for row in source.iter_rows(named=True):
        home_value = row["total_home_score"]
        away_value = row["total_away_score"]
        if home_value is not None and away_value is not None:
            cumulative[int(row["qtr"])] = (
                int(home_value),
                int(away_value),
            )

    if not cumulative:
        return (
            pd.DataFrame(columns=[
                "quarter",
                "home_points",
                "away_points",
                "status",
            ]),
            "MISSING: no recorded quarter score values.",
        )

    rows = []
    previous_scores: tuple[int, int] | None = (0, 0)
    maximum_quarter = max(cumulative)
    for quarter in range(1, maximum_quarter + 1):
        current = cumulative.get(quarter)
        if current is None:
            rows.append({
                "quarter": f"Q{quarter}" if quarter <= 4 else f"OT{quarter - 4}",
                "home_points": None,
                "away_points": None,
                "status": "MISSING",
            })
            previous_scores = None
            continue

        current_home, current_away = current
        if previous_scores is None:
            rows.append({
                "quarter": f"Q{quarter}" if quarter <= 4 else f"OT{quarter - 4}",
                "home_points": None,
                "away_points": None,
                "status": "MISSING",
            })
            previous_scores = current
            continue

        previous_home, previous_away = previous_scores
        home_points = current_home - previous_home
        away_points = current_away - previous_away
        status = (
            "CONFLICTED"
            if home_points < 0 or away_points < 0
            else "CONFIRMED"
        )
        rows.append({
            "quarter": f"Q{quarter}" if quarter <= 4 else f"OT{quarter - 4}",
            "home_points": home_points,
            "away_points": away_points,
            "status": status,
        })
        previous_scores = current

    final_scores = cumulative[max(cumulative)]
    if final_scores != (home_score, away_score):
        return (
            pd.DataFrame(rows),
            "CONFLICTED: final play-by-play score does not match the schedule.",
        )
    return pd.DataFrame(rows), "CONFIRMED: final PBP score reconciles to schedule."


def get_scoring_drives(plays: pl.DataFrame) -> pd.DataFrame:
    """List recorded score changes with their PBP drive identifiers."""

    required = {"play_id", "total_home_score", "total_away_score"}
    if not required.issubset(plays.columns):
        return pd.DataFrame(columns=[
            "drive",
            "quarter",
            "scoring_team_side",
            "points",
            "play_id",
            "description",
            "status",
        ])

    columns = [
        name
        for name in (
            "play_id",
            "qtr",
            "drive",
            "desc",
            "total_home_score",
            "total_away_score",
        )
        if name in plays.columns
    ]
    events = []
    previous_home = 0
    previous_away = 0
    for row in plays.select(columns).sort("play_id").iter_rows(named=True):
        home_value = row["total_home_score"]
        away_value = row["total_away_score"]
        if home_value is None or away_value is None:
            continue
        current_home = int(home_value)
        current_away = int(away_value)
        home_points = current_home - previous_home
        away_points = current_away - previous_away
        if home_points > 0:
            events.append({
                "drive": (
                    str(row["drive"])
                    if row.get("drive") is not None
                    else None
                ),
                "quarter": row.get("qtr"),
                "scoring_team_side": "Home",
                "points": home_points,
                "play_id": row["play_id"],
                "description": row.get("desc"),
                "status": (
                    "CONFIRMED"
                    if row.get("drive") is not None
                    else "MISSING drive identifier"
                ),
            })
        if away_points > 0:
            events.append({
                "drive": (
                    str(row["drive"])
                    if row.get("drive") is not None
                    else None
                ),
                "quarter": row.get("qtr"),
                "scoring_team_side": "Away",
                "points": away_points,
                "play_id": row["play_id"],
                "description": row.get("desc"),
                "status": (
                    "CONFIRMED"
                    if row.get("drive") is not None
                    else "MISSING drive identifier"
                ),
            })
        previous_home = current_home
        previous_away = current_away

    return pd.DataFrame(events, columns=[
        "drive",
        "quarter",
        "scoring_team_side",
        "points",
        "play_id",
        "description",
        "status",
    ])


def play_by_play_table(plays: pl.DataFrame) -> pd.DataFrame:
    """Return available play fields and preserve absent fields as MISSING."""

    result = plays.select([
        column for column in DISPLAY_COLUMNS if column in plays.columns
    ]).to_pandas()
    for column in DISPLAY_COLUMNS:
        if column not in result.columns:
            result[column] = None
    return result[DISPLAY_COLUMNS]


def records_to_json(records: pd.DataFrame) -> list[dict[str, Any]]:
    """Convert tabular records to JSON-safe dictionaries with null semantics."""

    return json.loads(records.to_json(orient="records", date_format="iso"))


def historical_game_json(
    game: dict[str, Any],
    quarter_scores: pd.DataFrame,
    scoring_drives: pd.DataFrame,
    play_by_play: pd.DataFrame,
    retrieval_timestamp: str | None,
    team_box_score: pd.DataFrame | None = None,
    player_box_score: pd.DataFrame | None = None,
    missing_fields: list[str] | None = None,
) -> str:
    """Serialize a completed-game report without inventing missing fields."""

    payload = {
        "source": "nflverse via nflreadpy",
        "retrieval_timestamp": retrieval_timestamp,
        "missing_fields": missing_fields or [],
        "game": game,
        "quarter_scores": records_to_json(quarter_scores),
        "scoring_drives": records_to_json(scoring_drives),
        "team_box_score": (
            records_to_json(team_box_score)
            if team_box_score is not None
            else []
        ),
        "player_box_score": (
            records_to_json(player_box_score)
            if player_box_score is not None
            else []
        ),
        "play_by_play": records_to_json(play_by_play),
    }
    return json.dumps(payload, indent=2, default=str)
