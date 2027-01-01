
"""Synchronize upcoming NFL game weather forecasts."""

import argparse
import time

from weather_forecast import (
    load_forecast_ready_games,
)

from weather_forecast_provider import (
    fetch_weather_forecast,
)

from weather_forecast_storage import (
    insert_weather_forecast,
    get_forecast_storage_summary,
)


REQUEST_DELAY_SECONDS = 3


def sync_weather_forecasts(
    limit=1,
    allow_network=False,
    write_database=False,
):
    if limit < 1:
        raise ValueError("Limit must be positive.")

    games = load_forecast_ready_games()

    selected = games.head(limit)

    print("UPCOMING WEATHER FORECAST SYNC")
    print("Eligible games:", len(games))
    print("Selected games:", len(selected))
    print("Network enabled:", allow_network)
    print("Database writes enabled:", write_database)

    if not allow_network:
        print("\nDRY RUN")

        print(
            selected[
                [
                    "game_id",
                    "stadium",
                    "kickoff_utc",
                    "forecast_status",
                ]
            ].to_string(index=False)
        )

        return

    if not write_database:
        raise PermissionError(
            "Database write approval is required."
        )

    inserted = 0
    skipped = 0
    partial = 0
    failures = 0

    for _, game in selected.iterrows():
        try:
            print(f"\nRetrieving {game['game_id']}")

            hourly, provenance = fetch_weather_forecast(
                latitude=game["latitude"],
                longitude=game["longitude"],
                allow_network=True,
            )

            result = insert_weather_forecast(
                game,
                hourly,
                provenance,
            )

            if result["inserted"]:
                inserted += 1

                if result["retrieval_status"] == "partial":
                    partial += 1
            else:
                skipped += 1

            for key, value in result.items():
                print(f"{key}: {value}")

        except Exception as error:
            failures += 1
            print("FAILED:", error)
            break

        time.sleep(REQUEST_DELAY_SECONDS)

    print("\nFORECAST SYNC SUMMARY")
    print("Inserted forecasts:", inserted)
    print("Partial forecasts:", partial)
    print("Skipped forecasts:", skipped)
    print("Failures:", failures)

    print("\nDATABASE SUMMARY")
    print(get_forecast_storage_summary())

    if failures:
        raise RuntimeError(
            "Forecast synchronization failed."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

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

    sync_weather_forecasts(
        limit=args.limit,
        allow_network=args.allow_network,
        write_database=args.write_database,
    )
