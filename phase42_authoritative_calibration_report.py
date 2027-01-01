from pathlib import Path
from datetime import datetime, timezone
import json
import socket

import pandas as pd
import numpy as np


ROOT = Path(__file__).resolve().parent


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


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


STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "phase42_authoritative_calibration" / STAMP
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

calibration_summary = calibration[
    [
        "dataset_id",
        "position",
        "target",
        "evaluation_season",
        "evaluation_records",
        "empirical_80pct_coverage",
        "mean_interval_width",
        "calibration_status",
    ]
].copy()
calibration_summary.to_csv(
    OUT / "authoritative_calibration_summary.csv",
    index=False,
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
ORIGINAL_DIR = (
    ROOT
    / "research_models"
    / "formal_calibration"
    / "20261217_233722_818592"
)
LOWER_BOUND = 0.75
UPPER_BOUND = 0.85

walkforward_dir = latest_directory(
    ROOT
    / "research_evaluations"
    / "record_level_walkforward",
    "chronological_record_level_walkforward.csv",
)
records = pd.read_csv(
    walkforward_dir
    / "chronological_record_level_walkforward.csv"
)
original = pd.read_csv(
    ORIGINAL_DIR
    / "formal_calibration_results.csv"
)
audit_lookup = audit.set_index("dataset_id")


def band(value):
    if value < LOWER_BOUND:
        return "below_acceptance_band"
    if value > UPPER_BOUND:
        return "above_acceptance_band"
    return "within_acceptance_band"


def interval_coverage(frame, half_width, count_target, outward):
    prediction = frame["model_prediction"].to_numpy()
    observed = frame["observed"].to_numpy()
    lower = prediction - half_width
    upper = prediction + half_width
    if count_target and outward:
        lower = np.maximum(0.0, np.floor(lower))
        upper = np.ceil(upper)
    elif count_target:
        lower = np.maximum(0.0, np.ceil(lower))
        upper = np.floor(upper)
    covered = (observed >= lower) & (observed <= upper)
    return float(covered.mean()), float((upper - lower).mean())


reproduction_rows = []
for (dataset_id, target), group in records.groupby(
    ["dataset_id", "statistical_target"],
):
    calibration_sample = group[group["evaluation_season"].eq(2023)]
    if calibration_sample.empty:
        continue
    half_width = float(
        np.quantile(
            np.abs(
                calibration_sample["observed"]
                - calibration_sample["model_prediction"]
            ),
            0.80,
        )
    )
    count_target = target in COUNT_TARGETS
    for season in (2024, 2025):
        sample = group[group["evaluation_season"].eq(season)]
        if sample.empty:
            continue
        corrected, width = interval_coverage(
            sample, half_width, count_target, False,
        )
        as_implemented, _ = interval_coverage(
            sample, half_width, count_target, True,
        )
        stored = calibration[
            calibration["dataset_id"].eq(dataset_id)
            & calibration["evaluation_season"].eq(season)
        ].iloc[0]
        previous = original[
            original["dataset_id"].eq(dataset_id)
            & original["evaluation_season"].eq(season)
        ].iloc[0]
        issues = []
        if count_target and band(as_implemented) != band(corrected):
            issues.append(
                "original outward integer rounding widened the interval "
                "beyond the calibrated residual quantile; corrected"
            )
        if count_target and band(as_implemented) == band(corrected):
            issues.append(
                "original outward integer rounding present; "
                "classification unchanged"
            )
        reproduction_rows.append({
            "dataset_id": dataset_id,
            "position": sample["position"].iloc[0],
            "target": target,
            "model_identifier": (
                f"{audit_lookup.loc[dataset_id, 'model_family']}:"
                f"{audit_lookup.loc[dataset_id, 'artifact_sha256'][:12]}"
            ),
            "calibration_season": 2023,
            "calibration_records": len(calibration_sample),
            "evaluation_season": season,
            "evaluation_records": len(sample),
            "nominal_coverage": 0.80,
            "half_width": half_width,
            "empirical_coverage_corrected": corrected,
            "empirical_coverage_original_as_implemented": as_implemented,
            "mean_interval_width_corrected": width,
            "acceptance_classification_corrected": band(corrected),
            "acceptance_classification_original": band(as_implemented),
            "duplicate_observations": int(
                sample.duplicated(["game_id", "player_id"]).sum()
            ),
            "missing_values": int(
                sample[["observed", "model_prediction"]]
                .isna().sum().sum()
            ),
            "reproduces_corrected_artifact": bool(
                abs(corrected - stored["empirical_80pct_coverage"]) < 1e-12
                and abs(width - stored["mean_interval_width"]) < 1e-9
            ),
            "reproduces_original_artifact": bool(
                abs(
                    as_implemented
                    - previous["empirical_80pct_coverage"]
                ) < 1e-12
            ),
            "methodology": (
                "symmetric +/- 80th percentile of absolute 2023 residuals"
            ),
            "evaluation_independence_classification": (
                "separate_sample_previously_examined_not_untouched"
            ),
            "verified_implementation_issues": "; ".join(issues) or "none",
            "remaining_statistical_limitations": (
                "single calibration season; pooled across players; "
                "evaluation seasons previously examined; "
                "no prospective data"
            ),
        })

reproduction = pd.DataFrame(reproduction_rows)
reproduction.to_csv(
    OUT / "calibration_reproduction_by_evaluation.csv",
    index=False,
)
original_bands = reproduction[
    "acceptance_classification_original"
].value_counts()
corrected_bands = reproduction[
    "acceptance_classification_corrected"
].value_counts()

passing = int(
    calibration[
        "calibration_status"
    ].eq("validated").sum()
)
not_passing = int(
    calibration[
        "calibration_status"
    ].ne("validated").sum()
)

retained_validated = int(
    audit[
        "classification"
    ].eq(
        "retained_independently_validated"
    ).sum()
)
retained_baseline = int(
    audit[
        "classification"
    ].eq(
        "retained_baseline_only"
    ).sum()
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "models_audited":
        len(audit),
    "models_loadable":
        int(
            audit[
                "artifact_status"
            ].eq("loadable").sum()
        ),
    "models_retained_independently_validated":
        retained_validated,
    "models_retained_baseline_only":
        retained_baseline,
    "calibration_model_season_evaluations":
        len(calibration),
    "calibration_evaluations_meeting_criteria":
        passing,
    "calibration_evaluations_outside_criteria":
        not_passing,
    "models_with_validated_calibration":
        0,
    "strict_point_in_time_calibration":
        "UNAVAILABLE",
    "authoritative_calibration_artifact":
        str(
            calibration_dir
            / "formal_calibration_results.csv"
        ),
    "conflicting_previous_counts":
        "19/50 and 38/50 were superseded by "
        "independent absolute-residual recalculation",
    "original_as_implemented_band_counts": {
        key: int(original_bands.get(key, 0))
        for key in (
            "below_acceptance_band",
            "within_acceptance_band",
            "above_acceptance_band",
        )
    },
    "corrected_band_counts": {
        key: int(corrected_bands.get(key, 0))
        for key in (
            "below_acceptance_band",
            "within_acceptance_band",
            "above_acceptance_band",
        )
    },
    "reproduction_matches_corrected_artifact":
        int(reproduction["reproduces_corrected_artifact"].sum()),
    "reproduction_matches_original_artifact":
        int(reproduction["reproduces_original_artifact"].sum()),
    "duplicate_observations_total":
        int(reproduction["duplicate_observations"].sum()),
    "missing_values_total":
        int(reproduction["missing_values"].sum()),
    "calibration_method_description":
        "Symmetric 80th percentile of absolute 2023 residuals "
        "(not 10/90 quantile bounds)",
    "evaluation_independence":
        "Separate calibration (2023) and evaluation (2024, 2025) samples; "
        "evaluation data previously examined; not genuinely untouched "
        "independent observations; zero prospective observations",
    "verified_implementation_defects": [
        "Count-target intervals were rounded outward (floor/ceil) after the "
        "half-width was calibrated on unrounded residuals, widening the "
        "evaluated interval; corrected to integer-support bounds "
        "[ceil, floor] in phase28b_formal_calibration.py",
        "Report described the method as 2023 residual 10/90 quantile "
        "bounds although the implementation uses the absolute-residual "
        "80th percentile",
        "Report described 2024/2025 as independent observations although "
        "they were previously examined",
    ],
    "calibration_by_evaluation_artifact":
        str(OUT / "calibration_reproduction_by_evaluation.csv"),
    "original_artifact_preserved":
        str(ORIGINAL_DIR / "formal_calibration_results.csv"),
    "output_directory":
        str(OUT),
}

(OUT / "phase42_authoritative_calibration_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "calibration_model_season_evaluations":
        len(calibration),
    "meeting_criteria":
        passing,
    "outside_criteria":
        not_passing,
}, indent=2))
