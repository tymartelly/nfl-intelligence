from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import mean_absolute_error, mean_squared_error


ROOT = Path(__file__).resolve().parent


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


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


directories = sorted(
    (ROOT / "research_models" / "chronological_research").glob("*")
)
directories = [
    path for path in directories
    if path.is_dir()
    and (path / "chronological_model_results.csv").exists()
]
if not directories:
    raise RuntimeError("No chronological model artifacts")

MODEL_DIR = directories[-1]
MODEL_DIRS = directories

STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_evaluations" / "phase25b_model_audit" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

stored = pd.read_csv(
    MODEL_DIR / "chronological_model_results.csv"
)

audit_rows = []
record_rows = []

for model in stored.itertuples(index=False):
    dataset_path = None
    artifact_path = None
    for candidate_dir in reversed(MODEL_DIRS):
        candidate_dataset = (
            candidate_dir
            / f"{model.dataset_id}_dataset.csv"
        )
        candidate_artifact = (
            candidate_dir
            / f"{model.dataset_id}_{model.model_family}.joblib"
        )
        if candidate_dataset.exists():
            dataset_path = candidate_dataset
        if candidate_artifact.exists():
            artifact_path = candidate_artifact
        if dataset_path and artifact_path:
            break

    if dataset_path is None:
        dataset_path = (
            MODEL_DIR
            / f"{model.dataset_id}_dataset.csv"
        )
    if artifact_path is None:
        artifact_path = (
            MODEL_DIR
            / f"{model.dataset_id}_{model.model_family}.joblib"
        )

    if not dataset_path.exists():
        status = "requires_dataset_correction"
        audit_rows.append({
            "dataset_id": model.dataset_id,
            "position": model.position,
            "target": model.target,
            "model_family": model.model_family,
            "artifact_status": "missing_dataset",
            "classification": status,
        })
        continue

    if not artifact_path.exists():
        status = "requires_artifact_correction"
        audit_rows.append({
            "dataset_id": model.dataset_id,
            "position": model.position,
            "target": model.target,
            "model_family": model.model_family,
            "artifact_status": "missing_artifact",
            "classification": status,
        })
        continue

    try:
        pipeline = joblib.load(artifact_path)
    except Exception as error:
        audit_rows.append({
            "dataset_id": model.dataset_id,
            "position": model.position,
            "target": model.target,
            "model_family": model.model_family,
            "artifact_status":
                f"load_failed:{type(error).__name__}",
            "classification": "requires_correction",
        })
        continue

    frame = pd.read_csv(dataset_path)
    holdout = frame.loc[
        frame["season"].eq(2025)
    ].copy()

    feature_text = model.feature_manifest
    feature_names = [
        item.strip().strip("'")
        for item in feature_text.strip("[]").split(",")
    ]

    missing_features = [
        name for name in feature_names
        if name not in holdout.columns
    ]
    if missing_features:
        audit_rows.append({
            "dataset_id": model.dataset_id,
            "position": model.position,
            "target": model.target,
            "model_family": model.model_family,
            "artifact_status":
                "missing_feature_columns",
            "classification":
                "requires_correction",
            "missing_features":
                ",".join(missing_features),
        })
        continue

    X_holdout = holdout[feature_names]
    y_holdout = holdout["target"]
    predictions = pipeline.predict(X_holdout)

    baseline = holdout[
        "baseline_target_mean"
    ].fillna(
        y_holdout.mean()
    ).to_numpy()

    mae = float(
        mean_absolute_error(
            y_holdout,
            predictions,
        )
    )
    rmse = float(
        mean_squared_error(
            y_holdout,
            predictions,
        ) ** 0.5
    )
    median_error = float(
        np.median(
            y_holdout.to_numpy()
            - predictions
        )
    )
    signed_error = float(
        np.mean(
            predictions
            - y_holdout.to_numpy()
        )
    )
    baseline_mae = float(
        mean_absolute_error(
            y_holdout,
            baseline,
        )
    )

    metric_delta = (
        mae - float(model.holdout_mae)
    )

    if mae < baseline_mae:
        classification = (
            "retained_independently_validated"
        )
    else:
        classification = (
            "retained_baseline_only"
        )

    audit_rows.append({
        "dataset_id": model.dataset_id,
        "position": model.position,
        "target": model.target,
        "model_family": model.model_family,
        "validation_tier":
            model.validation_tier,
        "development_records":
            int(model.development_records),
        "validation_records":
            int(model.validation_records),
        "holdout_records":
            len(holdout),
        "unique_players":
            int(holdout["player_id"].nunique()),
        "unique_games":
            int(holdout["game_id"].nunique()),
        "stored_holdout_mae":
            float(model.holdout_mae),
        "reproduced_holdout_mae":
            mae,
        "stored_mae_delta":
            float(metric_delta),
        "reproduced_holdout_rmse":
            rmse,
        "reproduced_median_signed_error":
            median_error,
        "reproduced_mean_signed_error":
            signed_error,
        "reproduced_baseline_mae":
            baseline_mae,
        "missing_prediction_count":
            int(
                np.isnan(predictions).sum()
            ),
        "artifact_status":
            "loadable",
        "artifact_sha256":
            sha256(artifact_path),
        "dataset_sha256":
            sha256(dataset_path),
        "classification":
            classification,
    })

    record = holdout[
        [
            "season",
            "game_id",
            "player_id",
            "team_normalized",
        ]
    ].copy()
    record["position"] = model.position
    record["target"] = model.target
    record["observed"] = y_holdout.to_numpy()
    record["model_prediction"] = predictions
    record["baseline_prediction"] = baseline
    record["prediction_error"] = (
        predictions
        - y_holdout.to_numpy()
    )
    record["model_family"] = model.model_family
    record["dataset_id"] = model.dataset_id
    record["validation_tier"] = (
        "chronological_research"
    )
    record["historical_information_cutoff"] = (
        "prior observations only"
    )
    record_rows.append(record)

