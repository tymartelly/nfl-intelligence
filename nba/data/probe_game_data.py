import hashlib
import importlib
import json
import time

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from nba.config import NBA_SEASON, NBA_DATA_DIR


ENDPOINTS = [
    ("traditional", "boxscoretraditionalv3", "BoxScoreTraditionalV3"),
    ("advanced", "boxscoreadvancedv3", "BoxScoreAdvancedV3"),
    ("tracking", "boxscoreplayertrackv3", "BoxScorePlayerTrackV3"),
    ("matchups", "boxscorematchupsv3", "BoxScoreMatchupsV3"),
    ("hustle", "boxscorehustlev2", "BoxScoreHustleV2"),
    ("scoring", "boxscorescoringv3", "BoxScoreScoringV3"),
    ("four_factors", "boxscorefourfactorsv3", "BoxScoreFourFactorsV3"),
    ("miscellaneous", "boxscoremiscv3", "BoxScoreMiscV3"),
    ("play_by_play", "playbyplayv3", "PlayByPlayV3"),
]


def get_sample_game():
    manifests = sorted(
        (NBA_DATA_DIR / "manifests").glob(
            "core_*.json"
        ),
        reverse=True,
    )

    if not manifests:
        raise RuntimeError("No core manifests found.")

    manifest = json.loads(
        manifests[0].read_text(encoding="utf-8")
    )

    if manifest["season"] != NBA_SEASON:
        raise RuntimeError("Season mismatch.")

    record = next(
        item for item in manifest["datasets"]
        if item["dataset"] == "team_game_logs"
        and item["status"] == "PASS"
    )

    path = Path(record["path"])

    if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
        raise RuntimeError("Raw file fingerprint mismatch.")

    raw = json.loads(
        path.read_text(encoding="utf-8")
    )

    tables = raw.get("resultSets", raw.get("resultSet"))

    if isinstance(tables, dict):
        tables = [tables]

    table = tables[0]

    frame = pd.DataFrame(
        table["rowSet"],
        columns=table["headers"],
    )

    frame["GAME_ID"] = frame["GAME_ID"].astype(str)
    frame["GAME_DATE"] = pd.to_datetime(
        frame["GAME_DATE"]
    )

    frame = frame[
        frame["GAME_ID"].str.startswith("00226")
    ].copy()

    if frame.empty:
        raise RuntimeError(
            "No verified 2026-27 regular-season game IDs."
        )

    counts = frame.groupby("GAME_ID").size()

    valid_ids = counts[counts == 2].index

    frame = frame[
        frame["GAME_ID"].isin(valid_ids)
    ]

    if frame.empty:
        raise RuntimeError("No paired team game records.")

    latest = frame.sort_values(
        "GAME_DATE",
        ascending=False,
    ).iloc[0]

    print("Unique paired game IDs:", len(valid_ids))
    print("Sample game:", latest["GAME_ID"])
    print("Game date:", latest["GAME_DATE"])
    print("Matchup:", latest["MATCHUP"])

    return str(latest["GAME_ID"])


def main():
    game_id = get_sample_game()

    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    raw_dir = (
        NBA_DATA_DIR / "raw" / NBA_SEASON
        / f"game_probe_{run_id}"
    )

    raw_dir.mkdir(parents=True, exist_ok=False)

    manifest_path = (
        NBA_DATA_DIR / "manifests"
        / f"game_probe_{run_id}.json"
    )

    manifest = {
        "season": NBA_SEASON,
        "game_id": game_id,
        "datasets": [],
    }

    for name, module_name, class_name in ENDPOINTS:

        record = {
            "dataset": name,
            "endpoint": class_name,
            "game_id": game_id,
            "source": "NBA.com",
        }

        print(f"Testing {name}...", flush=True)

        try:
            module = importlib.import_module(
                f"nba_api.stats.endpoints.{module_name}"
            )

            endpoint_class = getattr(
                module, class_name
            )

            endpoint = endpoint_class(
                game_id=game_id,
                timeout=45,
            )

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
    print("INDIVIDUAL GAME PROBE SUMMARY")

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
