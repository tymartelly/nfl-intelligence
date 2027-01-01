from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import gc
import pandas as pd
import numpy as np
import duckdb

DB = Path("data/nfl_intelligence.duckdb").resolve()

previous = json.loads(
    Path("pre_phase18_expanded_datasets.json")
    .read_text(encoding="utf-8-sig")
)

assert previous["expanded_research_datasets_built"]
assert previous["structural_validation_passed"]
assert not previous["training_authorized"]

CANDIDATE = Path(previous["candidate_path"])
OUTPUT = Path(previous["output_directory"])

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

before = sha(DB)
candidate_before = sha(CANDIDATE)

assert before == previous["live_database_sha256"]
assert candidate_before == previous["candidate_sha256"]

for path in (DB, CANDIDATE):
    assert not Path(str(path) + ".wal").exists()

print("=" * 75)
print("2026 EXPANDED FEATURE TEMPORAL AUDIT")
print("=" * 75)

print("\n1. EXPORTED FILE INTEGRITY")

for filename, metadata in previous["exports"].items():

    path = Path(filename)

    assert path.exists(), filename
    assert sha(path) == metadata["sha256"], filename

print("Verified exports:", len(previous["exports"]))
assert len(previous["exports"]) == 52

print("\n2. CENTRAL TEMPORAL METADATA")

with duckdb.connect(
    str(CANDIDATE),
    read_only=True,
) as c:

    temporal = c.execute("""
        SELECT *
        FROM central_temporal_catalog
    """).df()

    assert len(temporal) == 7296

    assert not temporal[
        "central_feature_id"
    ].duplicated().any()

    temporal_columns = list(temporal.columns)

    print("Temporal catalog records:", len(temporal))
    print("Temporal catalog columns:", temporal_columns)

    temporal.to_csv(
        OUTPUT / "central_temporal_catalog_audit.csv",
        index=False,
    )

print("\n3. POSITION FEATURE AUDITS")

summaries = {}
audit_frames = []

for position in ("QB", "RB", "WR", "TE"):

    print("\n" + "=" * 75)
    print("POSITION:", position)
    print("=" * 75)

    directory = OUTPUT / position.lower()

    context = pd.read_csv(
        directory / "context.csv",
        dtype={"player_id": str},
        low_memory=False,
    )

    registry = pd.read_csv(
        directory / "feature_registry.csv",
        low_memory=False,
    )

    coverage = pd.read_csv(
        directory / "feature_coverage.csv",
        low_memory=False,
    )

    labels = pd.read_csv(
        directory / "labels.csv",
        dtype={"player_id": str},
        low_memory=False,
    )

    assert len(registry) == 7980
    assert len(coverage) == 7980

    assert not registry[
        "central_feature_id"
    ].duplicated().any()

    assert not context.duplicated(KEYS).any()
    assert not labels.duplicated(KEYS).any()

    reference_keys = set(
        context[KEYS].itertuples(
            index=False,
            name=None,
        )
    )

    assert set(
        labels[KEYS].itertuples(
            index=False,
            name=None,
        )
    ) == reference_keys

    target_columns = [
        column
        for column in labels.columns
        if column.startswith("label_")
    ]

    assert not labels[
        target_columns
    ].isna().any().any()

    kickoff = pd.to_datetime(
        context["reference_kickoff_utc"],
        utc=True,
        errors="raise",
    )

    cutoff = pd.to_datetime(
        context["reference_cutoff_utc"],
        utc=True,
        errors="raise",
    )

    assert kickoff.notna().all()
    assert cutoff.notna().all()

    assert (
        kickoff - cutoff
    ).eq(
        pd.Timedelta(minutes=60)
    ).all()

    audit = registry.merge(
        coverage[[
            "central_feature_id",
            "total_records",
            "nonmissing_records",
            "missing_records",
            "coverage_pct",
        ]],
        on="central_feature_id",
        how="left",
        validate="one_to_one",
    )

    catalog = temporal.rename(
        columns={
            column: "catalog_" + column
            for column in temporal.columns
            if column != "central_feature_id"
        }
    )

    audit = audit.merge(
        catalog,
        on="central_feature_id",
        how="left",
        validate="one_to_one",
        indicator="temporal_catalog_match",
    )

    assert len(audit) == 7980

    audit["audit_position"] = position

    audit["audit_training_approved"] = False
    audit["audit_prediction_approved"] = False
    audit["audit_publication_verified"] = False
    audit["audit_completion_verified"] = False

    audit["audit_status"] = (
        "QUARANTINED_TEMPORAL_EVIDENCE"
    )

    audit.loc[
        audit["nonmissing_records"].eq(0),
        "audit_status",
    ] = "UNAVAILABLE"

    block_summaries = {}

    for name in (
        "player",
        "participation",
        "defense",
        "environment",
        "defense_coverage",
        "defense_front",
        "defense_explosive",
        "defense_situational",
    ):

        frame = pd.read_csv(
            directory / (
                "features_" + name + ".csv"
            ),
            dtype={"player_id": str},
            low_memory=False,
        )

        assert len(frame) == len(context)

        assert not frame.duplicated(
            KEYS
        ).any()

        assert set(
            frame[KEYS].itertuples(
                index=False,
                name=None,
            )
        ) == reference_keys

        features = [
            column
            for column in frame.columns
            if column not in KEYS
        ]

        expected = set(
            registry.loc[
                registry["feature_block"].eq(name),
                "central_feature_id",
            ]
        )

        assert set(features) == expected

        assert not (
            set(target_columns) & set(features)
        )

        actual_counts = frame[
            features
        ].notna().sum()

        recorded_counts = (
            coverage.set_index(
                "central_feature_id"
            )["nonmissing_records"]
            .reindex(features)
        )

        assert np.array_equal(
            actual_counts.to_numpy(),
            recorded_counts.to_numpy(),
        ), name

        numeric = frame[
            features
        ].select_dtypes(
            include="number"
        )

        infinity_count = int(
            np.isinf(
                numeric.to_numpy(
                    dtype=float,
                    na_value=np.nan,
                )
            ).sum()
        )

        assert infinity_count == 0, name

        block_summaries[name] = {
            "registered_features": len(features),
            "numeric_features": len(numeric.columns),
            "features_with_values": int(
                actual_counts.gt(0).sum()
            ),
            "entirely_missing": int(
                actual_counts.eq(0).sum()
            ),
            "infinite_values": infinity_count,
            "identity_alignment": True,
            "coverage_counts_verified": True,
        }

        print(
            name,
            "| features:", len(features),
            "| observed:", int(
                actual_counts.gt(0).sum()
            ),
            "| infinite:", infinity_count,
            "| PASS",
        )

        del frame
        del numeric

        gc.collect()

    matched = int(
        audit["temporal_catalog_match"]
        .eq("both").sum()
    )

    unmatched = int(
        audit["temporal_catalog_match"]
        .eq("left_only").sum()
    )

    audit.to_csv(
        directory / "feature_temporal_audit.csv",
        index=False,
    )

    summaries[position] = {
        "records": len(context),
        "registered_features": len(registry),
        "temporal_catalog_matches": matched,
        "temporal_catalog_unmatched": unmatched,
        "status_counts": audit[
            "audit_status"
        ].value_counts().to_dict(),
        "feature_blocks": block_summaries,
        "approved_training_features": 0,
        "approved_prediction_features": 0,
    }

    audit_frames.append(audit)

    print("Temporal catalog matches:", matched)
    print("Temporal catalog unmatched:", unmatched)
    print("Approved training features: 0")

