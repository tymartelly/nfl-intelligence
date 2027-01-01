import hashlib
import json

import pandas as pd
import database

from stage_current_sources import OUT_BASE, DB
from data_freshness import record_dataset_freshness


def fingerprint(path):
    with path.open("rb") as file:
        return hashlib.file_digest(
            file, "sha256"
        ).hexdigest()


def main():

    before = fingerprint(DB)

    candidates = []

    for path in OUT_BASE.glob(
        "*/staged_source_verification.json"
    ):
        report = json.loads(
            path.read_text(encoding="utf-8")
        )

        for item in report.get("results", []):

            if (
                item.get("dataset") == "schedules"
                and item.get("staged_status") == "staged_verified"
            ):
                candidates.append((
                    pd.Timestamp(item["retrieved_at_utc"]),
                    path,
                    item
                ))

    if not candidates:
        raise RuntimeError("No verified schedule found.")

    retrieved, manifest, item = max(
        candidates, key=lambda row: row[0]
    )

    path = manifest.parent / "staged" / "schedules.csv"

    if fingerprint(path) != item["content_sha256"]:
        raise RuntimeError("Schedule checksum mismatch.")

    schedule = pd.read_csv(path, low_memory=False)

    schedule = schedule[
        schedule["season"].eq(2026)
    ].copy()

    assert not schedule.empty
    assert not schedule["game_id"].duplicated().any()

    target = database.use_current_database()

    assert not database.is_protected_archive(target)

    with database.get_read_connection() as conn:

        existing = conn.execute(
            "SELECT game_id, home_score, away_score "
            "FROM schedules WHERE season = 2026"
        ).df()

    assert set(existing["game_id"]).issubset(
        set(schedule["game_id"])
    ), "Existing games missing from incoming schedule."

    completed = existing.dropna(
        subset=["home_score", "away_score"]
    )

    incoming_completed = schedule.dropna(
        subset=["home_score", "away_score"]
    )

    assert set(completed["game_id"]).issubset(
        set(incoming_completed["game_id"])
    ), "Previously completed games missing scores."

    database.update_season_schedule(2026, schedule)

    record_dataset_freshness(
        "schedules",
        retrieved.isoformat(),
        latest_season=2026,
        latest_week=int(schedule["week"].max()),
        row_count=len(schedule)
    )

    assert fingerprint(DB) == before

    print("PASS: Current schedule updated.")
    print("PASS: Protected archive unchanged.")
    print("Schedule records:", len(schedule))
    print("Completed games:", len(incoming_completed))
    print("Latest NFL week:", schedule["week"].max())


if __name__ == "__main__":
    main()
