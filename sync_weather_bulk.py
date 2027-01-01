"""Batched historical NFL weather ingestion."""

import argparse
import time

import pandas as pd

from weather_archive import prepare_historical_weather_games
from weather_provider import fetch_historical_weather
from weather_storage import (
    insert_weather_archive,
    get_weather_storage_summary,
)
from sync_weather_history import load_archived_game_ids


REQUEST_DELAY_SECONDS = 3


def load_pending_games():
    games = prepare_historical_weather_games()

    eligible = games.loc[
        games["archive_eligible"]
    ].copy()

    archived = load_archived_game_ids()

    pending = eligible.loc[
        ~eligible["game_id"].isin(archived)
    ].copy()

    pending["archive_month"] = (
        pd.to_datetime(pending["archive_start_date"])
        .dt.to_period("M")
        .astype(str)
    )

    return pending.sort_values(
        [
            "physical_venue_id",
            "archive_start_date",
            "game_id",
        ]
    )


def build_batches(pending):
    batches = []

    grouped = pending.groupby(
        [
            "physical_venue_id",
            "latitude",
            "longitude",
            "archive_month",
        ]
    )

    for key, games in grouped:
        venue, latitude, longitude, month = key

        batches.append({
            "physical_venue_id": venue,
            "latitude": float(latitude),
            "longitude": float(longitude),
            "month": month,
            "start_date": games["archive_start_date"].min(),
            "end_date": games["archive_end_date"].max(),
            "games": games.copy(),
            "game_count": len(games),
        })

    return batches


def sync_bulk_weather(
    limit_batches=5,
    allow_network=False,
    write_database=False,
):
    if limit_batches < 1:
        raise ValueError("Batch limit must be positive")

    pending = load_pending_games()
    batches = build_batches(pending)
    selected = batches[:limit_batches]

    selected_games = sum(
        batch["game_count"]
        for batch in selected
    )

    print("BULK WEATHER INGESTION")
    print("Pending games:", len(pending))
    print("Available batches:", len(batches))
    print("Selected batches:", len(selected))
    print("Selected games:", selected_games)
    print("Network enabled:", allow_network)
    print("Database writes enabled:", write_database)

    print("\nSELECTED BATCHES")

    for index, batch in enumerate(selected, start=1):
        print(
            f"{index}. "
            f"{batch['physical_venue_id']} | "
            f"{batch['start_date']} to "
            f"{batch['end_date']} | "
            f"{batch['game_count']} games"
        )

    if not allow_network:
        print("\nDry run complete.")
        return

    if not write_database:
        raise PermissionError(
            "Explicit database write approval required."
        )

    inserted = 0
    skipped = 0
    failed = 0
    partial = 0
    requests = 0

    for index, batch in enumerate(selected, start=1):

        print(
            f"\nBATCH {index}/{len(selected)}: "
            f"{batch['physical_venue_id']}"
        )

        try:
            hourly, provenance = fetch_historical_weather(
                latitude=batch["latitude"],
                longitude=batch["longitude"],
                start_date=batch["start_date"],
                end_date=batch["end_date"],
                allow_network=True,
            )

            requests += 1

            for _, game in batch["games"].iterrows():

                start = pd.Timestamp(
                    game["archive_start_date"],
                    tz="UTC",
                )

                end = (
                    pd.Timestamp(
                        game["archive_end_date"],
                        tz="UTC",
                    )
                    + pd.Timedelta(days=1)
                )

                game_hourly = hourly.loc[
                    hourly["weather_time_utc"].ge(start)
                    & hourly["weather_time_utc"].lt(end)
                ].copy()

                if game_hourly.empty:
                    raise ValueError(
                        f"No weather records for "
                        f"{game['game_id']}"
                    )

                game_provenance = provenance.copy()

                game_provenance["hourly_records"] = len(
                    game_hourly
                )

                result = insert_weather_archive(
                    game,
                    game_hourly,
                    game_provenance,
                )

                if result["status"] == "inserted":
                    inserted += 1

                    coverage = result.get("coverage_pct")

                    if coverage is not None and coverage < 90:
                        partial += 1

                else:
                    skipped += 1

                print(
                    game["game_id"],
                    result,
                )

        except Exception as error:
            failed += 1

            print(
                f"FAILED: {type(error).__name__}: "
                f"{error}"
            )

            print("Stopping after failure.")
            break

        if index < len(selected):
            time.sleep(REQUEST_DELAY_SECONDS)

    print("\nBULK SYNC SUMMARY")
    print("Successful API requests:", requests)
    print("Inserted archives:", inserted)
    print("Potential partial archives:", partial)
    print("Skipped:", skipped)
    print("Failures:", failed)

    print("\nDATABASE SUMMARY")
    print(get_weather_storage_summary())

    print(
        "\nRemaining pending games:",
        len(load_pending_games()),
    )

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit-batches",
        type=int,
        default=5,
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

    sync_bulk_weather(
        limit_batches=args.limit_batches,
        allow_network=args.allow_network,
        write_database=args.write_database,
    )