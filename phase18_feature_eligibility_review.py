from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pandas as pd
import numpy as np

ROOT = Path.cwd()
DB = ROOT / "data/nfl_intelligence.duckdb"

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

print("=" * 75)
print("PHASE 18A - CONSOLIDATED FEATURE ELIGIBILITY REVIEW")
print("=" * 75)

acceptance = load(
    "pre_phase18_final_structural_acceptance.json"
)

reconstruction = load(
    "pre_phase18_independent_reconstruction.json"
)

baseline = load(
    "pre_phase18_research_database_baseline.json"
)

before = sha(DB)

assert before == acceptance["database_sha256"]
assert before == baseline["database_sha256"]

assert acceptance["structural_recovery_completed"]
assert acceptance["phase18_feature_review_ready"]
assert acceptance["approved_training_features"] == 0

assert not Path(str(DB) + ".wal").exists()

for flag in (
    "training_authorized",
    "prediction_authorized",
    "forecast_generation_authorized",
    "production_authorized",
):
    assert acceptance[flag] is False

print("\n1. BASELINE PROTECTION: PASS")

print("\n2. RECONSTRUCTED EXPORT VERIFICATION")

directory = Path(
    reconstruction["output_directory"]
)

assert directory.exists()

exports = reconstruction["exports"]

verified_exports = {}

for name, metadata in exports.items():

    path = Path(name)

    if not path.is_absolute():

        if not path.exists():
            path = directory / path.name

    assert path.exists(), str(path)
    assert sha(path) == metadata["sha256"], str(path)

    verified_exports[path.name] = {
        "path": str(path.resolve()),
        "sha256": sha(path),
        "size_bytes": path.stat().st_size,
    }

    print(path.name, "| PASS")

assert len(verified_exports) == 8

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

EXPECTED = {
    "QB": (490, 22),
    "RB": (1254, 29),
    "WR": (1921, 22),
    "TE": (1060, 22),
}

print("\n3. POSITION-SPECIFIC DATASET REVIEW")

positions = {}
total_records = 0
total_features = 0
all_games = set()

for position, expected in EXPECTED.items():

    print("\n" + "-" * 65)
    print(position)
    print("-" * 65)

    feature_name = (
        position.lower()
        + "_independent_features.csv"
    )

    label_name = (
        position.lower()
        + "_independent_labels.csv"
    )

    lookup = {
        name.lower(): metadata
        for name, metadata in verified_exports.items()
    }

    assert feature_name in lookup, feature_name
    assert label_name in lookup, label_name

    features = pd.read_csv(
        lookup[feature_name]["path"],
        dtype={
            "player_id": str,
            "game_id": str,
        },
        low_memory=False,
    )

    labels = pd.read_csv(
        lookup[label_name]["path"],
        dtype={
            "player_id": str,
            "game_id": str,
        },
        low_memory=False,
    )

    expected_records, expected_features = expected

    assert len(features) == expected_records
    assert len(labels) == expected_records

    assert set(KEYS).issubset(features.columns)
    assert set(KEYS).issubset(labels.columns)

    assert not features[KEYS].isna().any().any()
    assert not labels[KEYS].isna().any().any()

    assert not features.duplicated(KEYS).any()
    assert not labels.duplicated(KEYS).any()

    identity = features[KEYS].merge(
        labels[KEYS],
        on=KEYS,
        how="outer",
        indicator=True,
        validate="one_to_one",
    )

    assert identity["_merge"].eq("both").all()

    assert features["season"].eq(2026).all()
    assert labels["season"].eq(2026).all()

    feature_names = reconstruction[
        "positions"
    ][position]["feature_names"]

    assert len(feature_names) == expected_features
    assert len(set(feature_names)) == expected_features

    assert set(feature_names).issubset(
        features.columns
    )

    assert not set(feature_names).intersection(
        KEYS
    )

    target_names = [
        name for name in labels.columns
        if name.startswith("label_")
    ]

    assert target_names

    assert not set(feature_names).intersection(
        target_names
    )

    assert "week" in labels.columns

    combined = features[
        KEYS + feature_names
    ].merge(
        labels[
            KEYS + ["week"] + target_names
        ],
        on=KEYS,
        validate="one_to_one",
    )

    assert combined["week"].between(1, 14).all()

    combined["review_partition"] = np.select(
        [
            combined["week"].between(1, 4),
            combined["week"].between(5, 9),
            combined["week"].between(10, 12),
            combined["week"].between(13, 14),
        ],
        [
            "initial_history",
            "development",
            "validation",
            "reserved_evaluation",
        ],
        default="invalid",
    )

    assert not combined[
        "review_partition"
    ].eq("invalid").any()

    partitions = {}

    for partition, group in combined.groupby(
        "review_partition"
    ):

        partitions[str(partition)] = {
            "records": len(group),
            "players": int(
                group["player_id"].nunique()
            ),
            "games": int(
                group["game_id"].nunique()
            ),
            "first_week": int(
                group["week"].min()
            ),
            "last_week": int(
                group["week"].max()
            ),
        }

    development = combined[
        combined["review_partition"].eq(
            "development"
        )
    ]

    feature_review = []

    for name in feature_names:

        numeric = pd.to_numeric(
            combined[name],
            errors="coerce",
        )

        invalid = (
            combined[name].notna()
            & numeric.isna()
        )

        assert not invalid.any(), name

        assert not np.isinf(
            numeric.to_numpy(dtype=float)
        ).any(), name

        dev_values = pd.to_numeric(
            development[name],
            errors="coerce",
        )

        observed = int(
            dev_values.notna().sum()
        )

        distinct = int(
            dev_values.nunique(dropna=True)
        )

        coverage = (
            observed / len(development)
            if len(development)
            else 0
        )

        if observed == 0:

            status = "unavailable_in_development"

        elif distinct <= 1:

            status = "constant_in_development"

        elif coverage < 0.50:

            status = "low_development_coverage"

        else:

            status = "retrospective_review_candidate"

        feature_review.append({
            "feature_name": name,
            "development_records": len(development),
            "development_observed": observed,
            "development_missing": int(
                dev_values.isna().sum()
            ),
            "development_coverage_pct": round(
                coverage * 100, 2
            ),
            "development_distinct_values": distinct,
            "review_status": status,
            "current_game_exclusion_reconstructed": True,
            "historical_publication_verified": False,
            "historical_completion_verified": False,
            "approved_for_training": False,
            "approved_for_prediction": False,
        })

    target_review = {}

    for target in target_names:

        values = pd.to_numeric(
            development[target],
            errors="coerce",
        )

        target_review[target] = {
            "development_records": len(values),
            "observed": int(
                values.notna().sum()
            ),
            "missing": int(
                values.isna().sum()
            ),
        }

    status_counts = {}

    for item in feature_review:

        status = item["review_status"]

        status_counts[status] = (
            status_counts.get(status, 0) + 1
        )

    positions[position] = {
        "records": len(combined),
        "features": len(feature_names),
        "feature_names": feature_names,
        "target_columns": target_names,
        "partitions": partitions,
        "feature_review": feature_review,
        "feature_status_counts": status_counts,
        "development_target_review": target_review,
    }

    total_records += len(combined)
    total_features += len(feature_names)

    all_games.update(
        combined["game_id"].unique()
    )

    print("Player-game records:", len(combined))
    print("Reconstructed features:", len(feature_names))
    print("Label columns:", target_names)

    print("\nPartitions:")

    for name, item in partitions.items():

        print(
            name,
            "| records:", item["records"],
            "| players:", item["players"],
            "| games:", item["games"],
        )

    print("\nFeature review:")

    for item in feature_review:

        print(
            item["feature_name"],
            "| coverage:",
            item["development_coverage_pct"],
            "|",
            item["review_status"],
        )

    print("\nFeature status counts:", status_counts)

