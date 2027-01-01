
import logging
from datetime import datetime
from pathlib import Path
from sync_rosters import sync_rosters
import nflreadpy as nfl
from data_quality import clean_player_statistics
from database import (
    initialize_database,
    update_season_schedule,
    update_season_statistics,
    database_status
)
from data_freshness import record_dataset_freshness
from prediction_pipeline import capture_weekly_prediction_snapshot

BASE_DIR = Path(__file__).resolve().parent

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

CURRENT_SEASON = 2026

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "sync.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)


def require_mutable_target():
    """Direct synchronization at the current-data database only."""

    import database

    target = database.use_current_database()
    if database.is_protected_archive(target):
        raise PermissionError("Synchronization must not target the archive.")
    return target


def sync_all():

    require_mutable_target()

    start = datetime.now()

    logging.info("Starting NFL synchronization")

    try:

        initialize_database()

        logging.info("Downloading schedules")

        schedules = nfl.load_schedules(
            seasons=[CURRENT_SEASON]
        ).to_pandas()

        update_season_schedule(
            CURRENT_SEASON,
            schedules
        )
        record_dataset_freshness(
            "schedules",
            datetime.now().astimezone().isoformat(),
            latest_season=CURRENT_SEASON,
            latest_week=int(schedules["week"].max()),
            row_count=len(schedules),
        )

        logging.info("Downloading team statistics")

        teams = nfl.load_team_stats(
            seasons=[CURRENT_SEASON],
            summary_level="week"
        ).to_pandas()

        update_season_statistics(
            "team_stats",
            CURRENT_SEASON,
            teams
        )
        record_dataset_freshness(
            "team_stats",
            datetime.now().astimezone().isoformat(),
            latest_season=CURRENT_SEASON,
            latest_week=int(teams["week"].max()),
            row_count=len(teams),
        )

        
        logging.info("Downloading player statistics")

        players = nfl.load_player_stats(
            seasons=[CURRENT_SEASON],
            summary_level="week"
        ).to_pandas()

        players = clean_player_statistics(
            players,
            CURRENT_SEASON
        )

        update_season_statistics(
            "player_stats",
            CURRENT_SEASON,
            players
        )
        record_dataset_freshness(
            "player_stats",
            datetime.now().astimezone().isoformat(),
            latest_season=CURRENT_SEASON,
            latest_week=int(players["week"].max()),
            row_count=len(players),
        )

        logging.info("Downloading roster records")

        sync_rosters()
        snapshot = capture_weekly_prediction_snapshot()
        logging.info(
            "Prediction inputs snapshotted: %s (%s; %s feature rows)",
            snapshot.snapshot_id,
            snapshot.snapshot_week,
            snapshot.feature_rows,
        )
        elapsed = datetime.now() - start

        logging.info("Synchronization successful")
        logging.info(f"Elapsed time: {elapsed}")

        print("\nDATABASE REGISTRY")
        print(database_status().to_string(index=False))

    except Exception:

        logging.exception("Synchronization failed")
        raise


if __name__ == "__main__":
    sync_all()
