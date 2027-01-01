"""Verify stored prospective candidate snapshots and per-game roster coverage.

Read-only: loads snapshots through the immutable store (which re-verifies the
content hash), then checks timestamps, applicable games and roster coverage
against the snapshot contents themselves. Evidence is written to
data/source_verification/ (git-ignored). Nothing here authenticates
publication time or authorizes predictions.
"""

import hashlib
import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from prospective_snapshot_storage import PermanentSnapshotStore

ROOT = Path(__file__).resolve().parent
STORE_ROOT = ROOT / "data" / "prospective_snapshots"
OUT_BASE = ROOT / "data" / "source_verification"
EASTERN = ZoneInfo("America/New_York")
CUTOFF = timedelta(minutes=60)


def kickoff_utc(row):

    local = pd.Timestamp(f"{row['gameday']} {row['gametime']}")

    return local.tz_localize(EASTERN).tz_convert("UTC")


def investigate_null_ids(null_rows, per_game, latest):

    """Look for genuine identifier evidence for roster rows without gsis_id.

    The nflverse players master is consulted read-only. A match must agree on
    name, team, position and status and be unique; otherwise the record stays
    unresolved. Nothing is written back into any roster snapshot.
    """

    import requests

    url = (
        "https://github.com/nflverse/nflverse-data/releases/download/"
        "players/players.csv"
    )
    response = requests.get(url, timeout=300)
    findings = {"players_master_url": url, "http_status": response.status_code}

    if response.status_code != 200:
        findings["records"] = []
        return findings

    players = pd.read_csv(io.BytesIO(response.content), low_memory=False)
    findings["players_master_sha256"] = hashlib.sha256(response.content).hexdigest()
    findings["players_master_rows"] = int(len(players))
    records = []

    for row in null_rows.itertuples():
        match = players[
            players["display_name"].eq(row.full_name)
            & players["latest_team"].eq(row.team)
            & players["position"].eq(row.position)
            & players["status"].astype(str).eq(str(row.status))
        ]
        on_latest = bool(
            (
                latest["full_name"].eq(row.full_name)
                & latest["team"].eq(row.team)
            ).any()
        )
        affected = [
            g["game_id"] for g in per_game
            if on_latest and row.team in (g["home_team"], g["away_team"])
        ]
        record = {
            "full_name": row.full_name,
            "team": row.team,
            "position": row.position,
            "roster_status": row.status,
            "on_latest_week_roster": on_latest,
            "status_description_abbr": getattr(row, "status_description_abbr", None),
            "roster_source_ids_present": {
                c: (not pd.isna(getattr(row, c)))
                for c in ("gsis_id", "espn_id", "pfr_id", "sleeper_id")
                if hasattr(row, c)
            },
            "affected_applicable_games": affected,
        }

        if len(match) == 1:
            found = match.iloc[0]
            record["resolution"] = "resolved_from_players_master"
            record["players_master_gsis_id"] = found["gsis_id"]
            record["players_master_pfr_id"] = (
                None if pd.isna(found["pfr_id"]) else found["pfr_id"]
            )
        else:
            record["resolution"] = (
                "unresolved_no_match" if len(match) == 0
                else "unresolved_ambiguous"
            )

        records.append(record)

    findings["records"] = records

    return findings


