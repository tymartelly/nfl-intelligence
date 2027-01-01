import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

from stage_current_sources import (
    DB,
    OUT_BASE,
    SOURCES,
    verify,
)

GROUPS = {
    "daily": [
        "play_by_play",
        "team_stats",
        "player_stats",
        "nextgen_stats_passing",
        "nextgen_stats_receiving",
        "nextgen_stats_rushing",
    ],
    "hourly": [
        "rosters",
        "depth_charts",
        "schedules",
    ],
    "injuries": [
        "injuries",
    ],
}


def fingerprint(path):
    with path.open("rb") as file:
        return hashlib.file_digest(
            file, "sha256"
        ).hexdigest()


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "group",
        choices=GROUPS
    )

    args = parser.parse_args()

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    out = OUT_BASE / stamp
    staged = out / "staged"

    staged.mkdir(parents=True, exist_ok=False)

    protected = [
        DB,
        DB.parent / "current" / "nfl_current.duckdb"
    ]

    before = {
        str(path): fingerprint(path)
        for path in protected
        if path.exists()
    }

    results = []

    with duckdb.connect(
        str(DB),
        read_only=True
    ) as connection:

        for name in GROUPS[args.group]:

            spec = dict(SOURCES[name])

            # Weekly rosters require week in their identity.
            if name == "rosters":

                spec["required"] = [
                    "season", "week", "team",
                    "gsis_id", "full_name",
                    "position", "status"
                ]

                spec["key"] = [
                    "season", "week", "team", "gsis_id"
                ]

            if name == "depth_charts":
                spec["required"] = list(
                    dict.fromkeys(
                        spec["required"] + ["pos_slot"]
                    )
                )

            print(f"Collecting {name}...", flush=True)

            result = verify(
                name,
                spec,
                connection,
                staged
            )

            results.append(result)

            print(
                name,
                result["staged_status"],
                "latest week:",
                result.get("latest_week"),
                "latest date:",
                result.get("latest_dt"),
                flush=True
            )

    after = {
        str(path): fingerprint(path)
        for path in protected
        if path.exists()
    }

    if before != after:
        raise RuntimeError(
            "Protected database fingerprints changed."
        )

    passed = all(
        item.get("staged_status") == "staged_verified"
        and item.get("remote_rows", 0) > 0
        for item in results
    )

    report = {
        "season": 2026,
        "group": args.group,
        "staged_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "results": results,
        "database_written": False,
        "protected_databases_verified": True,
        "publication_time_authenticated": False,
        "status": "PASS" if passed else "FAIL",
        "note": (
            "Archive freshness and staged freshness "
            "are reported separately."
        ),
    }

    filename = (
        "staged_source_verification.json"
        if passed
        else "failed_source_verification.json"
    )

    temporary = out / (filename + ".tmp")

    temporary.write_text(
        json.dumps(report, indent=2, default=str),
        encoding="utf-8"
    )

    temporary.replace(out / filename)

    print("\nReport:", out / filename)

    if not passed:
        raise RuntimeError(
            "Source verification failed. "
            "Previous verified snapshots preserved."
        )

    print("PASS: Source synchronization completed.")
    print("PASS: Protected databases unchanged.")
    print("PASS: No model retraining.")


if __name__ == "__main__":
    main()
