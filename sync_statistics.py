
import nflreadpy as nfl
from datetime import datetime, timezone

from database import (
    initialize_database,
    save_table,
    database_status
)
from data_freshness import record_dataset_freshness

SEASONS = list(range(2016, 2027))


def sync_statistics():

    initialize_database()

    print("Downloading NFL team statistics...")

    team_stats = nfl.load_team_stats(
        seasons=SEASONS,
        summary_level="week"
    ).to_pandas()

    if team_stats.empty:
        raise ValueError("Team statistics dataset is empty.")

    print(f"Team statistics records: {len(team_stats)}")

    save_table("team_stats", team_stats)
    record_dataset_freshness(
        "team_stats",
        datetime.now(timezone.utc).isoformat(),
        latest_season=int(team_stats["season"].max()),
        latest_week=int(team_stats["week"].max()),
        row_count=len(team_stats),
    )

    print("\nAvailable statistics:")

    for column in team_stats.columns:
        print(f" - {column}")

    print("\nStatistics synchronization complete!")

    print("\nDatabase Registry:")
    print(database_status().to_string(index=False))


if __name__ == "__main__":
    sync_statistics()
