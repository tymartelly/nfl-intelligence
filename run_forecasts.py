"""Local scheduled wrapper for preliminary forecast logging.

Runs the existing generator against the local database only. It makes no
network requests and never publishes, commits, pushes, or deploys.
"""

from __future__ import annotations

import argparse
import sys
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Sequence

import database
import prediction_forecast

LOG_PATH = database.BASE_DIR / "logs" / "forecast_runs.log"
STALE_SCHEDULE_AFTER = timedelta(days=3)


def _schedule_age_warning(now: datetime) -> str | None:
    """Warn when completed-game results have not been refreshed recently."""

    try:
        with database.get_connection() as connection:
            row = connection.execute("""
                SELECT retrieved_at
                FROM dataset_freshness
                WHERE dataset_name = 'schedules'
                ORDER BY retrieved_at DESC
                LIMIT 1
            """).fetchone()
    except Exception as error:
        return f"Could not read schedule freshness: {error}"
    if row is None or row[0] is None:
        return "Schedule/results retrieval time is unavailable."
    retrieved = datetime.fromisoformat(str(row[0]).replace("Z", "+00:00"))
    if retrieved.tzinfo is None:
        retrieved = retrieved.replace(tzinfo=timezone.utc)
    if now - retrieved > STALE_SCHEDULE_AFTER:
        return (
            f"Completed-game results were last refreshed {retrieved.isoformat()}; "
            "run the local data sync if newer results are expected."
        )
    return None


def _append_log(path: Path, lines: Sequence[str]) -> None:
    """Append plain-text lines to the run log, creating its folder if needed."""

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as log_file:
        log_file.write("\n".join(lines) + "\n")


def run(dry_run: bool = False, log_path: Path = LOG_PATH) -> int:
    """Run one forecast pass; return 0 on success and 1 on failure."""

    started = datetime.now(timezone.utc)
    mode = "dry-run" if dry_run else "generate"
    collected: list[str] = []
    stale = _schedule_age_warning(started)
    if stale:
        collected.append(stale)
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            batch = prediction_forecast.generate_upcoming_week_forecasts(
                dry_run=dry_run
            )
        collected.extend(
            f"{item.category.__name__}: {item.message}" for item in caught
        )
    except prediction_forecast.NoUpcomingGamesError as error:
        collected.append(str(error))
        _append_log(log_path, [
            f"{started.isoformat()} mode={mode} status=ok "
            "latest_completed_week=n/a games_forecast=0",
            *(f"  WARNING: {item}" for item in collected),
        ])
        print(f"No forecasts needed: {error}")
        return 0
    except Exception as error:
        _append_log(log_path, [
            f"{started.isoformat()} mode={mode} status=FAILED "
            f"error={type(error).__name__}: {error}",
            *(f"  WARNING: {item}" for item in collected),
        ])
        print(f"Forecast run failed: {error}", file=sys.stderr)
        return 1

    if batch.skipped:
        collected.append(f"{batch.skipped} games were already logged and skipped.")
    forecast_count = 0 if dry_run else batch.inserted
    _append_log(log_path, [
        f"{started.isoformat()} mode={mode} status=ok "
        f"week={batch.season}-W{batch.week} "
        f"latest_completed_week={batch.latest_completed_week_used or 'n/a'} "
        f"games_forecast={forecast_count} games_skipped={batch.skipped} "
        "preliminary=true",
        *(f"  WARNING: {item}" for item in collected),
    ])
    prediction_forecast._print_forecasts(batch)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments and run the local forecast wrapper."""

    parser = argparse.ArgumentParser(
        description="Local scheduled run of the preliminary Elo forecaster."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print forecasts and log the run without writing forecast rows",
    )
    args = parser.parse_args(argv)
    return run(dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
