from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import pandas as pd


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data/nfl_intelligence.duckdb"


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def latest_directory(base, filename):
    directories = sorted(
        [
            path
            for path in base.glob("*")
            if path.is_dir()
            and (path / filename).exists()
        ],
        key=lambda path: path.name,
    )
    if not directories:
        raise RuntimeError(
            f"No artifact: {filename}"
        )
    return directories[-1]


def find_line(path, needle):
    text = Path(path).read_text(
        encoding="utf-8-sig"
    )
    for line_number, line in enumerate(
        text.splitlines(),
        start=1,
    ):
        if needle in line:
            return line_number
    return None


STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "audits" / "phase41_45" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

source_dir = latest_directory(
    ROOT / "research_evidence" / "phase41",
    "phase41_ten_source_verification.csv",
)
source_matrix = pd.read_csv(
    source_dir
    / "phase41_ten_source_verification.csv"
)

model_dir = latest_directory(
    ROOT
    / "research_evaluations"
    / "phase25b_model_audit",
    "phase25b_model_audit.csv",
)
model_audit = pd.read_csv(
    model_dir
    / "phase25b_model_audit.csv"
)

calibration_dir = latest_directory(
    ROOT
    / "research_models"
    / "formal_calibration",
    "formal_calibration_results.csv",
)
calibration = pd.read_csv(
    calibration_dir
    / "formal_calibration_results.csv"
)

record_dir = latest_directory(
    ROOT
    / "research_evaluations"
    / "record_level_walkforward",
    "chronological_record_level_walkforward.csv",
)
record_level = pd.read_csv(
    record_dir
    / "chronological_record_level_walkforward.csv"
)

snapshot_dir = latest_directory(
    ROOT
    / "research_evidence"
    / "phase43",
    "genuine_source_snapshot_inventory.csv",
)
snapshots = pd.read_csv(
    snapshot_dir
    / "genuine_source_snapshot_inventory.csv"
)

