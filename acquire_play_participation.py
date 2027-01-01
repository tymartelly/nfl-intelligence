"""Acquire and inspect nflverse play participation data."""

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import nflreadpy as nfl
import polars as pl

started = time.perf_counter()

RAW_PATH = Path("data/participation/raw")
RAW_PATH.mkdir(parents=True, exist_ok=True)

SEASONS = range(2016, 2026)

manifest = []
failures = []

FIELDS = [
    "nflverse_game_id",
    "play_id",
    "possession_team",
    "offense_formation",
    "offense_personnel",
    "defense_personnel",
    "defenders_in_box",
    "number_of_pass_rushers",
    "players_on_play",
    "offense_players",
    "defense_players",
    "n_offense",
    "n_defense",
    "offense_positions",
    "defense_positions",
    "ngs_air_yards",
    "time_to_throw",
    "was_pressure",
    "route",
    "defense_man_zone_type",
    "defense_coverage_type",
]

loader = getattr(nfl, "load_participation", None)

if not callable(loader):
    raise RuntimeError(
        "Installed nflreadpy lacks load_participation"
    )

print("=" * 70)
print("BATCH E - PLAY PARTICIPATION ACQUISITION")
print("=" * 70)

print("2026: Deferred until postseason release")

for season in SEASONS:

    path = RAW_PATH / f"participation_{season}.parquet"

    try:

        if path.exists():

            frame = pl.read_parquet(path)
            status = "LOCAL"

        else:

            print(
                f"Downloading {season}...",
                flush=True,
            )

            frame = loader(season)

            if frame.height == 0:
                raise ValueError("Empty dataset")

            required = {
                "nflverse_game_id",
                "play_id",
            }

            if not required.issubset(frame.columns):
                raise ValueError("Missing play identifiers")

            temporary = path.with_suffix(".tmp")

            frame.write_parquet(temporary)
            temporary.replace(path)

            status = "DOWNLOADED"

        if frame.height == 0:
            raise ValueError("Empty dataset")

        required = {
            "nflverse_game_id",
            "play_id",
        }

        if not required.issubset(frame.columns):
            raise ValueError("Missing play identifiers")

        provider = (
            "NFL NextGenStats via nflverse"
            if season <= 2022
            else "FTN Data via nflverse"
        )

        coverage = {}

        for column in FIELDS:

            if column not in frame.columns:

                coverage[column] = {
                    "available": False,
                    "nonmissing": 0,
                    "coverage_pct": 0,
                }

                continue

            values = frame[column]

            if values.dtype == pl.String:

                count = (
                    values.str.strip_chars()
                    .ne("")
                    .fill_null(False)
                    .sum()
                )

            elif values.dtype in (
                pl.Float32,
                pl.Float64,
            ):

                count = values.is_finite().sum()

            else:

                count = (
                    frame.height
                    - values.null_count()
                )

            coverage[column] = {
                "available": True,
                "nonmissing": int(count),
                "coverage_pct": round(
                    count / frame.height * 100,
                    2,
                ),
            }

        duplicate_keys = (
            frame.height
            - frame.select([
                "nflverse_game_id",
                "play_id",
            ]).unique().height
        )

        manifest.append({
            "dataset": "play_participation",
            "season": season,
            "file": str(path),
            "provider": provider,
            "license": "CC-BY-SA-4.0",
            "records": frame.height,
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(
                path.read_bytes()
            ).hexdigest(),
            "schema": {
                name: str(dtype)
                for name, dtype in frame.schema.items()
            },
            "field_coverage": coverage,
            "duplicate_play_keys": duplicate_keys,
            "inspected_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "publication_time_verified": False,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        })

        print(
            f"{season}: {frame.height:,} records"
            f" | {len(frame.columns)} columns"
            f" | {status}",
            flush=True,
        )

        print(
            "Duplicate play keys:",
            duplicate_keys,
        )

        print(
            "Offensive player coverage:",
            coverage["offense_players"]["coverage_pct"],
        )

        print(
            "Primary receiver route coverage:",
            coverage["route"]["coverage_pct"],
        )

    except Exception as error:

        failures.append({
            "season": season,
            "error": str(error),
        })

        print(
            f"{season}: UNAVAILABLE - {error}",
            flush=True,
        )

        continue

manifest_path = RAW_PATH / "play_participation_manifest.json"

manifest_path.write_text(
    json.dumps({
        "sources": manifest,
        "failures": failures,
        "deferred_seasons": [2026],
        "actual_routes_run_supported": False,
    }, indent=2),
    encoding="utf-8",
)

print("\n" + "=" * 70)
print("FIELD COVERAGE BY SEASON")
print("=" * 70)

for column in FIELDS:

    print(f"\n{column}")

    for item in manifest:

        value = item["field_coverage"][column]

        print(
            f"  {item['season']}: "
            f"{value['coverage_pct']}%"
        )

print("\n" + "=" * 70)
print("SCHEMA AND SAMPLE INSPECTION")
print("=" * 70)

for season in (2016, 2022, 2023, 2025):

    path = RAW_PATH / f"participation_{season}.parquet"

    if not path.exists():
        continue

    frame = pl.read_parquet(path)

    print(f"\nSEASON: {season}")
    print("Schema:", frame.schema)

    for column in (
        "offense_players",
        "defense_players",
        "offense_positions",
        "defense_positions",
        "offense_personnel",
        "route",
        "defense_coverage_type",
    ):

        if column in frame.columns:

            print(f"\n{column} examples:")

            print(
                frame[column]
                .drop_nulls()
                .unique()
                .head(5)
                .to_list()
            )

print("\n" + "=" * 70)
print("LOCAL PLAY-BY-PLAY ALIGNMENT")
print("=" * 70)

with duckdb.connect(
    "data/nfl_intelligence.duckdb",
    read_only=True,
) as db:

    for item in manifest:

        season = item["season"]

        result = db.execute("""
            WITH participation AS (
                SELECT DISTINCT
                    CAST(nflverse_game_id AS VARCHAR)
                        AS game_id,
                    TRY_CAST(play_id AS DOUBLE)
                        AS play_id
                FROM read_parquet(?)
            ),
            archive AS (
                SELECT DISTINCT
                    game_id,
                    play_id
                FROM prediction_pbp_archive
                WHERE season = ?
            )
            SELECT
                COUNT(*) AS archive_plays,
                COUNT(p.game_id) AS matched_plays
            FROM archive a
            LEFT JOIN participation p
                ON a.game_id = p.game_id
                AND a.play_id = p.play_id
        """, [
            item["file"],
            season,
        ]).fetchall()[0]

        total, matched = result

        percentage = (
            round(matched / total * 100, 2)
            if total else 0
        )

        print(
            f"{season}: {matched:,}/{total:,}"
            f" matched archive plays"
            f" ({percentage}%)"
        )

print("\n" + "=" * 70)
print("ACQUISITION SUMMARY")
print("=" * 70)

print("Source files:", len(manifest))

print(
    "Total participation records:",
    sum(item["records"] for item in manifest),
)

print(
    "Total local size MB:",
    round(
        sum(item["bytes"] for item in manifest)
        / 1024**2,
        2,
    ),
)

print("Failures:", len(failures))
print("Deferred seasons: [2026]")
print("Manifest:", manifest_path)

if failures:

    print(json.dumps(failures, indent=2))
    print("BATCH E ACQUISITION: PARTIAL")

else:

    print("BATCH E ACQUISITION: COMPLETE")

print(
    "Elapsed seconds:",
    round(time.perf_counter() - started, 2),
)

print("Permanent database writes: 0")
print("NFL predictions generated: 0")
print("Models trained: 0")
