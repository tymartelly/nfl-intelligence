from pathlib import Path
from datetime import datetime, timezone
import json
import socket

import pandas as pd

from central_feature_registry import (
    build_central_registry,
)
from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH_FEATURE_IDS,
)


ROOT = Path(__file__).resolve().parent


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "phase25c_feature_expansion" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

registry = build_central_registry()
allowed = set(
    CHRONOLOGICAL_RESEARCH_FEATURE_IDS
)

rows = []
for feature_id in allowed:
    matches = registry[
        registry["central_feature_id"].eq(
            feature_id
        )
    ]
    if matches.empty:
        rows.append({
            "central_feature_id": feature_id,
            "disposition": "unresolved",
            "root_cause": "missing_central_registry_mapping",
            "physical_column_resolved": False,
            "missing_join_keys": "unknown",
            "historical_authentication_status":
                "unresolved",
            "strict_point_in_time_eligible":
                False,
        })
        continue

    row = matches.iloc[0]
    missing_keys = str(
        row["missing_source_join_keys"] or ""
    ).strip()
    resolved = bool(
        row["physical_column_resolved"]
    ) and not missing_keys

    rows.append({
        "central_feature_id": feature_id,
        "source_engine": row["source_engine"],
        "feature_family": row["feature_family"],
        "source_table": row["source_table"],
        "source_feature_name":
            row["source_feature_name"],
        "disposition":
            "chronological_approved"
            if resolved
            else "unresolved",
        "root_cause":
            ""
            if resolved
            else "source_mapping_or_join_keys_unresolved",
        "physical_column_resolved":
            resolved,
        "missing_join_keys":
            missing_keys,
        "historical_authentication_status":
            "unresolved",
        "strict_point_in_time_eligible":
            False,
    })

approved = pd.DataFrame(rows)
approved.to_csv(
    OUT / "chronological_feature_approval_registry.csv",
    index=False,
)

registered_count = len(registry)
approved_count = int(
    approved[
        "disposition"
    ].eq("chronological_approved").sum()
)
unresolved_count = int(
    approved[
        "disposition"
    ].eq("unresolved").sum()
)

family_summary = approved[
    approved["disposition"].eq(
        "chronological_approved"
    )
].groupby(
    ["source_engine", "feature_family"],
    dropna=False,
).size().rename(
    "approved_feature_count"
).reset_index()
family_summary.to_csv(
    OUT / "chronological_feature_family_summary.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "registered_features":
        registered_count,
    "previous_chronological_approved_features":
        8,
    "newly_approved_chronological_features":
        max(
            approved_count - 8,
            0,
        ),
    "total_chronological_approved_features":
        approved_count,
    "strict_point_in_time_approved_features":
        0,
    "unresolved_candidate_features":
        unresolved_count,
    "historical_source_authentication_status":
        "unresolved",
    "output_directory":
        str(OUT),
}

(OUT / "phase25c_feature_expansion_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "registered_features":
        registered_count,
    "total_chronological_approved_features":
        approved_count,
    "strict_point_in_time_approved_features":
        0,
}, indent=2))
