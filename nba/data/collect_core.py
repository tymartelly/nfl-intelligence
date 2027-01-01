import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from nba_api.stats.static import teams
from nba_api.stats.endpoints import (
    leaguegamelog,
    leaguedashplayerstats,
    leaguedashteamstats,
    commonteamroster,
    scheduleleaguev2,
    scoreboardv3,
)

from nba.config import NBA_SEASON, NBA_DATA_DIR


RUN_ID = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)

RAW_DIR = NBA_DATA_DIR / "raw" / NBA_SEASON / RUN_ID

MANIFEST_DIR = NBA_DATA_DIR / "manifests"

RAW_DIR.mkdir(parents=True, exist_ok=False)
MANIFEST_DIR.mkdir(parents=True, exist_ok=True)

MANIFEST_PATH = MANIFEST_DIR / f"core_{RUN_ID}.json"

manifest = {
    "run_id": RUN_ID,
    "season": NBA_SEASON,
    "season_type": "Regular Season",
    "datasets": [],
}


def save_manifest():
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )


def save_raw(name, content):
    path = RAW_DIR / f"{name}.json"

    path.write_text(content, encoding="utf-8")

    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(
            path.read_bytes()
        ).hexdigest(),
    }


def collect(name, fetch, parameters):
    print(f"Collecting {name}...", flush=True)

    started = datetime.now(timezone.utc)

    record = {
        "dataset": name,
        "season": NBA_SEASON,
        "parameters": parameters,
        "source": "NBA.com",
        "started_at": started.isoformat(),
    }

    try:
        endpoint = fetch()

        raw_json = endpoint.get_json()

        record.update(
            save_raw(name, raw_json)
        )

        frames = endpoint.get_data_frames()

        record["tables"] = [
            {
                "rows": len(frame),
                "columns": list(frame.columns),
            }
            for frame in frames
        ]

        record["rows"] = sum(
            len(frame) for frame in frames
        )

        record["status"] = (
            "PASS" if record["rows"] else "EMPTY"
        )

    except Exception as exc:
        record["status"] = "FAIL"
        record["error_type"] = type(exc).__name__
        record["error"] = str(exc)

    record["retrieved_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    manifest["datasets"].append(record)

    save_manifest()

    print(
        f"{name}: {record['status']} | "
        f"Rows: {record.get('rows', 'N/A')}",
        flush=True,
    )

    if record["status"] == "FAIL":
        print(record["error"], flush=True)

    time.sleep(2)


def main():
    nba_teams = teams.get_teams()

    team_record = {
        "dataset": "teams",
        "season": NBA_SEASON,
        "source": "nba_api static team directory",
        "rows": len(nba_teams),
        "status": (
            "PASS" if len(nba_teams) == 30
            else "FAIL"
        ),
        "retrieved_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    team_record.update(
        save_raw(
            "teams",
            json.dumps(nba_teams, indent=2),
        )
    )

    manifest["datasets"].append(team_record)
    save_manifest()

    print(f"Teams: {len(nba_teams)}")

    common = {
        "season": NBA_SEASON,
        "season_type_all_star": "Regular Season",
    }

    for entity in ("T", "P"):
        name = (
            "team_game_logs"
            if entity == "T"
            else "player_game_logs"
        )

        params = {
            **common,
            "player_or_team_abbreviation": entity,
        }

        collect(
            name,
            lambda p=params: leaguegamelog.LeagueGameLog(
                **p,
                timeout=45,
            ),
            params,
        )

    for measure in ("Base", "Advanced"):
        params = {
            **common,
            "measure_type_detailed_defense": measure,
            "per_mode_detailed": "PerGame",
        }

        collect(
            f"player_statistics_{measure.lower()}",
            lambda p=params:
                leaguedashplayerstats.LeagueDashPlayerStats(
                    **p,
                    timeout=45,
                ),
            params,
        )

        collect(
            f"team_statistics_{measure.lower()}",
            lambda p=params:
                leaguedashteamstats.LeagueDashTeamStats(
                    **p,
                    timeout=45,
                ),
            params,
        )

    schedule_params = {
        "league_id": "00",
        "season": NBA_SEASON,
    }

    collect(
        "league_schedule",
        lambda: scheduleleaguev2.ScheduleLeagueV2(
            **schedule_params,
            timeout=45,
        ),
        schedule_params,
    )

    from zoneinfo import ZoneInfo
    eastern_now = datetime.now(
        ZoneInfo("America/New_York")
    )
    scoreboard_params = {
        "game_date": eastern_now.strftime("%m/%d/%Y"),
    }

    collect(
        "scoreboard_" + eastern_now.strftime("%Y%m%d"),
        lambda: scoreboardv3.ScoreboardV3(
            **scoreboard_params,
            timeout=45,
        ),
        scoreboard_params,
    )

    for team in nba_teams:
        params = {
            "team_id": team["id"],
            "season": NBA_SEASON,
        }

        collect(
            f"roster_{team['abbreviation']}",
            lambda p=params:
                commonteamroster.CommonTeamRoster(
                    **p,
                    timeout=45,
                ),
            params,
        )

    manifest["completed_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    save_manifest()

    print()
    print("NBA CORE COLLECTION SUMMARY")

    for status in ("PASS", "EMPTY", "FAIL"):
        count = sum(
            item["status"] == status
            for item in manifest["datasets"]
        )

        print(f"{status}: {count}")

    print(f"Datasets: {len(manifest['datasets'])}")
    print(f"Raw directory: {RAW_DIR}")
    print(f"Manifest: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
