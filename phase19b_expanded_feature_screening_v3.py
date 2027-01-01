from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import socket

import numpy as np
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

def save_json(path, data):
    path = Path(path)
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(
            data,
            indent=2,
            allow_nan=False,
        ),
        encoding="utf-8",
    )
    temp.replace(path)

def deny_network(*args, **kwargs):
    raise RuntimeError(
        "Network access prohibited in Phase 19B"
    )

socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

print("=" * 75)
print("PHASE 19B - EXPANDED FEATURE ELIGIBILITY")
print("=" * 75)

baseline = load(
    "pre_phase18_research_database_baseline.json"
)

expanded = load(
    "pre_phase18_expanded_datasets.json"
)

temporal = load(
    "pre_phase18_feature_temporal_audit.json"
)

reconstruction = load(
    "pre_phase18_independent_reconstruction.json"
)

review = load(
    "phase18_feature_eligibility_review.json"
)

v1 = load(
    "phase18_retrospective_model_development.json"
)

evaluation = load(
    "phase19_reserved_evaluation.json"
)

before = sha(DB)

assert before == baseline["database_sha256"]
assert before == v1["database_sha256"]
assert before == evaluation["database_sha256"]

assert not Path(str(DB) + ".wal").exists()

assert v1["successful_experiments"] == 124
assert v1["failed_experiments"] == 0
assert evaluation["reserved_evaluation_completed"]
assert evaluation["targets_evaluated"] == 13

assert reconstruction[
    "unmatched_temporal_features"
] == 5952

assert reconstruction[
    "unmatched_features_quarantined"
]

for report in (
    baseline,
    review,
    v1,
    evaluation,
):

    for flag in (
        "prediction_authorized",
        "forecast_generation_authorized",
        "production_authorized",
    ):
        assert report[flag] is False

print("\n1. DATABASE AND AUTHORIZATION: PASS")

protected = {}

def protect(path, expected_hash=None):

    path = Path(path).resolve()

    assert path.is_file(), str(path)

    digest = sha(path)

    if expected_hash is not None:

        assert digest == expected_hash, str(path)

    protected[str(path)] = digest

    return path

report_names = [
    "pre_phase18_research_database_baseline.json",
    "pre_phase18_expanded_datasets.json",
    "pre_phase18_feature_temporal_audit.json",
    "pre_phase18_independent_reconstruction.json",
    "phase18_feature_eligibility_review.json",
    "phase18_retrospective_model_development.json",
    "phase19_reserved_evaluation.json",
]

for name in report_names:
    protect(ROOT / name)

print("\n2. VERSION 1 BENCHMARK PROTECTION")

model_dir = Path(v1["output_directory"])

for name, item in v1[
    "artifact_manifest"
].items():

    protect(
        model_dir / name,
        item["sha256"],
    )

evaluation_dir = Path(
    evaluation["output_directory"]
)

for name, item in evaluation[
    "exports"
].items():

    protect(
        evaluation_dir / name,
        item["sha256"],
    )

for name, item in review[
    "verified_exports"
].items():

    protect(
        item["path"],
        item["sha256"],
    )

print(
    "Version 1 model artifacts:",
    len(v1["artifact_manifest"]),
)

print(
    "Version 1 evaluation exports:",
    len(evaluation["exports"]),
)

print("Independent source exports: 8")
print("Version 1 protection: PASS")

print("\n3. EXPANDED EXPORT VERIFICATION")

directory = Path(
    expanded["output_directory"]
)

assert directory.exists()

exports = {}

for name, item in expanded[
    "exports"
].items():

    path = Path(name)

    if not path.is_absolute():

        if not path.exists():

            path = directory / path.name

    path = protect(
        path,
        item["sha256"],
    )

    relative = path.relative_to(directory.resolve())

    assert len(relative.parts) == 2, str(relative)

    position_folder = relative.parts[0].lower()

    assert position_folder in {
        "qb", "rb", "wr", "te"
    }, str(relative)

    export_key = (
        position_folder
        + "_"
        + path.name.lower()
    )

    assert export_key not in exports, export_key

    exports[export_key] = path

assert len(exports) == 52

print("Expanded exports verified:", len(exports))

audit_path = protect(
    temporal["audit_file"],
    temporal["audit_file_sha256"],
)

audit = pd.read_csv(
    audit_path,
    low_memory=False,
)

assert len(audit) == 31920

print("Temporal audit records:", len(audit))
print("Temporal audit columns:", list(audit.columns))

print("\n4. TEMPORAL AUDIT CONTRACT REVIEW")

audit_contract = {}

