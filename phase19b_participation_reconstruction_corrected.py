from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket
import re

import duckdb
import numpy as np
import pandas as pd

ROOT = Path.cwd()
DB = ROOT / "data/nfl_intelligence.duckdb"

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

def load(name):
    return json.loads(
        (ROOT / name).read_text(
            encoding="utf-8-sig"
        )
    )

def deny_network(*args, **kwargs):
    raise RuntimeError("Network prohibited")

socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

print("=" * 75)
print("PHASE 19B.2C.4 - CORRECTED PARTICIPATION RECONSTRUCTION")
print("=" * 75)

screening = load(
    "phase19b_expanded_feature_screening.json"
)

lineage = load(
    "phase19b_lineage_preparation.json"
)

previous = load(
    "phase19b_defense_environment_reconstruction.json"
)

expanded = load(
    "pre_phase18_expanded_datasets.json"
)

contracts = load(
    "phase19b_calculation_contracts.json"
)

before = sha(DB)

assert before == screening["database_sha256"]
assert before == previous["database_sha256"]
assert before == lineage["database_sha256"]
assert before == contracts["database_sha256"]

assert previous["reconstruction_matches"] == 5000
assert previous["player_level_mismatches"] == 0

assert not Path(str(DB) + ".wal").exists()

protected = screening["protected_files"]

def verify_integrity():

    assert sha(DB) == before
    assert not Path(str(DB) + ".wal").exists()

    for path, digest in protected.items():
        assert sha(path) == digest, path

    for report in (lineage, previous):

        for path, item in report["exports"].items():
            assert sha(path) == item["sha256"], path

    for name, item in contracts[
        "calculation_modules"
    ].items():
        assert sha(ROOT / name) == item["sha256"]

verify_integrity()

print("\n1. DATABASE AND ARTIFACT PROTECTION: PASS")

candidates = pd.read_csv(
    Path(lineage["output_directory"])
    / "reconstruction_candidates.csv",
    low_memory=False,
)

participation = candidates.loc[
    candidates["feature_block"].eq(
        "participation"
    )
].copy()

selected = participation.loc[
    participation["source_table"].eq(
        "participation_lagged_features"
    )
].copy()

snap = participation.loc[
    participation["source_table"].eq(
        "participation_snap_history"
    )
].copy()

assert len(participation) == 616
assert len(selected) == 484
assert len(snap) == 132

print("\n2. LOAD PARTICIPATION OBSERVATIONS")

with duckdb.connect(
    str(DB), read_only=True
) as db:

    actual = db.execute("""
        SELECT *
        FROM participation_advanced_actuals
        WHERE season = ?
    """, [2026]).fetchdf()

    history = db.execute("""
        SELECT *
        FROM participation_lagged_features
        WHERE season = ?
    """, [2026]).fetchdf()

    context = db.execute("""
        SELECT
            season,
            game_id,
            player_id,
            team_normalized,
            model_position,
            week
        FROM central_feature_context
        WHERE season = ?
    """, [2026]).fetchdf()

    schedules = db.execute("""
        SELECT
            season,
            game_id,
            gameday,
            gametime
        FROM schedules
        WHERE season = ?
          AND home_score IS NOT NULL
          AND away_score IS NOT NULL
    """, [2026]).fetchdf()

assert len(schedules) == 208

for frame in (actual, history, context):

    assert len(frame) == 4725
    assert not frame.duplicated(KEYS).any()
    assert frame[KEYS].notna().all().all()

def identity(frame):
    return set(
        frame[KEYS].itertuples(
            index=False,
            name=None,
        )
    )

assert identity(actual) == identity(history)
assert identity(actual) == identity(context)

schedules["timestamp"] = pd.to_datetime(
    schedules["gameday"].astype(str)
    + " "
    + schedules["gametime"].astype(str),
    errors="raise",
)

assert not schedules.duplicated([
    "season", "game_id"
]).any()

timeline = context.merge(
    schedules[[
        "season",
        "game_id",
        "timestamp",
    ]],
    on=["season", "game_id"],
    how="left",
    validate="many_to_one",
)

assert timeline["timestamp"].notna().all()

timeline = timeline.merge(
    actual,
    on=KEYS,
    how="left",
    validate="one_to_one",
)

timeline = timeline.sort_values([
    "season",
    "player_id",
    "team_normalized",
    "timestamp",
    "game_id",
]).reset_index(drop=True)

