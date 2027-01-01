from pathlib import Path
from datetime import datetime, timezone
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


directories = sorted(
    (
        ROOT
        / "research_evaluations"
        / "record_level_walkforward"
    ).glob("*")
)
directories = [
    path for path in directories
    if path.is_dir()
    and (
        path
        / "chronological_record_level_walkforward.csv"
    ).exists()
]
if not directories:
    raise RuntimeError(
        "No record-level walk-forward evaluation"
    )

SOURCE = directories[-1]

STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "formal_calibration" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

records = pd.read_csv(
    SOURCE
    / "chronological_record_level_walkforward.csv"
)

COUNT_TARGETS = {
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

calibration_rows = []

for (dataset_id, target), group in records.groupby(
    ["dataset_id", "statistical_target"],
):
    calibration = group[
        group["evaluation_season"].eq(2023)
    ].copy()
    if calibration.empty:
        continue

    residuals = (
        calibration["observed"].to_numpy()
        - calibration["model_prediction"].to_numpy()
    )
    half_width = float(
        np.quantile(
            np.abs(residuals),
            0.80,
        )
    )
    lower_quantile = -half_width
    upper_quantile = half_width

    for evaluation_season in (2024, 2025):
        evaluation = group[
            group["evaluation_season"].eq(
                evaluation_season
            )
        ].copy()
        if evaluation.empty:
            continue

        lower = (
            evaluation["model_prediction"]
            + lower_quantile
        )
        upper = (
            evaluation["model_prediction"]
            + upper_quantile
        )

        if target in COUNT_TARGETS:
            # An integer outcome lies inside [lower, upper] exactly when it
            # lies inside [ceil(lower), floor(upper)]. Rounding outward
            # (floor/ceil) widened the interval beyond the residual
            # quantile it was calibrated on and inflated coverage.
            lower = lower.map(
                lambda value:
                    max(0.0, float(np.ceil(value)))
            )
            upper = upper.map(
                lambda value:
                    float(np.floor(value))
            )

        covered = (
            evaluation["observed"].to_numpy()
            >= lower.to_numpy()
        ) & (
            evaluation["observed"].to_numpy()
            <= upper.to_numpy()
        )

        coverage = float(
            covered.mean()
        )
        width = float(
            (upper - lower).mean()
        )

        position = (
            evaluation["position"].iloc[0]
        )

        calibration_rows.append({
            "dataset_id": dataset_id,
            "position": position,
            "target": target,
            "calibration_season": 2023,
            "calibration_records":
                len(calibration),
            "evaluation_season":
                evaluation_season,
            "evaluation_records":
                len(evaluation),
            "empirical_80pct_coverage":
                coverage,
            "mean_interval_width":
                width,
            "residual_lower_quantile":
                lower_quantile,
            "residual_upper_quantile":
                upper_quantile,
            "calibration_status":
                "validated"
            if coverage >= 0.75
            and coverage <= 0.85
            else "not_well_calibrated",
            "prediction_authorized":
                False,
            "validation_tier":
                "chronological_research",
        })

calibration = pd.DataFrame(
    calibration_rows
)
calibration.to_csv(
    OUT / "formal_calibration_results.csv",
    index=False,
)

calibrated = int(
    calibration[
        "calibration_status"
    ].eq("validated").sum()
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "validation_tier":
        "chronological_research",
    "calibration_method":
        "Symmetric bounds: 80th percentile of absolute 2023 residuals "
        "(observed - model_prediction) applied as +/- half-width. "
        "Count targets use integer-support bounds "
        "[ceil(lower), floor(upper)], which are equivalent to the "
        "unrounded interval for integer outcomes.",
    "calibration_evaluation":
        "2024 and 2025 historical records, separate from the 2023 "
        "calibration sample but previously examined during model "
        "development and accuracy evaluation",
    "evaluation_independence":
        "separate_calibration_and_evaluation_samples; "
        "previously_examined_historical_evaluation_samples; "
        "NOT genuinely untouched independent observations; "
        "NO prospective observations",
    "calibration_result_rows":
        len(calibration),
    "model_season_evaluations_well_calibrated":
        calibrated,
    "evaluation_rows_not_used_to_set_interval_width":
        True,
    "previously_examined_evaluation_data":
        True,
    "genuinely_untouched_independent_observations":
        False,
    "prospective_observations":
        0,
    "strict_point_in_time_calibration":
        "UNAVAILABLE",
    "prediction_authorized":
        False,
    "output_directory":
        str(OUT),
}

(OUT / "formal_calibration_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "calibration_result_rows":
        len(calibration),
    "model_season_evaluations_well_calibrated":
        calibrated,
}, indent=2))
