"""Manual, local-only forecasts from the frozen Elo configuration."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence
from zoneinfo import ZoneInfo

import pandas as pd

import database
from prediction_backtest import (
    ELO_MODEL_VERSION,
    FROZEN_ELO_CONFIG,
    elo_game_probabilities,
)
from prediction_pipeline import (
    capture_weekly_prediction_snapshot,
    home_win_target,
    logged_forecast_game_ids,
    parse_kickoff_utc,
    record_manual_forecasts,
)

FIRST_ELO_SEASON = 2016
CURRENT_SEASON = 2026
FEATURE_CUTOFF = timedelta(minutes=60)
KICKOFF_TZ = ZoneInfo("America/New_York")
FORECAST_SCHEMA_VERSION = "nfl-manual-elo-forecast-v1"


class NoUpcomingGamesError(ValueError):
    """Raised when no upcoming 2026 game can still be forecast before cutoff."""


@dataclass(frozen=True)
class ForecastBatch:
    """Forecasts for one upcoming regular-season week and their provenance."""

    season: int
    week: int
    issued_at_utc: str
    snapshot_id: str
    data_version: str
    forecasts: tuple[Mapping[str, Any], ...]
    dry_run: bool = False
    inserted: int = 0
    skipped: int = 0

    @property
    def latest_completed_week_used(self) -> int | None:
        """Latest completed 2026 week feeding the ratings, if any."""

        weeks = {
            forecast.get("latest_completed_week_used")
            for forecast in self.forecasts
        }
        weeks.discard(None)
        return max(weeks) if weeks else None


def _utc_datetime(value: object | None) -> datetime:
    """Return a timezone-aware UTC datetime."""

    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as error:
            raise ValueError("Forecast time must be an ISO timestamp.") from error
    else:
        raise TypeError("Forecast time must be a timezone-aware datetime.")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("Forecast time must include a timezone.")
    return parsed.astimezone(timezone.utc)


def _home_field(location: object) -> float:
    """Map recorded nflverse home/neutral venue values to the Elo feature."""

    if not isinstance(location, str):
        raise ValueError("Schedule location must be recorded as Home or Neutral.")
    normalized = location.strip().casefold()
    if normalized == "home":
        return 1.0
    if normalized == "neutral":
        return 0.0
    raise ValueError(f"Unsupported schedule location: {location!r}.")


def _hash_json(value: object) -> str:
    """Hash deterministic, compact JSON provenance."""

    serialized = json.dumps(
        value,
        default=str,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _latest_pbp_versions(
    manifest_rows: Sequence[Sequence[object]],
    issued_at: datetime,
) -> dict[int, dict[str, str]]:
    """Select the latest archived PBP hash for each season as of issuance."""

    latest: dict[int, dict[str, str]] = {}
    for row in manifest_rows:
        season = int(row[0])
        source_hash = str(row[1])
        source_version = str(row[2])
        retrieved_at = str(row[3])
        parsed_retrieved_at = _utc_datetime(retrieved_at)
        if parsed_retrieved_at > issued_at:
            raise ValueError(
                f"PBP source for {season} was retrieved after forecast time."
            )
        current = latest.get(season)
        if (
            current is None
            or parsed_retrieved_at
            > _utc_datetime(current["retrieved_at_utc"])
        ):
            latest[season] = {
                "sha256": source_hash,
                "source_version": source_version,
                "retrieved_at_utc": retrieved_at,
            }
    if CURRENT_SEASON not in latest:
        raise ValueError("No archived 2026 PBP version is available locally.")
    return latest


def _schedule_material(
    rows: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Return the exact schedule fields used to build the Elo ratings."""

    fields = (
        "game_id",
        "season",
        "week",
        "gameday",
        "gametime",
        "home_team",
        "away_team",
        "home_score",
        "away_score",
        "location",
    )
    material = []
    for row in sorted(
        rows,
        key=lambda item: (
            int(item["season"]),
            int(item["week"]),
            str(item["game_id"]),
        ),
    ):
        record = {}
        for field in fields:
            value = row.get(field)
            if value is None or pd.isna(value):
                value = None
            elif hasattr(value, "item"):
                value = value.item()
            record[field] = value
        material.append(record)
    return material