print("\n4. CONSOLIDATED AUDIT")

combined = pd.concat(
    audit_frames,
    ignore_index=True,
)

assert len(combined) == 31920

assert not combined.duplicated([
    "audit_position",
    "central_feature_id",
]).any()

assert not combined[
    "audit_training_approved"
].any()

assert not combined[
    "audit_prediction_approved"
].any()

audit_path = OUTPUT / (
    "consolidated_feature_temporal_audit.csv"
)

combined.to_csv(
    audit_path,
    index=False,
)

print("\n5. DATABASE AND EXPORT PROTECTION")

assert sha(DB) == before
assert sha(CANDIDATE) == candidate_before

for path in (DB, CANDIDATE):
    assert not Path(str(path) + ".wal").exists()

for filename, metadata in previous["exports"].items():
    assert sha(filename) == metadata["sha256"]

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "positions": summaries,
    "player_records": 4725,
    "completed_games": 208,
    "position_feature_definitions_audited": len(combined),
    "temporal_catalog_records": len(temporal),
    "temporal_catalog_columns": temporal_columns,
    "registry_columns": list(registry.columns),
    "audit_status_counts": combined[
        "audit_status"
    ].value_counts().to_dict(),
    "audit_file": str(audit_path.resolve()),
    "audit_file_sha256": sha(audit_path),
    "export_integrity_verified": True,
    "feature_identity_verified": True,
    "feature_coverage_verified": True,
    "feature_metadata_audit_completed": True,
    "feature_level_temporal_audit_completed": False,
    "independent_lag_reconstruction_completed": False,
    "strict_temporal_validation_passed": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "approved_training_features": 0,
    "training_authorized": False,
    "prediction_authorized": False,
    "model_training_executed": False,
    "forecast_generation_executed": False,
    "candidate_activated": False,
    "candidate_unchanged": True,
    "live_database_unchanged": True,
}

Path(
    "pre_phase18_feature_temporal_audit.json"
).write_text(
    json.dumps(
        report,
        indent=2,
        default=str,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("EXPANDED FEATURE METADATA AUDIT: PASS")
print("=" * 75)
print("Position-feature definitions:", len(combined))
print("Temporal catalog records:", len(temporal))
print("Feature identity: PASS")
print("Feature coverage: PASS")
print("Original exports unchanged: True")
print("Live database unchanged: True")
print("Candidate unchanged: True")
print("Approved training features: 0")
print("Training executed: False")
print("Report: pre_phase18_feature_temporal_audit.json")
