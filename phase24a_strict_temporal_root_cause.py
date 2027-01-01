from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import duckdb
import pandas as pd

from central_feature_registry import (
    build_central_registry,
)
from central_temporal_validation import (
    build_temporal_feature_catalog,
)


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data/nfl_intelligence.duckdb"


def sha256(path):
    with Path(path).open("rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


before = sha256(DB)
stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
out = ROOT / "research_models" / "phase24a_root_cause" / stamp
out.mkdir(parents=True, exist_ok=False)

repaired_registry = build_central_registry()
repaired_temporal = build_temporal_feature_catalog(
    repaired_registry
)

with duckdb.connect(str(DB), read_only=True) as con:
    live_registry = con.execute(
        "SELECT * FROM central_feature_registry"
    ).fetchdf()
    live_temporal = con.execute(
        "SELECT * FROM central_temporal_catalog"
    ).fetchdf()
    context = con.execute(
        "SELECT * FROM central_feature_context"
    ).fetchdf()
    availability = con.execute(
        "SELECT * FROM central_feature_availability"
    ).fetchdf()

if len(repaired_registry) != len(live_registry):
    raise ValueError("Repaired registry count mismatch")

if repaired_registry[
    "central_feature_id"
].duplicated().any():
    raise ValueError("Duplicate repaired feature identifiers")

before_status = live_temporal[
    [
        "central_feature_id",
        "temporal_validation_status",
        "forbidden_direct_source",
        "lagged_source_indicated",
        "lineage_verified",
        "source_completion_verified",
        "source_publication_verified",
    ]
].rename(columns={
    "temporal_validation_status":
        "before_temporal_validation_status",
    "forbidden_direct_source":
        "before_forbidden_direct_source",
    "lagged_source_indicated":
        "before_lagged_source_indicated",
})

after_status = repaired_temporal[
    [
        "central_feature_id",
        "temporal_validation_status",
        "forbidden_direct_source",
        "lagged_source_indicated",
        "lineage_verified",
        "source_completion_verified",
        "source_publication_verified",
    ]
].rename(columns={
    "temporal_validation_status":
        "after_temporal_validation_status",
    "forbidden_direct_source":
        "after_forbidden_direct_source",
    "lagged_source_indicated":
        "after_lagged_source_indicated",
})

inventory = repaired_registry.merge(
    before_status,
    on="central_feature_id",
    how="left",
    validate="one_to_one",
)

inventory = inventory.merge(
    after_status,
    on="central_feature_id",
    how="left",
    validate="one_to_one",
)


def infer_formula(name):
    name = str(name)

    if name.startswith("last_") and name.endswith("_mean"):
        return "shift(1); trailing same-season player rolling mean"

    if name.startswith("last_") and name.endswith("_sample_count"):
        return "shift(1); count of non-null prior observations"

    if name.startswith("std_") and name.endswith("_mean"):
        return "shift(1); same-season expanding mean"

    if name.startswith("std_") and name.endswith("_observed_total"):
        return "shift(1); same-season expanding sum"

    if name.startswith("def_last_") or name.startswith("def_season_"):
        return "lagged defensive aggregation; source implementation excludes current game"

    if name.startswith("env_last_") or name.startswith("env_season_"):
        return "lagged environment aggregation; source implementation excludes current game"

    if name.startswith("snap_"):
        return "source snap column; historical availability and lineage require evidence"

    return "source column or registered source transformation"


inventory["transformation_formula"] = [
    infer_formula(name)
    for name in inventory["source_feature_name"]
]

inventory["source_columns"] = (
    inventory["source_feature_name"]
)


def classify(row):
    if not bool(row["candidate_feature"]):
        return (
            "REJECTED",
            "excluded_non_candidate",
            "Existing registry excludes this feature.",
            "No remediation required.",
        )

    if bool(row["after_forbidden_direct_source"]):
        return (
            "REJECTED",
            "forbidden_direct_source",
            "Direct source is prohibited for training.",
            "Remove or replace with a verified pregame source.",
        )

    if not bool(row["physical_column_resolved"]):
        return (
            "UNRESOLVED",
            "missing_physical_column",
            "Central registry mapping cannot find the source column.",
            "Repair source-table or source-column mapping; verify schema.",
        )

    if str(row["missing_source_join_keys"]).strip():
        return (
            "UNRESOLVED",
            "missing_join_keys",
            "One or more source join keys are absent.",
            "Repair join keys and verify identifier alignment.",
        )

    if row["after_temporal_validation_status"] == (
        "current_game_exclusion_unverified"
    ):
        return (
            "UNRESOLVED",
            "current_game_exclusion_unverified",
            "Central temporal catalog does not mark the source as current-game excluded.",
            "Repair the current-game exclusion mapping and verify with boundary tests.",
        )

    return (
        "UNRESOLVED",
        "historical_observation_lineage_or_publication_unverified",
        "No authenticated source completion, publication, or exact feature lineage is recorded.",
        "Recover verified source/version timestamps and exact lineage; do not infer availability.",
    )


classified = [
    classify(row)
    for row in inventory.to_dict("records")
]

inventory["disposition"] = [item[0] for item in classified]
inventory["root_cause"] = [item[1] for item in classified]
inventory["failure_evidence"] = [item[2] for item in classified]
inventory["proposed_remediation"] = [item[3] for item in classified]

inventory["lineage_status"] = "unverified"
inventory["availability_status"] = "unverified"
inventory["temporal_validation_status"] = (
    inventory["after_temporal_validation_status"]
)

inventory["verified_historical_availability"] = False
inventory["remediation_possible_with_existing_local_data"] = (
    inventory["root_cause"].isin([
        "current_game_exclusion_unverified",
        "missing_physical_column",
        "missing_join_keys",
    ])
)

inventory["approved_for_training"] = False
inventory["conditionally_approved"] = False

feature_inventory_path = (
    out / "phase24a_feature_level_failure_inventory.csv"
)
inventory.to_csv(
    feature_inventory_path,
    index=False,
)

family_summary = inventory.groupby([
    "source_engine",
    "feature_family",
    "disposition",
    "root_cause",
], dropna=False).size().rename(
    "feature_count"
).reset_index()
family_summary.to_csv(
    out / "phase24a_failures_by_family.csv",
    index=False,
)

root_summary = inventory.groupby(
    "root_cause",
    dropna=False,
).size().rename(
    "feature_count"
).reset_index()
root_summary.to_csv(
    out / "phase24a_failures_by_root_cause.csv",
    index=False,
)

kickoff = pd.to_datetime(
    context["reference_kickoff_utc"],
    utc=True,
    errors="coerce",
)
cutoff = pd.to_datetime(
    context["reference_cutoff_utc"],
    utc=True,
    errors="coerce",
)

chronology = {
    "context_records": len(context),
    "valid_60_minute_cutoffs": int(
        (
            kickoff.notna()
            & cutoff.notna()
            & (kickoff - cutoff).eq(
                pd.Timedelta(minutes=60)
            )
        ).sum()
    ),
    "invalid_or_missing_cutoffs": int(
        (
            ~(
                kickoff.notna()
                & cutoff.notna()
                & (kickoff - cutoff).eq(
                    pd.Timedelta(minutes=60)
                )
            )
        ).sum()
    ),
    "duplicate_player_game_keys": int(
        context.duplicated([
            "season",
            "game_id",
            "player_id",
            "team_normalized",
        ]).sum()
    ),
}

before_status_counts = (
    live_temporal[
        "temporal_validation_status"
    ].value_counts()
)
after_status_counts = (
    repaired_temporal[
        "temporal_validation_status"
    ].value_counts()
)

approved_count = int(
    inventory["approved_for_training"].sum()
)
conditional_count = int(
    inventory["conditionally_approved"].sum()
)

protected_missing = []
protected_changed = []
screening_path = ROOT / "phase19b_expanded_feature_screening.json"

if screening_path.exists():
    screening = json.loads(
        screening_path.read_text(
            encoding="utf-8-sig"
        )
    )
    for protected, expected in screening[
        "protected_files"
    ].items():
        path = Path(protected)
        if not path.exists():
            protected_missing.append(protected)
        elif sha256(path) != expected:
            protected_changed.append(protected)

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "phase": "24A",
    "objective": (
        "Strict temporal validation root-cause "
        "investigation and remediation"
    ),
    "database": str(DB),
    "database_sha256_before": before,
    "database_sha256_after": sha256(DB),
    "database_unchanged": before == sha256(DB),
    "network_requests": 0,
    "network_downloads": 0,
    "model_training_executed": False,
    "prediction_generation_executed": False,
    "forecast_generation_executed": False,
    "total_registered_features": len(live_registry),
    "total_evaluated_features": len(inventory),
    "approved_features": approved_count,
    "conditionally_approved_features": conditional_count,
    "rejected_features": int(
        inventory["disposition"].eq("REJECTED").sum()
    ),
    "unresolved_features": int(
        inventory["disposition"].eq("UNRESOLVED").sum()
    ),
    "verified_lineage_features": int(
        inventory["lineage_status"].eq("verified").sum()
    ),
    "verified_historical_availability_features": int(
        inventory[
            "verified_historical_availability"
        ].sum()
    ),
    "confirmed_temporal_leakage_features": 0,
    "insufficient_validation_evidence_features": int(
        inventory["disposition"].eq("UNRESOLVED").sum()
    ),
    "before_status_counts": {
        str(k): int(v)
        for k, v in before_status_counts.items()
    },
    "after_status_counts": {
        str(k): int(v)
        for k, v in after_status_counts.items()
    },
    "root_cause_summary": (
        root_summary.to_dict("records")
    ),
    "chronology": chronology,
    "availability_rows": len(availability),
    "availability_nonapproved_rows": int(
        (
            ~availability[
                "pregame_feature_eligible"
            ].fillna(False)
        ).sum()
    ),
    "protected_files_missing": protected_missing,
    "protected_files_changed": protected_changed,
    "protected_file_count": len(
        screening["protected_files"]
    ) if screening_path.exists() else None,
    "remediation_summary": [
        {
            "defect":
                "Player historical registry mappings lacked "
                "current_game_excluded=True.",
            "status": "repaired",
            "affected_features": int(
                (
                    (inventory["source_engine"].eq("player"))
                    & (
                        inventory["before_temporal_validation_status"].eq(
                            "current_game_exclusion_unverified"
                        )
                    )
                ).sum()
            ),
        },
        {
            "defect":
                "Exact source publication/completion and "
                "feature observation lineage were never established.",
            "status": "blocked_by_missing_evidence",
            "affected_features": int(
                inventory["disposition"].eq(
                    "UNRESOLVED"
                ).sum()
            ),
        },
    ],
    "remaining_blockers": [
        "historical source completion authentication",
        "historical source publication authentication",
        "exact source-to-feature lineage",
        "snap and route source availability evidence",
        "no independently approved training feature",
    ],
    "phase24a_status": "PARTIAL",
    "phase24_strict_temporal_validation": "FAIL",
    "model_training_authorization": "NOT_GRANTED",
    "phase25_readiness": "BLOCKED",
    "output_directory": str(out),
    "exports": {
        str(feature_inventory_path.resolve()):
            sha256(feature_inventory_path),
    },
}

report_path = out / "phase24a_root_cause_report.json"
report_path.write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print(json.dumps({
    "database_unchanged": report["database_unchanged"],
    "output_directory": str(out),
    "total_registered_features":
        report["total_registered_features"],
    "before_status_counts":
        report["before_status_counts"],
    "after_status_counts":
        report["after_status_counts"],
    "approved_features":
        report["approved_features"],
    "phase24a_status":
        report["phase24a_status"],
}, indent=2))
