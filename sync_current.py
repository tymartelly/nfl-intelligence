
import nflreadpy as nfl
from datetime import datetime

from database import (
    initialize_database,
    update_season_schedule,
    database_status
)

CURRENT_SEASON = 2026


def sync_current():
    initialize_database()

    print(f"Downloading {CURRENT_SEASON} NFL schedule...")

    schedule = nfl.load_schedules(
        seasons=[CURRENT_SEASON]
    ).to_pandas()

    update_season_schedule(
        CURRENT_SEASON,
        schedule
    )

    completed = schedule[
        schedule["home_score"].notna()
        & schedule["away_score"].notna()
    ]

    upcoming = schedule[
        schedule["home_score"].isna()
        & schedule["away_score"].isna()
    ]

    print("\nCurrent season synchronization complete!")
    print(f"Season: {CURRENT_SEASON}")
    print(f"Schedule records: {len(schedule)}")
    print(f"Completed games: {len(completed)}")
    print(f"Games without scores: {len(upcoming)}")
    print(f"Updated: {datetime.now()}")

    print("\nDatabase Registry:")
    print(database_status().to_string(index=False))


if __name__ == "__main__":
    sync_current()
