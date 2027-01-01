
"""Controlled synchronization of archived weather forecasts."""

import hashlib
import math
import time

from pathlib import Path
from datetime import datetime, timezone
from urllib.request import (
    HTTPRedirectHandler,
    build_opener,
)

import duckdb
import pandas as pd

import weather_historical_provider as provider

from weather_historical_eligibility import (
    parse_utc_timestamp,
    select_candidate_model_run,
)

from weather_historical_storage import (
    insert_historical_forecast,
    MANIFEST_TABLE,
)


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

DEFAULT_METADATA_PATH = Path(
    "config/stadium_metadata.csv"
)

SYNC_VERSION = "1.0.0"

DEFAULT_MODEL = "ecmwf_ifs"

DEFAULT_PUBLICATION_BUFFER = 8

DEFAULT_CYCLE_HOURS = (0, 12)

MAX_REQUESTS_PER_RUN = 100


def load_historical_forecast_candidates(
    season,
    *,
    database_path=DEFAULT_DB_PATH,
    metadata_path=DEFAULT_METADATA_PATH,
):

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        games = con.execute("""
            SELECT
                game_id,
                season,
                week,
                gameday,
                gametime,
                stadium_id,
                stadium,
                roof,
                home_team,
                away_team
            FROM schedules
            WHERE season = ?
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
              AND LOWER(roof) IN (
                  'outdoors', 'open'
              )
            ORDER BY gameday DESC, gametime DESC
        """, [int(season)]).fetchdf()

    finally:

        con.close()

    metadata = pd.read_csv(
        metadata_path
    )

    required_columns = {
        "stadium_id",
        "stadium",
        "physical_venue_id",
        "latitude",
        "longitude",
        "verification_status",
        "field_exposure",
    }

    missing = (
        required_columns - set(metadata.columns)
    )

    if missing:

        raise ValueError(
            f"Missing stadium metadata: {missing}"
        )

    metadata = metadata.loc[
        metadata["verification_status"]
        .astype(str)
        .str.lower()
        .str.strip()
        .eq("verified")
    ].copy()

    if metadata.duplicated(
        ["stadium_id", "stadium"]
    ).any():

        raise ValueError(
            "Duplicate verified stadium metadata"
        )

    games = games.merge(
        metadata[
            list(required_columns)
        ],
        on=["stadium_id", "stadium"],
        how="inner",
        validate="many_to_one",
    )

    games = games.loc[
        games["field_exposure"].isin([
            "exposed",
            "modified",
            "conditional",
        ])
    ].copy()

    if games.empty:

        return games

    kickoff = pd.to_datetime(
        games["gameday"].astype(str)
        + " "
        + games["gametime"].astype(str),
        errors="raise",
    )

    games["kickoff_utc"] = (
        kickoff.dt.tz_localize(
            "America/New_York",
            ambiguous="raise",
            nonexistent="raise",
        ).dt.tz_convert("UTC")
    )

    games = games.loc[
        games["kickoff_utc"]
        < pd.Timestamp.now(tz="UTC")
    ].copy()

    games["weather_exposure"] = (
        games["field_exposure"]
    )

    games.loc[
        games["field_exposure"].eq(
            "conditional"
        )
        & games["roof"].str.lower().eq("open"),
        "weather_exposure",
    ] = "exposed"

    games = games.loc[
        games["weather_exposure"].isin([
            "exposed",
            "modified",
        ])
    ].copy()

    games["metadata_verified"] = True

    if games["game_id"].duplicated().any():

        raise ValueError(
            "Duplicate candidate game IDs"
        )

    return games.reset_index(drop=True)