for column in audit.columns:

    series = audit[column]

    unique = int(series.nunique(dropna=True))

    item = {
        "dtype": str(series.dtype),
        "nonmissing": int(series.notna().sum()),
        "distinct_values": unique,
    }

    if unique <= 30:

        item["value_counts"] = {
            str(k): int(v)
            for k, v in series.value_counts(
                dropna=False
            ).items()
        }

        print(
            column,
            "|",
            item["value_counts"],
        )

    audit_contract[column] = item

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

EXPECTED = {
    "QB": (490, 169),
    "RB": (1254, 426),
    "WR": (1921, 658),
    "TE": (1060, 369),
}

BLOCKS = {
    "player": 2217,
    "participation": 599,
    "defense": 1380,
    "environment": 2296,
    "defense_explosive": 192,
    "defense_situational": 1296,
}

QUARANTINED = {
    "defense_explosive",
    "defense_situational",
}

def read_csv(path):

    return pd.read_csv(
        path,
        dtype={
            "player_id": str,
            "game_id": str,
        },
        low_memory=False,
    )

def find_export(position, suffix):

    name = (
        position.lower()
        + "_"
        + suffix
        + ".csv"
    )

    assert name in exports, (
        name,
        sorted(exports),
    )

    return exports[name]

stamp = datetime.now(
    timezone.utc
).strftime("%Y%m%d_%H%M%S_%f")

OUT = (
    ROOT
    / "research_models"
    / "2026_version2"
    / stamp
)

OUT.mkdir(parents=True, exist_ok=False)

print("\n5. DEVELOPMENT-ONLY FEATURE SCREENING")

screening_rows = []
position_summary = {}
registry_contracts = {}

for position, expected in EXPECTED.items():

    print("\n" + "-" * 65)
    print(position)
    print("-" * 65)

    total_expected, dev_expected = expected

    context = read_csv(
        find_export(position, "context")
    )

    registry = read_csv(
        find_export(position, "feature_registry")
    )

    assert len(context) == total_expected
    assert len(registry) == 7980

    assert set(KEYS).issubset(context.columns)
    assert "week" in context.columns

    assert context["season"].eq(2026).all()
    assert not context[KEYS].isna().any().any()
    assert not context.duplicated(KEYS).any()

    dev_keys = context.loc[
        context["week"].between(5, 9),
        KEYS,
    ].copy()

    assert len(dev_keys) == dev_expected

    registry_contracts[position] = {
        "columns": list(registry.columns),
        "dtypes": {
            str(k): str(v)
            for k, v in registry.dtypes.items()
        },
        "sample_records": json.loads(
            registry.head(5).to_json(
                orient="records"
            )
        ),
    }

    print("Registry columns:", list(registry.columns))

    summaries = {}

    for block, expected_features in BLOCKS.items():

        path = find_export(
            position,
            "features_" + block,
        )

        frame = read_csv(path)

        assert len(frame) == total_expected
        assert set(KEYS).issubset(frame.columns)
        assert not frame.duplicated(KEYS).any()
        assert not frame[KEYS].isna().any().any()

        identity = context[KEYS].merge(
            frame[KEYS],
            on=KEYS,
            how="outer",
            indicator=True,
            validate="one_to_one",
        )

        assert identity["_merge"].eq("both").all()

        feature_names = [
            name for name in frame.columns
            if name not in KEYS
        ]

        assert len(feature_names) == expected_features, (
            position,
            block,
            len(feature_names),
            expected_features,
        )

        dev = dev_keys.merge(
            frame,
            on=KEYS,
            validate="one_to_one",
        )

        assert len(dev) == dev_expected

        statuses = Counter()
        duplicate_signatures = {}

        for name in feature_names:

            raw = dev[name]

            values = pd.to_numeric(
                raw,
                errors="coerce",
            )

            invalid = int(
                (raw.notna() & values.isna()).sum()
            )

            infinite = int(
                np.isinf(
                    values.to_numpy(dtype=float)
                ).sum()
            )

            observed = int(values.notna().sum())

            distinct = int(
                values.nunique(dropna=True)
            )

            coverage = (
                100.0 * observed / dev_expected
            )

            duplicate_of = None

            if block in QUARANTINED:

                status = "quarantined_temporal_metadata"

            elif name.lower().startswith("label_"):

                status = "excluded_outcome_column"

            elif invalid or infinite:

                status = "excluded_invalid_numeric"

            elif observed == 0:

                status = "excluded_unavailable"

            elif distinct <= 1:

                status = "excluded_constant"

            elif coverage < 50:

                status = "excluded_low_coverage"

            else:

                arr = values.to_numpy(
                    dtype=np.float64,
                    copy=True,
                )

                arr[np.isnan(arr)] = np.nan
                arr[arr == 0] = 0

                signature = hashlib.sha256(
                    arr.tobytes()
                ).hexdigest()

                if signature in duplicate_signatures:

                    duplicate_of = duplicate_signatures[
                        signature
                    ]

                    status = "duplicate_development_values"

                else:

                    duplicate_signatures[
                        signature
                    ] = name

                    status = "numeric_screen_pass"

            statuses[status] += 1

            screening_rows.append({
                "position": position,
                "feature_block": block,
                "feature_name": name,
                "development_records": dev_expected,
                "development_observed": observed,
                "development_coverage_pct": round(
                    coverage, 4
                ),
                "development_distinct_values": distinct,
                "invalid_numeric_records": invalid,
                "infinite_records": infinite,
                "duplicate_of": duplicate_of,
                "screening_status": status,
                "feature_lineage_review_completed": False,
                "approved_for_retrospective_training": False,
                "approved_for_pregame_training": False,
                "approved_for_prediction": False,
            })

        summaries[block] = {
            "feature_definitions": len(feature_names),
            "status_counts": dict(statuses),
        }

        print(
            block,
            "|",
            len(feature_names),
            "|",
            dict(statuses),
        )

        del frame
        del dev

    position_summary[position] = {
        "records": total_expected,
        "development_records": dev_expected,
        "blocks": summaries,
    }

