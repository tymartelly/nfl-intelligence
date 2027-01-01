from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re
import socket

import duckdb
import numpy as np
import pandas as pd

ROOT = Path.cwd()
DB = ROOT / "data/nfl_intelligence.duckdb"

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def load(name):
    return json.loads(
        (ROOT / name).read_text(encoding="utf-8-sig")
    )

def deny_network(*args, **kwargs):
    raise RuntimeError("Network access prohibited")

socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

print("=" * 75)
print("PHASE 19B.2C.6 - INDEPENDENT HISTORICAL RECONSTRUCTION")
print("=" * 75)

contracts = load("phase19b_calculation_contracts.json")
lineage = load("phase19b_lineage_preparation.json")
screening = load("phase19b_expanded_feature_screening.json")
expanded = load("pre_phase18_expanded_datasets.json")

before = sha(DB)

assert before == contracts["database_sha256"]
assert before == lineage["database_sha256"]
assert before == screening["database_sha256"]

assert contracts["season"] == 2026
assert contracts["candidate_definitions"] == 6564
assert contracts["expanded_features_approved_for_training"] == 0

assert not Path(str(DB) + ".wal").exists()

for flag in (
    "version2_training_executed",
    "prediction_authorized",
    "forecast_generation_authorized",
    "production_authorized",
):
    assert contracts[flag] is False

protected = screening["protected_files"]

for path, digest in protected.items():
    assert sha(path) == digest, path

for path, item in lineage["exports"].items():
    assert sha(path) == item["sha256"], path

for name, item in contracts["calculation_modules"].items():
    assert sha(ROOT / name) == item["sha256"], name

assert sha(contracts["source_review_path"]) == (
    contracts["source_review_sha256"]
)

candidate_path = (
    Path(lineage["output_directory"])
    / "reconstruction_candidates.csv"
)

candidates = pd.read_csv(candidate_path, low_memory=False)

assert len(candidates) == 6564

selected = candidates.loc[
    candidates["feature_block"].isin([
        "defense",
        "environment",
    ])
].copy()


assert len(selected) == 5948

previous = load(
    "phase19b_defense_environment_reconstruction.json"
)

assert previous["reconstruction_matches"] == 5000
assert previous["unmatched_definitions"] == 948
assert previous["database_sha256"] == before

for path, item in previous["exports"].items():
    assert sha(path) == item["sha256"]

previous_results = pd.read_csv(
    Path(previous["output_directory"])
    / "position_reconstruction_results.csv"
)

pending = previous_results.loc[
    previous_results["status"].ne(
        "reconstruction_match"
    ),
    ["position", "feature_name"],
]

assert len(pending) == 948

selected = selected.merge(
    pending,
    on=["position", "feature_name"],
    how="inner",
    validate="one_to_one",
)

assert len(selected) == 948


print("\n1. DATABASE AND ARTIFACT PROTECTION: PASS")

print("\n2. LOAD HISTORICAL OBSERVATIONS")

frames = {}

with duckdb.connect(str(DB), read_only=True) as db:

    tables = set(
        row[0] for row in db.execute(
            "SHOW TABLES"
        ).fetchall()
    )

    required = {
        table
        for table in selected["source_table"].unique()
    }

    required.update({
        table
        for table in tables
        if table.startswith((
            "defense_actual_",
            "environment_actual_",
        ))
    })

    for table in sorted(required):

        assert table in tables
        assert table.replace("_", "").isalnum()

        frames[table] = db.execute(
            f'SELECT * FROM "{table}" WHERE season = ?',
            [2026],
        ).fetchdf()

    schedules = db.execute("""
        SELECT
            season,
            game_id,
            gameday,
            gametime,
            game_type,
            home_team,
            away_team
        FROM schedules
        WHERE season = ?
          AND home_score IS NOT NULL
          AND away_score IS NOT NULL
    """, [2026]).fetchdf()

    context = db.execute("""
        SELECT
            season,
            game_id,
            player_id,
            team_normalized,
            model_position,
            opponent_team,
            week
        FROM central_feature_context
        WHERE season = ?
    """, [2026]).fetchdf()

assert len(schedules) == 208
assert len(context) == 4725

