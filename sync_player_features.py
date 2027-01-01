
import argparse
import json

from pathlib import Path

from player_feature_dataset import (
    build_partitioned_player_dataset,
)

from player_feature_storage import (
    prepare_storage_frames,
    write_player_feature_season,
)

from player_feature_storage_config import (
    DEFAULT_DB_PATH,
)


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Build historical player research features"
        )
    )

    parser.add_argument(
        "--season",
        type=int,
        required=True,
    )

    parser.add_argument(
        "--database",
        type=Path,
        default=DEFAULT_DB_PATH,
    )

    parser.add_argument(
        "--allow-write",
        action="store_true",
    )

    parser.add_argument(
        "--replace-existing",
        action="store_true",
    )

    args = parser.parse_args()

    if not 2016 <= args.season <= 2026:
        parser.error("Season must be between 2016 and 2026")

    if args.replace_existing and not args.allow_write:
        parser.error(
            "--replace-existing requires --allow-write"
        )

    if not args.database.is_file():
        raise FileNotFoundError(args.database)

    print(
        f"Building season {args.season}...",
        flush=True,
    )

    datasets, diagnostics = (
        build_partitioned_player_dataset(
            start_season=args.season,
            end_season=args.season,
        )
    )

    frames = prepare_storage_frames(datasets)

    print("\nSEASON STORAGE PREVIEW")

    print(
        "Player records:",
        diagnostics["source_records"],
    )

    print(
        "Candidate features:",
        diagnostics["candidate_feature_count"],
    )

    for table, frame in frames.items():

        print(
            table,
            "| Records:", len(frame),
            "| Columns:", len(frame.columns),
        )

    if not args.allow_write:

        print("\nDRY RUN COMPLETE")
        print("Database writes requested: 0")

    else:

        del frames

        result = write_player_feature_season(
            datasets=datasets,
            season=args.season,
            database_path=args.database,
            allow_write=True,
            replace_existing=args.replace_existing,
        )

        print("\nSTORAGE COMPLETE")

        print(
            json.dumps(
                result,
                indent=2,
            )
        )

    print("Network requests: 0")
    print("NFL predictions generated: 0")


if __name__ == "__main__":
    main()
