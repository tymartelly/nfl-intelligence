import json
import os
import tempfile
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path("data/top_picks/existing_projections")
ROOT.mkdir(parents=True, exist_ok=True)

def save_projection(
    sport, game_id, player_id, target, projection,
    player_name, team, position, start, matchup
):
    sport = str(sport).upper()

    if sport not in ("NFL", "NBA"):
        raise ValueError("Unsupported sport")

    import hashlib
    import math

    projection = float(projection)

    if not math.isfinite(projection):
        return

    key = "|".join(map(str, (
        sport, game_id, player_id, target
    )))

    filename = hashlib.sha256(
        key.encode("utf-8")
    ).hexdigest() + ".json"

    record = {
        "sport": sport,
        "game_id": str(game_id),
        "player_id": str(player_id),
        "target": str(target),
        "projection": projection,
        "player_name": str(player_name),
        "team": str(team),
        "position": str(position),
        "start": str(start),
        "matchup": str(matchup),
        "captured_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    destination = ROOT / filename

    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=ROOT,
        suffix=".tmp",
        delete=False,
    ) as handle:
        json.dump(record, handle, allow_nan=False)
        temporary = handle.name

    os.replace(temporary, destination)


def load_existing_projections():
    records = []

    for path in ROOT.glob("*.json"):
        records.append(
            json.loads(
                path.read_text(encoding="utf-8")
            )
        )

    return records


# Shared projection persistence

def key(*parts):
    return "|".join(map(str, parts))


def revision(sport):
    import hashlib
    from pathlib import Path

    if sport == "NFL":
        from player_dashboard_games import load_dashboard_games
        from top_picks.nfl_fingerprints import (
            game_fingerprints,
            revision_from_fingerprints,
        )
        games = load_dashboard_games(2026, "Upcoming Matchups")
        return revision_from_fingerprints(game_fingerprints(games))

    paths = [
        Path("data/nba/reports/nba13_working_database.json"),
        Path("data/nba/reports/nba13_preview_latest.json")
    ]

    return hashlib.sha256(
        b"".join(p.read_bytes() for p in paths)
    ).hexdigest()


def snapshot(sport):
    import json
    from pathlib import Path

    path = Path("data/top_picks/shared") / (
        sport.lower() + ".json"
    )

    if not path.exists():
        return None

    data = json.loads(
        path.read_text(encoding="utf-8-sig")
    )

    if data.get("revision") != revision(sport):
        return None

    if not data.get("complete", False):
        return None

    return data


SHARED_ROOT = Path("data/top_picks/shared")


def candidate_path(sport):
    """Work-in-progress snapshot. The website never reads this file."""
    return SHARED_ROOT / (sport.lower() + ".candidate.json")


def promote_candidate(sport):
    """Replace the served snapshot with the validated candidate."""
    os.replace(candidate_path(sport), SHARED_ROOT / (sport.lower() + ".json"))


def publish(sport, rev, values, records, counts,
            complete=True, candidate=False):
    import json
    import os
    import tempfile
    from pathlib import Path
    from datetime import datetime, timezone

    if rev != revision(sport):
        raise RuntimeError(
            "Source changed during projection calculation."
        )

    root = SHARED_ROOT
    root.mkdir(parents=True, exist_ok=True)

    # Writers that are not final write to the candidate file only, so the
    # served snapshot is replaced exclusively through promote_candidate().
    destination = (
        candidate_path(sport) if candidate
        else root / (sport.lower() + ".json")
    )

    payload = {
        "sport": sport,
        "revision": rev,
        "published_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "complete": complete,
        "values": values,
        "records": records,
        "counts": counts
    }

    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=root,
        delete=False
    ) as handle:
        json.dump(payload, handle, default=str)
        temporary = handle.name

    os.replace(temporary, destination)

