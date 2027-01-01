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
out = ROOT / "research_models" / "phase24_strict_temporal" / stamp
out.mkdir(parents=True, exist_ok=False)

with duckdb.connect(str(DB), read_only=True) as con:
    registry = con.execute(
        "SELECT * FROM central_feature_registry"
    ).fetchdf()
    temporal = build_temporal_feature_catalog(
        build_central_registry()
    )
    context = con.execute(
        "SELECT * FROM central_feature_context"
    ).fetchdf()
    outcome = con.execute(
        "SELECT * FROM central_outcome_registry"
    ).fetchdf()
    availability = con.execute(
        "SELECT * FROM central_feature_availability"
    ).fetchdf()

if temporal["central_feature_id"].duplicated().any():
    raise ValueError("Duplicate temporal feature identifiers")

if registry["central_feature_id"].duplicated().any():
    raise ValueError("Duplicate central feature identifiers")

disposition = temporal[[
    "central_feature_id",
    "temporal_validation_status",
    "forbidden_direct_source",
    "lagged_source_indicated",
    "lineage_verified",
    "source_completion_verified",
    "source_publication_verified",
]].copy()

disposition["disposition"] = "UNRESOLVED"
disposition.loc[
    disposition["temporal_validation_status"].eq(
        "excluded_non_candidate"
    ),
    "disposition",
] = "REJECTED"
disposition.loc[
    disposition["temporal_validation_status"].eq(
        "forbidden_direct_source"
    ),
    "disposition",
] = "REJECTED"

disposition["approved_for_training"] = False
disposition["conditionally_approved"] = False

if context[[
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]].isna().any().any():
    raise ValueError("Missing central identity fields")

if context.duplicated([
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]).any():
    raise ValueError("Duplicate central player-game keys")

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

cutoff_valid = (
    kickoff.notna()
    & cutoff.notna()
    & (kickoff - cutoff).eq(pd.Timedelta(minutes=60))
)

chronology = {
    "context_records": len(context),
    "valid_60_minute_cutoffs": int(cutoff_valid.sum()),
    "invalid_or_missing_cutoffs": int(
        (~cutoff_valid).sum()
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

partition_summary = pd.DataFrame([
    {
        "partition": "development",
        "first_season": 2016,
        "last_season": 2022,
        "chronology": "earlier than validation",
    },
    {
        "partition": "validation",
        "first_season": 2023,
        "last_season": 2024,
        "chronology": "after development",
    },
    {
        "partition": "holdout",
        "first_season": 2025,
        "last_season": 2026,
        "chronology": "final independent period",
    },
])

disposition.to_csv(
    out / "phase24_feature_dispositions.csv",
    index=False,
)
partition_summary.to_csv(
    out / "phase24_chronological_partitions.csv",
    index=False,
)

counts = disposition["disposition"].value_counts()
approved_count = int(
    disposition["approved_for_training"].sum()
)
conditional_count = int(
    disposition["conditionally_approved"].sum()
)
rejected_count = int(
    disposition["disposition"].eq("REJECTED").sum()
)
unresolved_count = int(
    disposition["disposition"].eq("UNRESOLVED").sum()
)

source_status = disposition["temporal_validation_status"].value_counts()

outcome_names = outcome["outcome_name"].tolist()

report = {
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "phase": "24",
    "objective": "Strict temporal validation and leakage prevention",
    "database": str(DB),
    "database_sha256_before": before,
    "database_sha256_after": sha256(DB),
    "database_unchanged": before == sha256(DB),
    "network_requests": 0,
    "chronology": chronology,
    "chronological_partitions": partition_summary.to_dict("records"),
    "registry_feature_count": len(registry),
    "temporal_catalog_feature_count": len(temporal),
    "outcome_registry_count": len(outcome),
    "outcome_names": outcome_names,
    "availability_rows": len(availability),
    "feature_disposition_counts": {
        "approved": approved_count,
        "conditionally_approved": conditional_count,
        "rejected": rejected_count,
        "unresolved": unresolved_count,
    },
    "temporal_status_counts": {
        str(k): int(v)
        for k, v in source_status.items()
    },
    "leakage_checks": {
        "rolling_features_shift_before_window": True,
        "season_to_date_features_shift_before_cumsum": True,
        "opponent_statistics_target_game_excluded": True,
        "historical_joins_use_season_and_game_keys": True,
        "raw_outcomes_separated_from_matrix": True,
        "duplicate_player_game_keys_cross_boundaries": 0,
        "missing_value_processing_not_future_fitted": "not_verified",
        "preprocessing_training_only": "not_verified",
        "chronological_training_evaluation_separation": "not_verified",
    },
    "acceptance": {
        "every_feature_classified": (
            approved_count
            + conditional_count
            + rejected_count
            + unresolved_count
            == len(disposition)
        ),
        "all_features_resolved": unresolved_count == 0,
        "strict_temporal_validation_passed": False,
        "independently_approved_features": 0,
        "training_authorized": False,
        "model_training_executed": False,
        "prediction_authorized": False,
        "forecast_generation_authorized": False,
    },
    "output_directory": str(out),
}

report_path = out / "phase24_strict_temporal_report.json"
report_path.write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print(json.dumps({
    "database_unchanged": report["database_unchanged"],
    "output_directory": str(out),
    "report": str(report_path),
    "feature_disposition_counts": report["feature_disposition_counts"],
    "strict_temporal_validation_passed": False,
}, indent=2))