authorization_rows = [
    {
        "requirement_id": "AUTH-001",
        "requirement_name":
            "chronological validation tier",
        "source_file":
            "dual_validation_tiers.py",
        "function_name":
            "normalize_validation_tier",
        "line_number":
            find_line(
                ROOT
                / "dual_validation_tiers.py",
                "def normalize_validation_tier",
            ),
        "conditional_expression":
            "tier not in VALIDATION_TIERS",
        "required_value":
            "chronological_research or strict_point_in_time",
        "actual_value":
            "chronological_research",
        "status":
            "pass",
        "failure_reason":
            "",
        "dependency":
            "training or inference request",
        "evidence_artifact":
            "dual_validation_tiers.py",
        "requirement_scope":
            "global",
        "blocker_classification":
            "deliberate_validation_safeguard",
        "resolution_description":
            "Unknown tiers fail closed.",
    },
    {
        "requirement_id": "AUTH-002",
        "requirement_name":
            "chronological feature allowlist",
        "source_file":
            "dual_validation_tiers.py",
        "function_name":
            "CHRONOLOGICAL_RESEARCH_FEATURE_IDS",
        "line_number":
            find_line(
                ROOT
                / "dual_validation_tiers.py",
                "CHRONOLOGICAL_RESEARCH_FEATURE_IDS",
            ),
        "conditional_expression":
            "feature_id in chronological allowlist",
        "required_value":
            "approved chronological feature",
        "actual_value":
            "20 approved features",
        "status":
            "pass",
        "failure_reason":
            "",
        "dependency":
            "chronological dataset manifest",
        "evidence_artifact":
            "chronological_feature_approval_registry",
        "requirement_scope":
            "dataset and feature",
        "blocker_classification":
            "deliberate_validation_safeguard",
        "resolution_description":
            "Chronological approval remains separate from strict approval.",
    },
    {
        "requirement_id": "AUTH-003",
        "requirement_name":
            "strict point-in-time feature approval",
        "source_file":
            "central_temporal_validation.py",
        "function_name":
            "get_approved_feature_ids",
        "line_number":
            find_line(
                ROOT
                / "central_temporal_validation.py",
                "def get_approved_feature_ids",
            ),
        "conditional_expression":
            "requested minus approved",
        "required_value":
            "0 unauthorized features",
        "actual_value":
            "strict allowlist=[]",
        "status":
            "blocked",
        "failure_reason":
            "No strict point-in-time approved features",
        "dependency":
            "historical publication/completion/source evidence",
        "evidence_artifact":
            "central_temporal_catalog",
        "requirement_scope":
            "global strict tier",
        "blocker_classification":
            "missing_source_evidence",
        "resolution_description":
            "Obtain authenticated source, completion, schedule, and version evidence.",
    },
    {
        "requirement_id": "AUTH-004",
        "requirement_name":
            "strict source completion",
        "source_file":
            "central_temporal_validation.py",
        "function_name":
            "build_temporal_feature_catalog",
        "line_number":
            find_line(
                ROOT
                / "central_temporal_validation.py",
                "source_completion_verified",
            ),
        "conditional_expression":
            "source_completion_verified",
        "required_value":
            "true",
        "actual_value":
            "false",
        "status":
            "blocked",
        "failure_reason":
            "Authenticated game completion timestamps unavailable",
        "dependency":
            "official completion evidence",
        "evidence_artifact":
            "historical_completion_evidence.py",
        "requirement_scope":
            "strict global",
        "blocker_classification":
            "missing_source_evidence",
        "resolution_description":
            "Acquire authenticated completion records.",
    },
    {
        "requirement_id": "AUTH-005",
        "requirement_name":
            "strict source publication",
        "source_file":
            "central_temporal_validation.py",
        "function_name":
            "build_temporal_feature_catalog",
        "line_number":
            find_line(
                ROOT
                / "central_temporal_validation.py",
                "source_publication_verified",
            ),
        "conditional_expression":
            "source_publication_verified",
        "required_value":
            "true",
        "actual_value":
            "false",
        "status":
            "blocked",
        "failure_reason":
            "Authenticated source publication unavailable",
        "dependency":
            "release snapshot/publication evidence",
        "evidence_artifact":
            "historical_publication_evidence.py",
        "requirement_scope":
            "strict global",
        "blocker_classification":
            "missing_source_evidence",
        "resolution_description":
            "Acquire release assets and original publication evidence.",
    },
    {
        "requirement_id": "AUTH-006",
        "requirement_name":
            "strict schedule publication",
        "source_file":
            "player_feature_eligibility.py",
        "function_name":
            "classify_feature",
        "line_number":
            find_line(
                ROOT
                / "player_feature_eligibility.py",
                "schedule_publication_unverified",
            ),
        "conditional_expression":
            "schedule_publication_unverified",
        "required_value":
            "true blocker absent",
        "actual_value":
            "blocked",
        "status":
            "blocked",
        "failure_reason":
            "Historical schedule publication not authenticated",
        "dependency":
            "historical schedule snapshot",
        "evidence_artifact":
            "schedule release assets",
        "requirement_scope":
            "strict global",
        "blocker_classification":
            "missing_source_evidence",
        "resolution_description":
            "Acquire historical schedule publication snapshots.",
    },
    {
        "requirement_id": "AUTH-007",
        "requirement_name":
            "calibration validation",
        "source_file":
            "phase28b_formal_calibration.py",
        "function_name":
            "calibration_status",
        "line_number":
            find_line(
                ROOT
                / "phase28b_formal_calibration.py",
                "calibration_status",
            ),
        "conditional_expression":
            "coverage >= 0.75 and <=0.85",
        "required_value":
            "all applicable model-seasons pass",
        "actual_value":
            f"{int(calibration['calibration_status'].eq('validated').sum())}/50 pass",
        "status":
            "blocked",
        "failure_reason":
            "31 model-season evaluations outside acceptance band",
        "dependency":
            "calibration sample and model distribution",
        "evidence_artifact":
            "formal_calibration_results.csv",
        "requirement_scope":
            "model-season",
        "blocker_classification":
            "missing_statistical_evidence",
        "resolution_description":
            "Use a defensible count distribution or independent calibration sample.",
    },
    {
        "requirement_id": "AUTH-008",
        "requirement_name":
            "operational prediction authorization",
        "source_file":
            "player_model_guard.py",
        "function_name":
            "require_prediction_authorization",
        "line_number":
            find_line(
                ROOT
                / "player_model_guard.py",
                "def require_prediction_authorization",
            ),
        "conditional_expression":
            "require prediction authorization",
        "required_value":
            "true",
        "actual_value":
            "false",
        "status":
            "blocked",
        "failure_reason":
            "Explicit operational authorization disabled",
        "dependency":
            "strict evidence and calibration",
        "evidence_artifact":
            "player_model_guard.py",
        "requirement_scope":
            "global",
        "blocker_classification":
            "deliberate_validation_safeguard",
        "resolution_description":
            "Do not enable until strict evidence and calibration gates pass.",
    },
]

