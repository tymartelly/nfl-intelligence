"""Offline, as-of-kickoff NFL feature snapshots and provenance checks."""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Mapping, Sequence
from zoneinfo import ZoneInfo

import pandas as pd

import database
from prediction_pbp_archive import feature_filter_version
from team_aliases import normalize_team

FEATURE_SCHEMA_VERSION = "nfl-game-features-v2"
SNAPSHOT_SCHEMA_VERSION = "nfl-input-snapshot-v2"
AUTOMATIC_FORECASTING_ENABLED = False
SNAPSHOT_SEASONS = (2025, 2026)
KICKOFF_TZ = ZoneInfo("America/New_York")

FEATURE_COLUMNS: tuple[str, ...] = (
    "offense_adj_epa_per_play_diff",
    "offense_adj_success_rate_diff",
    "defense_adj_epa_allowed_per_play_diff",
    "defense_adj_success_rate_allowed_diff",
    "turnovers_per_game_diff",
    "rest_days_diff",
    "home_field",
    "custom_epa_rating_diff",
    "qb_epa_per_dropback_diff",
    "qb_secondary_rating_diff",
    "home_qb_change",
    "away_qb_change",
    "qb_production_diff",
    "rb_production_diff",
    "wr_production_diff",
    "te_production_diff",
    "def_vs_qb_yards_allowed_diff",
    "def_vs_qb_half_ppr_diff",
    "def_vs_rb_yards_allowed_diff",
    "def_vs_rb_half_ppr_diff",
    "def_vs_wr_yards_allowed_diff",
    "def_vs_wr_half_ppr_diff",
    "def_vs_te_yards_allowed_diff",
    "def_vs_te_half_ppr_diff",
    "head_to_head_residual",
)

FEATURE_UNAVAILABLE_REASONS = {
    "offense_adj_epa_per_play_diff": (
        "Archived PBP is present; a selected, development-tuned team-rating "
        "configuration is not yet attached to prospective snapshots."
    ),
    "offense_adj_success_rate_diff": (
        "Archived PBP is present; a selected, development-tuned team-rating "
        "configuration is not yet attached to prospective snapshots."
    ),
    "defense_adj_epa_allowed_per_play_diff": (
        "Archived PBP is present; a selected, development-tuned team-rating "
        "configuration is not yet attached to prospective snapshots."
    ),
    "defense_adj_success_rate_allowed_diff": (
        "Archived PBP is present; a selected, development-tuned team-rating "
        "configuration is not yet attached to prospective snapshots."
    ),
    "custom_epa_rating_diff": (
        "The custom EPA rating depends on the selected PBP-derived team "
        "rating configuration."
    ),
    "qb_epa_per_dropback_diff": (
        "No local PBP dropback records or archived pre-cutoff starter snapshots."
    ),
    "qb_secondary_rating_diff": (
        "No archived pre-cutoff expected-starter and QB support snapshot."
    ),
    "home_qb_change": (
        "No archived pre-cutoff depth chart or previous-starter identifier."
    ),
    "away_qb_change": (
        "No archived pre-cutoff depth chart or previous-starter identifier."
    ),
    "qb_production_diff": (
        "Expected QB starter source is unavailable at the required cutoff."
    ),
    "rb_production_diff": (
        "Expected RB starters and expected-usage weights are not archived."
    ),
    "wr_production_diff": (
        "Expected WR starters and expected-usage weights are not archived."
    ),
    "te_production_diff": (
        "Expected TE starters and expected-usage weights are not archived."
    ),
    "def_vs_qb_yards_allowed_diff": (
        "Pre-cutoff player-position data and approved adjustment snapshots "
        "are unavailable."
    ),
    "def_vs_qb_half_ppr_diff": (
        "Pre-cutoff player-position data and approved adjustment snapshots "
        "are unavailable."
    ),
    "def_vs_rb_yards_allowed_diff": (
        "Pre-cutoff player-position data and approved adjustment snapshots "
        "are unavailable."
    ),
    "def_vs_rb_half_ppr_diff": (
        "Pre-cutoff player-position data and approved adjustment snapshots "
        "are unavailable."
    ),
    "def_vs_wr_yards_allowed_diff": (
        "Pre-cutoff player-position data and approved adjustment snapshots "
        "are unavailable."
    ),
    "def_vs_wr_half_ppr_diff": (
        "Pre-cutoff player-position data and approved adjustment snapshots "
        "are unavailable."
    ),
    "def_vs_te_yards_allowed_diff": (
        "Pre-cutoff player-position data and approved adjustment snapshots "
        "are unavailable."
    ),
    "def_vs_te_half_ppr_diff": (
        "Pre-cutoff player-position data and approved adjustment snapshots "
        "are unavailable."
    ),
    "head_to_head_residual": (
        "Requires a pregame rating residual; it is not derived from the "
        "selected game's result."
    ),
}