def build_upcoming_week_forecasts(
    schedule_rows: Sequence[Mapping[str, Any]],
    *,
    issued_at_utc: object,
    snapshot_id: str,
    snapshot_source_hash: str,
    schedule_retrieved_at_utc: str,
    pbp_archive_versions: Mapping[int, Mapping[str, str]],
) -> ForecastBatch:
    """Build preliminary probabilities from completed Elo history and schedules."""

    issued_at = _utc_datetime(issued_at_utc)
    retrieved_at = _utc_datetime(schedule_retrieved_at_utc)
    if retrieved_at > issued_at:
        raise ValueError("Schedule data was retrieved after forecast time.")
    if not snapshot_id.strip() or not snapshot_source_hash.strip():
        raise ValueError("A local source snapshot is required.")
    if CURRENT_SEASON not in pbp_archive_versions:
        raise ValueError("No archived 2026 PBP version is available locally.")
    archive_versions: dict[str, dict[str, str]] = {}
    for season, source in sorted(pbp_archive_versions.items()):
        required_source_fields = {
            "sha256",
            "source_version",
            "retrieved_at_utc",
        }
        if required_source_fields - set(source):
            raise ValueError(
                f"PBP version metadata for {season} is incomplete."
            )
        source_retrieved_at = _utc_datetime(source["retrieved_at_utc"])
        if source_retrieved_at > issued_at:
            raise ValueError(
                f"PBP source for {season} was retrieved after forecast time."
            )
        archive_versions[str(season)] = {
            field: str(source[field])
            for field in required_source_fields
        }

    parsed_rows: list[dict[str, Any]] = []
    for source_row in schedule_rows:
        if source_row.get("game_type") != "REG":
            continue
        try:
            season = int(source_row["season"])
            week = int(source_row["week"])
            kickoff = parse_kickoff_utc(source_row)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(
                "Regular-season schedules require valid season, week, "
                "date, and kickoff fields."
            ) from error
        if not FIRST_ELO_SEASON <= season <= CURRENT_SEASON:
            continue
        game_id = source_row.get("game_id")
        home_team = source_row.get("home_team")
        away_team = source_row.get("away_team")
        if (
            not isinstance(game_id, str)
            or not game_id.strip()
            or not isinstance(home_team, str)
            or not home_team.strip()
            or not isinstance(away_team, str)
            or not away_team.strip()
            or home_team == away_team
        ):
            raise ValueError("Schedule games require valid IDs and team codes.")
        if week < 1:
            raise ValueError("Schedule weeks must be positive integers.")
        row = dict(source_row)
        row.update({
            "game_id": game_id,
            "season": season,
            "week": week,
            "home_team": home_team,
            "away_team": away_team,
            "kickoff_utc": kickoff.isoformat(),
            "home_field": _home_field(source_row.get("location")),
        })
        home_score = source_row.get("home_score")
        away_score = source_row.get("away_score")
        home_missing = pd.isna(home_score)
        away_missing = pd.isna(away_score)
        if home_missing != away_missing and kickoff > issued_at:
            raise ValueError(
                f"Future game {game_id} has a partially recorded score."
            )
        row["target_home_win"] = home_win_target(home_score, away_score)
        row["_kickoff"] = kickoff
        parsed_rows.append(row)

    future_games = [
        row for row in parsed_rows
        if row["season"] == CURRENT_SEASON
        and row["_kickoff"] > issued_at
        and pd.isna(row["home_score"])
        and pd.isna(row["away_score"])
    ]
    if not future_games:
        raise NoUpcomingGamesError(
            "No upcoming 2026 regular-season games are archived."
        )
    target_week = min(row["week"] for row in future_games)
    target_games = [
        row for row in future_games if row["week"] == target_week
    ]
    eligible_games = [
        row for row in target_games
        if issued_at <= row["_kickoff"] - FEATURE_CUTOFF
    ]
    if not eligible_games:
        raise NoUpcomingGamesError(
            f"No games in upcoming week {target_week} remain before the "
            "60-minute feature cutoff."
        )

    history = [
        row for row in parsed_rows
        if row["target_home_win"] is not None
        and row["_kickoff"] <= issued_at
        and (
            row["season"] < CURRENT_SEASON
            or (
                row["season"] == CURRENT_SEASON
                and row["week"] < target_week
            )
        )
    ]
    available_history_seasons = {row["season"] for row in history}
    missing_seasons = sorted(
        set(range(FIRST_ELO_SEASON, CURRENT_SEASON))
        - available_history_seasons
    )
    if missing_seasons:
        raise ValueError(
            "Frozen Elo requires completed regular-season history for "
            f"2016-2025; missing seasons: {missing_seasons}."
        )
    completed_current_season_weeks = [
        row["week"] for row in history
        if row["season"] == CURRENT_SEASON
    ]
    latest_completed_week_used = (
        max(completed_current_season_weeks)
        if completed_current_season_weeks
        else None
    )

    model_rows = [
        {
            "game_id": row["game_id"],
            "season": row["season"],
            "week": row["week"],
            "kickoff_utc": row["kickoff_utc"],
            "home_team": row["home_team"],
            "away_team": row["away_team"],
            "home_field": row["home_field"],
            "target_home_win": row["target_home_win"],
        }
        for row in history
    ]
    model_rows.extend(
        {
            "game_id": row["game_id"],
            "season": row["season"],
            "week": row["week"],
            "kickoff_utc": row["kickoff_utc"],
            "home_team": row["home_team"],
            "away_team": row["away_team"],
            "home_field": row["home_field"],
            "target_home_win": None,
        }
        for row in target_games
    )
    probabilities = {
        row["game_id"]: row
        for row in elo_game_probabilities(
            pd.DataFrame(model_rows),
            FROZEN_ELO_CONFIG,
        )
    }

    rating_schedule = _schedule_material(history + target_games)
    schedule_hash = _hash_json(rating_schedule)
    data_version = _hash_json({
        "snapshot_id": snapshot_id,
        "snapshot_source_hash": snapshot_source_hash,
        "elo_schedule_sha256": schedule_hash,
        "schedule_retrieved_at_utc": schedule_retrieved_at_utc,
        "pbp_archive_versions": archive_versions,
    })
    issued = issued_at.isoformat()
    forecast_records: list[dict[str, Any]] = []
    for game in sorted(
        eligible_games,
        key=lambda row: (row["_kickoff"], row["game_id"]),
    ):
        probability_row = probabilities[game["game_id"]]
        kickoff = game["_kickoff"]
        cutoff = kickoff - FEATURE_CUTOFF
        forecast_id = _hash_json({
            "game_id": game["game_id"],
            "issued_at_utc": issued,
            "model_version": ELO_MODEL_VERSION,
            "data_version": data_version,
        })
        payload = {
            "schema_version": FORECAST_SCHEMA_VERSION,
            "preliminary": True,
            "status": "preliminary_source_vintage_unverified",
            "source_vintage_verified": False,
            "model": {
                "version": ELO_MODEL_VERSION,
                "algorithm": "Elo",
                "parameters": asdict(FROZEN_ELO_CONFIG),
                "initial_rating_season": FIRST_ELO_SEASON,
                "same_week_results_used": False,
            },
            "data": {
                "version": data_version,
                "snapshot_id": snapshot_id,
                "snapshot_source_hash": snapshot_source_hash,
                "elo_schedule_sha256": schedule_hash,
                "schedule_retrieved_at_utc": schedule_retrieved_at_utc,
                "pbp_archive_versions": archive_versions,
                "pbp_features_used_by_elo": False,
                "elo_history_games": len(history),
                "latest_completed_season_used": (
                    CURRENT_SEASON
                    if latest_completed_week_used is not None
                    else None
                ),
                "latest_completed_week_used": latest_completed_week_used,
            },
            "game": {
                "game_id": game["game_id"],
                "season": CURRENT_SEASON,
                "week": target_week,
                "home_team": game["home_team"],
                "away_team": game["away_team"],
                "kickoff_utc": kickoff.isoformat(),
                "feature_cutoff_utc": cutoff.isoformat(),
                "home_rating_before_week": probability_row["home_rating"],
                "away_rating_before_week": probability_row["away_rating"],
            },
            "p_home_win": probability_row["p_home_win"],
        }
        forecast_records.append({
            "forecast_id": forecast_id,
            "game_id": game["game_id"],
            "season": CURRENT_SEASON,
            "week": target_week,
            "away_team": game["away_team"],
            "home_team": game["home_team"],
            "kickoff_utc": kickoff.isoformat(),
            "kickoff_et": kickoff.astimezone(KICKOFF_TZ).strftime(
                "%Y-%m-%d %I:%M %p ET"
            ),
            "feature_cutoff_utc": cutoff.isoformat(),
            "issued_at_utc": issued,
            "p_home_win": probability_row["p_home_win"],
            "latest_completed_week_used": latest_completed_week_used,
            "snapshot_id": snapshot_id,
            "data_version": data_version,
            "model_version": ELO_MODEL_VERSION,
            "payload": payload,
        })
    return ForecastBatch(
        season=CURRENT_SEASON,
        week=target_week,
        issued_at_utc=issued,
        snapshot_id=snapshot_id,
        data_version=data_version,
        forecasts=tuple(forecast_records),
    )


