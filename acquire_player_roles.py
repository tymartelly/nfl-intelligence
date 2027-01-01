"""Acquire and inspect historical depth charts and weekly rosters."""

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

DATA_DIR = Path("data/participation/raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)

SEASONS = range(2016, 2027)

DATASETS = {
    "depth_charts": "load_depth_charts",
    "weekly_rosters": "load_rosters_weekly",
}

manifest = []
summaries = []
failures = []

print("=" * 70)
print("BATCH C - DEPTH CHARTS AND WEEKLY ROSTERS")
print("=" * 70)

# Verify loaders before downloading.

for dataset, loader_name in DATASETS.items():

    if not callable(getattr(nfl, loader_name, None)):
        raise RuntimeError(
            f"Installed nflreadpy does not support {loader_name}"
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

    tables = db.execute("SHOW TABLES").fetchall()

print("Existing player context:", len(context))

print(
    "Existing related tables:",
    [
        row[0] for row in tables
        if any(
            word in row[0].lower()
            for word in ("depth", "roster")
        )
    ],
)

identity = pd.read_parquet(
    DATA_DIR / "players.parquet"
)

known_ids = set(
    identity["gsis_id"]
    .dropna()
    .astype(str)
    .str.strip()
)

def inspect_dataset(frame, dataset, season):

    columns = frame.columns

    id_column = next(
        (
            column for column in (
                "gsis_id",
                "player_id",
                "gsis",
            )
            if column in columns
        ),
        None,
    )

    summary = {
        "dataset": dataset,
        "season": season,
        "records": frame.height,
        "columns": len(columns),
        "id_column": id_column,
        "unique_players": None,
        "known_identity_records": None,
        "missing_identifiers": None,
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

        summary["known_identity_records"] = int(
            ids.isin(known_ids).sum()
        )

        summary["missing_identifiers"] = int(
            ids.isna().sum()
        )

    return summary


for dataset, loader_name in DATASETS.items():

    print("\n" + "=" * 70)
    print(dataset.upper())
    print("=" * 70)

    loader = getattr(nfl, loader_name)

    previous_schema = None

    for season in SEASONS:

        path = DATA_DIR / f"{dataset}_{season}.parquet"

        try:

            if path.exists():

                frame = pl.read_parquet(path)
                status = "LOCAL"

            else:

                frame = loader(season)

                if frame.height == 0:
                    raise ValueError("Empty dataset")

                temporary = path.with_suffix(".tmp")

                frame.write_parquet(temporary)
                temporary.replace(path)

                status = "DOWNLOADED"

            if frame.height == 0:
                raise ValueError("Empty dataset")

            digest = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()

            manifest.append({
                "dataset": dataset,
                "season": season,
                "file": str(path),
                "source": f"nflverse.{loader_name}({season})",
                "records": frame.height,
                "bytes": path.stat().st_size,
                "sha256": digest,
                "schema": {
                    name: str(dtype)
                    for name, dtype in frame.schema.items()
                },
                "inspected_at_utc": datetime.now(
                    timezone.utc
                ).isoformat(),
                "pregame_feature_eligible": False,
                "model_training_eligible": False,
            })

            summaries.append(
                inspect_dataset(
                    frame,
                    dataset,
                    season,
                )
            )

            print(
                f"{season}: {frame.height:,} records"
                f" | {len(frame.columns)} columns"
                f" | {status}",
                flush=True,
            )

            schema = {
                name: str(dtype)
                for name, dtype in frame.schema.items()
            }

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

        except Exception as error:

            failures.append({
                "dataset": dataset,
                "season": season,
                "error": str(error),
            })

            print(
                f"{season}: FAILED - {error}",
                flush=True,
            )

            # Stop this dataset rather than retrying.
            break

print("\n" + "=" * 70)
print("DATASET COVERAGE")
print("=" * 70)

summary_frame = pd.DataFrame(summaries)

if not summary_frame.empty:
    print(summary_frame.to_string(index=False))

print("\nSCHEMA AND SAMPLE INSPECTION")

for dataset in DATASETS:

    for season in (2016, 2024, 2025, 2026):

        path = DATA_DIR / f"{dataset}_{season}.parquet"

        if not path.exists():
            continue

        frame = pl.read_parquet(path)

        print(f"\n{dataset} - {season}")

        relevant_columns = [
            column for column in frame.columns
            if any(
                word in column.lower()
                for word in (
                    "season",
                    "week",
                    "team",
                    "player",
                    "gsis",
                    "pfr",
                    "position",
                    "depth",
                    "rank",
                    "status",
                    "date",
                    "time",
                    "starter",
                )
            )
        ]

        if relevant_columns:

            print(
                frame.select(relevant_columns)
                .head(3)
                .to_pandas()
                .to_string(index=False)
            )

        for column in relevant_columns:

            if any(
                word in column.lower()
                for word in (
                    "status",
                    "depth",
                    "rank",
                    "starter",
                )
            ):

                print(f"\n{column} values:")

                print(
                    frame[column]
                    .value_counts()
                    .sort("count", descending=True)
                    .head(15)
                )

manifest_path = DATA_DIR / "depth_roster_manifest.json"

manifest_path.write_text(
    json.dumps({
        "sources": manifest,
        "failures": failures,
    }, indent=2),
    encoding="utf-8",
)

print("\n" + "=" * 70)
print("ACQUISITION SUMMARY")
print("=" * 70)

print("Source files:", len(manifest))
print("Total records:", sum(x["records"] for x in manifest))

print(
    "Total source size MB:",
    round(
        sum(x["bytes"] for x in manifest) / 1024**2,
        2,
    ),
)

print("Failures:", len(failures))
print("Manifest:", manifest_path)

if failures:

    print(json.dumps(failures, indent=2))
    print("BATCH C ACQUISITION: PARTIAL")

else:

    print("BATCH C ACQUISITION: COMPLETE")

print("Elapsed seconds:", round(time.perf_counter() - started, 2))
print("Permanent database writes: 0")
print("NFL predictions generated: 0")
print("Predictive models trained: 0")
