from pathlib import Path
from datetime import datetime, timezone
import json
import ast

import pandas as pd

from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH_FEATURE_IDS,
)


ROOT = Path(__file__).resolve().parent

STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "phase25d_feature_usage" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

model_dirs = sorted(
    (
        ROOT
        / "research_evaluations"
        / "phase25b_model_audit"
    ).glob("*")
)
model_dirs = [
    path for path in model_dirs
    if path.is_dir()
    and (
        path
        / "phase25b_model_audit.csv"
    ).exists()
]
if not model_dirs:
    raise RuntimeError("No model audit")

audit_dir = model_dirs[-1]
audit = pd.read_csv(
    audit_dir
    / "phase25b_model_audit.csv"
)

feature_usage = {}
for manifest_text in audit[
    "dataset_sha256"
].index:
    pass

model_dirs2 = sorted(
    (
        ROOT
        / "research_models"
        / "chronological_research"
    ).glob("*")
)
model_dirs2 = [
    path for path in model_dirs2
    if path.is_dir()
    and (
        path
        / "chronological_model_results.csv"
    ).exists()
]
if not model_dirs2:
    raise RuntimeError("No model registry")

registry = pd.read_csv(
    model_dirs2[-1]
    / "chronological_model_results.csv"
)

used_features = set()
for text in registry["feature_manifest"]:
    try:
        features = ast.literal_eval(text)
    except (ValueError, SyntaxError):
        continue
    used_features.update(features)

approved = list(
    CHRONOLOGICAL_RESEARCH_FEATURE_IDS
)

feature_rows = []
for feature_id in approved:
    source_name = feature_id.rsplit("__", 1)[-1]
    used = source_name in used_features
    feature_rows.append({
        "central_feature_id": feature_id,
        "source_feature_name": source_name,
        "chronological_approved": True,
        "strict_point_in_time_approved": False,
        "used_by_existing_models": used,
        "historical_authentication_status":
            "unresolved",
    })

feature_report = pd.DataFrame(feature_rows)
feature_report.to_csv(
    OUT / "phase25d_20_feature_usage.csv",
    index=False,
)

model_usage = []
for row in registry.itertuples(index=False):
    try:
        features = ast.literal_eval(
            row.feature_manifest
        )
    except (ValueError, SyntaxError):
        features = []
    model_usage.append({
        "dataset_id": row.dataset_id,
        "position": row.position,
        "target": row.target,
        "approved_feature_count":
            len(features),
        "feature_manifest":
            ",".join(features),
    })

pd.DataFrame(model_usage).to_csv(
    OUT / "phase25d_model_feature_usage.csv",
    index=False,
)

coverage = pd.read_csv(
    audit_dir
    / "phase25b_25_target_coverage.csv"
)
coverage.to_csv(
    OUT / "phase25e_25_target_coverage.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "chronological_approved_feature_count":
        len(feature_rows),
    "features_used_by_existing_models":
        int(
            feature_report[
                "used_by_existing_models"
            ].sum()
        ),
    "chronological_approved_features_unused":
        int(
            (~feature_report[
                "used_by_existing_models"
            ]).sum()
        ),
    "strict_point_in_time_approved_feature_count":
        0,
    "implemented_position_targets":
        int(
            coverage[
                "status"
            ].eq("implemented").sum()
        ),
    "unsupported_position_targets":
        coverage[
            coverage["status"].ne("implemented")
        ][
            ["position", "target"]
        ].to_dict("records"),
    "output_directory":
        str(OUT),
}

(OUT / "phase25d_feature_usage_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "chronological_approved_feature_count":
        len(feature_rows),
    "features_used_by_existing_models":
        report[
            "features_used_by_existing_models"
        ],
    "implemented_position_targets":
        report[
            "implemented_position_targets"
        ],
}, indent=2))