def generate_upcoming_week_forecasts(
    issued_at_utc: object | None = None,
    *,
    dry_run: bool = False,
) -> ForecastBatch:
    """Compute Elo probabilities from local data and log new forecasts.

    Games already logged for the same model and data version/snapshot are
    skipped, so repeated runs never duplicate rows. With ``dry_run=True`` the
    probabilities are computed but nothing is written to the database.
    """

    requested_time = _utc_datetime(issued_at_utc)
    snapshot = capture_weekly_prediction_snapshot(
        requested_time,
        persist=not dry_run,
    )
    issued_at = (
        requested_time
        if issued_at_utc is not None
        else datetime.now(timezone.utc)
    )
    snapshot_source_hash = snapshot.source_hash
    with database.get_connection() as connection:
        schedule_rows = connection.execute("""
            SELECT
                game_id, season, week, game_type, gameday, gametime,
                home_team, away_team, home_score, away_score, location
            FROM schedules
            WHERE season BETWEEN ? AND ?
              AND game_type = 'REG'
            ORDER BY season, week, game_id
        """, [FIRST_ELO_SEASON, CURRENT_SEASON]).df().to_dict("records")
        schedule_freshness = connection.execute("""
            SELECT retrieved_at
            FROM dataset_freshness
            WHERE dataset_name = 'schedules'
            ORDER BY retrieved_at DESC
            LIMIT 1
        """).fetchone()
        if schedule_freshness is None or schedule_freshness[0] is None:
            raise ValueError("Schedule retrieval timestamp is unavailable.")
        manifest_rows = connection.execute("""
            SELECT
                season, source_file_sha256, source_version, retrieved_at_utc
            FROM prediction_pbp_archive_manifest
            WHERE season BETWEEN ? AND ?
            ORDER BY season, retrieved_at_utc, source_file_sha256
        """, [FIRST_ELO_SEASON, CURRENT_SEASON]).fetchall()
    pbp_versions = _latest_pbp_versions(manifest_rows, issued_at)
    batch = build_upcoming_week_forecasts(
        schedule_rows,
        issued_at_utc=issued_at,
        snapshot_id=snapshot.snapshot_id,
        snapshot_source_hash=snapshot_source_hash,
        schedule_retrieved_at_utc=str(schedule_freshness[0]),
        pbp_archive_versions=pbp_versions,
    )
    if dry_run:
        skipped = len(logged_forecast_game_ids(batch.forecasts))
        return replace(batch, dry_run=True, skipped=skipped)
    inserted = record_manual_forecasts(
        batch.forecasts,
        explicit_opt_in=True,
    )
    return replace(
        batch,
        inserted=inserted,
        skipped=len(batch.forecasts) - inserted,
    )


