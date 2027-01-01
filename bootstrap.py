
from database import (
    DB_PATH,
    get_read_connection,
    initialize_database
)

from sync_data import sync_data
from sync_statistics import sync_statistics
from sync_players import sync_players
from prediction_pipeline import capture_weekly_prediction_snapshot
from clean_historical import clean_historical
from validate_data import validate_data
from sync_rosters import sync_rosters

REQUIRED_TABLES = {
    "teams",
    "schedules",
    "team_stats",
    "player_stats",
    "rosters",
    "data_registry"
}


def database_ready():

    if not DB_PATH.exists():
        return False

    with get_read_connection() as conn:

        tables = conn.execute(
            "SHOW TABLES"
        ).df()

        if not REQUIRED_TABLES.issubset(
            set(tables["name"])
        ):
            return False

        for table in REQUIRED_TABLES:

            count = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            if count == 0:
                return False

    return True


def bootstrap_database():

    if database_ready():

        print("Database already initialized.")

        return

    print("Initializing NFL Intelligence database...")

    initialize_database()

    sync_data()
    sync_statistics()
    sync_players()
    sync_rosters()
    clean_historical()
    validate_data()

    if not database_ready():
        raise RuntimeError(
            "Database initialization incomplete."
        )

    snapshot = capture_weekly_prediction_snapshot()
    print(
        "Prediction inputs snapshotted: "
        f"{snapshot.snapshot_id} ({snapshot.feature_rows} feature rows)."
    )
    print("Database initialization complete.")


if __name__ == "__main__":

    bootstrap_database()