assert not timeline.duplicated([
    "season",
    "player_id",
    "team_normalized",
    "timestamp",
]).any()

stored = timeline[KEYS].merge(
    history,
    on=KEYS,
    how="left",
    validate="one_to_one",
)

print("Player-game records:", len(timeline))
print("Lagged candidates:", len(selected))
print("Snap candidates deferred:", len(snap))

print("\n3. INDEPENDENT HISTORICAL CALCULATIONS")

pattern = re.compile(
    r"^part_(last_[358]|season)_(ctx_.+)_"
    r"(sample_count|mean|std)$"
)

groups = [
    np.asarray(indices, dtype=int)
    for indices in timeline.groupby(
        ["season", "player_id", "team_normalized"],
        sort=False,
    ).indices.values()
]

chronology_checks = 0

for indices in groups:

    timestamps = timeline.loc[
        indices, "timestamp"
    ].to_numpy()

    assert np.all(
        timestamps[1:] > timestamps[:-1]
    )

    chronology_checks += sum(
        range(len(indices))
    )

def numeric(series):

    values = pd.to_numeric(
        series,
        errors="raise",
    ).to_numpy(
        dtype=float,
        na_value=np.nan,
    )

    assert not np.isinf(values).any()

    return values

def compare(expected, observed, operation):

    exact = operation == "sample_count"

    matches = np.isclose(
        expected,
        observed,
        atol=0 if exact else 1e-6,
        rtol=0 if exact else 1e-8,
        equal_nan=True,
    )

    return int((~matches).sum())

physical = []
reconstructed = {}

for name in sorted(
    selected["source_feature_name"].unique()
):

    record = {
        "source_feature_name": name,
        "comparisons": 0,
        "mismatches": None,
        "status": "unsupported_formula",
    }

    parsed = pattern.fullmatch(name)

    if parsed is None:
        physical.append(record)
        continue

    window, metric, operation = parsed.groups()

    record.update({
        "actual_metric": metric,
        "operation": operation,
        "window": window,
    })

    if metric not in actual.columns:

        record["status"] = "missing_actual_metric"
        physical.append(record)
        continue

    size = (
        None
        if window == "season"
        else int(window.split("_")[-1])
    )

    values = numeric(timeline[metric])

    expected = np.full(
        len(timeline),
        np.nan,
    )

    for indices in groups:

        for i, row in enumerate(indices):

            start = (
                0
                if size is None
                else max(0, i - size)
            )

            prior = indices[start:i]

            observed = values[prior]

            observed = observed[
                np.isfinite(observed)
            ]

            if operation == "sample_count":

                expected[row] = len(observed)

            elif operation == "mean":

                if len(observed):
                    expected[row] = np.mean(
                        observed
                    )

            elif operation == "std":

                if len(observed) >= 2:
                    expected[row] = np.std(
                        observed,
                        ddof=1,
                    )

    mismatches = compare(
        expected,
        numeric(stored[name]),
        operation,
    )

    record.update({
        "comparisons": len(expected),
        "mismatches": mismatches,
        "status": (
            "reconstruction_match"
            if mismatches == 0
            else "reconstruction_mismatch"
        ),
    })

    if mismatches == 0:
        reconstructed[name] = expected

    physical.append(record)

physical = pd.DataFrame(physical)

print("Chronology checks:", chronology_checks)

print(
    physical["status"]
    .value_counts()
    .to_string()
)

print("\n4. POSITION EXPORT EQUIVALENCE")

reconstruction = pd.concat([
    timeline[KEYS + ["model_position"]],
    pd.DataFrame(reconstructed),
], axis=1)

results = []

directory = Path(
    expanded["output_directory"]
)

