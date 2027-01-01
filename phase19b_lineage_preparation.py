from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import ast
import socket

import pandas as pd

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

def deny_network(*args, **kwargs):
    raise RuntimeError(
        "Network access prohibited"
    )

socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

print("=" * 75)
print("PHASE 19B.2A - FEATURE LINEAGE PREPARATION")
print("=" * 75)

screening = load(
    "phase19b_expanded_feature_screening.json"
)

temporal = load(
    "pre_phase18_feature_temporal_audit.json"
)

before = sha(DB)

assert before == screening["database_sha256"]
assert screening["version1_preserved"]
assert screening[
    "development_only_numeric_screening_completed"
]
assert screening["numeric_screen_pass_count"] == 9717
assert screening["expanded_features_approved_for_training"] == 0

assert not Path(str(DB) + ".wal").exists()

for flag in (
    "prediction_authorized",
    "forecast_generation_authorized",
    "production_authorized",
    "version2_training_executed",
):
    assert screening[flag] is False

protected = screening["protected_files"]

for path, digest in protected.items():
    assert sha(path) == digest, path

directory = Path(
    screening["output_directory"]
)

for name, item in screening["exports"].items():
    assert sha(directory / name) == item["sha256"]

audit_path = Path(temporal["audit_file"])

assert sha(audit_path) == temporal[
    "audit_file_sha256"
]

print("\n1. DATABASE AND ARTIFACT PROTECTION: PASS")

numeric = pd.read_csv(
    directory / "expanded_numeric_screening.csv",
    low_memory=False,
)

audit = pd.read_csv(
    audit_path,
    low_memory=False,
)

assert len(numeric) == 31920
assert len(audit) == 31920

audit = audit.rename(columns={
    "audit_position": "position",
    "central_feature_id": "feature_name",
})

KEYS = [
    "position",
    "feature_block",
    "feature_name",
]

merged = numeric.merge(
    audit,
    on=KEYS,
    how="outer",
    validate="one_to_one",
    indicator=True,
)

assert len(merged) == 31920
assert merged["_merge"].eq("both").all()

print("\n2. SCREENING AND TEMPORAL IDENTITY: PASS")

passed = merged.loc[
    merged["screening_status"].eq(
        "numeric_screen_pass"
    )
].copy()

assert len(passed) == 9717

def true(series):
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .eq("true")
    )

def false(series):
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .eq("false")
    )

conditions = (
    passed["temporal_catalog_match"].eq("both")
    & true(passed["candidate_feature"])
    & true(passed["catalog_candidate_feature"])
    & true(passed["current_game_excluded"])
    & true(passed["catalog_current_game_excluded"])
    & true(passed["catalog_lagged_source_indicated"])
    & false(passed["catalog_forbidden_direct_source"])
    & true(passed["physical_column_resolved"])
    & true(passed["catalog_physical_column_resolved"])
    & passed["missing_source_join_keys"].isna()
    & passed["catalog_missing_source_join_keys"].isna()
    & passed["integration_status"].eq(
        "research_candidate"
    )
    & passed["catalog_temporal_validation_status"].eq(
        "requires_observation_lineage"
    )
    & passed["source_table"].eq(
        passed["catalog_source_table"]
    )
    & passed["source_feature_name"].eq(
        passed["catalog_source_feature_name"]
    )
    & passed["source_engine"].eq(
        passed["catalog_source_engine"]
    )
    & passed["feature_family"].eq(
        passed["catalog_feature_family"]
    )
    & passed["join_keys"].eq(
        passed["catalog_join_keys"]
    )
    & passed["physical_data_type"].isin(
        ["DOUBLE", "BIGINT"]
    )
    & passed["source_classification"].isin([
        "lagged_historical_research",
        "lagged_research_candidate",
    ])
)

passed["lineage_review_status"] = (
    "excluded_pending_temporal_evidence"
)

passed.loc[
    conditions,
    "lineage_review_status",
] = "reconstruction_candidate"

candidates = passed.loc[
    conditions
].copy()

assert not candidates["feature_block"].isin([
    "defense_explosive",
    "defense_situational",
]).any()

assert not true(
    candidates["audit_training_approved"]
).any()

assert not true(
    candidates["audit_prediction_approved"]
).any()

print("\n3. TEMPORAL METADATA INTERSECTION")

print("Numeric candidates:", len(passed))
print("Reconstruction candidates:", len(candidates))
print(
    "Excluded pending temporal evidence:",
    len(passed) - len(candidates),
)

print("\nCandidates by position and engine:")

print(
    candidates.groupby(
        ["position", "feature_block"]
    )
    .size()
    .unstack(fill_value=0)
    .to_string()
)

print("\nCandidates by source table:")

table_counts = (
    candidates.groupby(
        ["source_table", "feature_family"]
    )
    .size()
    .sort_values(ascending=False)
)

print(table_counts.to_string())

print("\n4. SOURCE IMPLEMENTATION DISCOVERY")

tables = sorted(
    candidates["source_table"]
    .dropna()
    .unique()
    .tolist()
)

