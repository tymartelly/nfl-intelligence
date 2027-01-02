
import hashlib
import json
import os
import shutil
from pathlib import Path
from datetime import datetime, timezone

import duckdb

ROOT = Path(__file__).resolve().parents[1]

LIVE = ROOT / "data/current/nfl_current.duckdb"

ARCHIVE = ROOT / "data/nfl_intelligence.duckdb"

STATE = ROOT / "data/current/feature_rebuilds/step7"

SEASON = 2026

COMPONENTS = (
    "defense_against_positions",
    "offensive_epa",
    "defensive_epa",
    "opponent_defense",
    "target_share",
    "red_zone_usage",
    "offensive_tendencies",
    "season_average",
)

def digest(path):

    with Path(path).open("rb") as file:

        return hashlib.file_digest(
            file, "sha256"
        ).hexdigest()

def save_json(path, data):

    temporary = path.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(data, indent=2, default=str),
        encoding="utf-8"
    )

    os.replace(temporary, path)

def table_fingerprint(connection, table):

    columns = connection.execute(
        f'DESCRIBE "{table}"'
    ).fetchall()

    names = [row[0] for row in columns]

    if "season" not in names:

        raise RuntimeError(
            f"Season column missing: {table}"
        )

    frame = connection.execute(
        f'SELECT * FROM "{table}" '
        'WHERE season = ?',
        [SEASON]
    ).df()

    import pandas as pd

    hashes = pd.util.hash_pandas_object(
        frame,
        index=False
    ).sort_values()

    checksum = hashlib.sha256()

    checksum.update(
        json.dumps(columns, default=str).encode()
    )

    checksum.update(
        hashes.to_numpy().tobytes()
    )

    return {
        "rows": len(frame),
        "sha256": checksum.hexdigest()
    }

def latest_fully_completed_week(connection, season=SEASON):
    """Return N where every scheduled regular-season game in weeks 1..N is scored.

    Statistical inputs advance only by whole weeks, so a partially completed
    week never moves the cutoff. Returns 0 when no week is fully completed.
    """
    rows = connection.execute(
        '''
        SELECT week,
               COUNT(*) AS scheduled,
               COUNT(*) FILTER (
                   WHERE home_score IS NOT NULL
                     AND away_score IS NOT NULL
               ) AS completed
        FROM schedules
        WHERE season = ?
          AND game_type = 'REG'
        GROUP BY week
        ORDER BY week
        ''',
        [season]
    ).fetchall()

    cutoff = 0

    for week, scheduled, completed in rows:
        if scheduled == 0 or completed != scheduled:
            break
        cutoff = week

    return cutoff

def statistical_state(path=LIVE):

    with duckdb.connect(
        str(path),
        read_only=True
    ) as connection:

        tables = [
            "player_stats",
            "team_stats",
            "prediction_pbp_archive",
            "prediction_pbp_supplement"
        ]

        fingerprints = {
            table: table_fingerprint(
                connection, table
            )
            for table in tables
        }

        completed = connection.execute(
            '''
            SELECT game_id, week,
                   home_score, away_score,
                   gameday, gametime,
                   home_team, away_team
            FROM schedules
            WHERE season = 2026
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
            ORDER BY game_id
            '''
        ).fetchall()

        latest_week = max(
            row[1] for row in completed
        )

        cutoff = latest_fully_completed_week(
            connection
        )

        policy_games = [
            row for row in completed
            if row[1] <= cutoff
        ]

        fingerprints["completed_schedule"] = {
            "rows": len(policy_games),
            "sha256": hashlib.sha256(
                json.dumps(
                    policy_games,
                    default=str
                ).encode()
            ).hexdigest()
        }

        coverage = {}

        for table in [
            "player_feature_context",
            "defense_feature_context",
            "central_feature_context"
        ]:

            count, week = connection.execute(
                f'SELECT COUNT(*), MAX(week) '
                f'FROM "{table}" '
                'WHERE season = ?',
                [SEASON]
            ).fetchone()

            coverage[table] = {
                "rows": count,
                "latest_week": week
            }

    return {
        "season": SEASON,
        "latest_completed_week": latest_week,
        "completed_games": len(completed),
        "latest_fully_completed_week": cutoff,
        "fully_completed_games": len(policy_games),
        "fingerprints": fingerprints,
        "feature_coverage": coverage
    }