for position in ("QB", "RB", "WR", "TE"):

    subset = selected.loc[
        selected["position"].eq(position)
    ]

    population = reconstruction.loc[
        reconstruction["model_position"].eq(
            position
        )
    ].reset_index(drop=True)

    path = (
        directory
        / position.lower()
        / "features_participation.csv"
    )

    export = pd.read_csv(
        path,
        usecols=KEYS + subset[
            "feature_name"
        ].tolist(),
        low_memory=False,
    )

    assert not export.duplicated(KEYS).any()
    assert identity(export) == identity(population)

    export = population[KEYS].merge(
        export,
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    for row in subset.itertuples(index=False):

        name = row.source_feature_name

        record = {
            "position": position,
            "feature_block": "participation",
            "feature_name": row.feature_name,
            "source_table": row.source_table,
            "source_feature_name": name,
            "comparisons": 0,
            "mismatches": None,
            "status":
                "physical_reconstruction_failed",
            "training_approved": False,
        }

        if name in reconstructed:

            operation = pattern.fullmatch(
                name
            ).group(3)

            mismatches = compare(
                numeric(population[name]),
                numeric(export[row.feature_name]),
                operation,
            )

            record.update({
                "comparisons": len(population),
                "mismatches": mismatches,
                "status": (
                    "reconstruction_match"
                    if mismatches == 0
                    else "export_alignment_mismatch"
                ),
            })

        results.append(record)

    print(
        position,
        "| reviewed:", len(subset),
        "| records:", len(population),
    )

for row in snap.itertuples(index=False):

    results.append({
        "position": row.position,
        "feature_block": "participation",
        "feature_name": row.feature_name,
        "source_table": row.source_table,
        "source_feature_name":
            row.source_feature_name,
        "comparisons": 0,
        "mismatches": None,
        "status": "raw_snap_source_pending",
        "training_approved": False,
    })

results = pd.DataFrame(results)

assert len(results) == 616

assert not results.duplicated([
    "position",
    "feature_name",
]).any()

matched = int(
    results["status"].eq(
        "reconstruction_match"
    ).sum()
)

print("\n5. PARTICIPATION RESULTS")

print(
    results.groupby([
        "position",
        "status",
    ]).size().to_string()
)

print("\n6. FINAL INTEGRITY VERIFICATION")

verify_integrity()

stamp = datetime.now(
    timezone.utc
).strftime("%Y%m%d_%H%M%S_%f")

OUT = (
    Path(lineage["output_directory"])
    / ("participation_reconstruction_corrected_" + stamp)
)

report_path = (
    ROOT
    / "phase19b_participation_reconstruction_corrected.json"
)

assert not report_path.exists()

OUT.mkdir(
    parents=True,
    exist_ok=False,
)

physical_path = (
    OUT / "participation_physical_results.csv"
)

results_path = (
    OUT / "participation_position_results.csv"
)

physical.to_csv(
    physical_path,
    index=False,
)

results.to_csv(
    results_path,
    index=False,
)

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "database_sha256": before,
    "database_unchanged": True,
    "version1_preserved": True,
    "protected_files_verified": len(protected),
    "participation_candidates": 616,
    "lagged_candidates_reviewed": 484,
    "snap_candidates_pending": 132,
    "participation_reconstruction_matches": matched,
    "participation_unmatched": 616 - matched,
    "previous_reconstruction_matches": 5000,
    "combined_reconstruction_matches":
        5000 + matched,
    "combined_pending_definitions":
        6564 - 5000 - matched,
    "chronology_checks": chronology_checks,
    "player_level_comparisons": int(
        results["comparisons"].sum()
    ),
    "player_level_mismatches": int(
        results["mismatches"].fillna(0).sum()
    ),
    "status_counts": {
        str(k): int(v)
        for k, v in results[
            "status"
        ].value_counts().items()
    },
    "output_directory": str(OUT.resolve()),
    "exports": {
        str(path.resolve()): {
            "sha256": sha(path),
            "size_bytes": path.stat().st_size,
        }
        for path in (
            physical_path,
            results_path,
        )
    },
    "raw_observation_lineage_fully_verified": False,
    "independent_reconstruction_completed": False,
    "expanded_features_approved_for_training": 0,
    "version2_training_executed": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "strict_temporal_validation_passed": False,
    "fresh_holdout_available": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "upcoming_forecasts_generated": False,
}

report_path.write_text(
    json.dumps(
        report,
        indent=2,
        allow_nan=False,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("PARTICIPATION RECONSTRUCTION BATCH COMPLETE")
print("=" * 75)

print("Participation definitions:", 616)
print("Participation matches:", matched)
print("Participation pending:", 616 - matched)
print("Combined matches:", 5000 + matched)
print("Combined pending:", 6564 - 5000 - matched)
print("Player-level comparisons:",
      report["player_level_comparisons"])
print("Player-level mismatches:",
      report["player_level_mismatches"])
print("Protected files:", len(protected))
print("Database unchanged: True")
print("Version 1 preserved: True")
print("Training features approved: 0")
print("Version 2 training executed: False")
print("Production authorized: False")
print("Report:", report_path)
print("Detailed results:", OUT)