_SNAPSHOT_QUERIES: dict[str, tuple[str, str]] = {
    "schedules": (
        """
        SELECT
            game_id, season, game_type, week, gameday, gametime,
            away_team, away_score, home_team, home_score, location,
            away_rest, home_rest
        FROM schedules
        WHERE season IN (2025, 2026)
        ORDER BY season, game_id
        """,
        "season|game_id",
    ),
    "team_stats": (
        """
        SELECT * FROM team_stats
        WHERE season IN (2025, 2026)
          AND season_type = 'REG'
        ORDER BY season, game_id, team
        """,
        "season|game_id|team",
    ),
    "player_stats": (
        """
        SELECT * FROM player_stats
        WHERE season IN (2025, 2026)
          AND season_type = 'REG'
        ORDER BY season, game_id, player_id, team
        """,
        "season|game_id|player_id|team",
    ),
    "rosters": (
        """
        SELECT * FROM rosters
        WHERE season IN (2025, 2026)
        ORDER BY season, gsis_id, team, position
        """,
        "season|gsis_id|team|position",
    ),
}

_PBP_MANIFEST_QUERY = (
    """
    SELECT
        season, source_file_sha256, source_version, source_filename,
        retrieved_at_utc, source_size_bytes, source_row_count,
        archived_row_count, archive_schema_version, projected_columns_json
    FROM prediction_pbp_archive_manifest
    ORDER BY season, source_file_sha256
    """,
    "season|source_file_sha256",
)


@dataclass(frozen=True)
class SnapshotResult:
    """Summary of a content-addressed, append-only weekly source snapshot."""

    snapshot_id: str
    snapshot_week: str
    captured_at_utc: str
    source_hash: str
    row_counts: Mapping[str, int]
    feature_rows: int
    created: bool


class ForecastingDisabledError(RuntimeError):
    """Raised when a forecast write bypasses the explicit local Elo opt-in."""


def _utc_datetime(value: object, *, field_name: str) -> datetime:
    """Parse a timezone-aware timestamp and normalize it to UTC."""

    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        normalized = value.replace("Z", "+00:00")
        try:
            parsed = datetime.fromisoformat(normalized)
        except ValueError as error:
            raise ValueError(f"{field_name} must be an ISO timestamp.") from error
    else:
        raise TypeError(f"{field_name} must be a timezone-aware datetime.")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field_name} must include a timezone.")
    return parsed.astimezone(timezone.utc)


def parse_kickoff_utc(game: Mapping[str, Any]) -> datetime:
    """Convert nflverse's Eastern schedule date/time to an aware UTC instant."""

    game_day = game.get("gameday")
    game_time = game.get("gametime")
    if not isinstance(game_day, (str, date)) or not isinstance(game_time, str):
        raise ValueError("A valid schedule date and kickoff time are required.")
    try:
        local_date = (
            game_day
            if isinstance(game_day, date)
            else date.fromisoformat(game_day)
        )
        local_time = time.fromisoformat(game_time)
    except ValueError as error:
        raise ValueError("Schedule date/time could not be parsed.") from error
    return datetime.combine(
        local_date,
        local_time,
        tzinfo=KICKOFF_TZ,
    ).astimezone(timezone.utc)


def home_win_target(
    home_score: object,
    away_score: object,
) -> int | None:
    """Return a binary home-win label; ties and incomplete games are excluded."""

    if pd.isna(home_score) or pd.isna(away_score):
        return None
    home = float(home_score)
    away = float(away_score)
    if not math.isfinite(home) or not math.isfinite(away) or home == away:
        return None
    return int(home > away)


def assert_feature_timestamps_before_cutoff(
    feature_available_at: Mapping[str, object],
    feature_cutoff_utc: object,
) -> None:
    """Reject any feature-source timestamp after the game's forecast cutoff."""

    cutoff = _utc_datetime(
        feature_cutoff_utc,
        field_name="feature_cutoff_utc",
    )
    for feature, timestamp in feature_available_at.items():
        if timestamp is None:
            continue
        available_at = _utc_datetime(
            timestamp,
            field_name=f"{feature}.available_at",
        )
        if available_at > cutoff:
            raise ValueError(
                f"Feature {feature!r} was not available by its cutoff."
            )


def _source_timestamp(
    source_available_at: Mapping[str, object],
    source: str,
    cutoff: datetime,
) -> str | None:
    """Return a usable source timestamp only when it precedes the cutoff."""

    value = source_available_at.get(source)
    if value is None:
        return None
    try:
        parsed = _utc_datetime(value, field_name=f"{source}.available_at")
    except (TypeError, ValueError):
        return None
    return parsed.isoformat() if parsed <= cutoff else None


def _numeric(value: object) -> float | None:
    """Return a finite numeric value without turning missing values into zero."""

    if value is None or pd.isna(value):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _unavailable(reason: str, source: str | None = None) -> dict[str, Any]:
    """Describe a missing feature without attaching a post-cutoff timestamp."""

    return {
        "available": False,
        "reason": reason,
        "source": source,
        "available_at": None,
    }


def _available(
    value: object,
    *,
    source: str,
    available_at: str,
    support: Mapping[str, int] | None = None,
) -> dict[str, Any]:
    """Describe a recorded feature and its source support."""

    return {
        "available": True,
        "reason": None,
        "source": source,
        "available_at": available_at,
        "support": dict(support or {}),
    }


