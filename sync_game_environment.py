"""Read-only game environment synchronization planner."""

import argparse

import duckdb

from game_environment_storage import (
    DB_PATH,
    SOURCE_MANIFEST,
    build_environment_fingerprint,
)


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

        rows = connection.execute(
            f"""
            SELECT season, season_fingerprint
            FROM {SOURCE_MANIFEST}
            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY season
                ORDER BY captured_at_utc DESC,
                         build_id DESC
            ) = 1
            """
        ).fetchall()

    return dict(rows)


def build_sync_plan(seasons):

    previous = load_previous_fingerprints()

    result = []

    for season in seasons:

        fingerprint = (
            build_environment_fingerprint(
                season
            )
        )

        current = fingerprint[
            "season_fingerprint"
        ]

        if season not in previous:

            status = "new_season"
            action = "build"

        elif previous[season] == current:

            status = "unchanged"
            action = "skip"

        else:

            status = "source_changed"
            action = "rebuild"

        result.append({
            "season": season,
            "status": status,
            "action": action,
            "fingerprint": current,
        })

    return result


def main():

    parser = argparse.ArgumentParser()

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
        range(2016, 2027)
        if args.all_seasons
        else [args.season]
    )

    for item in build_sync_plan(seasons):

        print(
            item["season"],
            item["status"],
            item["action"],
            item["fingerprint"],
        )

    print("Permanent database writes: 0")


if __name__ == "__main__":
    main()