assert total_records == 4725
assert total_features == 95
assert len(all_games) == 208

print("\n4. RESEARCH POLICY")

policy = {
    "season": 2026,
    "initial_history_weeks": [1, 4],
    "development_weeks": [5, 9],
    "validation_weeks": [10, 12],
    "reserved_evaluation_weeks": [13, 14],
    "minimum_initial_feature_coverage_pct": 50,
    "coverage_threshold_is_provisional": True,
    "feature_screening_uses_development_only": True,
    "preprocessing_fitted": False,
    "models_fitted": False,
    "reserved_target_statistics_computed": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "retrospective_research_only": True,
    "retrospective_training_authorized": False,
    "strict_pregame_training_authorized": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
}

print("Development-only feature screening: PASS")
print("Feature and outcome separation: PASS")
print("Historical temporal verification: UNRESOLVED")
print("Participant-selection bias: UNRESOLVED")
print("Retrospective training authorization: PENDING")

assert sha(DB) == before
assert not Path(str(DB) + ".wal").exists()

for item in verified_exports.values():

    assert sha(
        item["path"]
    ) == item["sha256"]

result = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "database_sha256": before,
    "database_unchanged": True,
    "reconstruction_report_sha256": sha(
        ROOT / "pre_phase18_independent_reconstruction.json"
    ),
    "verified_exports": verified_exports,
    "positions": positions,
    "total_player_records": total_records,
    "total_reconstructed_features": total_features,
    "completed_games": len(all_games),
    "policy": policy,
    "feature_eligibility_review_completed": True,
    "approved_training_features": 0,
    "training_authorized": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "model_training_executed": False,
    "forecast_generation_executed": False,
}

output = ROOT / "phase18_feature_eligibility_review.json"

output.write_text(
    json.dumps(result, indent=2),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("PHASE 18A FEATURE ELIGIBILITY REVIEW: PASS")
print("=" * 75)

print("Positions reviewed:", len(positions))
print("Player-game records:", total_records)
print("Reconstructed features reviewed:", total_features)
print("Completed games:", len(all_games))
print("Exports verified:", len(verified_exports))
print("Database unchanged: True")
print("Approved training features: 0")
print("Model training executed: False")
print("Forecast generation executed: False")
print("Report:", output)