def _completed_games_before_cutoff(
    schedules: pd.DataFrame,
    season: int,
    cutoff: datetime,
) -> pd.DataFrame:
    """Select same-season completed games whose kickoff preceded cutoff."""

    required = {
        "season",
        "game_id",
        "game_type",
        "gameday",
        "gametime",
        "home_score",
        "away_score",
    }
    if not required.issubset(schedules.columns):
        return pd.DataFrame()
    season_rows = schedules.loc[
        (pd.to_numeric(schedules["season"], errors="coerce") == season)
        & (schedules["game_type"] == "REG")
        & schedules["home_score"].notna()
        & schedules["away_score"].notna()
    ]
    eligible_ids = []
    for game in season_rows.to_dict("records"):
        try:
            prior_kickoff = parse_kickoff_utc(game)
        except (TypeError, ValueError):
            continue
        if prior_kickoff < cutoff:
            eligible_ids.append(str(game["game_id"]))
    return season_rows.loc[
        season_rows["game_id"].astype(str).isin(eligible_ids)
    ].copy()


def _turnovers_per_game(
    team_stats: pd.DataFrame,
    prior_games: pd.DataFrame,
    team: str,
    season: int,
) -> tuple[float | None, int]:
    """Calculate recorded interceptions plus lost fumbles per prior game."""

    required = {
        "season",
        "season_type",
        "game_id",
        "team",
        "passing_interceptions",
        "fumbles_lost_total",
    }
    if not required.issubset(team_stats.columns) or prior_games.empty:
        return None, 0
    prior_ids = set(prior_games["game_id"].astype(str))
    rows = team_stats.loc[
        (pd.to_numeric(team_stats["season"], errors="coerce") == season)
        & (team_stats["season_type"] == "REG")
        & team_stats["game_id"].astype(str).isin(prior_ids)
        & team_stats["team"].map(normalize_team).eq(team)
    ]
    if rows.empty:
        return None, 0
    if rows["game_id"].astype(str).duplicated().any():
        return None, int(rows["game_id"].nunique())
    interceptions = pd.to_numeric(
        rows["passing_interceptions"],
        errors="coerce",
    )
    fumbles_lost = pd.to_numeric(
        rows["fumbles_lost_total"],
        errors="coerce",
    )
    games_played = int(rows["game_id"].nunique())
    if (
        games_played == 0
        or interceptions.isna().any()
        or fumbles_lost.isna().any()
    ):
        return None, games_played
    return float((interceptions + fumbles_lost).sum() / games_played), games_played


def build_game_feature_row(
    game: Mapping[str, Any],
    schedules: pd.DataFrame,
    team_stats: pd.DataFrame,
    source_available_at: Mapping[str, object],
    *,
    captured_at_utc: object,
) -> dict[str, Any]:
    """Build safe pre-kickoff fields and explicit availability for one game.

    Unresolved opponent-adjustment parameters and unavailable timestamped
    sources remain null. This function does not emit a forecast.
    """

    if game.get("game_type") != "REG":
        raise ValueError("Prediction features are limited to regular-season games.")
    game_id = game.get("game_id")
    season = game.get("season")
    week = game.get("week")
    if not isinstance(game_id, str) or not game_id.strip():
        raise ValueError("A non-empty game_id is required.")
    if isinstance(season, bool) or not isinstance(season, int):
        raise ValueError("A valid integer season is required.")
    if isinstance(week, bool) or not isinstance(week, int):
        raise ValueError("A valid integer week is required.")

    kickoff = parse_kickoff_utc(game)
    cutoff = kickoff - timedelta(minutes=60)
    captured = _utc_datetime(captured_at_utc, field_name="captured_at_utc")
    schedule_at = _source_timestamp(source_available_at, "schedules", cutoff)
    team_stats_at = _source_timestamp(source_available_at, "team_stats", cutoff)
    past_games = _completed_games_before_cutoff(schedules, season, cutoff)
    feature_values: dict[str, object] = {name: None for name in FEATURE_COLUMNS}
    availability: dict[str, dict[str, Any]] = {
        name: _unavailable(
            FEATURE_UNAVAILABLE_REASONS.get(
                name,
                "Required timestamped source data is unavailable.",
            )
        )
        for name in FEATURE_COLUMNS
    }
    support: dict[str, Any] = {
        "home_games_played": None,
        "away_games_played": None,
        "turnovers_home_games": 0,
        "turnovers_away_games": 0,
    }

    if captured > cutoff:
        unavailable_reason = "Snapshot was captured after the feature cutoff."
        for name in FEATURE_COLUMNS:
            feature_values[name] = None
            availability[name] = _unavailable(unavailable_reason)
        return {
            "feature_schema_version": FEATURE_SCHEMA_VERSION,
            "game_id": game_id,
            "season": season,
            "week": week,
            "kickoff_utc": kickoff.isoformat(),
            "feature_cutoff_utc": cutoff.isoformat(),
            "home_team": normalize_team(game.get("home_team")),
            "away_team": normalize_team(game.get("away_team")),
            "features": feature_values,
            "availability": availability,
            "feature_available_at": {},
            "support": support,
            "pbp_filter_version": feature_filter_version(),
            "pbp_feature_diagnostics": {
                "source_sha256": None,
                "source_retrieved_at_utc": None,
                "eligible_plays_before_game": None,
                "null_wp_plays_retained": None,
            },
            "source_vintage_verified": False,
            "target_home_win": home_win_target(
                game.get("home_score"),
                game.get("away_score"),
            ),
            "training_eligible": False,
        }

    if schedule_at is not None:
        home_rest = _numeric(game.get("home_rest"))
        away_rest = _numeric(game.get("away_rest"))
        if home_rest is not None and away_rest is not None:
            feature_values["rest_days_diff"] = home_rest - away_rest
            availability["rest_days_diff"] = _available(
                feature_values["rest_days_diff"],
                source="schedules",
                available_at=schedule_at,
            )

        location = str(game.get("location") or "").strip().lower()
        if location in {"home", "neutral"}:
            feature_values["home_field"] = int(location == "home")
            availability["home_field"] = _available(
                feature_values["home_field"],
                source="schedules.location",
                available_at=schedule_at,
            )

    home_team = normalize_team(game.get("home_team"))
    away_team = normalize_team(game.get("away_team"))
    if (
        schedule_at is not None
        and team_stats_at is not None
        and home_team
        and away_team
    ):
        turnover_at = max(
            _utc_datetime(schedule_at, field_name="schedules.available_at"),
            _utc_datetime(team_stats_at, field_name="team_stats.available_at"),
        ).isoformat()
        home_turnovers, home_games = _turnovers_per_game(
            team_stats,
            past_games,
            home_team,
            season,
        )
        away_turnovers, away_games = _turnovers_per_game(
            team_stats,
            past_games,
            away_team,
            season,
        )
        support["home_games_played"] = home_games
        support["away_games_played"] = away_games
        support["turnovers_home_games"] = home_games
        support["turnovers_away_games"] = away_games
        if home_turnovers is not None and away_turnovers is not None:
            feature_values["turnovers_per_game_diff"] = (
                home_turnovers - away_turnovers
            )
            availability["turnovers_per_game_diff"] = _available(
                feature_values["turnovers_per_game_diff"],
                source="schedules+team_stats",
                available_at=turnover_at,
                support={
                    "home_games_played": home_games,
                    "away_games_played": away_games,
                },
            )

    feature_available_at = {
        name: details["available_at"]
        for name, details in availability.items()
        if details["available"]
    }
    assert_feature_timestamps_before_cutoff(feature_available_at, cutoff)
    return {
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "game_id": game_id,
        "season": season,
        "week": week,
        "kickoff_utc": kickoff.isoformat(),
        "feature_cutoff_utc": cutoff.isoformat(),
        "home_team": home_team,
        "away_team": away_team,
        "features": feature_values,
        "availability": availability,
        "feature_available_at": feature_available_at,
        "support": support,
        "pbp_filter_version": feature_filter_version(),
        "pbp_feature_diagnostics": {
            "source_sha256": None,
            "source_retrieved_at_utc": None,
            "eligible_plays_before_game": None,
            "null_wp_plays_retained": None,
        },
        "source_vintage_verified": False,
        "target_home_win": home_win_target(
            game.get("home_score"),
            game.get("away_score"),
        ),
        "training_eligible": home_win_target(
            game.get("home_score"),
            game.get("away_score"),
        ) is not None,
    }


