from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import numpy as np
import pandas as pd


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
            f"No directory with {filename}"
        )
    return directories[-1]


STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_evaluations" / "phase32_model_accuracy" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

audit_dir = latest_directory(
    ROOT
    / "research_evaluations"
    / "phase25b_model_audit",
    "phase25b_model_audit.csv",
)
audit = pd.read_csv(
    audit_dir
    / "phase25b_model_audit.csv"
)

record_dirs = latest_directory(
    ROOT
    / "research_evaluations"
    / "record_level_walkforward",
    "chronological_record_level_walkforward.csv",
)
records = pd.read_csv(
    record_dirs
    / "chronological_record_level_walkforward.csv"
)

summary = records.groupby(
    [
        "position",
        "statistical_target",
        "dataset_id",
    ],
).agg(
    evaluation_records=("observed", "size"),
    unique_players=("player_id", "nunique"),
    unique_games=("game_id", "nunique"),
).reset_index()

metric_rows = []
for key, group in records.groupby(
    [
        "position",
        "statistical_target",
        "dataset_id",
    ],
):
    prediction_error = (
        group["prediction_error"]
        .to_numpy()
    )
    baseline_error = (
        group["baseline_error"]
        .to_numpy()
    )
    metric_rows.append({
        "position": key[0],
        "statistical_target": key[1],
        "dataset_id": key[2],
        "mae": float(
            np.mean(
                np.abs(prediction_error)
            )
        ),
        "rmse": float(
            np.sqrt(
                np.mean(
                    prediction_error ** 2
                )
            )
        ),
        "median_absolute_error": float(
            np.median(
                np.abs(prediction_error)
            )
        ),
        "mean_signed_error": float(
            np.mean(prediction_error)
        ),
        "baseline_mae": float(
            np.mean(
                np.abs(baseline_error)
            )
        ),
        "missing_prediction_count":
            int(
                np.isnan(
                    group["model_prediction"]
                ).sum()
            ),
    })

metrics = summary.merge(
    pd.DataFrame(metric_rows),
    on=[
        "position",
        "statistical_target",
        "dataset_id",
    ],
    how="left",
    validate="one_to_one",
)

metrics.to_csv(
    OUT / "phase32_independent_model_accuracy.csv",
    index=False,
)

audit_summary = audit[
    [
        "dataset_id",
        "position",
        "target",
        "stored_holdout_mae",
        "reproduced_holdout_mae",
        "stored_mae_delta",
        "artifact_status",
        "classification",
        "artifact_sha256",
        "dataset_sha256",
    ]
].copy()
audit_summary.to_csv(
    OUT / "phase32_artifact_integrity.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "validation_tier":
        "chronological_research",
    "models_audited":
        len(audit),
    "models_loadable":
        int(
            audit[
                "artifact_status"
            ].eq("loadable").sum()
        ),
    "record_level_evaluation_records":
        len(records),
    "unique_evaluated_players":
        int(records["player_id"].nunique()),
    "unique_evaluated_games":
        int(records["game_id"].nunique()),
    "missing_prediction_count":
        int(
            records[
                "model_prediction"
            ].isna().sum()
        ),
    "independently_validated_models":
        int(
            audit[
                "classification"
            ].eq(
                "retained_independently_validated"
            ).sum()
        ),
    "baseline_only_models":
        int(
            audit[
                "classification"
            ].eq(
                "retained_baseline_only"
            ).sum()
        ),
    "output_directory":
        str(OUT),
}

(OUT / "phase32_model_accuracy_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "models_audited":
        report["models_audited"],
    "record_level_evaluation_records":
        report[
            "record_level_evaluation_records"
        ],
}, indent=2))
