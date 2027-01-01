
import argparse
import gc
import time

import duckdb

from player_source_fingerprint import (
    DEFAULT_DB_PATH,
    build_season_fingerprint,
)

from player_feature_source_manifest import (
    assess_season_update,
)

from player_feature_dataset import (
    build_partitioned_player_dataset,
)

from player_feature_storage import (
    write_player_feature_season,
)


def assess_update(season, fingerprint):

    connection = duckdb.connect(
        str(DEFAULT_DB_PATH),
        read_only=True,
    )

    try:

        return assess_season_update(
            connection,
            season,
            fingerprint,
        )

    finally:

        connection.close()


def synchronize_season(
    season,
    allow_write=False,
    allow_baseline_rebuild=False,
):

    started = time.perf_counter()

    print("\n" + "=" * 60)
    print(f"PLAYER FEATURE SEASON {season}")
    print("=" * 60)

    before = build_season_fingerprint(season)

    assessment = assess_update(
        season,
        before,
    )

    status = assessment["status"]
    action = assessment["action"]

    print("Status:", status)
    print("Recommended action:", action)

    print(
        "Current fingerprint:",
        before["season_fingerprint"],
    )

    if action == "skip":

        print("Season unchanged. Skipping.")

        return "skipped"

    if action == "review":

        print("Manual migration review required.")

        return "review_required"

    if not allow_write:

        print("Preview only. No database writes.")

        return "preview"

    if (
        status == "baseline_missing"
        and not allow_baseline_rebuild
    ):

        print(
            "Initial baseline rebuild requires "
            "--allow-baseline-rebuild"
        )

        return "approval_required"

    print("Building player feature dataset...")

    datasets, diagnostics = (
        build_partitioned_player_dataset(
            start_season=season,
            end_season=season,
        )
    )

    print(
        "Player records:",
        diagnostics["source_records"],
    )

    print(
        "Candidate features:",
        diagnostics["candidate_feature_count"],
    )

    print("Checking source stability...")

    after = build_season_fingerprint(season)

    if (
        before["season_fingerprint"]
        != after["season_fingerprint"]
    ):

        raise RuntimeError(
            "Sources changed during feature generation. "
            "Synchronization cancelled."
        )

    latest_assessment = assess_update(
        season,
        after,
    )

    if (
        latest_assessment["previous_build"]
        != assessment["previous_build"]
    ):

        raise RuntimeError(
            "Stored build changed during synchronization."
        )

    print("Source stability: PASS")

    result = write_player_feature_season(
        datasets=datasets,
        season=season,
        database_path=DEFAULT_DB_PATH,
        allow_write=True,
        replace_existing=(action == "rebuild"),
        source_fingerprint=after,
    )

    verified = assess_update(
        season,
        after,
    )

    if verified["status"] != "unchanged":

        raise RuntimeError(
            "Post-write fingerprint validation failed. "
            "Inspect the committed build before retrying."
        )

    print("Build ID:", result["build_id"])

    print(
        "Records stored:",
        result["player_records"],
    )

    print("Fingerprint recording: PASS")
    print("Post-write validation: PASS")

    print(
        "Elapsed seconds:",
        round(time.perf_counter() - started, 2),
    )

    del datasets
    del diagnostics
    del result

    gc.collect()

    return "synchronized"


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Incremental historical player "
            "feature synchronization"
        )
    )

    parser.add_argument(
        "--season",
        type=int,
    )

    parser.add_argument(
        "--all-seasons",
        action="store_true",
    )

    parser.add_argument(
        "--allow-write",
        action="store_true",
    )

    parser.add_argument(
        "--allow-baseline-rebuild",
        action="store_true",
    )

    args = parser.parse_args()

    if (
        (args.season is None)
        == (not args.all_seasons)
    ):

        parser.error(
            "Specify either --season or --all-seasons."
        )

    if (
        args.allow_baseline_rebuild
        and not args.allow_write
    ):

        parser.error(
            "--allow-baseline-rebuild requires --allow-write"
        )

    if args.season is not None:

        if not 2016 <= args.season <= 2026:

            parser.error(
                "Season must be between 2016 and 2026."
            )

        seasons = [args.season]

    else:

        seasons = list(range(2016, 2027))

    print("INCREMENTAL PLAYER FEATURE SYNCHRONIZATION")

    print(
        "Database writes authorized:",
        args.allow_write,
    )

    print(
        "Baseline rebuild authorized:",
        args.allow_baseline_rebuild,
    )

    results = {}

    for season in seasons:

        results[season] = synchronize_season(
            season=season,
            allow_write=args.allow_write,
            allow_baseline_rebuild=(
                args.allow_baseline_rebuild
            ),
        )

    print("\nSYNCHRONIZATION SUMMARY")

    for season, status in results.items():

        print(season, "|", status)

    print("\nStorage mode: historical_research_only")
    print("Pregame eligibility: False")
    print("Training eligibility: False")
    print("Network requests: 0")
    print("NFL predictions generated: 0")


if __name__ == "__main__":

    main()
