from pathlib import Path
from datetime import datetime, timezone
import json

import pandas as pd


ROOT = Path(__file__).resolve().parent
STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "chronological_uncertainty" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

model_dirs = sorted(
    (ROOT / "research_models" / "chronological_research").glob("*")
)
model_dirs = [
    path for path in model_dirs
    if path.is_dir()
    and (path / "chronological_model_results.csv").exists()
]
if not model_dirs:
    raise RuntimeError("No chronological model results")

models = pd.read_csv(
    model_dirs[-1] / "chronological_model_results.csv"
)

walk_dirs = sorted(
    (
        ROOT
        / "research_evaluations"
        / "chronological_walkforward"
    ).glob("*")
)
walk_dirs = [
    path for path in walk_dirs
    if path.is_dir()
    and (
        path
        / "chronological_walkforward_results.csv"
    ).exists()
]
if not walk_dirs:
    raise RuntimeError("No chronological walk-forward results")

walk = pd.read_csv(
    walk_dirs[-1]
    / "chronological_walkforward_results.csv"
)

uncertainty = models[
    [
        "dataset_id",
        "validation_tier",
        "position",
        "target",
        "holdout_records",
        "interval_coverage_80pct_proxy",
        "mean_interval_width",
        "historical_authentication_status",
        "strict_point_in_time_eligible",
        "training_authorized",
        "prediction_authorized",
    ]
].copy()

uncertainty["uncertainty_method"] = (
    "validation_residual_quantile_proxy"
)
uncertainty["calibration_status"] = (
    "not_calibrated"
)
uncertainty["uncertainty_status"] = (
    "research_only"
)
uncertainty["interval_claim"] = (
    "Not a calibrated 80% prediction interval"
)

uncertainty.to_csv(
    OUT / "chronological_uncertainty_status.csv",
    index=False,
)

reliability = models[
    [
        "dataset_id",
        "validation_tier",
        "position",
        "target",
        "holdout_records",
        "holdout_mae",
        "holdout_rmse",
        "holdout_mean_bias",
        "baseline_holdout_mae",
        "interval_coverage_80pct_proxy",
        "mean_interval_width",
    ]
].copy()

reliability["reliability_status"] = (
    "chronological_research"
)
reliability["calibration_status"] = (
    "not_calibrated"
)
reliability["improvement_over_baseline"] = (
    reliability["holdout_mae"]
    < reliability["baseline_holdout_mae"]
)

reliability.to_csv(
    OUT / "chronological_reliability_status.csv",
    index=False,
)

walk.to_csv(
    OUT / "chronological_walkforward_summary.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "validation_tier":
        "chronological_research",
    "models_with_residual_uncertainty":
        len(uncertainty),
    "models_with_validated_calibration":
        0,
    "models_with_uncertainty_claim":
        0,
    "calibration_status":
        "NOT_CALIBRATED",
    "reliability_status":
        "CHRONOLOGICAL_RESEARCH_ONLY",
    "strict_point_in_time_uncertainty":
        "UNAVAILABLE",
    "prediction_authorized":
        False,
    "walkforward_result_rows":
        len(walk),
    "output_directory":
        str(OUT),
}

(OUT / "chronological_uncertainty_calibration_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "models_with_residual_uncertainty":
        len(uncertainty),
    "models_with_validated_calibration":
        0,
}, indent=2))