def _csv_path(path: Path) -> Path:
    """Validate an explicit CSV destination without overwriting existing files."""

    resolved = path.expanduser()
    if resolved.exists():
        raise FileExistsError(f"Refusing to overwrite existing CSV: {resolved}")
    if not resolved.parent.is_dir():
        raise FileNotFoundError(
            f"CSV output directory does not exist: {resolved.parent}"
        )
    return resolved


def save_forecasts_csv(
    forecasts: Sequence[Mapping[str, Any]],
    path: Path,
) -> None:
    """Write the requested local CSV without replacing an existing file."""

    destination = _csv_path(path)
    fields = (
        "forecast_id",
        "game_id",
        "season",
        "week",
        "away_team",
        "home_team",
        "kickoff_et",
        "kickoff_utc",
        "p_home_win",
        "latest_completed_week_used",
        "issued_at_utc",
        "model_version",
        "data_version",
        "snapshot_id",
        "status",
    )
    with destination.open("x", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fields)
        writer.writeheader()
        for forecast in forecasts:
            row = {
                field: forecast.get(field)
                for field in fields
            }
            row["status"] = "preliminary_source_vintage_unverified"
            writer.writerow(row)


def _print_forecasts(batch: ForecastBatch) -> None:
    """Print the requested matchup, kickoff, and home-win probability table."""

    print(
        "PRELIMINARY - historical source vintages are not point-in-time "
        "verified."
    )
    print(
        f"Model: {ELO_MODEL_VERSION}; data: {batch.data_version}; "
        f"week: {batch.season} Week {batch.week}"
    )
    rows = [
        {
            "game": f"{forecast['away_team']} @ {forecast['home_team']}",
            "kickoff": forecast["kickoff_et"],
            "home win probability": f"{forecast['p_home_win']:.1%}",
            "status": "preliminary",
        }
        for forecast in batch.forecasts
    ]
    print(pd.DataFrame(rows).to_string(index=False))
    if batch.dry_run:
        print(
            f"DRY RUN: nothing written. {batch.skipped} of "
            f"{len(batch.forecasts)} games are already logged and would be "
            "skipped."
        )
    else:
        print(
            f"Logged {batch.inserted} new forecasts; skipped "
            f"{batch.skipped} already logged."
        )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the forecast command only after an explicit generation flag."""

    parser = argparse.ArgumentParser(
        description="Generate local preliminary frozen-Elo NFL forecasts."
    )
    parser.add_argument(
        "--generate",
        action="store_true",
        help="explicitly generate and store forecasts for the next 2026 week",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the forecast table without writing anything to the log",
    )
    parser.add_argument(
        "--save-csv",
        type=Path,
        metavar="PATH",
        help="also save the output to a new local CSV file",
    )
    args = parser.parse_args(argv)
    if args.generate == args.dry_run:
        parser.error(
            "Pass exactly one of --generate or --dry-run; no forecast data "
            "was written."
        )
    if args.save_csv is not None:
        _csv_path(args.save_csv)

    batch = generate_upcoming_week_forecasts(dry_run=args.dry_run)
    _print_forecasts(batch)
    if args.save_csv is not None:
        save_forecasts_csv(batch.forecasts, args.save_csv)
        print(f"CSV saved to {args.save_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