assert not schedules.duplicated([
    "season", "game_id"
]).any()

schedules["timestamp"] = pd.to_datetime(
    schedules["gameday"].astype(str)
    + " "
    + schedules["gametime"].astype(str),
    errors="raise",
)

assert schedules["timestamp"].notna().all()

dates = schedules.set_index(
    ["season", "game_id"]
)["timestamp"]

print("Completed games:", len(schedules))
print("Player-game records:", len(context))
print("Source tables loaded:", len(frames))

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

assert not context.duplicated(KEYS).any()

PATTERN = re.compile(
    r"^(def|env)_(last_[358]|season)_(.+?)_"
    r"(weighted_mean|observed_plays|sample_count|mean|std)$"
)

reconstructed = {}
physical_results = []
position_results = []

def parse_feature(name):

    match = PATTERN.fullmatch(name)

    if not match:
        return None

    engine, window, metric, operation = match.groups()

    size = (
        None
        if window == "season"
        else int(window.split("_")[-1])
    )

    return metric, size, operation

def calculate(values, weights, operation):

    valid = np.isfinite(values)
    observed = values[valid]

    if operation == "sample_count":
        return float(len(observed))

    if operation == "mean":
        return (
            float(np.mean(observed))
            if len(observed)
            else np.nan
        )

    if operation == "std":
        return (
            float(np.std(observed, ddof=1))
            if len(observed) >= 2
            else np.nan
        )

    if operation in (
        "weighted_mean",
        "observed_plays",
    ):

        usable = (
            valid
            & np.isfinite(weights)
            & (weights > 0)
        )

        x = values[usable]
        w = weights[usable]

        total = float(np.sum(w))

        if operation == "observed_plays":
            return total

        return (
            float(np.sum(x * w) / total)
            if total > 0
            else np.nan
        )

    raise ValueError(operation)

def numeric(series):

    return pd.to_numeric(
        series,
        errors="raise",
    ).to_numpy(
        dtype=float,
        na_value=np.nan,
    )

def compare(expected, stored, operation):

    expected = np.asarray(expected, dtype=float)
    stored = np.asarray(stored, dtype=float)

    # Counts must agree exactly.
    if operation in (
        "sample_count",
        "observed_plays",
    ):
        tolerance = 0.0
        relative = 0.0
    else:
        tolerance = 1e-6
        relative = 1e-8

    same = np.isclose(
        expected,
        stored,
        atol=tolerance,
        rtol=relative,
        equal_nan=True,
    )

    finite = (
        np.isfinite(expected)
        & np.isfinite(stored)
    )

    maximum = (
        float(np.max(
            np.abs(expected[finite] - stored[finite])
        ))
        if finite.any()
        else None
    )

    return int((~same).sum()), maximum

