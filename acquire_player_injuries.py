"""Acquire and validate nflverse historical injury reports."""

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import nflreadpy as nfl
import pandas as pd
import polars as pl

started = time.perf_counter()

RAW_PATH = Path("data/participation/raw")
RAW_PATH.mkdir(parents=True, exist_ok=True)

SEASONS = range(2016, 2027)

manifest = []
failures = []
summaries = []

print("=" * 70)
print("BATCH D - INJURY DATA ACQUISITION")
print("=" * 70)

loader = getattr(nfl, "load_injuries", None)

if not callable(loader):
    raise RuntimeError(
        "Installed nflreadpy does not support load_injuries"
    )

identity = pd.read_parquet(
    RAW_PATH / "players.parquet"
)

known_ids = set(
    identity["gsis_id"]
    .dropna()
    .astype(str)
    .str.strip()
)

with duckdb.connect(
    "data/nfl_intelligence.duckdb",
    read_only=True,
) as db:

    context = db.execute("""
        SELECT
            season,
            week,
            game_id,
            player_id,
            team_normalized,
            model_position
        FROM player_feature_context
    """).fetchdf()

print("Existing player context:", len(context))
print("Known player identifiers:", len(known_ids))

previous_schema = None

for season in SEASONS:

    path = RAW_PATH / f"injuries_{season}.parquet"

    try:

        if path.exists():

            frame = pl.read_parquet(path)
            acquisition_status = "LOCAL"

        else:

            frame = loader(season)

            if frame.height == 0:
                raise ValueError("Empty injury dataset")

            temporary = path.with_suffix(".tmp")

            frame.write_parquet(temporary)
            temporary.replace(path)

            acquisition_status = "DOWNLOADED"

        if frame.height == 0:
            raise ValueError("Empty injury dataset")

        schema = {
            name: str(dtype)
            for name, dtype in frame.schema.items()
        }

        print(
            f"{season}: {frame.height:,} records"
            f" | {len(frame.columns)} columns"
            f" | {acquisition_status}",
            flush=True,
        )

        if schema != previous_schema:

            print("Schema:", schema)

            if previous_schema is not None:

                print(
                    "Added columns:",
                    sorted(
                        set(schema)
                        - set(previous_schema)
                    ),
                )

                print(
                    "Removed columns:",
                    sorted(
                        set(previous_schema)
                        - set(schema)
                    ),
                )

            previous_schema = schema

        id_column = next(
            (
                column for column in (
                    "gsis_id",
                    "player_id",
                    "gsis",
                )
                if column in frame.columns
            ),
            None,
        )

        summary = {
            "season": season,
            "records": frame.height,
            "columns": len(frame.columns),
            "unique_players": None,
            "missing_ids": None,
            "known_identity_records": None,
            "unique_weeks": None,
            "first_week": None,
            "last_week": None,
        }

        if id_column:

            ids = (
                frame[id_column]
                .to_pandas()
                .astype("string")
                .str.strip()
                .replace("", pd.NA)
            )

            summary["unique_players"] = int(
                ids.nunique()
            )

            summary["missing_ids"] = int(
                ids.isna().sum()
            )

            summary["known_identity_records"] = int(
                ids.isin(known_ids).sum()
            )

        if "week" in frame.columns:

            summary["unique_weeks"] = (
                frame["week"].n_unique()
            )

            summary["first_week"] = (
                frame["week"].min()
            )

            summary["last_week"] = (
                frame["week"].max()
            )

        summaries.append(summary)

        manifest.append({
            "dataset": "injuries",
            "season": season,
            "file": str(path),
            "source": f"nflverse.load_injuries({season})",
            "records": frame.height,
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(
                path.read_bytes()
            ).hexdigest(),
            "schema": schema,
            "inspected_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "publication_time_verified": False,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        })

    except Exception as error:

        failures.append({
            "season": season,
            "error": str(error),
        })

        print(
            f"{season}: UNAVAILABLE - {error}",
            flush=True,
        )

        # Continue inspecting other approved seasons.
        # Do not retry failed downloads.
        continue

print("\n" + "=" * 70)
print("HISTORICAL COVERAGE")
print("=" * 70)

if summaries:

    print(
        pd.DataFrame(summaries)
        .to_string(index=False)
    )

print("\n" + "=" * 70)
print("INJURY REPORT SCHEMA INSPECTION")
print("=" * 70)

for season in (2016, 2020, 2024, 2025, 2026):

    path = RAW_PATH / f"injuries_{season}.parquet"

    if not path.exists():
        continue

    frame = pl.read_parquet(path)

    print(f"\nSEASON: {season}")
    print("Columns:", frame.columns)

    print("\nSample records:")

    print(
        frame.head(5)
        .to_pandas()
        .to_string(index=False)
    )

    for column in frame.columns:

        name = column.lower()

        if any(
            word in name
            for word in (
                "status",
                "injury",
                "practice",
                "participation",
                "report",
            )
        ):

            print(f"\n{column} distribution:")

            print(
                frame[column]
                .value_counts()
                .sort("count", descending=True)
                .head(20)
            )

        if any(
            word in name
            for word in (
                "date",
                "time",
                "modified",
                "updated",
            )
        ):

            values = frame[column].drop_nulls()

            print(f"\n{column} timestamp inspection:")
            print("Missing:", frame[column].null_count())
            print("Unique:", values.n_unique())

            if len(values):

                print("Minimum:", values.min())
                print("Maximum:", values.max())

                print(
                    values.unique()
                    .head(5)
                    .to_list()
                )

manifest_path = RAW_PATH / "injury_source_manifest.json"

manifest_path.write_text(
    json.dumps({
        "sources": manifest,
        "failures": failures,
    }, indent=2, default=str),
    encoding="utf-8",
)

print("\n" + "=" * 70)
print("ACQUISITION SUMMARY")
print("=" * 70)

print("Source files:", len(manifest))

print(
    "Total injury records:",
    sum(item["records"] for item in manifest),
)

print(
    "Total source size MB:",
    round(
        sum(item["bytes"] for item in manifest)
        / 1024**2,
        2,
    ),
)

print(
    "Available seasons:",
    [item["season"] for item in manifest],
)

print(
    "Unavailable seasons:",
    [item["season"] for item in failures],
)

print("Failures:", len(failures))
print("Manifest:", manifest_path)

if failures:

    print(json.dumps(failures, indent=2))

    print("BATCH D ACQUISITION: PARTIAL")

else:

    print("BATCH D ACQUISITION: COMPLETE")

print(
    "Elapsed seconds:",
    round(time.perf_counter() - started, 2),
)

print("Permanent database writes: 0")
print("NFL predictions generated: 0")
print("Models trained: 0")