screening = pd.DataFrame(screening_rows)

assert len(screening) == 31920

assert not screening.duplicated(
    [
        "position",
        "feature_block",
        "feature_name",
    ]
).any()

quarantined = int(
    screening["screening_status"].eq(
        "quarantined_temporal_metadata"
    ).sum()
)

assert quarantined == 5952

numeric_pass = int(
    screening["screening_status"].eq(
        "numeric_screen_pass"
    ).sum()
)

print("\n6. CONSOLIDATED SCREENING RESULTS")

summary = (
    screening.groupby(
        ["feature_block", "screening_status"]
    )
    .size()
    .unstack(fill_value=0)
)

print(summary.to_string())

status_counts = {
    str(k): int(v)
    for k, v in screening[
        "screening_status"
    ].value_counts().items()
}

print("\nOverall screening counts:")

for name, count in status_counts.items():

    print(name, "|", count)

screening_path = OUT / "expanded_numeric_screening.csv"

screening.to_csv(
    screening_path,
    index=False,
)

contract_path = OUT / "feature_metadata_contracts.json"

save_json(
    contract_path,
    {
        "temporal_audit_columns": list(audit.columns),
        "temporal_audit_contract": audit_contract,
        "temporal_audit_sample": json.loads(
            audit.head(10).to_json(
                orient="records"
            )
        ),
        "position_registry_contracts": registry_contracts,
    },
)

print("\n7. FINAL PROTECTION VERIFICATION")

assert sha(DB) == before
assert not Path(str(DB) + ".wal").exists()

for path, expected_hash in protected.items():

    assert sha(path) == expected_hash, path

result = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "database_sha256": before,
    "database_unchanged": True,
    "version1_preserved": True,
    "version1_model_artifacts_verified": len(
        v1["artifact_manifest"]
    ),
    "version1_evaluation_exports_verified": len(
        evaluation["exports"]
    ),
    "expanded_exports_verified": len(exports),
    "independent_exports_verified": 8,
    "protected_files": protected,
    "position_summary": position_summary,
    "feature_definitions_screened": len(screening),
    "numeric_screen_pass_count": numeric_pass,
    "quarantined_temporal_features": quarantined,
    "status_counts": status_counts,
    "output_directory": str(OUT.resolve()),
    "exports": {
        path.name: {
            "sha256": sha(path),
            "size_bytes": path.stat().st_size,
        }
        for path in (
            screening_path,
            contract_path,
        )
    },
    "development_weeks": [5, 9],
    "validation_weeks": [10, 12],
    "previously_evaluated_weeks": [13, 14],
    "fresh_holdout_available": False,
    "development_only_numeric_screening_completed": True,
    "expanded_feature_lineage_review_completed": False,
    "expanded_features_approved_for_training": 0,
    "conditional_research_authorization_received": True,
    "version2_training_executed": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "strict_temporal_validation_passed": False,
    "strict_pregame_training_authorized": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "external_downloads_authorized": False,
    "live_database_modifications_authorized": False,
    "upcoming_forecasts_generated": False,
}

report = ROOT / "phase19b_expanded_feature_screening.json"

save_json(report, result)

print("\n" + "=" * 75)
print("PHASE 19B.1 - NUMERIC FEATURE SCREENING: PASS")
print("=" * 75)
print("Version 1 preserved: True")
print("Expanded exports verified:", len(exports))
print("Feature definitions screened:", len(screening))
print("Numeric screening passed:", numeric_pass)
print("Quarantined temporal features:", quarantined)
print("Expanded training features approved: 0")
print("Protected files verified:", len(protected))
print("Database unchanged: True")
print("Version 2 training executed: False")
print("Upcoming forecasts generated: False")
print("Production authorized: False")
print("Metadata contracts:", contract_path)
print("Report:", report)
