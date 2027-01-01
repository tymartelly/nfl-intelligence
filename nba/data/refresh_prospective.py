import json
import hashlib
import duckdb
import pandas as pd

from pathlib import Path
from nba_api.stats.endpoints.scheduleleaguev2 import ScheduleLeagueV2
from nba_api.stats.library.http import NBAStatsResponse

root = Path("data/nba")
season = "2026-27"

pointer = root / "reports/nba13_working_database.json"

report = json.loads(
    pointer.read_text(encoding="utf-8")
)

database = Path(report["database"])
protected = Path(report["protected_source"])

def fingerprint(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()

assert database.resolve() != protected.resolve()
assert database.parent.resolve() == (root / "staging").resolve()
assert database.name.startswith("nba_prospective_")
assert fingerprint(database) == report["database_sha256"]
assert fingerprint(protected) == report["protected_source_sha256"]

manifest_path = sorted(
    (root / "manifests").glob("core_*.json")
)[-1]

manifest = json.loads(
    manifest_path.read_text(encoding="utf-8")
)

assert manifest["season"] == season

entries = {
    item["dataset"]: item
    for item in manifest["datasets"]
    if item["status"] == "PASS"
}

def verified_raw(entry):
    path = Path(entry["path"])
    raw = path.read_bytes()

    assert hashlib.sha256(
        raw
    ).hexdigest().lower() == entry["sha256"].lower()

    assert entry["season"] == season

    return raw

def lineage(entry, count):
    return (
        entry["dataset"],
        season,
        entry["source"],
        entry["path"],
        entry["sha256"],
        entry["retrieved_at"],
        None,
        count,
        "UNVERIFIED",
    )

lineage_rows = []

# REFRESHED SCHEDULE

meta = entries["league_schedule"]
raw = verified_raw(meta)

endpoint = ScheduleLeagueV2(get_request=False)

endpoint.nba_response = NBAStatsResponse(
    response=raw.decode("utf-8"),
    status_code=200,
    url="https://stats.nba.com/stats/scheduleleaguev2",
)

endpoint.load_response()

schedule = next(
    frame for frame in endpoint.get_data_frames()
    if "gameId" in frame.columns
    and "gameStatus" in frame.columns
).copy()

schedule["gameId"] = schedule["gameId"].astype(str)

schedule = schedule[
    schedule["gameId"].str.startswith("00226")
].copy()

assert len(schedule) == 1230
assert not schedule["gameId"].duplicated().any()

schedule["tipoff"] = pd.to_datetime(
    schedule["gameDateTimeUTC"],
    utc=True,
    errors="raise",
)

schedule["date"] = pd.to_datetime(
    schedule["gameDateEst"],
    errors="raise",
).dt.date

schedule["gameStatus"] = pd.to_numeric(
    schedule["gameStatus"],
    errors="raise",
).astype(int)

assert schedule["tipoff"].notna().all()
assert set(schedule["gameStatus"]).issubset({1, 2, 3})

def optional_int(value):
    return None if pd.isna(value) else int(value)

schedule_rows = []

for row in schedule.to_dict("records"):

    final = row["gameStatus"] == 3

    schedule_rows.append((
        season,
        row["gameId"],
        row["date"],
        row["tipoff"].to_pydatetime(),
        int(row["homeTeam_teamId"]),
        int(row["awayTeam_teamId"]),
        int(row["gameStatus"]),
        optional_int(row["homeTeam_score"]) if final else None,
        optional_int(row["awayTeam_score"]) if final else None,
        meta["retrieved_at"],
        meta["sha256"],
    ))

lineage_rows.append(
    lineage(meta, len(schedule_rows))
)

# REFRESHED ROSTERS

roster_entries = {
    name: entry
    for name, entry in entries.items()
    if name.startswith("roster_")
}

assert len(roster_entries) == 30

roster_rows = []
player_rows = {}

for name, entry in sorted(roster_entries.items()):

    raw = json.loads(verified_raw(entry))

    tables = raw.get(
        "resultSets", raw.get("resultSet")
    )

    if isinstance(tables, dict):
        tables = [tables]

    table = next(
        item for item in tables
        if "PLAYER_ID" in item["headers"]
        and "PLAYER" in item["headers"]
        and "TeamID" in item["headers"]
    )

    frame = pd.DataFrame(
        table["rowSet"],
        columns=table["headers"],
    )

    expected_team = int(
        entry["parameters"]["team_id"]
    )

    assert not frame.empty
    assert set(frame["TeamID"].astype(int)) == {expected_team}

    for row in frame.to_dict("records"):

        player_id = int(row["PLAYER_ID"])
        player_name = str(row["PLAYER"]).strip()

        assert player_name

        position = (
            None
            if pd.isna(row["POSITION"])
            else str(row["POSITION"]).strip()
        )

        roster_rows.append((
            season,
            player_id,
            expected_team,
            position,
            entry["source"],
            entry["retrieved_at"],
            entry["sha256"],
        ))

        if player_id in player_rows:
            raise RuntimeError(
                f"Duplicate current roster player: {player_id}"
            )

        player_rows[player_id] = (
            player_id,
            player_name,
            entry["source"],
            entry["retrieved_at"],
        )

    lineage_rows.append(
        lineage(entry, len(frame))
    )

    print("PASS:", name, len(frame))

assert len(roster_rows) == len(player_rows)

# DATABASE RECONCILIATION

with duckdb.connect(str(database)) as conn:

    stored_games = {
        row[0]
        for row in conn.execute("""
            SELECT DISTINCT game_id
            FROM nba_team_game_traditional
        """).fetchall()
    }

    final_games = set(
        schedule.loc[
            schedule["gameStatus"] == 3,
            "gameId"
        ]
    )

    assert (
        stored_games == final_games
        or (
            __import__("os").environ.get("NBA_ALLOW_INCOMPLETE_HISTORY") == "1"
            and stored_games.issubset(final_games)
        )
    ), (
        "Completed games require reconciliation. "
        "No database update performed."
    )

    old_schedule = {
        row[0]: tuple(row[1:])
        for row in conn.execute("""
            SELECT game_id, home_team_id, away_team_id
            FROM nba_schedule
        """).fetchall()
    }

    new_schedule = {
        row[1]: (row[4], row[5])
        for row in schedule_rows
    }

    assert old_schedule == new_schedule

    before = conn.execute("""
        SELECT COUNT(*)
        FROM nba_player_game_outcomes
    """).fetchone()[0]

    conn.execute("BEGIN TRANSACTION")

    try:

        conn.executemany("""
            UPDATE nba_schedule
            SET season = ?,
                game_date = ?,
                scheduled_tipoff_utc = ?,
                home_team_id = ?,
                away_team_id = ?,
                game_status = ?,
                home_score = ?,
                away_score = ?,
                retrieved_at = ?,
                source_sha256 = ?
            WHERE game_id = ?
        """, [
            (r[0], *r[2:], r[1])
            for r in schedule_rows
        ])

        conn.executemany("""
            INSERT INTO nba_players (
                player_id,
                player_name,
                source,
                retrieved_at
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT (player_id) DO NOTHING
        """, list(player_rows.values()))

        conn.executemany("""
            INSERT INTO nba_roster_snapshots
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT DO NOTHING
        """, roster_rows)

        conn.executemany("""
            INSERT INTO nba_source_lineage
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT DO NOTHING
        """, lineage_rows)

        after = conn.execute("""
            SELECT COUNT(*)
            FROM nba_player_game_outcomes
        """).fetchone()[0]

        assert before == after

        status_counts = conn.execute("""
            SELECT game_status, COUNT(*)
            FROM nba_schedule
            GROUP BY game_status
            ORDER BY game_status
        """).fetchall()

        conn.execute("COMMIT")

    except Exception:
        conn.execute("ROLLBACK")
        raise

assert fingerprint(protected) == report["protected_source_sha256"]

report.update({
    "status": "PROSPECTIVE_SNAPSHOT_READY",
    "database_sha256": fingerprint(database),
    "core_manifest": str(manifest_path.resolve()),
    "core_manifest_sha256": fingerprint(manifest_path),
    "completed_games": len(stored_games),
    "missing_completed_games": len(final_games - stored_games),
    "historical_data_complete": stored_games == final_games,
    "schedule_records": len(schedule_rows),
    "refreshed_roster_players": len(roster_rows),
    "historical_outcomes": after,
    "schedule_status_counts": status_counts,
    "live_inference_enabled": False,
    "strict_training_approved": False,
})

pointer.write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("\n=== NBA13 SNAPSHOT SUMMARY ===")
print(json.dumps(report, indent=2))

print("\nPASS: Refreshed schedule integrated")
print("PASS: Refreshed rosters integrated")
print("PASS: Source lineage recorded")
print("PASS: Historical outcomes unchanged")
print("PASS: Original foundation protected")