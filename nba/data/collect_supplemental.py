import importlib
import inspect
import json
import hashlib
import time

from datetime import datetime, timezone

from nba.config import NBA_SEASON, NBA_DATA_DIR


DATASETS = [
    (
        "player_shooting_detail",
        "leaguedashplayerptshot",
        "LeagueDashPlayerPtShot",
    ),
    (
        "team_shooting_detail",
        "leaguedashteamptshot",
        "LeagueDashTeamPtShot",
    ),
    (
        "player_opponent_shooting",
        "leaguedashoppptshot",
        "LeagueDashOppPtShot",
    ),
    (
        "player_defensive_matchups",
        "leagueseasonmatchups",
        "LeagueSeasonMatchups",
    ),
    (
        "player_rebound_tracking",
        "leaguedashptstats",
        "LeagueDashPtStats",
    ),
]


def main():
    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    raw_dir = (
        NBA_DATA_DIR / "raw" / NBA_SEASON
        / f"supplemental_{run_id}"
    )

    raw_dir.mkdir(parents=True, exist_ok=False)

    manifest_path = (
        NBA_DATA_DIR / "manifests"
        / f"supplemental_{run_id}.json"
    )

    manifest = {
        "run_id": run_id,
        "season": NBA_SEASON,
        "datasets": [],
    }

    for name, module_name, class_name in DATASETS:

        record = {
            "dataset": name,
            "endpoint": class_name,
            "season": NBA_SEASON,
            "source": "NBA.com",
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

            params = {
                "season": NBA_SEASON,
                "season_type_all_star": "Regular Season",
                "timeout": 45,
            }

            if name == "player_rebound_tracking":
                params.update({
                    "pt_measure_type": "Rebounding",
                    "player_or_team": "Player",
                })

            if name == "player_defensive_matchups":
                params.pop("season_type_all_star")
                params["season_type_playoffs"] = "Regular Season"

            unsupported = set(params) - set(signature)

            if unsupported:
                raise ValueError(
                    f"Unsupported parameters: {unsupported}"
                )

            record["parameters"] = params

            endpoint = endpoint_class(**params)

            path = raw_dir / f"{name}.json"

            path.write_text(
                endpoint.get_json(),
                encoding="utf-8",
            )

            record["path"] = str(path)

            record["sha256"] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()

            frames = endpoint.get_data_frames()

            record["tables"] = [
                {
                    "rows": len(frame),
                    "columns": [
                        str(col) for col in frame.columns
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

        manifest_path.write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8",
        )

        print(
            f"{name}: {record['status']} | "
            f"Rows: {record.get('rows', 'N/A')}",
            flush=True,
        )

        if record["status"] == "FAIL":
            print(record["error"])

        time.sleep(2)

    print()
    print("SUPPLEMENTAL COLLECTION SUMMARY")

    for status in ("PASS", "EMPTY", "FAIL"):
        print(
            status,
            sum(
                item["status"] == status
                for item in manifest["datasets"]
            ),
        )

    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
