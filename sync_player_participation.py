"""Read-only Phase 5 incremental synchronization planner."""

import argparse

import duckdb

from player_participation_fingerprint import (
    VERSION,
    build_shared_fingerprint,
    build_participation_fingerprint,
)

DATABASE_PATH = "data/nfl_intelligence.duckdb"

SOURCE_MANIFEST = "participation_source_manifest"


def load_previous_fingerprints():

    with duckdb.connect(
        DATABASE_PATH,
        read_only=True,
    ) as db:

        exists = db.execute("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'main'
              AND table_name = ?
        """, [SOURCE_MANIFEST]).fetchall()[0][0]

        if not exists:

            return {}

        records = db.execute("""
            SELECT
                season,
                season_fingerprint,
                fingerprint_version
            FROM participation_source_manifest
            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY season
                ORDER BY captured_at_utc DESC,
                         build_id DESC
            ) = 1
        """).fetchall()

    return {
        season: {
            "season_fingerprint": fingerprint,
            "fingerprint_version": version,
        }
        for season, fingerprint, version in records
    }


def assess_update(current, previous):

    if previous is None:

        return "new_season", "build"

    if (
        previous["fingerprint_version"]
        != current["fingerprint_version"]
    ):

        return "version_changed", "review"

    if (
        previous["season_fingerprint"]
        != current["season_fingerprint"]
    ):

        return "source_changed", "rebuild"

    return "unchanged", "skip"


def build_sync_plan(seasons):

    previous = load_previous_fingerprints()

    shared = build_shared_fingerprint()

    plan = []

    for season in seasons:

        print(
            f"Fingerprinting season {season}...",
            flush=True,
        )

        current = build_participation_fingerprint(
            season,
            shared=shared,
        )

        status, action = assess_update(
            current,
            previous.get(season),
        )

        plan.append({
            "season": season,
            "status": status,
            "action": action,
            "fingerprint": current,
        })

    return plan


def main():

    parser = argparse.ArgumentParser()

    selection = parser.add_mutually_exclusive_group(
        required=True
    )

    selection.add_argument(
        "--season",
        type=int,
        choices=range(2016, 2027),
    )

    selection.add_argument(
        "--all-seasons",
        action="store_true",
    )

    args = parser.parse_args()

    seasons = (
        list(range(2016, 2027))
        if args.all_seasons
        else [args.season]
    )

    plan = build_sync_plan(seasons)

    print("\nPARTICIPATION SYNCHRONIZATION PLAN")

    for record in plan:

        print(
            record["season"],
            "|", record["status"],
            "|", record["action"],
            "|",
            record["fingerprint"][
                "season_fingerprint"
            ][:16],
        )

    print("\nSeasons evaluated:", len(plan))

    for action in (
        "build",
        "rebuild",
        "skip",
        "review",
    ):

        print(
            action,
            ":",
            sum(
                row["action"] == action
                for row in plan
            ),
        )

    print("\nREAD-ONLY SYNC PLAN COMPLETE")
    print("Network requests: 0")
    print("Permanent database writes: 0")
    print("NFL predictions generated: 0")
    print("Models trained: 0")


if __name__ == "__main__":

    main()