def load_existing_forecast_keys(
    database_path=DEFAULT_DB_PATH,
):

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        tables = {
            row[0]
            for row in con.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        if MANIFEST_TABLE not in tables:

            return set()

        rows = con.execute(f"""
            SELECT
                game_id,
                requested_model,
                requested_model_run_time_utc
            FROM {MANIFEST_TABLE}
        """).fetchall()

        return {
            (
                str(game_id),
                str(model),
                parse_utc_timestamp(model_run),
            )
            for game_id, model, model_run in rows
        }

    finally:

        con.close()


def build_sync_plan(
    season,
    *,
    model=DEFAULT_MODEL,
    database_path=DEFAULT_DB_PATH,
    metadata_path=DEFAULT_METADATA_PATH,
):

    games = load_historical_forecast_candidates(
        season,
        database_path=database_path,
        metadata_path=metadata_path,
    )

    existing = load_existing_forecast_keys(
        database_path
    )

    plan = []

    for game in games.to_dict("records"):

        latitude, longitude = (
            provider.validate_coordinates(
                game["latitude"],
                game["longitude"],
            )
        )

        candidate = select_candidate_model_run(
            game["kickoff_utc"],
            buffer_hours=(
                DEFAULT_PUBLICATION_BUFFER
            ),
            cycle_hours=DEFAULT_CYCLE_HOURS,
        )

        model_run = candidate[
            "model_run_time_utc"
        ]

        key = (
            str(game["game_id"]),
            model,
            model_run,
        )

        plan.append({
            "game": game,
            "game_id": game["game_id"],
            "model": model,
            "model_run_time_utc": model_run,
            "latitude": latitude,
            "longitude": longitude,
            "estimated_publication_utc":
                candidate[
                    "estimated_publication_utc"
                ],
            "prediction_cutoff_utc":
                candidate[
                    "prediction_cutoff_utc"
                ],
            "status": (
                "already_exists"
                if key in existing
                else "pending"
            ),
            "pregame_forecast_eligible": False,
            "model_training_eligible": False,
        })

    return plan


class NoRedirect(HTTPRedirectHandler):

    def redirect_request(
        self,
        req,
        fp,
        code,
        msg,
        headers,
        newurl,
    ):

        return None


def synchronize_historical_forecasts(
    season,
    *,
    model=DEFAULT_MODEL,
    max_requests=1,
    request_interval_seconds=2.0,
    database_path=DEFAULT_DB_PATH,
    metadata_path=DEFAULT_METADATA_PATH,
    allow_network=False,
    allow_write=False,
):

    if (
        isinstance(max_requests, bool)
        or not isinstance(max_requests, int)
        or not 1 <= max_requests <= (
            MAX_REQUESTS_PER_RUN
        )
    ):

        raise ValueError(
            "Invalid maximum request count"
        )

    if (
        not math.isfinite(
            request_interval_seconds
        )
        or request_interval_seconds < 0
    ):

        raise ValueError(
            "Invalid request interval"
        )

    plan = build_sync_plan(
        season,
        model=model,
        database_path=database_path,
        metadata_path=metadata_path,
    )

    pending = [
        item for item in plan
        if item["status"] == "pending"
    ]

    summary = {
        "sync_version": SYNC_VERSION,
        "season": int(season),
        "candidate_games": len(plan),
        "already_exists": (
            len(plan) - len(pending)
        ),
        "pending_games": len(pending),
        "maximum_requests": max_requests,
        "network_requests": 0,
        "automatic_retries": 0,
        "forecasts_inserted": 0,
        "records_inserted": 0,
        "failed_games": [],
        "results": [],
        "pregame_forecast_eligible": False,
        "model_training_eligible": False,
    }

    # Default behavior: read-only planning.

    if allow_network is not True:

        summary["status"] = "dry_run"

        return summary

    if allow_write is not True:

        raise PermissionError(
            "Synchronization requires explicit "
            "database write authorization"
        )

    opener = build_opener(
        NoRedirect()
    )

    original_urlopen = provider.urlopen

    def controlled_urlopen(
        request,
        timeout=30,
    ):

        if summary["network_requests"] >= (
            max_requests
        ):

            raise RuntimeError(
                "Authorized request limit reached"
            )

        summary["network_requests"] += 1

        return opener.open(
            request,
            timeout=timeout,
        )

    provider.urlopen = controlled_urlopen

    try:

        for item in pending[:max_requests]:

            game = item["game"]

            try:

                forecast = (
                    provider.retrieve_historical_forecast(
                        latitude=item["latitude"],
                        longitude=item["longitude"],
                        model=item["model"],
                        model_run_time_utc=item[
                            "model_run_time_utc"
                        ],
                        kickoff_utc=game[
                            "kickoff_utc"
                        ],
                        allow_network=True,
                    )
                )

                raw_response = forecast[
                    "raw_response"
                ]

                request_details = forecast[
                    "request_details"
                ]

                provenance = {
                    "response_sha256":
                        forecast[
                            "response_sha256"
                        ],
                    "requested_at_utc":
                        forecast[
                            "requested_at_utc"
                        ],
                    "retrieved_at_utc":
                        forecast[
                            "retrieved_at_utc"
                        ],
                    "network_requested": True,
                    "sync_version": SYNC_VERSION,
                }

                result = (
                    insert_historical_forecast(
                        game,
                        request_details,
                        raw_response,
                        provenance,
                        database_path=database_path,
                        metadata_verified=True,
                        allow_write=True,
                    )
                )

                summary["results"].append({
                    "game_id": item["game_id"],
                    **result,
                })

                if result["status"] == "inserted":

                    summary[
                        "forecasts_inserted"
                    ] += 1

                    summary[
                        "records_inserted"
                    ] += result[
                        "records_inserted"
                    ]

            except Exception as error:

                summary["failed_games"].append({
                    "game_id": item["game_id"],
                    "error_type": type(error).__name__,
                    "error": str(error),
                })

                # Stop on first failure.
                # No automatic retries.

                break

            if summary["network_requests"] < (
                min(max_requests, len(pending))
            ):

                time.sleep(
                    request_interval_seconds
                )

    finally:

        provider.urlopen = original_urlopen

    summary["status"] = (
        "stopped_on_error"
        if summary["failed_games"]
        else "complete"
    )

    return summary