audit = pd.DataFrame(audit_rows)
audit.to_csv(
    OUT / "phase25b_model_audit.csv",
    index=False,
)

if record_rows:
    record_level = pd.concat(
        record_rows,
        ignore_index=True,
    )
    record_level.to_csv(
        OUT / "phase25b_record_level_holdout_2025.csv",
        index=False,
    )
else:
    record_level = pd.DataFrame()

coverage = [
    ("QB", "passing_attempts"),
    ("QB", "passing_completions"),
    ("QB", "passing_yards"),
    ("QB", "passing_tds"),
    ("QB", "passing_interceptions"),
    ("QB", "rushing_attempts"),
    ("QB", "rushing_yards"),
    ("QB", "rushing_tds"),
    ("RB", "rushing_attempts"),
    ("RB", "rushing_yards"),
    ("RB", "rushing_tds"),
    ("RB", "targets"),
    ("RB", "receptions"),
    ("RB", "receiving_yards"),
    ("RB", "receiving_tds"),
    ("WR", "targets"),
    ("WR", "receptions"),
    ("WR", "receiving_yards"),
    ("WR", "receiving_tds"),
    ("WR", "rushing_attempts"),
    ("WR", "rushing_yards"),
    ("TE", "targets"),
    ("TE", "receptions"),
    ("TE", "receiving_yards"),
    ("TE", "receiving_tds"),
]

implemented = set(
    audit[["position", "target"]].itertuples(
        index=False,
        name=None,
    )
) if not audit.empty else set()

coverage_rows = []
for position, target in coverage:
    status = (
        "implemented"
        if (position, target) in implemented
        else "unsupported_or_missing_mapping"
    )
    coverage_rows.append({
        "position": position,
        "target": target,
        "status": status,
    })

coverage_frame = pd.DataFrame(
    coverage_rows
)
coverage_frame.to_csv(
    OUT / "phase25b_25_target_coverage.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "model_artifacts_audited":
        len(stored),
    "models_loadable":
        int(
            audit[
                "artifact_status"
            ].eq("loadable").sum()
        )
        if "artifact_status" in audit
        else 0,
    "retained_independently_validated":
        int(
            audit[
                "classification"
            ].eq(
                "retained_independently_validated"
            ).sum()
        )
        if "classification" in audit
        else 0,
    "retained_baseline_only":
        int(
            audit[
                "classification"
            ].eq(
                "retained_baseline_only"
            ).sum()
        )
        if "classification" in audit
        else 0,
    "record_level_holdout_records":
        len(record_level),
    "unique_holdout_players":
        int(
            record_level["player_id"].nunique()
        )
        if not record_level.empty
        else 0,
    "unique_holdout_games":
        int(
            record_level["game_id"].nunique()
        )
        if not record_level.empty
        else 0,
    "planned_position_targets":
        25,
    "implemented_position_targets":
        int(
            coverage_frame[
                "status"
            ].eq("implemented").sum()
        ),
    "missing_position_targets":
        coverage_frame[
            coverage_frame["status"].ne("implemented")
        ][
            ["position", "target"]
        ].to_dict("records"),
    "output_directory":
        str(OUT),
}

(OUT / "phase25b_model_audit_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "models_loadable":
        report["models_loadable"],
    "record_level_holdout_records":
        report[
            "record_level_holdout_records"
        ],
    "missing_position_targets":
        report[
            "missing_position_targets"
        ],
}, indent=2))
