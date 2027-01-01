import hashlib
import importlib
import inspect
import json
import time

from datetime import datetime, timezone

from nba.config import NBA_SEASON, NBA_DATA_DIR


COMMON = {
    "season": NBA_SEASON,
    "season_type_all_star": "Regular Season",
}

DATASETS = [
    (
        "player_usage",
        "leaguedashplayerstats",
        "LeagueDashPlayerStats",
        {"measure_type_detailed_defense": "Usage"},
    ),
    (
        "player_scoring",
        "leaguedashplayerstats",
        "LeagueDashPlayerStats",
        {"measure_type_detailed_defense": "Scoring"},
    ),
    (
        "player_defense",
        "leaguedashplayerstats",
        "LeagueDashPlayerStats",
        {"measure_type_detailed_defense": "Defense"},
    ),
    (
        "team_opponent",
        "leaguedashteamstats",
        "LeagueDashTeamStats",
        {"measure_type_detailed_defense": "Opponent"},
    ),
    (
        "team_scoring",
        "leaguedashteamstats",
        "LeagueDashTeamStats",
        {"measure_type_detailed_defense": "Scoring"},
    ),
    (
        "player_hustle",
        "leaguehustlestatsplayer",
        "LeagueHustleStatsPlayer",
        {},
    ),
    (
        "team_hustle",
        "leaguehustlestatsteam",
        "LeagueHustleStatsTeam",
        {},
    ),
    (
        "player_shooting",
        "leaguedashplayershotlocations",
        "LeagueDashPlayerShotLocations",
        {},
    ),
    (
        "team_shooting",
        "leaguedashteamshotlocations",
        "LeagueDashTeamShotLocations",
        {},
    ),
    (
        "player_defensive_shooting",
        "leaguedashptdefend",
        "LeagueDashPtDefend",
        {},
    ),
    (
        "player_lineups",
        "leaguedashlineups",
        "LeagueDashLineups",
        {"group_quantity": 5},
    ),
    (
        "player_biographical",
        "leaguedashplayerbiostats",
        "LeagueDashPlayerBioStats",
        {},
    ),
]

TRACKING_TYPES = {
    "drives": "Drives",
    "defense": "Defense",
    "catch_shoot": "CatchShoot",
    "passing": "Passing",
    "possession": "Possessions",
    "pull_up": "PullUpShot",
    "rebounding": "Rebounding",
    "shooting": "Shooting",
    "speed_distance": "SpeedDistance",
    "efficiency": "Efficiency",
    "elbow_touch": "ElbowTouch",
    "post_touch": "PostTouch",
    "paint_touch": "PaintTouch",
}

for name, tracking_type in TRACKING_TYPES.items():
    for entity in ("Player", "Team"):
        DATASETS.append((
            f"{entity.lower()}_tracking_{name}",
            "leaguedashptstats",
            "LeagueDashPtStats",
            {
                "pt_measure_type": tracking_type,
                "player_or_team": entity,
            },
        ))


def main():
    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    raw_dir = (
        NBA_DATA_DIR / "raw" / NBA_SEASON
        / f"advanced_{run_id}"
    )

    manifest_dir = NBA_DATA_DIR / "manifests"

    raw_dir.mkdir(parents=True, exist_ok=False)
    manifest_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = (
        manifest_dir / f"advanced_{run_id}.json"
    )

    manifest = {
        "run_id": run_id,
        "season": NBA_SEASON,
        "season_type": "Regular Season",
        "datasets": [],
    }

    def save_manifest():
        manifest_path.write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8",
        )

    for name, module_name, class_name, extra in DATASETS:

        record = {
            "dataset": name,
            "endpoint": class_name,
            "season": NBA_SEASON,
            "source": "NBA.com",
            "started_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

        print(f"Collecting {name}...", flush=True)

        try:
            module = importlib.import_module(
                f"nba_api.stats.endpoints.{module_name}"
            )

            endpoint_class = getattr(
                module, class_name
            )

            signature = inspect.signature(
                endpoint_class
            ).parameters

            requested = {
                **COMMON,
                **extra,
                "timeout": 45,
            }

            unsupported = (
                set(requested) - set(signature)
            )

            if unsupported:
                raise ValueError(
                    "Unsupported parameters: "
                    + ", ".join(sorted(unsupported))
                )

            record["parameters"] = requested

            endpoint = endpoint_class(**requested)

            raw_json = endpoint.get_json()

            path = raw_dir / f"{name}.json"

            path.write_text(
                raw_json,
                encoding="utf-8",
            )

            record["path"] = str(path)

            record["bytes"] = path.stat().st_size

            record["sha256"] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()

            frames = endpoint.get_data_frames()

            record["tables"] = [
                {
                    "rows": len(frame),
                    "columns": [
                        str(col)
                        for col in frame.columns
                    ],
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

    manifest["completed_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    save_manifest()

    print()
    print("NBA ADVANCED COLLECTION SUMMARY")

    for status in ("PASS", "EMPTY", "FAIL"):
        count = sum(
            item["status"] == status
            for item in manifest["datasets"]
        )

        print(f"{status}: {count}")

    print(f"Datasets: {len(manifest['datasets'])}")
    print(f"Raw directory: {raw_dir}")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
