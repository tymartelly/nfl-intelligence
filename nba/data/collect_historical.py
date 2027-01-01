import argparse
import hashlib
import importlib
import json
import time

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from nba.config import NBA_SEASON, NBA_DATA_DIR
from nba.data.probe_game_data import ENDPOINTS


ROOT = NBA_DATA_DIR / "raw" / NBA_SEASON / "historical_games"

REPORT_PATH = (
    NBA_DATA_DIR / "reports"
    / "historical_collection.json"
)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def fingerprint(path):
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def atomic_json(path, content):
    path.parent.mkdir(
        parents=True, exist_ok=True
    )

    temp = path.with_suffix(".tmp")

    temp.write_text(
        json.dumps(content, indent=2),
        encoding="utf-8",
    )

    import time as retry_time

    for attempt in range(15):

        try:
            temp.replace(path)
            break

        except PermissionError:

            if attempt == 14:
                raise

            delay = min(0.25 * (2 ** attempt), 5.0)

            print(
                f"Temporary file lock: {path.name}. "
                f"Retry {attempt + 1}/14 in {delay:.2f}s",
                flush=True,
            )

            retry_time.sleep(delay)


def get_games():
    manifests = sorted(
        (NBA_DATA_DIR / "manifests").glob(
            "core_*.json"
        ),
        reverse=True,
    )

    if not manifests:
        raise RuntimeError("No core manifest found.")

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

    if fingerprint(path) != record["sha256"]:
        raise RuntimeError(
            "Game log fingerprint mismatch."
        )

    raw = json.loads(
        path.read_text(encoding="utf-8")
    )

    tables = raw.get(
        "resultSets", raw.get("resultSet")
    )

    if isinstance(tables, dict):
        tables = [tables]

    table = tables[0]

    frame = pd.DataFrame(
        table["rowSet"],
        columns=table["headers"],
    )

    frame["GAME_ID"] = (
        frame["GAME_ID"].astype(str)
    )

    frame = frame[
        frame["GAME_ID"].str.startswith("00226")
    ].copy()

    frame["GAME_DATE"] = pd.to_datetime(
        frame["GAME_DATE"]
    )

    games = []

    for game_id, group in frame.groupby("GAME_ID"):

        if len(group) != 2:
            continue

        if group["TEAM_ID"].nunique() != 2:
            continue

        if group["GAME_DATE"].nunique() != 1:
            continue

        if group["PTS"].isna().any():
            continue

        if set(group["WL"]) != {"W", "L"}:
            continue

        games.append({
            "game_id": str(game_id),
            "game_date": str(
                group["GAME_DATE"].iloc[0].date()
            ),
            "team_ids": [
                int(value)
                for value in group["TEAM_ID"]
            ],
        })

    return sorted(
        games,
        key=lambda game: (
            game["game_date"],
            game["game_id"],
        ),
    )


def already_collected(raw_path, metadata_path):
    if not raw_path.exists():
        return False

    if not metadata_path.exists():
        return False

    try:
        metadata = json.loads(
            metadata_path.read_text(
                encoding="utf-8"
            )
        )

        return (
            metadata["status"] == "PASS"
            and metadata["season"] == NBA_SEASON
            and metadata["sha256"]
            == fingerprint(raw_path)
        )

    except Exception:
        return False


def _collect_once(game, name, module_name, class_name):
    game_id = game["game_id"]

    game_dir = ROOT / game_id

    game_dir.mkdir(
        parents=True, exist_ok=True
    )

    raw_path = game_dir / f"{name}.json"

    metadata_path = (
        game_dir / f"{name}.metadata.json"
    )

    if already_collected(
        raw_path, metadata_path
    ):
        return "SKIPPED"

    record = {
        "season": NBA_SEASON,
        "game_id": game_id,
        "game_date": game["game_date"],
        "dataset": name,
        "endpoint": class_name,
        "source": "NBA.com",
        "parameters": {
            "game_id": game_id,
        },
        "started_at": utc_now(),
    }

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

        raw_json = endpoint.get_json()

        json.loads(raw_json)

        temp = raw_path.with_suffix(".tmp")

        temp.write_text(
            raw_json,
            encoding="utf-8",
        )

        temp.replace(raw_path)

        record["sha256"] = fingerprint(
            raw_path
        )

        record["bytes"] = (
            raw_path.stat().st_size
        )

        record["path"] = str(raw_path)

        record["status"] = (
            "PASS"
            if record["rows"] > 0
            else "EMPTY"
        )

    except Exception as exc:
        record["status"] = "FAIL"
        record["error_type"] = type(exc).__name__
        record["error"] = str(exc)

    record["retrieved_at"] = utc_now()

    atomic_json(
        metadata_path, record
    )

    print(
        f"{game_id} | {name} | "
        f"{record['status']} | "
        f"Rows: {record.get('rows', 'N/A')}",
        flush=True,
    )

    if record["status"] == "FAIL":
        print(
            record["error"],
            flush=True,
        )

    time.sleep(2)

    return record["status"]



# AUTOMATIC ENDPOINT RETRIES
def collect(game, name, module_name, class_name):
    for attempt in range(3):
        status = _collect_once(
            game, name, module_name, class_name
        )

        if status in ("PASS", "SKIPPED"):
            return status

        if attempt < 2:
            delay = 5 * (attempt + 1)
            print(
                f"Retrying {game['game_id']} {name} "
                f"in {delay}s ({attempt + 2}/3)",
                flush=True
            )
            time.sleep(delay)

    return status


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
    )

    args = parser.parse_args()

    games = get_games()

    print("Season:", NBA_SEASON)
    print("Eligible games:", len(games))

    if args.limit is not None:
        if args.limit < 1:
            raise ValueError(
                "Limit must be positive."
            )

        games = games[:args.limit]

    print("Selected games:", len(games))
    print(
        "Target datasets:",
        len(games) * len(ENDPOINTS),
    )

    counts = {
        "PASS": 0,
        "EMPTY": 0,
        "FAIL": 0,
        "SKIPPED": 0,
    }

    consecutive_failures = 0

    def save_report(status):
        atomic_json(
            REPORT_PATH,
            {
                "season": NBA_SEASON,
                "selected_games": len(games),
                "target_datasets": (
                    len(games) * len(ENDPOINTS)
                ),
                "counts": counts,
                "status": status,
                "updated_at": utc_now(),
            },
        )

    try:
        for index, game in enumerate(
            games, start=1
        ):
            print(
                f"\nGame {index}/{len(games)}: "
                f"{game['game_id']}",
                flush=True,
            )

            for name, module_name, class_name in ENDPOINTS:

                status = collect(
                    game,
                    name,
                    module_name,
                    class_name,
                )

                counts[status] += 1

                if status == "FAIL":
                    consecutive_failures += 1
                else:
                    consecutive_failures = 0

                save_report("IN_PROGRESS")

                if consecutive_failures >= 5:
                    save_report("PAUSED")

                    print(
                        "Paused after five "
                        "consecutive failures."
                    )

                    return

    except KeyboardInterrupt:
        save_report("INTERRUPTED")

        print(
            "\nCollection interrupted. "
            "Saved datasets can be resumed."
        )

        return

    final_status = (
        "COMPLETE"
        if counts["FAIL"] == 0
        and counts["EMPTY"] == 0
        else "PARTIAL"
    )

    save_report(final_status)

    print("\nHISTORICAL COLLECTION SUMMARY")

    for status, count in counts.items():
        print(f"{status}: {count}")

    print("Report:", REPORT_PATH)


if __name__ == "__main__":
    main()