def create_checkpoint():

    archive_before = digest(ARCHIVE)

    live_before = digest(LIVE)

    current = statistical_state()

    assert digest(ARCHIVE) == archive_before

    assert digest(LIVE) == live_before

    for table, details in (
        current["feature_coverage"].items()
    ):

        assert details["rows"] > 0

        assert details["latest_week"] == (
            current["latest_fully_completed_week"]
        ), f"Stale feature coverage: {table}"

    checkpoint = {
        "captured_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "database_sha256": live_before,
        "archive_sha256": archive_before,
        "components": list(COMPONENTS),
        "statistics": current,
        "weather_enabled": False,
        "historical_matchups_enabled": False,
        "automatic_model_training": False
    }

    path = STATE / "published_statistics_state.json"

    if path.exists():

        existing = json.loads(
            path.read_text(encoding="utf-8")
        )

        if (
            existing["statistics"]["fingerprints"]
            != current["fingerprints"]
        ):

            raise RuntimeError(
                "Published checkpoint differs from "
                "current statistics. Rebuild required."
            )

        return existing

    save_json(path, checkpoint)

    return checkpoint

def detect_changes(path=LIVE):

    previous = json.loads(
        (
            STATE / "published_statistics_state.json"
        ).read_text(encoding="utf-8")
    )

    current = statistical_state(path)

    old = previous["statistics"]["fingerprints"]

    new = current["fingerprints"]

    changed = sorted(
        name for name in new
        if new[name] != old.get(name)
    )

    stale = [
        table
        for table, details in
        current["feature_coverage"].items()
        if details["latest_week"]
        != current["latest_fully_completed_week"]
    ]

    return {
        "season": SEASON,
        "changed_sources": changed,
        "stale_feature_tables": stale,
        "rebuild_required": bool(changed or stale),
        "statistics": current
    }



def advance_published_checkpoint(publication, validation, archive_hash):
    """Advance statistical state only after verified publication."""

    if publication.get("published") is not True:
        raise RuntimeError("Verified publication required")

    live_hash = digest(LIVE)

    if live_hash != publication["published_sha256"]:
        raise RuntimeError("Published database fingerprint mismatch")

    if digest(ARCHIVE) != archive_hash:
        raise RuntimeError("Protected archive fingerprint mismatch")

    if validation.get("research_features_current") is not True:
        raise RuntimeError("Research feature coverage not current")

    current = statistical_state()

    if current["season"] != SEASON:
        raise RuntimeError("Invalid statistical season")

    if current["fully_completed_games"] != validation["completed_games"]:
        raise RuntimeError("Completed game count mismatch")

    if current["latest_fully_completed_week"] != validation["latest_completed_week"]:
        raise RuntimeError("Completed week mismatch")

    for table, details in current["feature_coverage"].items():
        if details["rows"] <= 0:
            raise RuntimeError(f"Empty feature table: {table}")

        if details["latest_week"] != current["latest_fully_completed_week"]:
            raise RuntimeError(f"Stale feature table: {table}")

    if digest(LIVE) != live_hash:
        raise RuntimeError("Live database changed during checkpoint capture")

    if digest(ARCHIVE) != archive_hash:
        raise RuntimeError("Protected archive changed")

    path = STATE / "published_statistics_state.json"

    if path.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        shutil.copy2(
            path,
            STATE / f"published_statistics_state.{stamp}.bak.json"
        )

    result = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "database_sha256": live_hash,
        "archive_sha256": archive_hash,
        "components": list(COMPONENTS),
        "statistics": current,
        "weather_enabled": False,
        "historical_matchups_enabled": False,
        "automatic_model_training": False,
        "publication_verified": True
    }

    save_json(path, result)

    return result


if __name__ == "__main__":

    STATE.mkdir(parents=True, exist_ok=True)

    checkpoint = create_checkpoint()

    changes = detect_changes()

    print(json.dumps(changes, indent=2))

    print("Statistical checkpoint: PASS")

    print(
        "Rebuild required:",
        changes["rebuild_required"]
    )
