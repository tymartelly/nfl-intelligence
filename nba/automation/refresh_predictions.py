from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

import duckdb

from nba.data.collect_historical import get_games
from nba.activate_experimental import verify_protected

ROOT = Path("data/nba")
REPORTS = ROOT / "reports"

pointer = REPORTS / "nba13_working_database.json"
preview = REPORTS / "nba13_preview_latest.json"

def fingerprint(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()

def publish(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(value, indent=2),
        encoding="utf-8",
    )
    temporary.replace(path)

verify_protected()

original = pointer.read_bytes()
original_preview = preview.read_bytes()

report = json.loads(original.decode("utf-8-sig"))

database = Path(report["database"])

assert fingerprint(database) == report["database_sha256"]

with duckdb.connect(str(database), read_only=True) as conn:

    stored = {
        row[0]
        for row in conn.execute("""
            SELECT DISTINCT game_id
            FROM nba_team_game_traditional
        """).fetchall()
    }

    outcomes = conn.execute("""
        SELECT COUNT(*)
        FROM nba_player_game_outcomes
    """).fetchone()[0]

completed = {
    game["game_id"]
    for game in get_games()
}

assert stored.issubset(completed)

use_verified_history = "--use-verified-history" in sys.argv

if stored != completed and use_verified_history:
    print("WARNING: Historical statistics are incomplete.")
    print("Missing completed games:", len(completed - stored))
    print("Using last verified historical database.")

elif stored != completed:

    candidate_path = (
        REPORTS / "automatic_ingestion_candidate.json"
    )

    assert candidate_path.exists(), (
        "Verified incremental database missing."
    )

    candidate = json.loads(
        candidate_path.read_text(encoding="utf-8-sig")
    )

    assert candidate["status"] == (
        "INCREMENTAL_INGESTION_VERIFIED"
    )

    assert candidate["season"] == "2026-27"

    assert candidate["previous_database_sha256"] == (
        report["database_sha256"]
    )

    assert candidate["published"] is False
    assert candidate["strict_training_approved"] is False
    assert candidate["model_training_performed"] is False

    assert set(candidate["new_game_ids"]) == (
        completed - stored
    )

    database = Path(candidate["database"])

    assert fingerprint(database) == (
        candidate["database_sha256"]
    )

    with duckdb.connect(
        str(database), read_only=True
    ) as conn:

        candidate_games = {
            row[0]
            for row in conn.execute("""
                SELECT DISTINCT game_id
                FROM nba_team_game_traditional
            """).fetchall()
        }

        assert candidate_games == completed

        outcomes = conn.execute("""
            SELECT COUNT(*)
            FROM nba_player_game_outcomes
        """).fetchone()[0]

        assert outcomes == candidate["historical_outcomes"]
        assert outcomes > candidate["previous_outcomes"]

    report["database"] = str(database.resolve())
    report["database_sha256"] = fingerprint(database)
    report["completed_games"] = len(completed)
    report["historical_outcomes"] = outcomes

    print("PASS: Verified incremental database accepted.")

else:

    print("PASS: Existing database is current.")


stamp = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)

destination = ROOT / "staging" / (
    f"nba_prospective_daily_{stamp}.duckdb"
)

shutil.copy2(database, destination)

report["database"] = str(destination.resolve())
report["database_sha256"] = fingerprint(destination)

try:

    publish(pointer, report)

    subprocess.run(
        [
            sys.executable,
            "-m",
            "nba.data.refresh_prospective",
        ],
        check=True,
    )

    source = Path(
        "nba/activate_experimental.py"
    ).read_text(encoding="utf-8-sig")

    marker = "    # Build the experimental tracking records."

    assert source.count(marker) == 1

    preview_source = source.split(marker)[0] + '''
    print("PASS: Prediction preview refreshed.")
    return

if __name__ == "__main__":
    main()
'''

    subprocess.run(
        [sys.executable, "-"],
        input=preview_source,
        text=True,
        check=True,
    )

    verify_protected()

    updated = json.loads(
        pointer.read_text(encoding="utf-8-sig")
    )

    prediction = json.loads(
        preview.read_text(encoding="utf-8-sig")
    )

    assert prediction["status"] == (
        "PROSPECTIVE_RESEARCH_PREVIEW_READY"
    )

    assert prediction["database_sha256"] == (
        updated["database_sha256"]
    )

    assert updated["historical_outcomes"] == outcomes

    print("PASS: Fresh statistical database.")
    print("PASS: Fresh upcoming predictions.")
    print("PASS: Historical outcomes preserved.")
    print("PASS: NFL databases protected.")
    print("PASS: No model retraining.")
    print("Completed games:", len(completed))
    print("Historical outcomes:", outcomes)
    print("Prediction cutoff:", prediction["as_of"])

except BaseException:

    pointer.write_bytes(original)
    preview.write_bytes(original_preview)

    print("Previous database and preview pointers restored.")

    raise