def reconstruct_table(table, features):

    history = frames[table].copy()

    actual_table = table.replace(
        "_history_",
        "_actual_",
        1,
    )

    actual = frames[actual_table].copy()

    defense = table.startswith("defense_")

    team = (
        "defense_team"
        if defense
        else "offense_team"
    )

    keys = ["season", "game_id", team]

    if table in (
        "defense_history_position",
        "defense_history_adjusted",
    ):
        keys.append("model_position")

    group_keys = [
        key for key in keys
        if key != "game_id"
    ]

    assert not history.duplicated(keys).any(), table
    assert not actual.duplicated(keys).any(), actual_table

    assert history[keys].notna().all().all()
    assert actual[keys].notna().all().all()

    timeline = history[keys].copy()

    timeline["timestamp"] = [
        dates.loc[(season, game_id)]
        for season, game_id in timeline[
            ["season", "game_id"]
        ].itertuples(index=False, name=None)
    ]

    timeline = timeline.sort_values(
        group_keys + ["timestamp", "game_id"]
    ).reset_index(drop=True)

    assert not timeline.duplicated(
        group_keys + ["timestamp"]
    ).any(), table

    actual_keys = set(
        actual[keys].itertuples(
            index=False,
            name=None,
        )
    )

    timeline_keys = set(
        timeline[keys].itertuples(
            index=False,
            name=None,
        )
    )

    assert actual_keys.issubset(timeline_keys), table

    metrics = set()

    for name in features:

        parsed = parse_feature(name)

        if parsed is not None:

            metric, window, operation = parsed

            if metric in actual.columns:
                metrics.add(metric)

            weight = metric + "_sample_count"

            if weight in actual.columns:
                metrics.add(weight)

    timeline = timeline.merge(
        actual[keys + sorted(metrics)],
        on=keys,
        how="left",
        validate="one_to_one",
    )

    groups = [
        np.asarray(indices, dtype=int)
        for indices in timeline.groupby(
            group_keys,
            sort=False,
            dropna=False,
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

    stored = timeline[keys].merge(
        history[keys + sorted(features)],
        on=keys,
        how="left",
        validate="one_to_one",
    )

    output = {}

    for name in sorted(features):

        parsed = parse_feature(name)

        if parsed is None:

            physical_results.append({
                "source_table": table,
                "source_feature_name": name,
                "status": "unsupported_formula",
            })

            continue

        metric, window, operation = parsed

        if metric not in timeline.columns:

            physical_results.append({
                "source_table": table,
                "source_feature_name": name,
                "status": "missing_actual_metric",
            })

            continue

        weight_name = metric + "_sample_count"

        if (
            operation in (
                "weighted_mean",
                "observed_plays",
            )
            and weight_name not in timeline.columns
        ):

            physical_results.append({
                "source_table": table,
                "source_feature_name": name,
                "status": "missing_weight_metric",
            })

            continue

        values = numeric(timeline[metric])

        weights = (
            numeric(timeline[weight_name])
            if weight_name in timeline.columns
            else np.full(len(timeline), np.nan)
        )

        expected = np.full(
            len(timeline),
            np.nan,
        )

        for indices in groups:

            for i, row in enumerate(indices):

                start = (
                    0
                    if window is None
                    else max(0, i - window)
                )

                # Explicitly excludes current and future rows.
                prior = indices[start:i]

                expected[row] = calculate(
                    values[prior],
                    weights[prior],
                    operation,
                )

        mismatches, maximum = compare(
            expected,
            numeric(stored[name]),
            operation,
        )

        status = (
            "reconstruction_match"
            if mismatches == 0
            else "reconstruction_mismatch"
        )

        physical_results.append({
            "source_table": table,
            "source_feature_name": name,
            "actual_source_table": actual_table,
            "actual_metric": metric,
            "operation": operation,
            "window": window,
            "comparisons": len(expected),
            "mismatches": mismatches,
            "maximum_absolute_difference": maximum,
            "status": status,
        })

        if mismatches == 0:
            output[name] = expected

    result = pd.concat([
        timeline[keys],
        pd.DataFrame(output),
    ], axis=1)

    print(
        table,
        "| requested:", len(features),
        "| matched:", len(output),
        "| chronology checks:", chronology_checks,
        flush=True,
    )

    return result

print("\n3. INDEPENDENT ROLLING RECONSTRUCTION")

requested = {}

for table, group in selected.groupby("source_table"):

    if table == "environment_history_opponent":
        continue

    requested[table] = set(
        group["source_feature_name"]
    )

opponent = selected.loc[
    selected["source_table"].eq(
        "environment_history_opponent"
    )
]

# Add any underlying opponent metrics not already
# included in the direct feature candidate list.

for name in opponent["source_feature_name"].unique():

    match = re.fullmatch(
        r"opp_(.+?)_(env_.+)",
        name,
    )

    assert match, name

    family, underlying = match.groups()

    table = "environment_history_" + family

    assert table in frames
    assert underlying in frames[table].columns

    requested.setdefault(
        table, set()
    ).add(underlying)

for table, features in sorted(requested.items()):

    reconstructed[table] = reconstruct_table(
        table,
        features,
    )

print("\n4. INDEPENDENT OPPONENT ALIGNMENT")

table = "environment_history_opponent"

history = frames.get(table, pd.DataFrame()).copy()

keys = [
    "season",
    "game_id",
    "offense_team",
]


if opponent.empty:
    history = pd.DataFrame(
        columns=keys + ["opponent_team"]
    )

assert not history.duplicated(keys).any()
assert "opponent_team" in history.columns


opponent_result = history[keys].copy()

opponent_keys = history[
    keys + ["opponent_team"]
].copy()

for name in sorted(
    opponent["source_feature_name"].unique()
):

    family, underlying = re.fullmatch(
        r"opp_(.+?)_(env_.+)",
        name,
    ).groups()

    source_table = (
        "environment_history_" + family
    )

    source = reconstructed[source_table]

    if underlying not in source.columns:

        physical_results.append({
            "source_table": table,
            "source_feature_name": name,
            "status": "underlying_reconstruction_failed",
        })

        continue

    aligned = opponent_keys.merge(
        source[
            keys + [underlying]
        ].rename(columns={
            "offense_team": "opponent_team",
            underlying: name,
        }),
        on=[
            "season",
            "game_id",
            "opponent_team",
        ],
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    assert aligned["_merge"].eq("both").all()

    operation = parse_feature(underlying)[2]

    mismatches, maximum = compare(
        numeric(aligned[name]),
        numeric(history[name]),
        operation,
    )

    physical_results.append({
        "source_table": table,
        "source_feature_name": name,
        "actual_source_table": source_table,
        "actual_metric": underlying,
        "operation": operation,
        "comparisons": len(history),
        "mismatches": mismatches,
        "maximum_absolute_difference": maximum,
        "status": (
            "reconstruction_match"
            if mismatches == 0
            else "reconstruction_mismatch"
        ),
    })

    if mismatches == 0:
        opponent_result[name] = aligned[name]

reconstructed[table] = opponent_result

print(
    "Opponent physical features matched:",
    len(opponent_result.columns) - len(keys),
)

print("\n5. PLAYER-GAME EXPORT EQUIVALENCE")

directory = Path(expanded["output_directory"])

for position in ("QB", "RB", "WR", "TE"):

    population = context.loc[
        context["model_position"].eq(position)
    ].copy()

    population = population.reset_index(drop=True)

    subset = selected.loc[
        selected["position"].eq(position)
    ]

    for block, block_group in subset.groupby(
        "feature_block"
    ):

        path = (
            directory
            / position.lower()
            / ("features_" + block + ".csv")
        )

        export = pd.read_csv(
            path,
            usecols=KEYS + block_group[
                "feature_name"
            ].tolist(),
            low_memory=False,
        )

        assert not export.duplicated(KEYS).any()

        assert set(
            export[KEYS].itertuples(
                index=False, name=None
            )
        ) == set(
            population[KEYS].itertuples(
                index=False, name=None
            )
        )

        export = population[KEYS].merge(
            export,
            on=KEYS,
            how="left",
            validate="one_to_one",
        )

        for table, group in block_group.groupby(
            "source_table"
        ):

            source = reconstructed[table]

            team = (
                "defense_team"
                if block == "defense"
                else "offense_team"
            )

            join_keys = [
                "season",
                "game_id",
                team,
            ]

            matchup = population.copy()

            matchup[team] = (
                matchup["opponent_team"]
                if block == "defense"
                else matchup["team_normalized"]
            )

            if "model_position" in source.columns:
                join_keys.append("model_position")

            names = sorted(
                set(group["source_feature_name"])
                & set(source.columns)
            )

            aligned = matchup.merge(
                source[join_keys + names],
                on=join_keys,
                how="left",
                validate="many_to_one",
                indicator=True,
            )

            assert len(aligned) == len(population)
            assert aligned["_merge"].eq("both").all()

            for row in group.itertuples(index=False):

                name = row.source_feature_name

                record = {
                    "position": position,
                    "feature_block": block,
                    "feature_name": row.feature_name,
                    "source_table": table,
                    "source_feature_name": name,
                    "development_coverage_pct":
                        row.development_coverage_pct,
                    "comparisons": 0,
                    "mismatches": None,
                    "status": "physical_reconstruction_failed",
                    "training_approved": False,
                }

                if name in names:

                    underlying = name

                    if name.startswith("opp_"):

                        underlying = re.fullmatch(
                            r"opp_(.+?)_(env_.+)",
                            name,
                        ).group(2)

                    operation = parse_feature(
                        underlying
                    )[2]

                    mismatches, maximum = compare(
                        numeric(aligned[name]),
                        numeric(export[row.feature_name]),
                        operation,
                    )

                    record.update({
                        "comparisons": len(population),
                        "mismatches": mismatches,
                        "maximum_absolute_difference": maximum,
                        "status": (
                            "reconstruction_match"
                            if mismatches == 0
                            else "export_alignment_mismatch"
                        ),
                    })

                position_results.append(record)

    print(
        position,
        "| player records:", len(population),
        "| candidate definitions:", len(subset),
        flush=True,
    )

physical = pd.DataFrame(physical_results)
results = pd.DataFrame(position_results)

assert len(results) == 948

assert not results.duplicated([
    "position",
    "feature_name",
]).any()

print("\n6. RECONSTRUCTION RESULTS")

print("\nPhysical feature results:")

print(
    physical["status"]
    .value_counts()
    .to_string()
)

print("\nPosition-specific results:")

print(
    results.groupby([
        "position",
        "feature_block",
        "status",
    ]).size().to_string()
)

matched = int(
    results["status"].eq(
        "reconstruction_match"
    ).sum()
)

print("\nMatched position-specific definitions:", matched)
print("Remaining unmatched:", len(results) - matched)

print("\n7. FINAL INTEGRITY VERIFICATION")

assert sha(DB) == before
assert not Path(str(DB) + ".wal").exists()

for path, digest in protected.items():
    assert sha(path) == digest, path

for name, item in contracts["calculation_modules"].items():
    assert sha(ROOT / name) == item["sha256"]

for path, item in lineage["exports"].items():
    assert sha(path) == item["sha256"]


for path, item in previous["exports"].items():
    assert sha(path) == item["sha256"]

stamp = datetime.now(
    timezone.utc
).strftime("%Y%m%d_%H%M%S_%f")

OUT = (
    Path(lineage["output_directory"])
    / ("weighted_reconstruction_" + stamp)
)

OUT.mkdir(parents=True, exist_ok=False)

physical_path = OUT / "physical_reconstruction_results.csv"
results_path = OUT / "position_reconstruction_results.csv"

physical.to_csv(physical_path, index=False)
results.to_csv(results_path, index=False)

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "database_sha256": before,
    "database_unchanged": True,
    "version1_preserved": True,
    "protected_files_verified": len(protected),
    "candidate_definitions": len(results),
    "reconstruction_matches": matched,
    "unmatched_definitions": len(results) - matched,
    
    "previous_defense_environment_matches": 5000,
    "previous_participation_matches": 484,
    "combined_reconstruction_matches": 5484 + matched,
    "combined_pending_definitions": 1080 - matched,
    "participation_candidates_pending": 132,

    "physical_status_counts": {
        str(k): int(v)
        for k, v in physical[
            "status"
        ].value_counts().items()
    },
    "position_status_counts": {
        str(k): int(v)
        for k, v in results[
            "status"
        ].value_counts().items()
    },
    "player_level_comparisons": int(
        results["comparisons"].sum()
    ),
    "player_level_mismatches": int(
        results["mismatches"].fillna(0).sum()
    ),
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
    "defense_environment_reconstruction_executed": True,
    "raw_observation_lineage_fully_verified": False,
    "independent_reconstruction_completed": False,
    "expanded_features_approved_for_training": 0,
    "version2_training_executed": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "strict_temporal_validation_passed": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "upcoming_forecasts_generated": False,
}

report_path = (
    ROOT
    / "phase19b_weighted_feature_reconstruction.json"
)

assert not report_path.exists()

report_path.write_text(
    json.dumps(
        report,
        indent=2,
        allow_nan=False,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("PHASE 19B.2C.6 - RECONSTRUCTION BATCH COMPLETE")
print("=" * 75)
print("Definitions reviewed:", len(results))
print("Definitions matched:", matched)
print("Definitions unmatched:", len(results) - matched)
print("Player-level comparisons:",
      report["player_level_comparisons"])
print("Player-level mismatches:",
      report["player_level_mismatches"])
print("Snap history candidates pending: 132")
print("Protected files:", len(protected))
print("Database unchanged: True")
print("Version 1 preserved: True")
print("Additional training features approved: 0")
print("Version 2 training executed: False")
print("Production authorized: False")
print("Report:", report_path)
print("Detailed results:", OUT)
