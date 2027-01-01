
import nflreadpy as nfl
from datetime import datetime, timezone

from database import (
    initialize_database,
    save_table,
    database_status
)
from data_freshness import record_dataset_freshness

SEASONS = list(range(2016, 2027))


def sync_data():
    initialize_database()

    print("Downloading NFL teams...")
    teams = nfl.load_teams().to_pandas()
    save_table("teams", teams)

    print("Downloading historical NFL schedules...")
    schedules = nfl.load_schedules(
        seasons=SEASONS
    ).to_pandas()

    save_table("schedules", schedules)
    record_dataset_freshness(
        "schedules",
        datetime.now(timezone.utc).isoformat(),
        latest_season=int(schedules["season"].max()),
        latest_week=int(schedules["week"].max()),
        row_count=len(schedules),
    )

    print("\nDatabase synchronization complete!")
    print(database_status().to_string(index=False))


if __name__ == "__main__":
    sync_data()