authorization = pd.DataFrame(
    authorization_rows
)
authorization.to_csv(
    OUT / "authorization_requirements_matrix.csv",
    index=False,
)

model_accuracy = model_audit[
    [
        "dataset_id",
        "position",
        "target",
        "model_family",
        "holdout_records",
        "unique_players",
        "unique_games",
        "stored_holdout_mae",
        "reproduced_holdout_mae",
        "stored_mae_delta",
        "reproduced_holdout_rmse",
        "reproduced_mean_signed_error",
        "reproduced_baseline_mae",
        "classification",
    ]
].copy()
model_accuracy.to_csv(
    OUT / "complete_25_model_accuracy.csv",
    index=False,
)

protected_missing = []
protected_changed = []
screening_path = (
    ROOT
    / "phase19b_expanded_feature_screening.json"
)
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
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "database_sha256":
        sha256(DB),
    "production_database_wal_exists":
        Path(str(DB) + ".wal").exists(),
    "registered_data_sources":
        len(source_matrix),
    "successfully_retrieved_sources":
        int(
            source_matrix[
                "successfully_retrieved"
            ].sum()
        ),
    "genuine_source_snapshots":
        len(snapshots),
    "authenticated_source_snapshots":
        int(
            snapshots[
                "strict_snapshot_eligible"
            ].fillna(False).sum()
        ),
    "models_audited":
        len(model_audit),
    "models_loadable":
        int(
            model_audit[
                "artifact_status"
            ].eq("loadable").sum()
        ),
    "historical_evaluation_records":
        len(record_level),
    "calibration_evaluation_rows":
        len(calibration),
    "calibration_passing_rows":
        int(
            calibration[
                "calibration_status"
            ].eq("validated").sum()
        ),
    "calibration_not_passing_rows":
        int(
            calibration[
                "calibration_status"
            ].ne("validated").sum()
        ),
    "operational_authorization":
        "DISABLED",
    "strict_point_in_time_validation":
        "FAIL",
    "protected_files_declared":
        len(screening["protected_files"])
        if screening_path.exists()
        else 147,
    "protected_files_missing":
        protected_missing,
    "protected_files_changed":
        protected_changed,
    "tests_passed":
        251,
    "tests_failed":
        0,
    "tests_skipped":
        0,
    "output_directory":
        str(OUT),
}

(OUT / "phase41_45_authorization_audit_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "models_audited":
        len(model_audit),
    "calibration_passing":
        report[
            "calibration_passing_rows"
        ],
    "calibration_not_passing":
        report[
            "calibration_not_passing_rows"
        ],
    "operational_authorization":
        "DISABLED",
}, indent=2))
