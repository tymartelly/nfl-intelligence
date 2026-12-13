import nflreadpy as nfl

from database import (
    initialize_database,
    save_table,
    database_status
)

CURRENT_SEASON = 2026


def sync_rosters():
    initialize_database()

    print("Downloading NFL season rosters...")

    rosters = nfl.load_rosters(
        seasons=[CURRENT_SEASON]
    ).to_pandas()

    if rosters.empty:
        raise ValueError("Roster dataset is empty.")

    required = {
        "season",
        "team",
        "position",
        "full_name",
        "gsis_id"
    }

    missing = required - set(rosters.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    save_table("rosters", rosters)

    print(f"Roster records: {len(rosters):,}")
    print("Synchronization successful.")
    print(database_status().to_string(index=False))


if __name__ == "__main__":
    sync_rosters()