def main():

    store = PermanentSnapshotStore(STORE_ROOT)
    manifests = store.list_manifests()
    report = {"snapshots": [], "checks": {}}
    frames = {}
    retrieved = {}

    for manifest in manifests:
        snapshot_id = manifest["snapshot_id"] if "snapshot_id" in manifest else None
        metadata = manifest["metadata"]
        dataset_id = metadata["dataset_id"]
        package = store.load(snapshot_id) if snapshot_id else None
        content = package["content"] if package and "content" in package else None

        entry = {
            "snapshot_id": snapshot_id,
            "dataset_id": dataset_id,
            "source_id": metadata["source_id"],
            "source_version": metadata["source_version"],
            "requested_at_utc": metadata["requested_at_utc"],
            "retrieved_at_utc": metadata["retrieved_at_utc"],
            "content_sha256": manifest["content_sha256"],
            "integrity_reverified_on_load": package is not None,
            "classification": manifest["validation_classification"],
            "snapshot_version": manifest["snapshot_version"],
            "applicable_games": len(manifest["applicable_game_ids"]),
            "capture_timestamp_authenticated": manifest["capture_timestamp_authenticated"],
            "source_publication_verified": manifest["source_publication_verified"],
            "prediction_authorized": manifest["prediction_authorized"],
            "training_authorized": manifest["training_authorized"],
        }
        report["snapshots"].append(entry)

        if content is not None:
            frames[dataset_id] = pd.read_csv(io.BytesIO(content), low_memory=False)
            retrieved[dataset_id] = pd.Timestamp(metadata["retrieved_at_utc"])

        applicable = tuple(manifest["applicable_game_ids"])
        report["checks"].setdefault("applicable_sets_equal", set()).add(applicable)

    sets = report["checks"].pop("applicable_sets_equal")
    report["checks"]["applicable_game_ids_identical_across_snapshots"] = len(sets) == 1

    schedule = frames.get("schedules")
    rosters = frames.get("weekly_rosters")
    injuries = frames.get("injury_reports")

    applicable_ids = list(next(iter(sets))) if sets else []

    if schedule is not None:
        games = schedule[schedule["game_id"].isin(applicable_ids)].copy()
        report["checks"]["applicable_ids_found_in_schedule"] = len(games) == len(applicable_ids)
        games["kickoff_utc"] = games.apply(kickoff_utc, axis=1)
        schedule_retrieved = retrieved["schedules"]
        report["checks"]["applicable_games_unplayed_in_snapshot"] = bool(
            games["home_score"].isna().all() and games["away_score"].isna().all()
        )
        report["checks"]["applicable_games_kickoff_after_retrieval_plus_cutoff"] = bool(
            (games["kickoff_utc"] - CUTOFF > schedule_retrieved).all()
        )
        report["checks"]["earliest_applicable_kickoff_utc"] = str(games["kickoff_utc"].min())

        unplayed = schedule[
            (schedule["season"] == games["season"].iloc[0])
            & schedule["home_score"].isna()
            & schedule["away_score"].isna()
        ].copy()
        unplayed["kickoff_utc"] = unplayed.apply(kickoff_utc, axis=1)
        expected = set(
            unplayed[unplayed["kickoff_utc"] - CUTOFF > schedule_retrieved]["game_id"]
        )
        report["checks"]["applicable_ids_equal_recomputed_set"] = expected == set(applicable_ids)

        if rosters is not None:
            season = int(games["season"].iloc[0])
            season_rosters = rosters[rosters["season"] == season]
            latest_week = int(season_rosters["week"].max())
            latest = season_rosters[season_rosters["week"] == latest_week]
            report["checks"]["roster_latest_week"] = latest_week
            per_game = []

            for game in games.itertuples():
                row = {"game_id": game.game_id}
                ok = True
                active_ok = True
                null_rows = []

                for side, team in (("home", game.home_team), ("away", game.away_team)):
                    team_rows = latest[latest["team"] == team]
                    active = team_rows[team_rows["status"].astype(str).str.upper().eq("ACT")]
                    qbs = active[active["position"] == "QB"]
                    row[f"{side}_team"] = team
                    row[f"{side}_roster_rows"] = int(len(team_rows))
                    row[f"{side}_active_rows"] = int(len(active))
                    row[f"{side}_active_qbs"] = int(len(qbs))
                    row[f"{side}_null_player_ids"] = int(team_rows["gsis_id"].isna().sum())
                    row[f"{side}_active_null_player_ids"] = int(active["gsis_id"].isna().sum())
                    ok = ok and len(active) >= 40 and len(qbs) >= 1 and row[f"{side}_null_player_ids"] == 0
                    active_ok = active_ok and len(active) >= 40 and len(qbs) >= 1 and row[f"{side}_active_null_player_ids"] == 0
                    null_rows.append(team_rows[team_rows["gsis_id"].isna()])

                row["roster_coverage_complete"] = ok
                row["active_roster_coverage_complete"] = active_ok
                row["null_id_player_names"] = sorted(
                    {n for frame in null_rows for n in frame["full_name"]}
                )
                row["null_id_player_statuses"] = sorted(
                    {str(s) for frame in null_rows for s in frame["status"]}
                )
                per_game.append(row)

            report["per_game_roster"] = per_game
            report["checks"]["games_with_complete_roster_coverage"] = sum(
                r["roster_coverage_complete"] for r in per_game
            )
            report["checks"]["games_with_complete_active_roster_coverage"] = sum(
                r["active_roster_coverage_complete"] for r in per_game
            )
            report["checks"]["games_checked"] = len(per_game)
            report["null_identifier_investigation"] = investigate_null_ids(
                season_rosters[season_rosters["gsis_id"].isna()].drop_duplicates(
                    ["full_name", "team", "position", "status"]
                ),
                per_game,
                latest,
            )

        if injuries is not None:
            season = int(games["season"].iloc[0])
            inj = injuries[injuries["season"] == season]
            teams = set(games["home_team"]) | set(games["away_team"])
            report["checks"]["injury_latest_week"] = int(inj["week"].max())
            report["checks"]["injury_teams_present_for_applicable_games"] = len(
                teams & set(inj["team"])
            )
            report["checks"]["applicable_teams"] = len(teams)

    report["verified_at_utc"] = datetime.now(timezone.utc).isoformat()
    report["limitations"] = [
        "Retrieval timestamps are local clock readings and are not authenticated.",
        "Source publication time is not authenticated; nflverse files are replaced in place.",
        "Roster coverage is a consistency check on stored content, not proof of game-day activation.",
    ]

    out = OUT_BASE / datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out.mkdir(parents=True, exist_ok=False)
    (out / "prospective_snapshot_verification.json").write_text(
        json.dumps(report, indent=2, default=str), encoding="utf-8"
    )

    print(json.dumps({"snapshots": report["snapshots"], "checks": report["checks"]}, indent=2, default=str))
    print(out)


if __name__ == "__main__":
    main()