def _json_value(value: object) -> object:
    """Convert database scalar values into strict JSON-compatible values."""

    if value is None:
        return None
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def _json_dump(value: object) -> str:
    """Serialize values deterministically and reject non-standard NaN JSON."""

    return json.dumps(
        value,
        default=_json_value,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )


def _create_prediction_tables(connection: Any) -> None:
    """Create append-only snapshot and future forecast/market schemas."""

    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_snapshot_manifest (
            snapshot_id VARCHAR PRIMARY KEY,
            snapshot_week VARCHAR NOT NULL,
            captured_at_utc VARCHAR NOT NULL,
            schema_version VARCHAR NOT NULL,
            source_hash VARCHAR NOT NULL,
            source_metadata_json VARCHAR NOT NULL,
            row_counts_json VARCHAR NOT NULL,
            feature_row_count INTEGER NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_snapshot_records (
            snapshot_id VARCHAR NOT NULL,
            dataset_name VARCHAR NOT NULL,
            record_key VARCHAR NOT NULL,
            source_available_at_utc VARCHAR,
            payload_json VARCHAR NOT NULL,
            PRIMARY KEY (snapshot_id, dataset_name, record_key)
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_feature_snapshots (
            snapshot_id VARCHAR NOT NULL,
            game_id VARCHAR NOT NULL,
            feature_cutoff_utc VARCHAR NOT NULL,
            feature_schema_version VARCHAR NOT NULL,
            feature_row_json VARCHAR NOT NULL,
            PRIMARY KEY (snapshot_id, game_id)
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_market_snapshots (
            market_snapshot_id VARCHAR PRIMARY KEY,
            source VARCHAR NOT NULL,
            game_id VARCHAR NOT NULL,
            market_ticker VARCHAR,
            series_ticker VARCHAR,
            market_description VARCHAR,
            home_team_side VARCHAR,
            snapshot_kind VARCHAR NOT NULL
                CHECK (snapshot_kind = 'forecast_cutoff'),
            quote_ts_utc VARCHAR NOT NULL,
            retrieved_at_utc VARCHAR,
            entered_by VARCHAR,
            yes_bid DOUBLE,
            yes_ask DOUBLE,
            no_bid DOUBLE,
            no_ask DOUBLE,
            yes_bid_size DOUBLE,
            yes_ask_size DOUBLE,
            no_bid_size DOUBLE,
            no_ask_size DOUBLE,
            last_price DOUBLE,
            volume DOUBLE,
            open_interest DOUBLE,
            p_market_home DOUBLE,
            mid DOUBLE,
            spread DOUBLE,
            payload_json VARCHAR NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_forecast_log (
            forecast_id VARCHAR PRIMARY KEY,
            game_id VARCHAR NOT NULL,
            issued_at_utc VARCHAR NOT NULL,
            kickoff_utc VARCHAR NOT NULL,
            feature_cutoff_utc VARCHAR NOT NULL,
            snapshot_id VARCHAR NOT NULL,
            data_version VARCHAR,
            model_version VARCHAR NOT NULL,
            p_home_win DOUBLE NOT NULL,
            market_source VARCHAR,
            market_probability DOUBLE,
            edge DOUBLE,
            fee_component DOUBLE,
            half_spread_component DOUBLE,
            calibration_bound_component DOUBLE,
            fee_schedule_source VARCHAR,
            fee_verified_on VARCHAR,
            fee_config_version VARCHAR,
            decision VARCHAR NOT NULL,
            payload_json VARCHAR NOT NULL
        )
    """)
    connection.execute("""
        ALTER TABLE prediction_forecast_log
        ADD COLUMN IF NOT EXISTS data_version VARCHAR
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_forecast_grades (
            forecast_id VARCHAR PRIMARY KEY,
            graded_at_utc VARCHAR NOT NULL,
            home_win INTEGER NOT NULL,
            brier_score DOUBLE NOT NULL,
            log_loss DOUBLE NOT NULL,
            calibration_bin VARCHAR,
            clv DOUBLE,
            closing_market_source VARCHAR,
            closing_market_probability DOUBLE,
            closing_quote_ts_utc VARCHAR,
            closing_snapshot_json VARCHAR,
            payload_json VARCHAR NOT NULL
        )
    """)
    connection.execute("""
        ALTER TABLE prediction_forecast_log
        ADD COLUMN IF NOT EXISTS fee_schedule_source VARCHAR
    """)
    connection.execute("""
        ALTER TABLE prediction_forecast_log
        ADD COLUMN IF NOT EXISTS fee_verified_on VARCHAR
    """)
    connection.execute("""
        ALTER TABLE prediction_forecast_log
        ADD COLUMN IF NOT EXISTS fee_config_version VARCHAR
    """)
    connection.execute("""
        ALTER TABLE prediction_forecast_grades
        ADD COLUMN IF NOT EXISTS closing_market_source VARCHAR
    """)
    connection.execute("""
        ALTER TABLE prediction_forecast_grades
        ADD COLUMN IF NOT EXISTS closing_market_probability DOUBLE
    """)
    connection.execute("""
        ALTER TABLE prediction_forecast_grades
        ADD COLUMN IF NOT EXISTS closing_quote_ts_utc VARCHAR
    """)
    connection.execute("""
        ALTER TABLE prediction_forecast_grades
        ADD COLUMN IF NOT EXISTS closing_snapshot_json VARCHAR
    """)


def _read_freshness(connection: Any) -> dict[str, str | None]:
    """Return exact UTC retrieval timestamps, not naive registry timestamps."""

    rows = connection.execute("""
        SELECT dataset_name, retrieved_at
        FROM dataset_freshness
    """).fetchall()
    return {
        str(dataset): str(retrieved_at) if retrieved_at is not None else None
        for dataset, retrieved_at in rows
    }


def _table_exists(connection: Any, table_name: str) -> bool:
    """Check whether an optional local DuckDB source table is available."""

    return bool(connection.execute("""
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_name = ?
    """, [table_name]).fetchone()[0])


def _snapshot_week(captured_at: datetime) -> str:
    """Format the UTC ISO week used to deduplicate unchanged weekly inputs."""

    iso = captured_at.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"


def _key_for_record(
    columns: Sequence[str],
    row: Sequence[object],
    key_spec: str,
    row_number: int,
) -> str:
    """Build deterministic record identifiers for copied source rows."""

    by_name = dict(zip(columns, row))
    key_parts = []
    for column in key_spec.split("|"):
        value = by_name.get(column)
        key_parts.append("" if value is None else str(_json_value(value)))
    key = "|".join(key_parts)
    return key if key.strip("|") else f"row-{row_number}"


def _query_hash_and_count(
    connection: Any,
    query: str,
    dataset: str,
    digest: Any,
) -> tuple[int, list[str]]:
    """Hash a bounded query result in chunks without pandas/PBP conversion."""

    cursor = connection.cursor()
    cursor.execute(query)
    columns = [item[0] for item in cursor.description]
    count = 0
    while True:
        chunk = cursor.fetchmany(1000)
        if not chunk:
            break
        for row in chunk:
            serialized = _json_dump(dict(zip(columns, row)))
            digest.update(dataset.encode("utf-8"))
            digest.update(b"\0")
            digest.update(serialized.encode("utf-8"))
            digest.update(b"\n")
            count += 1
    return count, columns


def _insert_query_records(
    connection: Any,
    snapshot_id: str,
    dataset: str,
    query: str,
    key_spec: str,
    source_timestamp: str | None,
) -> None:
    """Copy a local input table into the snapshot store in bounded batches."""

    cursor = connection.cursor()
    cursor.execute(query)
    columns = [item[0] for item in cursor.description]
    retrieved_index = (
        columns.index("retrieved_at_utc")
        if "retrieved_at_utc" in columns
        else None
    )
    row_number = 0
    while True:
        chunk = cursor.fetchmany(1000)
        if not chunk:
            break
        records = []
        for row in chunk:
            record_key = _key_for_record(
                columns,
                row,
                key_spec,
                row_number,
            )
            records.append((
                snapshot_id,
                dataset,
                record_key,
                (
                    str(row[retrieved_index])
                    if retrieved_index is not None
                    and row[retrieved_index] is not None
                    else source_timestamp
                ),
                _json_dump(dict(zip(columns, row))),
            ))
            row_number += 1
        connection.executemany("""
            INSERT INTO prediction_snapshot_records
            VALUES (?, ?, ?, ?, ?)
        """, records)


def _snapshot_current_features(
    connection: Any,
    snapshot_id: str,
    captured_at: datetime,
    source_timestamps: Mapping[str, str | None],
) -> int:
    """Persist as-of feature rows for upcoming 2026 regular-season games."""

    schedules = connection.execute("""
        SELECT *
        FROM schedules
        WHERE season = 2026 AND game_type = 'REG'
        ORDER BY week, game_id
    """).df()
    team_stats = connection.execute("""
        SELECT *
        FROM team_stats
        WHERE season = 2026 AND season_type = 'REG'
    """).df()
    pbp_team_games = pd.DataFrame()
    pbp_diagnostics = None
    pbp_retrieved_at = None
    pbp_source_hash = None
    if (
        _table_exists(connection, "prediction_pbp_archive_manifest")
        and _table_exists(connection, "prediction_pbp_archive")
    ):
        from prediction_features import build_team_game_table

        pbp_team_games, pbp_diagnostics = build_team_game_table(
            connection,
            start_season=2026,
            end_season=2026,
        )
        pbp_row = connection.execute("""
            SELECT source_file_sha256, retrieved_at_utc
            FROM prediction_pbp_archive_manifest
            WHERE season = 2026
            ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC
            LIMIT 1
        """).fetchone()
        if pbp_row is not None:
            pbp_source_hash = str(pbp_row[0])
            pbp_retrieved_at = str(pbp_row[1])
    feature_count = 0
    for game in schedules.to_dict("records"):
        if pd.notna(game.get("home_score")) or pd.notna(game.get("away_score")):
            continue
        try:
            kickoff = parse_kickoff_utc(game)
        except (TypeError, ValueError):
            continue
        cutoff = kickoff - timedelta(minutes=60)
        if cutoff <= captured_at:
            continue
        feature_row = build_game_feature_row(
            game,
            schedules,
            team_stats,
            source_timestamps,
            captured_at_utc=captured_at,
        )
        if (
            pbp_diagnostics is not None
            and not pbp_team_games.empty
            and pbp_source_hash is not None
            and pbp_retrieved_at is not None
            and _utc_datetime(
                pbp_retrieved_at,
                field_name="play_by_play.retrieved_at_utc",
            ) <= cutoff
        ):
            prior_pbp = pbp_team_games.loc[
                pbp_team_games["week"] < int(game["week"])
            ]
            feature_row["pbp_feature_diagnostics"] = {
                "source_sha256": pbp_source_hash,
                "source_retrieved_at_utc": pbp_retrieved_at,
                "eligible_plays_before_game": int(
                    prior_pbp["offensive_plays"].sum()
                ),
                "null_wp_plays_retained": int(
                    prior_pbp["null_wp_plays"].sum()
                ),
            }
        connection.execute("""
            INSERT INTO prediction_feature_snapshots
            VALUES (?, ?, ?, ?, ?)
        """, [
            snapshot_id,
            feature_row["game_id"],
            feature_row["feature_cutoff_utc"],
            feature_row["feature_schema_version"],
            _json_dump(feature_row),
        ])
        feature_count += 1
    return feature_count


def capture_weekly_prediction_snapshot(
    captured_at_utc: object | None = None,
    *,
    persist: bool = True,
) -> SnapshotResult:
    """Persist current local 2025-2026 inputs and future-game feature rows.

    This function performs no network access and never writes forecasts. Source
    records are copied into append-only tables and identified by a content hash.
    With ``persist=False`` only the content hash and snapshot ID are computed,
    and nothing is written to the database.
    """

    captured = _utc_datetime(
        captured_at_utc or datetime.now(timezone.utc),
        field_name="captured_at_utc",
    )
    week = _snapshot_week(captured)
    with database.get_connection() as connection:
        if persist:
            _create_prediction_tables(connection)
        freshness = _read_freshness(connection)
        snapshot_queries = dict(_SNAPSHOT_QUERIES)
        if (
            _table_exists(connection, "prediction_pbp_archive_manifest")
            and _table_exists(connection, "prediction_pbp_archive")
        ):
            snapshot_queries["pbp_archive_manifest"] = _PBP_MANIFEST_QUERY
        source_times = {
            name: freshness.get(name)
            for name in ("schedules", "team_stats", "player_stats", "rosters")
        }
        source_times["play_by_play"] = freshness.get("play_by_play")
        digest = hashlib.sha256()
        digest.update(_json_dump(source_times).encode("utf-8"))
        row_counts: dict[str, int] = {}
        source_columns: dict[str, list[str]] = {}
        for dataset, (query, _) in snapshot_queries.items():
            row_counts[dataset], source_columns[dataset] = (
                _query_hash_and_count(
                    connection,
                    query,
                    dataset,
                    digest,
                )
            )
        source_metadata = {
            name: {
                "retrieved_at_utc": source_times.get(name),
                "raw_records_persisted": name in snapshot_queries,
            }
            for name in (
                "schedules",
                "team_stats",
                "player_stats",
                "rosters",
                "play_by_play",
            )
        }
        source_metadata["play_by_play"]["note"] = (
            "The weekly snapshot records the source manifest hash; immutable "
            "projected PBP rows remain in prediction_pbp_archive."
        )
        source_metadata["play_by_play_archive"] = {
            "manifest_rows_snapshotted": (
                "pbp_archive_manifest" in snapshot_queries
            ),
            "filter_version": feature_filter_version(),
            "note": (
                "Raw PBP versions are append-only and selected by season "
                "and source hash; the weekly snapshot references their "
                "content hashes."
            ),
        }
        source_metadata["columns"] = source_columns
        source_hash = digest.hexdigest()
        snapshot_id = hashlib.sha256(
            f"{SNAPSHOT_SCHEMA_VERSION}|{week}|{source_hash}".encode("utf-8")
        ).hexdigest()

        existing = (
            connection.execute("""
                SELECT captured_at_utc, feature_row_count
                FROM prediction_snapshot_manifest
                WHERE snapshot_id = ?
            """, [snapshot_id]).fetchone()
            if _table_exists(connection, "prediction_snapshot_manifest")
            else None
        )
        if not persist and not existing:
            return SnapshotResult(
                snapshot_id=snapshot_id,
                snapshot_week=week,
                captured_at_utc=captured.isoformat(),
                source_hash=source_hash,
                row_counts=row_counts,
                feature_rows=0,
                created=False,
            )
        if existing:
            return SnapshotResult(
                snapshot_id=snapshot_id,
                snapshot_week=week,
                captured_at_utc=str(existing[0]),
                source_hash=source_hash,
                row_counts=row_counts,
                feature_rows=int(existing[1]),
                created=False,
            )

        connection.execute("BEGIN TRANSACTION")
        try:
            for dataset, (query, key_spec) in snapshot_queries.items():
                _insert_query_records(
                    connection,
                    snapshot_id,
                    dataset,
                    query,
                    key_spec,
                    source_times.get(dataset),
                )
            feature_count = _snapshot_current_features(
                connection,
                snapshot_id,
                captured,
                source_times,
            )
            connection.execute("""
                INSERT INTO prediction_snapshot_manifest
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                snapshot_id,
                week,
                captured.isoformat(),
                SNAPSHOT_SCHEMA_VERSION,
                source_hash,
                _json_dump(source_metadata),
                _json_dump(row_counts),
                feature_count,
            ])
            connection.execute("COMMIT")
        except Exception:
            connection.execute("ROLLBACK")
            raise

    return SnapshotResult(
        snapshot_id=snapshot_id,
        snapshot_week=week,
        captured_at_utc=captured.isoformat(),
        source_hash=source_hash,
        row_counts=row_counts,
        feature_rows=feature_count,
        created=True,
    )


def record_manual_forecasts(
    forecasts: Sequence[Mapping[str, Any]],
    *,
    explicit_opt_in: bool = False,
) -> int:
    """Append explicitly authorized, preliminary local forecasts for grading."""

    if not explicit_opt_in:
        raise ForecastingDisabledError(
            "Pass the explicit local-generation flag to record forecasts."
        )
    if not forecasts:
        raise ValueError("At least one forecast is required.")

    required = {
        "forecast_id",
        "game_id",
        "issued_at_utc",
        "kickoff_utc",
        "feature_cutoff_utc",
        "snapshot_id",
        "data_version",
        "model_version",
        "p_home_win",
        "payload",
    }
    prepared: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for forecast in forecasts:
        missing = required - set(forecast)
        if missing:
            raise ValueError(
                f"Forecast is missing fields: {sorted(missing)}"
            )
        forecast_id = str(forecast["forecast_id"]).strip()
        game_id = str(forecast["game_id"]).strip()
        snapshot_id = str(forecast["snapshot_id"]).strip()
        data_version = str(forecast["data_version"]).strip()
        model_version = str(forecast["model_version"]).strip()
        if not all((forecast_id, game_id, snapshot_id, data_version, model_version)):
            raise ValueError("Forecast identifiers and versions cannot be blank.")
        if forecast_id in seen_ids:
            raise ValueError("Forecast IDs must be unique within a batch.")
        seen_ids.add(forecast_id)

        issued_at = _utc_datetime(
            forecast["issued_at_utc"],
            field_name="issued_at_utc",
        )
        kickoff = _utc_datetime(
            forecast["kickoff_utc"],
            field_name="kickoff_utc",
        )
        cutoff = _utc_datetime(
            forecast["feature_cutoff_utc"],
            field_name="feature_cutoff_utc",
        )
        expected_cutoff = kickoff - timedelta(minutes=60)
        if cutoff != expected_cutoff:
            raise ValueError(
                "Forecast cutoff must be exactly 60 minutes before kickoff."
            )
        if issued_at > cutoff:
            raise ValueError("Forecast must be issued by its feature cutoff.")

        try:
            probability = float(forecast["p_home_win"])
        except (TypeError, ValueError) as error:
            raise ValueError("Home win probability must be numeric.") from error
        if not math.isfinite(probability) or not 0 <= probability <= 1:
            raise ValueError("Home win probability must be finite in [0, 1].")
        payload = forecast["payload"]
        if not isinstance(payload, Mapping) or payload.get("preliminary") is not True:
            raise ValueError("Forecast payload must mark the result preliminary.")
        payload_model = payload.get("model")
        payload_data = payload.get("data")
        if (
            not isinstance(payload_model, Mapping)
            or payload_model.get("version") != model_version
            or not isinstance(payload_data, Mapping)
            or payload_data.get("version") != data_version
            or payload_data.get("snapshot_id") != snapshot_id
        ):
            raise ValueError(
                "Forecast payload must match its model and data versions."
            )
        prepared.append({
            "forecast_id": forecast_id,
            "game_id": game_id,
            "issued_at_utc": issued_at.isoformat(),
            "kickoff_utc": kickoff.isoformat(),
            "feature_cutoff_utc": cutoff.isoformat(),
            "snapshot_id": snapshot_id,
            "data_version": data_version,
            "model_version": model_version,
            "p_home_win": probability,
            "payload_json": _json_dump(payload),
        })

    with database.get_connection() as connection:
        _create_prediction_tables(connection)
        for forecast in prepared:
            snapshot_row = connection.execute("""
                SELECT captured_at_utc
                FROM prediction_snapshot_manifest
                WHERE snapshot_id = ?
            """, [forecast["snapshot_id"]]).fetchone()
            if snapshot_row is None:
                raise ValueError(
                    "Forecast snapshot_id does not exist in the local manifest."
                )
            snapshot_time = _utc_datetime(
                str(snapshot_row[0]),
                field_name="snapshot.captured_at_utc",
            )
            issued_time = _utc_datetime(
                forecast["issued_at_utc"],
                field_name="issued_at_utc",
            )
            if snapshot_time > issued_time:
                raise ValueError(
                    "Forecast snapshot was captured after its issue time."
                )

        connection.execute("BEGIN TRANSACTION")
        inserted = 0
        try:
            for forecast in prepared:
                already_logged = connection.execute("""
                    SELECT 1
                    FROM prediction_forecast_log
                    WHERE game_id = ?
                      AND model_version = ?
                      AND (data_version = ? OR snapshot_id = ?)
                    LIMIT 1
                """, [
                    forecast["game_id"],
                    forecast["model_version"],
                    forecast["data_version"],
                    forecast["snapshot_id"],
                ]).fetchone()
                if already_logged:
                    continue
                inserted += 1
                connection.execute("""
                    INSERT INTO prediction_forecast_log (
                        forecast_id, game_id, issued_at_utc, kickoff_utc,
                        feature_cutoff_utc, snapshot_id, data_version,
                        model_version, p_home_win, market_source,
                        market_probability, edge, fee_component,
                        half_spread_component, calibration_bound_component,
                        fee_schedule_source, fee_verified_on,
                        fee_config_version, decision, payload_json
                    )
                    VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, NULL, NULL,
                        NULL, NULL, NULL, NULL, NULL, 'preliminary_only', ?
                    )
                """, [
                    forecast["forecast_id"],
                    forecast["game_id"],
                    forecast["issued_at_utc"],
                    forecast["kickoff_utc"],
                    forecast["feature_cutoff_utc"],
                    forecast["snapshot_id"],
                    forecast["data_version"],
                    forecast["model_version"],
                    forecast["p_home_win"],
                    forecast["payload_json"],
                ])
            connection.execute("COMMIT")
        except Exception:
            connection.execute("ROLLBACK")
            raise
    return inserted


def logged_forecast_game_ids(
    forecasts: Sequence[Mapping[str, Any]],
) -> set[str]:
    """Read-only: return games already logged for the same model and data/snapshot."""

    with database.get_connection() as connection:
        if not _table_exists(connection, "prediction_forecast_log"):
            return set()
        columns = {
            str(row[0])
            for row in connection.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_name = 'prediction_forecast_log'"
            ).fetchall()
        }
        logged: set[str] = set()
        for forecast in forecasts:
            conditions = ["snapshot_id = ?"]
            params = [
                forecast["game_id"],
                forecast["model_version"],
                forecast["snapshot_id"],
            ]
            if "data_version" in columns:
                conditions.append("data_version = ?")
                params.append(forecast["data_version"])
            row = connection.execute(
                "SELECT 1 FROM prediction_forecast_log WHERE game_id = ? "
                f"AND model_version = ? AND ({' OR '.join(conditions)}) LIMIT 1",
                params,
            ).fetchone()
            if row:
                logged.add(str(forecast["game_id"]))
    return logged


def record_forecast(*_args: object, **_kwargs: object) -> None:
    """Keep the generic forecast writer disabled; use the explicit Elo CLI."""

    raise ForecastingDisabledError(
        "Generic forecast writing is disabled; use the explicit local Elo "
        "generation command."
    )
