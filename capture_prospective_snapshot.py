"""Capture immutable snapshots of free nflverse files before upcoming games.

Run manually: .venv\\Scripts\\python.exe capture_prospective_snapshot.py
Nothing here reads or writes the production database, and no snapshot
authorizes training or prediction.
"""

import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from prospective_evidence_policy import CUTOFF_MINUTES
from prospective_snapshot import build_source_snapshot
from prospective_snapshot_storage import PermanentSnapshotStore

ROOT = Path(__file__).resolve().parent
STORE_ROOT = ROOT / "data" / "prospective_snapshots"
BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/"

EASTERN = ZoneInfo("America/New_York")

SOURCES = (
    ("schedules", "games.csv", "schedules/games.csv"),
    ("injury_reports", "injuries_{season}.csv", "injuries/injuries_{season}.csv"),
    (
        "weekly_rosters",
        "roster_weekly_{season}.csv",
        "weekly_rosters/roster_weekly_{season}.csv",
    ),
)


def fetch_url(url):

    response = requests.get(url, timeout=120)
    response.raise_for_status()

    version = " | ".join(
        f"{name}={response.headers[name]}"
        for name in ("Last-Modified", "ETag")
        if name in response.headers
    )

    return response.content, version or "no_version_headers"


def upcoming_games(schedule_content, now):
    """Unplayed games kicking off after the evidence cutoff, earliest first."""

    schedule = pd.read_csv(io.BytesIO(schedule_content))
    schedule = schedule[
        schedule["home_score"].isna() & schedule["away_score"].isna()
    ]
    games = []

    for row in schedule.itertuples():

        if pd.isna(row.gameday) or pd.isna(row.gametime):
            continue

        kickoff = datetime.strptime(
            f"{row.gameday} {row.gametime}", "%Y-%m-%d %H:%M"
        ).replace(tzinfo=EASTERN).astimezone(timezone.utc)

        if kickoff - timedelta(minutes=CUTOFF_MINUTES) > now:
            games.append((kickoff, str(row.game_id), int(row.season)))

    return sorted(games)


def capture_snapshots(store, fetch=fetch_url, now=None):

    now = now or datetime.now(timezone.utc)
    results = []

    requested = now
    content, version = fetch(BASE_URL + SOURCES[0][2])
    games = upcoming_games(content, now)

    if not games:
        return results

    kickoff, reference_game, season = games[0]
    applicable = [game_id for _, game_id, _ in games]

    fetched = {"schedules": (content, version, requested)}

    for dataset_id, _, path in SOURCES[1:]:

        requested = datetime.now(timezone.utc)
        fetched[dataset_id] = (
            *fetch(BASE_URL + path.format(season=season)),
            requested,
        )

    for dataset_id, (data, version, requested) in fetched.items():

        retrieved = datetime.now(timezone.utc)
        number, earlier = store.next_version("nflverse", dataset_id)

        if earlier is not None:

            previous = store.load(earlier)

            if previous["content"] == data:
                results.append(
                    {"dataset_id": dataset_id, "status": "unchanged",
                     "snapshot_id": earlier}
                )
                continue

        metadata = {
            "source_id": "nflverse",
            "dataset_id": dataset_id,
            "source_version": version,
            "evidence_record_id": f"nflverse-{dataset_id}-v{number}",
            "reference_game_id": reference_game,
            "requested_at_utc": requested.isoformat(),
            "retrieved_at_utc": retrieved.isoformat(),
            "reference_kickoff_utc": kickoff.isoformat(),
        }

        package = build_source_snapshot(
            metadata, data, applicable, version=number, supersedes=earlier
        )
        saved = store.save(package)

        results.append(
            {
                "dataset_id": dataset_id,
                "status": saved["storage_status"],
                "snapshot_id": package["snapshot_id"],
                "version": number,
                "classification": package["manifest"][
                    "validation_classification"
                ],
                "bytes": len(data),
                "applicable_games": len(applicable),
            }
        )

    return results


if __name__ == "__main__":

    print(json.dumps(capture_snapshots(PermanentSnapshotStore(STORE_ROOT)), indent=2))
