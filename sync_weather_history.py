"""Controlled historical NFL weather ingestion."""

import argparse
import time

import duckdb

from weather_archive import (
    prepare_historical_weather_games,
)

from weather_provider import (
    fetch_historical_weather,
)

from weather_storage import (
    DEFAULT_DB_PATH,
    insert_weather_archive,
    get_weather_storage_summary,
)


def load_archived_game_ids() -> set:
    con = duckdb.connect(
        str(DEFAULT_DB_PATH),
        read_only=True,
    )

    try:
        rows = con.execute("""
            SELECT DISTINCT game_id
            FROM weather_archive_manifest
            WHERE provider = 'Open-Meteo'
                AND weather_model = 'era5'
                AND retrieval_status IN (
                    'complete',
                    'complete_supported_variables'
                )
        """).fetchall()

        return {row[0] for row in rows}

    finally:
        con.close()


def sync_historical_weather(
    stadium: str = "Lambeau Field",
    limit: int = 1,
    allow_network: bool = False,
    write_database: bool = False,
) -> None:

    if limit < 1:
        raise ValueError("Limit must be positive")

    games = prepare_historical_weather_games()

    games = games.loc[
        games["archive_eligible"]
        & games["stadium"].eq(stadium)
    ].copy()

    archived = load_archived_game_ids()

    pending = games.loc[
        ~games["game_id"].isin(archived)
    ].copy()

    selected = pending.head(limit)

    print("HISTORICAL WEATHER SYNC")
    print("Stadium:", stadium)
    print("Eligible games:", len(games))
    print("Already archived:", len(games) - len(pending))
    print("Pending games:", len(pending))
    print("Selected games:", len(selected))
    print("Network enabled:", allow_network)
    print("Database writes enabled:", write_database)

    if not allow_network:
        print("\nDry run only.")
        return

    if not write_database:
        raise PermissionError(
            "Explicit database write approval required"
        )

    inserted = 0
    skipped = 0
    failed = 0

    for index, (_, game) in enumerate(
        selected.iterrows(), start=1
    ):

        game_id = game["game_id"]

        print(
            f"\n[{index}/{len(selected)}] {game_id}"
        )

        try:
            hourly, provenance = fetch_historical_weather(
                latitude=float(game["latitude"]),
                longitude=float(game["longitude"]),
                start_date=game["archive_start_date"],
                end_date=game["archive_end_date"],
                allow_network=True,
            )

            result = insert_weather_archive(
                game,
                hourly,
                provenance,
            )

            if result["status"] == "inserted":
                inserted += 1
            else:
                skipped += 1

            print(result)

        except Exception as error:
            failed += 1
            print(
                f"FAILED: {type(error).__name__}: {error}"
            )
            print("Stopping sync after failure.")
            break

        if index < len(selected):
            time.sleep(1)

    print("\nSYNC SUMMARY")
    print("Inserted:", inserted)
    print("Skipped:", skipped)
    print("Failed:", failed)

    print("\nWEATHER DATABASE")

    for table, count in get_weather_storage_summary().items():
        print(f"{table}: {count}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--stadium",
        default="Lambeau Field",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=1,
    )

    parser.add_argument(
        "--allow-network",
        action="store_true",
    )

    parser.add_argument(
        "--write-database",
        action="store_true",
    )

    args = parser.parse_args()

    sync_historical_weather(
        stadium=args.stadium,
        limit=args.limit,
        allow_network=args.allow_network,
        write_database=args.write_database,
    )