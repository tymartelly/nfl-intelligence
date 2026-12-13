
from datetime import datetime
from pathlib import Path

from database import get_connection

BASE_DIR = Path(__file__).resolve().parent

QUARANTINE_DIR = BASE_DIR / "data" / "quarantine"

QUARANTINE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def clean_historical():

    with get_connection() as conn:

        invalid = conn.execute("""
            SELECT *
            FROM player_stats
            WHERE season < 2026
              AND player_id IS NULL
        """).df()

        print("HISTORICAL DATA CLEANUP")
        print(f"Unidentified records: {len(invalid)}")

        if invalid.empty:
            print("No cleanup required.")
            return

        print("\nRECORDS BY SEASON")
        print(
            invalid.groupby("season")
            .size()
            .to_string()
        )

        invalid["quarantine_reason"] = (
            "Missing historical player identifier"
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        quarantine_path = (
            QUARANTINE_DIR /
            f"historical_players_{timestamp}.parquet"
        )

        invalid.to_parquet(
            quarantine_path,
            index=False
        )

        print(f"\nRecords preserved: {quarantine_path}")

        conn.execute("BEGIN TRANSACTION")

        try:

            conn.execute("""
                DELETE FROM player_stats
                WHERE season < 2026
                  AND player_id IS NULL
            """)

            conn.execute("""
                INSERT OR REPLACE INTO data_registry
                SELECT
                    'player_stats',
                    COUNT(*),
                    CURRENT_TIMESTAMP
                FROM player_stats
            """)

            conn.execute("COMMIT")

        except Exception:

            conn.execute("ROLLBACK")
            raise

        print("\nHistorical cleanup successful.")

        remaining = conn.execute("""
            SELECT COUNT(*)
            FROM player_stats
        """).fetchone()[0]

        print(f"Remaining player records: {remaining:,}")


if __name__ == "__main__":
    clean_historical()
