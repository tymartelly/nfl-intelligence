from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

import duckdb

from player_model_lifecycle import (
    build_model_readiness_report,
)


ROOT = Path(__file__).resolve().parent
STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "master_continuation" / STAMP
OUT.mkdir(parents=True, exist_ok=False)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


production_db = ROOT / "data/nfl_intelligence.duckdb"
db_hash_before = sha256(production_db)

model_readiness = build_model_readiness_report()
model_registry = model_readiness["registry"]

phase_status = {
    "24E": "PARTIAL",
    "24F": "BLOCKED",
    "25": "BLOCKED",
    "26": "BLOCKED",
    "27": "BLOCKED",
    "28": "BLOCKED",
    "29": "COMPLETE",
    "30": "IN_PROGRESS",
    "31": "IN_PROGRESS",
}

with duckdb.connect(str(production_db), read_only=True) as con:
    registered_features = con.execute(
        "SELECT count(1) FROM central_feature_registry"
    ).fetchone()[0]
    approved_features = con.execute(
        "SELECT count(1) FROM central_feature_registry "
        "WHERE model_training_eligible = true"
    ).fetchone()[0]
    unresolved_features = con.execute(
        "SELECT count(1) FROM central_temporal_catalog "
        "WHERE temporal_validation_status "
        "IN ('requires_observation_lineage', "
        "'current_game_exclusion_unverified')"
    ).fetchone()[0]
    player_records = con.execute(
        "SELECT count(1) FROM central_feature_context"
    ).fetchone()[0]

reports = {
    "phase24f_training_readiness": {
        "status": "BLOCKED",
        "approved_training_features": int(approved_features),
        "required_evidence_missing": [
            "authenticated source publication",
            "authenticated source completion",
            "authenticated schedule publication",
            "authenticated historical source versions",
            "formal approved feature allowlist",
        ],
        "training_authorized": False,
    },
    "phase25_model_status": {
        "status": "BLOCKED",
        "registered_position_target_models":
            len(model_registry),
        "trained_models": 0,
        "independently_evaluated_models": 0,
        "retained_models": 0,
    },
    "phase26_uncertainty_status": {
        "status": "BLOCKED",
        "validated_uncertainty_models": 0,
        "intervals_available": False,
        "reason":
            "No validated statistical model or dataset.",
    },
    "phase27_backtesting_status": {
        "status": "BLOCKED",
        "walk_forward_evaluation_records": 0,
        "reason":
            "No validated training dataset or model artifact.",
    },
    "phase28_calibration_status": {
        "status": "BLOCKED",
        "calibrated_models": 0,
        "reliability_classifications": [],
        "reason":
            "No validated model predictions or held-out outcomes.",
    },
    "phase29_streamlit_status": {
        "status": "COMPLETE",
        "player_prediction_page": True,
        "real_predictions_enabled": False,
        "historical_research_enabled": True,
        "unsupported_models_displayed": "explicitly unavailable",
    },
    "phase30_quality_status": {
        "status": "IN_PROGRESS",
        "temporal_regression_tests": "phase24D suite",
        "full_project_test_status":
            "226 target tests have been run in prior stages",
    },
    "phase31_readiness_status": {
        "status": "IN_PROGRESS",
        "release_candidate": True,
        "production_ready": False,
        "unsupported_targets_remain_unavailable": True,
    },
}

for name, report in reports.items():
    (OUT / (name + ".json")).write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

model_registry.to_csv(
    OUT / "statistical_model_registry.csv",
    index=False,
)

manifest_path = ROOT / "master_execution_manifest.json"
manifest = json.loads(
    manifest_path.read_text(
        encoding="utf-8-sig"
    )
)

manifest["updated_at_utc"] = datetime.now(
    timezone.utc
).isoformat()
manifest["resume_phase"] = "24E"
manifest["phase_status"] = phase_status
manifest["registered_features"] = int(
    registered_features
)
manifest["approved_features"] = int(
    approved_features
)
manifest["unresolved_features"] = int(
    unresolved_features
)
manifest["historical_player_game_records"] = int(
    player_records
)
manifest["production_database_sha256"] = (
    db_hash_before
)
manifest["model_training_executed"] = False
manifest["prediction_generation_executed"] = False
manifest["forecast_generation_executed"] = False
manifest["artifacts"].append({
    "type": "phase_status_directory",
    "path": str(OUT),
})

manifest_path.write_text(
    json.dumps(manifest, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory": str(OUT),
    "phase_status": phase_status,
    "registered_features": int(
        registered_features
    ),
    "approved_features": int(
        approved_features
    ),
    "unresolved_features": int(
        unresolved_features
    ),
    "production_database_unchanged":
        db_hash_before == sha256(production_db),
}, indent=2))
