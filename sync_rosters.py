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
    if not rosters["season"].eq(CURRENT_SEASON).all():
        raise ValueError("Roster season mismatch.")

    if rosters["full_name"].isna().any():
        raise ValueError("Missing player names.")

    if rosters["team"].isna().any():
        raise ValueError("Missing team identifiers.")

    identified = rosters.dropna(subset=["gsis_id"])

    if identified.duplicated(
        subset=["gsis_id", "team"]
    ).any():
        raise ValueError("Duplicate roster records.")
    save_table("rosters", rosters)

    print(f"Roster records: {len(rosters):,}")
    print("Synchronization successful.")
    print(database_status().to_string(index=False))


if __name__ == "__main__":
    sync_rosters()