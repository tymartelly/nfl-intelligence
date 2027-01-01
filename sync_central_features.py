"""Read-only central feature synchronization planning."""

import argparse

import duckdb
import pandas as pd

from central_feature_registry import (
    DB_PATH,
    build_central_registry,
)

from central_source_fingerprint import (
    build_central_fingerprint,
)

VERSION = "1.0.0"

SOURCE_MANIFEST = (
    "central_source_manifest"
)

START_SEASON = 2016

END_SEASON = 2026


def load_previous_fingerprints():

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        tables = {
            row[0]
            for row in connection.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        if SOURCE_MANIFEST not in tables:

            return {}

        frame = connection.execute(f"""
            SELECT
                season,
                season_fingerprint,
                fingerprint_version
            FROM {SOURCE_MANIFEST}
            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY season
                ORDER BY captured_at_utc DESC,
                         build_id DESC
            ) = 1
        """).fetchdf()

    return {
        int(row["season"]): row
        for row in frame.to_dict(
            "records"
        )
    }


def assess_update(
    current,
    previous=None,
):

    if previous is None:

        return {
            "status": "new_season",
            "action": "initialize",
        }

    if (
        current["fingerprint_version"]
        != previous["fingerprint_version"]
    ):

        return {
            "status":
                "fingerprint_version_changed",
            "action": "review",
        }

    if (
        current["season_fingerprint"]
        != previous["season_fingerprint"]
    ):

        return {
            "status": "source_changed",
            "action": "rebuild",
        }

    return {
        "status": "unchanged",
        "action": "skip",
    }


def build_sync_plan(seasons):

    registry = build_central_registry()

    previous = load_previous_fingerprints()

    records = []

    for season in sorted(set(seasons)):

        print(
            f"Fingerprinting central sources: "
            f"{season}",
            flush=True,
        )

        current = build_central_fingerprint(
            season,
            registry=registry,
        )

        decision = assess_update(
            current,
            previous.get(season),
        )

        records.append({
            "season": season,
            **decision,
            "source_tables": len(
                current["source_tables"]
            ),
            "fingerprint":
                current["season_fingerprint"],
            "write_authorized": False,
            "research_only": True,
            "model_training_eligible": False,
        })

    return pd.DataFrame(records)


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Read-only central feature "
            "synchronization planner"
        )
    )

    group = parser.add_mutually_exclusive_group(
        required=True
    )

    group.add_argument(
        "--season",
        type=int,
    )

    group.add_argument(
        "--all-seasons",
        action="store_true",
    )

    args = parser.parse_args()

    seasons = (
        range(
            START_SEASON,
            END_SEASON + 1,
        )
        if args.all_seasons
        else [args.season]
    )

    plan = build_sync_plan(
        seasons
    )

    print("\nCENTRAL SYNCHRONIZATION PLAN")

    print(
        plan.to_string(index=False)
    )

    print("\nREAD-ONLY PLANNING: PASS")
    print("Permanent database writes: 0")


if __name__ == "__main__":

    main()