skip_dirs = {
    ".venv",
    "venv",
    ".git",
    "__pycache__",
    "backups",
    "research_models",
    "research_datasets",
    "research_evaluations",
    "tests",
}

source_files = {}
matched_tables = set()

for path in ROOT.rglob("*.py"):

    relative = path.relative_to(ROOT)

    if any(
        part in skip_dirs
        for part in relative.parts
    ):
        continue

    if path.name.startswith((
        "phase",
        "test_",
    )):
        continue

    text = path.read_text(
        encoding="utf-8-sig"
    )

    matches = [
        table for table in tables
        if table in text
    ]

    if not matches:
        continue

    tree = ast.parse(text)

    functions = [
        node.name
        for node in tree.body
        if isinstance(
            node,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
            ),
        )
    ]

    source_files[str(relative)] = {
        "sha256": sha(path),
        "matched_source_tables": matches,
        "functions": functions,
        "lines": len(text.splitlines()),
    }

    matched_tables.update(matches)

    print(
        str(relative),
        "| tables:", len(matches),
        "| functions:", len(functions),
    )

unmatched = sorted(
    set(tables) - matched_tables
)

print("\nSource tables:", len(tables))
print("Source modules matched:", len(source_files))
print("Unmatched source tables:", unmatched)

print("\n5. EXPORT RECONSTRUCTION REVIEW PACKAGE")

stamp = datetime.now(
    timezone.utc
).strftime("%Y%m%d_%H%M%S_%f")

OUT = (
    directory /
    ("lineage_review_" + stamp)
)

OUT.mkdir(
    parents=True,
    exist_ok=False,
)

columns = [
    "position",
    "feature_block",
    "feature_name",
    "source_engine",
    "feature_family",
    "source_table",
    "source_feature_name",
    "source_classification",
    "join_keys",
    "physical_data_type",
    "development_coverage_pct",
    "development_distinct_values",
    "catalog_temporal_validation_status",
    "lineage_review_status",
]

candidate_path = OUT / "reconstruction_candidates.csv"

candidates[columns].to_csv(
    candidate_path,
    index=False,
)

disposition_path = OUT / "numeric_candidate_dispositions.csv"

passed[columns].to_csv(
    disposition_path,
    index=False,
)

source_path = (
    ROOT /
    "phase19b_lineage_source_review.txt"
)

assert not source_path.exists(), source_path

with source_path.open(
    "w",
    encoding="utf-8",
) as f:

    f.write(
        "PHASE 19B.2A SOURCE REVIEW\n"
        "RESEARCH ONLY - NO TRAINING APPROVAL\n\n"
    )

    f.write(
        table_counts.to_string()
        + "\n\n"
    )

    for name, metadata in sorted(
        source_files.items()
    ):

        f.write("\n" + "=" * 80 + "\n")
        f.write("FILE: " + name + "\n")
        f.write(
            json.dumps(
                metadata,
                indent=2,
            )
            + "\n"
        )
        f.write("=" * 80 + "\n")

        f.write(
            (ROOT / name).read_text(
                encoding="utf-8-sig"
            )
        )

        f.write("\n")

print("\n6. FINAL INTEGRITY VERIFICATION")

assert sha(DB) == before
assert not Path(str(DB) + ".wal").exists()

for path, digest in protected.items():
    assert sha(path) == digest, path

for name, metadata in source_files.items():
    assert sha(ROOT / name) == metadata["sha256"]

for name, item in screening["exports"].items():
    assert sha(directory / name) == item["sha256"]

result = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "database_sha256": before,
    "database_unchanged": True,
    "version1_preserved": True,
    "protected_files_verified": len(protected),
    "screening_report_sha256": sha(
        ROOT /
        "phase19b_expanded_feature_screening.json"
    ),
    "numeric_candidates": len(passed),
    "reconstruction_candidates": len(candidates),
    "excluded_pending_temporal_evidence":
        len(passed) - len(candidates),
    "source_tables": tables,
    "source_modules": source_files,
    "unmatched_source_tables": unmatched,
    "output_directory": str(OUT.resolve()),
    "candidate_counts_by_position": {
        str(k): int(v)
        for k, v in candidates.groupby(
            "position"
        ).size().items()
    },
    "exports": {
        str(path.resolve()): {
            "sha256": sha(path),
            "size_bytes": path.stat().st_size,
        }
        for path in (
            candidate_path,
            disposition_path,
            source_path,
        )
    },
    "metadata_intersection_completed": True,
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

report = (
    ROOT /
    "phase19b_lineage_preparation.json"
)

assert not report.exists()

report.write_text(
    json.dumps(
        result,
        indent=2,
        allow_nan=False,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("PHASE 19B.2A - LINEAGE PREPARATION: PASS")
print("=" * 75)
print("Numeric candidates:", len(passed))
print("Reconstruction candidates:", len(candidates))
print("Source modules:", len(source_files))
print("Protected files:", len(protected))
print("Version 1 preserved: True")
print("Database unchanged: True")
print("Expanded training features approved: 0")
print("Version 2 training executed: False")
print("Production authorized: False")
print("Source review:", source_path)
print("Candidate export:", candidate_path)
print("Report:", report)
