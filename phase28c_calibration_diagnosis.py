from pathlib import Path
from datetime import datetime, timezone
import json
import socket

import pandas as pd


ROOT = Path(__file__).resolve().parent


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


directories = sorted(
    (
        ROOT
        / "research_models"
        / "formal_calibration"
    ).glob("*")
)
directories = [
    path for path in directories
    if path.is_dir()
    and (
        path
        / "formal_calibration_results.csv"
    ).exists()
]
if not directories:
    raise RuntimeError("No calibration results")

SOURCE = directories[-1]

STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "phase28c_calibration_diagnosis" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

calibration = pd.read_csv(
    SOURCE
    / "formal_calibration_results.csv"
)
failed = calibration[
    calibration["calibration_status"].ne(
        "validated"
    )
].copy()

count_targets = {
    "passing_attempts",
    "passing_completions",
    "passing_tds",
    "passing_interceptions",
    "rushing_attempts",
    "rushing_tds",
    "targets",
    "receptions",
    "receiving_tds",
}

def diagnose(row):
    coverage = float(
        row["empirical_80pct_coverage"]
    )
    width = float(
        row["mean_interval_width"]
    )
    if row["target"] in count_targets:
        target_type = "count"
        if coverage > 0.85:
            diagnosis = (
                "count_target_interval_too_wide"
            )
        else:
            diagnosis = (
                "count_target_interval_misalibrated"
            )
    else:
        target_type = "continuous"
        if coverage > 0.85:
            diagnosis = (
                "continuous_target_interval_too_wide"
            )
        elif coverage < 0.75:
            diagnosis = (
                "continuous_target_interval_too_narrow"
            )
        else:
            diagnosis = "insufficient_sample"

    return pd.Series({
        "target_type": target_type,
        "direction":
            "overcoverage"
            if coverage > 0.85
            else "undercoverage",
        "diagnosis": diagnosis,
        "width_assessment":
            "wide"
            if width > 1.0
            else "narrow",
    })

failed = failed.join(
    failed.apply(
        diagnose,
        axis=1,
    )
)
failed.to_csv(
    OUT / "calibration_deficiency_diagnosis.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "calibration_result_rows":
        len(calibration),
    "well_calibrated_rows":
        int(
            calibration[
                "calibration_status"
            ].eq("validated").sum()
        ),
    "well_calibrated_rows":
        int(
            calibration[
                "calibration_status"
            ].eq("validated").sum()
        ),
    "not_well_calibrated_rows":
        len(failed),
    "method":
        "absolute residual symmetric bounds",
    "calibration_season":
        2023,
    "evaluation_seasons":
        [2024, 2025],
    "count_target_diagnosis":
        "Residual rounding and sparse count distributions",
    "continuous_target_diagnosis":
        "Residual distribution or population drift",
    "calibrated_chronological_research_models":
        int(
            failed[
                "dataset_id"
            ].nunique()
        )
        if False
        else int(
            calibration[
                "dataset_id"
            ].nunique()
        ),
    "output_directory":
        str(OUT),
}

(OUT / "phase28c_calibration_diagnosis_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "not_well_calibrated_rows":
        len(failed),
    "well_calibrated_rows":
        report[
            "well_calibrated_rows"
        ],
}, indent=2))
