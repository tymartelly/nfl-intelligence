import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import nflreadpy as nfl
import pandas as pd

from team_identity import normalize_team

started = time.perf_counter()

DATA_DIR = Path("data/participation/raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)

SEASONS = list(range(2016, 2027))

manifest = []

def save_dataset(frame, filename, source):

    path = DATA_DIR / filename

    if not path.exists():
        temporary = path.with_suffix(".tmp")
        frame.write_parquet(temporary)
        temporary.replace(path)

    digest = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    manifest.append({
        "file": str(path),
        "source": source,
        "records": frame.height,
        "columns": frame.columns,
        "sha256": digest,
        "bytes": path.stat().st_size,
        "validated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
    })

    return path


print("=" * 70)
print("PHASE 5 - SNAP COUNT ACQUISITION")
print("=" * 70)

print("\n1. PLAYER IDENTITY DATASET")

identity_path = DATA_DIR / "players.parquet"

if identity_path.exists():

    import polars as pl

    players = pl.read_parquet(identity_path)

    print("Using existing local identity file")

else:

    players = nfl.load_players()

save_dataset(
    players,
    "players.parquet",
    "nflverse.load_players",
)

print("Identity records:", players.height)
print("Identity columns:", players.columns)

print("\n2. HISTORICAL SNAP COUNTS")

snap_frames = []
failed_seasons = []

for season in SEASONS:

    filename = f"snap_counts_{season}.parquet"
    path = DATA_DIR / filename

    try:

        if path.exists():

            import polars as pl

            frame = pl.read_parquet(path)
            status = "LOCAL"

        else:

            frame = nfl.load_snap_counts(season)
            status = "DOWNLOADED"

        if frame.height == 0:
            raise ValueError("Empty dataset")

        save_dataset(
            frame,
            filename,
            f"nflverse.load_snap_counts({season})",
        )

        snap_frames.append(frame.to_pandas())

        print(
            f"{season}: {frame.height:,} records"
            f" | {status}"
        )

    except Exception as error:

        failed_seasons.append(season)

        print(f"{season}: FAILED - {error}")

        break

if failed_seasons:
    raise RuntimeError(
        f"Acquisition stopped: {failed_seasons}"
    )

snaps = pd.concat(
    snap_frames,
    ignore_index=True,
)

print("\n3. SNAP COUNT SCHEMA")

print(snaps.dtypes.to_string())

required = {
    "game_id",
    "season",
    "week",
    "pfr_player_id",
    "position",
    "team",
    "offense_snaps",
    "offense_pct",
    "defense_snaps",
    "defense_pct",
    "st_snaps",
    "st_pct",
}

missing = required - set(snaps.columns)

if missing:
    raise ValueError(
        f"Missing snap count columns: {missing}"
    )

print("\n4. SNAP COUNT COVERAGE")

print(
    snaps.groupby("season").agg(
        records=("game_id", "size"),
        games=("game_id", "nunique"),
        players=("pfr_player_id", "nunique"),
        first_week=("week", "min"),
        last_week=("week", "max"),
    ).to_string()
)

print("\n5. PLAYER IDENTITY MATCHING")

identity = players.to_pandas()

pfr_column = next(
    (
        col for col in ("pfr_id", "pfr_player_id")
        if col in identity.columns
    ),
    None,
)

gsis_column = next(
    (
        col for col in ("gsis_id", "player_id")
        if col in identity.columns
    ),
    None,
)

if not pfr_column or not gsis_column:

    raise ValueError(
        "Required PFR/GSIS identity fields unavailable. "
        f"Available columns: {list(identity.columns)}"
    )

mapping = identity[
    [pfr_column, gsis_column]
].copy()

mapping.columns = [
    "pfr_player_id",
    "player_id",
]

for col in mapping.columns:

    mapping[col] = (
        mapping[col]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

mapping = (
    mapping.dropna()
    .drop_duplicates()
)

ambiguous_pfr = (
    mapping.groupby("pfr_player_id")
    ["player_id"].nunique()
)

ambiguous_pfr = ambiguous_pfr[
    ambiguous_pfr > 1
].index

mapping = mapping.loc[
    ~mapping["pfr_player_id"].isin(
        ambiguous_pfr
    )
]

snaps["pfr_player_id"] = (
    snaps["pfr_player_id"]
    .astype("string")
    .str.strip()
    .replace("", pd.NA)
)

snaps = snaps.merge(
    mapping,
    on="pfr_player_id",
    how="left",
    validate="many_to_one",
)

snaps["team_normalized"] = (
    snaps["team"].map(normalize_team)
)

print("Ambiguous PFR identifiers:", len(ambiguous_pfr))

print(
    "Matched snap records:",
    int(snaps["player_id"].notna().sum()),
)

print(
    "Unmatched snap records:",
    int(snaps["player_id"].isna().sum()),
)

print(
    "Identity match percentage:",
    round(
        100 * snaps["player_id"].notna().mean(),
        2,
    ),
)

print("\n6. SNAP COUNT VALIDATION")

keys = [
    "season",
    "game_id",
    "pfr_player_id",
    "team_normalized",
]

duplicates = int(
    snaps.loc[
        snaps["pfr_player_id"].notna()
    ].duplicated(keys).sum()
)

print("Duplicate snap keys:", duplicates)

for column in (
    "offense_snaps",
    "defense_snaps",
    "st_snaps",
):

    values = pd.to_numeric(
        snaps[column],
        errors="coerce",
    )

    print(
        column,
        "| missing:", int(values.isna().sum()),
        "| negative:", int((values < 0).sum()),
        "| maximum:", values.max(),
    )

for column in (
    "offense_pct",
    "defense_pct",
    "st_pct",
):

    values = pd.to_numeric(
        snaps[column],
        errors="coerce",
    )

    print(
        column,
        "| missing:", int(values.isna().sum()),
        "| minimum:", values.min(),
        "| maximum:", values.max(),
        "| above 1:", int((values > 1).sum()),
    )

print("\n7. EXISTING PLAYER FEATURE ALIGNMENT")

with duckdb.connect(
    "data/nfl_intelligence.duckdb",
    read_only=True,
) as db:

    context = db.execute("""
        SELECT
            season,
            game_id,
            player_id,
            team_normalized,
            model_position
        FROM player_feature_context
    """).fetchdf()

    schedules = db.execute("""
        SELECT
            season,
            game_id,
            home_team,
            away_team,
            home_score,
            away_score
        FROM schedules
    """).fetchdf()

    tables = [
        row[0]
        for row in db.execute(
            "SHOW TABLES"
        ).fetchall()
    ]

    print(
        "Existing snap-related tables:",
        [
            table for table in tables
            if "snap_count" in table.lower()
            or "participation" in table.lower()
        ],
    )

join_keys = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

matched_snaps = snaps.loc[
    snaps["player_id"].notna()
].copy()

mapped_duplicates = int(
    matched_snaps.duplicated(join_keys).sum()
)

print("Mapped duplicate player keys:", mapped_duplicates)

if mapped_duplicates:

    matched_snaps = matched_snaps.loc[
        ~matched_snaps.duplicated(
            join_keys,
            keep=False,
        )
    ]

aligned = context.merge(
    matched_snaps[
        join_keys + [
            "offense_snaps",
            "offense_pct",
        ]
    ],
    on=join_keys,
    how="left",
    validate="one_to_one",
    indicator=True,
)

aligned["snap_matched"] = (
    aligned["_merge"].eq("both")
)

print("Existing player records:", len(context))

print(
    "Matched player records:",
    int(aligned["snap_matched"].sum()),
)

print(
    "Unmatched player records:",
    int((~aligned["snap_matched"]).sum()),
)

print("\nCoverage by position:")

coverage = aligned.groupby(
    "model_position"
).agg(
    records=("player_id", "size"),
    matched=("snap_matched", "sum"),
)

coverage["coverage_pct"] = (
    100 * coverage["matched"]
    / coverage["records"]
)

print(coverage.round(2).to_string())

print("\nCoverage by season:")

print(
    aligned.groupby("season").agg(
        records=("player_id", "size"),
        matched=("snap_matched", "sum"),
    ).to_string()
)

print("\n8. SCHEDULE ALIGNMENT")

completed = schedules.loc[
    schedules["home_score"].notna()
    & schedules["away_score"].notna()
]

snap_games = snaps[
    ["season", "game_id"]
].drop_duplicates()

game_alignment = snap_games.merge(
    completed[
        ["season", "game_id"]
    ].drop_duplicates(),
    on=["season", "game_id"],
    how="left",
    indicator=True,
)

print(
    "Snap games matching completed schedules:",
    int(game_alignment["_merge"].eq("both").sum()),
)

print(
    "Unmatched snap games:",
    int(game_alignment["_merge"].ne("both").sum()),
)

print("\n9. SOURCE MANIFEST")

manifest_path = DATA_DIR / "source_manifest.json"

manifest_path.write_text(
    json.dumps(manifest, indent=2),
    encoding="utf-8",
)

print("Manifest:", manifest_path)
print("Source files:", len(manifest))

print(
    "Total source size MB:",
    round(
        sum(row["bytes"] for row in manifest)
        / 1024**2,
        2,
    ),
)

print("\n" + "=" * 70)
print("BATCH B ACQUISITION AND INSPECTION: COMPLETE")
print("Elapsed seconds:", round(time.perf_counter() - started, 2))
print("Permanent database writes: 0")
print("NFL predictions generated: 0")
print("Predictive models trained: 0")
