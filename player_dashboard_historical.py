"""Read-only display of stored historical research estimates.

Every value shown is read from the archived record-level walk-forward
evaluation. Nothing is generated, no model is loaded, and no operational
prediction is produced. Estimates are retrospective research records, not
predictions made before the game.
"""

from functools import lru_cache
from pathlib import Path

import pandas as pd
import streamlit as st

from player_dashboard_config import TARGET_LABELS

VERSION = "1.0.0"

ROOT = Path(__file__).resolve().parent

WALKFORWARD_FILE = "chronological_record_level_walkforward.csv"
AUDIT_FILE = "phase25b_model_audit.csv"
CALIBRATION_FILE = "calibration_reproduction_by_evaluation.csv"

WALKFORWARD_BASE = ROOT / "research_evaluations" / "record_level_walkforward"
AUDIT_BASE = ROOT / "research_evaluations" / "phase25b_model_audit"
CALIBRATION_BASE = ROOT / "research_models" / "phase42_authoritative_calibration"

RECORD_COLUMNS = (
    "season",
    "game_id",
    "player_id",
    "position",
    "statistical_target",
    "observed",
    "model_prediction",
    "baseline_prediction",
    "dataset_id",
    "dataset_fingerprint",
    "validation_tier",
    "evaluation_season",
    "historical_information_cutoff",
)

CALIBRATION_SEASON = 2023

RESEARCH_DISCLAIMER = (
    "Historical research estimate, not a prediction. "
    "These values were produced retrospectively for research "
    "evaluation, are not authenticated pregame information, and "
    "operational use is not authorized."
)

LIMITATIONS = (
    "Retrospective estimate; the source stack cannot authenticate what "
    "was published before kickoff.",
    "Evaluation seasons 2023-2025 were examined during model development "
    "and are not untouched independent observations.",
    "No prospective observations exist.",
)


def _latest_directory(base, filename):

    candidates = sorted(
        (
            path
            for path in Path(base).glob("*")
            if path.is_dir() and (path / filename).exists()
        ),
        key=lambda path: path.name,
    )

    return candidates[-1] if candidates else None


@lru_cache(maxsize=None)
def load_historical_records(base=WALKFORWARD_BASE):

    directory = _latest_directory(base, WALKFORWARD_FILE)

    if directory is None:

        return None

    return pd.read_csv(
        directory / WALKFORWARD_FILE,
        usecols=list(RECORD_COLUMNS),
    )


@lru_cache(maxsize=None)
def load_model_audit(base=AUDIT_BASE):

    directory = _latest_directory(base, AUDIT_FILE)

    if directory is None:

        return None

    return pd.read_csv(directory / AUDIT_FILE)


@lru_cache(maxsize=None)
def load_calibration_rows(base=CALIBRATION_BASE):

    directory = _latest_directory(base, CALIBRATION_FILE)

    if directory is None:

        return None

    return pd.read_csv(directory / CALIBRATION_FILE)


def find_historical_record(records, game_id, player_id, target):
    """Return the one stored record for this exact game, player and target."""

    if records is None:

        return None

    matches = records[
        (records["game_id"] == game_id)
        & (records["player_id"] == player_id)
        & (records["statistical_target"] == target)
    ]

    if matches.empty:

        return None

    if len(matches) > 1:

        raise ValueError(
            "Multiple stored historical records match this selection"
        )

    return matches.iloc[0]


def get_player_target_history(records, player_id, target):

    if records is None:

        return pd.DataFrame()

    history = records[
        (records["player_id"] == player_id)
        & (records["statistical_target"] == target)
    ].sort_values("game_id")

    return history.reset_index(drop=True)


def get_model_summary(audit, dataset_id):

    if audit is None:

        return None

    rows = audit[audit["dataset_id"] == dataset_id]

    if rows.empty:

        return None

    return rows.iloc[0]


def get_calibration_row(calibration, dataset_id, evaluation_season):

    if calibration is None:

        return None

    rows = calibration[
        (calibration["dataset_id"] == dataset_id)
        & (calibration["evaluation_season"] == evaluation_season)
    ]

    if rows.empty:

        return None

    return rows.iloc[0]


def describe_retention(summary):
    """State only what the recorded holdout MAE comparison supports."""

    if summary is None:

        return "Model audit record unavailable."

    model_mae = float(summary["reproduced_holdout_mae"])
    baseline_mae = float(summary["reproduced_baseline_mae"])
    comparison = (
        f"holdout MAE {model_mae:.3f} vs baseline MAE {baseline_mae:.3f}"
    )

    if summary["classification"] == "retained_independently_validated":

        return f"Retained: model beat its baseline ({comparison})."

    if summary["classification"] == "retained_baseline_only":

        return (
            "Baseline-only: recorded evidence does not show the model "
            f"outperforming its baseline ({comparison})."
        )

    return f"{summary['classification']} ({comparison})."


def build_historical_estimate(record, summary=None, calibration_row=None):

    estimate = float(record["model_prediction"])
    observed = float(record["observed"])
    baseline = float(record["baseline_prediction"])

    result = {
        "estimate": estimate,
        "observed": observed,
        "signed_error": observed - estimate,
        "absolute_error": abs(observed - estimate),
        "baseline_estimate": baseline,
        "baseline_absolute_error": abs(observed - baseline),
        "dataset_id": record["dataset_id"],
        "dataset_fingerprint": record["dataset_fingerprint"],
        "validation_tier": record["validation_tier"],
        "evaluation_season": int(record["evaluation_season"]),
        "information_cutoff": record["historical_information_cutoff"],
        "model_family": None,
        "model_artifact_sha256": None,
        "retention": describe_retention(summary),
        "calibration": None,
        "interval_lower": None,
        "interval_upper": None,
    }

    if summary is not None:

        result["model_family"] = summary["model_family"]
        result["model_artifact_sha256"] = summary["artifact_sha256"]

    if calibration_row is not None:

        half_width = float(calibration_row["half_width"])
        result["interval_lower"] = max(0.0, estimate - half_width)
        result["interval_upper"] = estimate + half_width
        result["calibration"] = {
            "nominal": float(calibration_row["nominal_coverage"]),
            "empirical": float(
                calibration_row["empirical_coverage_corrected"]
            ),
            "classification": calibration_row[
                "acceptance_classification_corrected"
            ],
        }

    return result


def _unavailable_reason(records, season):

    if records is None:

        return "The stored historical evaluation archive was not found."

    seasons = sorted(records["evaluation_season"].unique())

    if int(season) not in seasons:

        return (
            "Stored historical estimates exist only for seasons "
            f"{seasons[0]}-{seasons[-1]}."
        )

    return (
        "No stored record exists for this player, game and target "
        "(the player may not have been evaluated for this outcome)."
    )


def render_historical_estimate(season, game, player, target):

    records = load_historical_records()

    label = TARGET_LABELS.get(target, target)

    st.subheader(label)

    st.warning(RESEARCH_DISCLAIMER)

    record = find_historical_record(
        records,
        game["game_id"],
        player["player_id"],
        target,
    )

    if record is None:

        st.info(
            "Historical estimate unavailable. "
            + _unavailable_reason(records, season)
        )

        return None

    summary = get_model_summary(load_model_audit(), record["dataset_id"])

    calibration_row = get_calibration_row(
        load_calibration_rows(),
        record["dataset_id"],
        int(record["evaluation_season"]),
    )

    result = build_historical_estimate(record, summary, calibration_row)

    columns = st.columns(4)

    columns[0].metric(
        "Historical research estimate", f"{result['estimate']:.2f}"
    )
    columns[1].metric("Observed outcome", f"{result['observed']:.2f}")
    columns[2].metric(
        "Signed error (observed - estimate)",
        f"{result['signed_error']:+.2f}",
    )
    columns[3].metric(
        "Absolute error", f"{result['absolute_error']:.2f}"
    )

    columns = st.columns(2)

    columns[0].metric(
        "Baseline estimate", f"{result['baseline_estimate']:.2f}"
    )
    columns[1].metric(
        "Baseline absolute error",
        f"{result['baseline_absolute_error']:.2f}",
    )

    if result["calibration"] is not None:

        calibration = result["calibration"]

        st.caption(
            "Historical research interval "
            f"({calibration['nominal']:.0%} nominal): "
            f"{result['interval_lower']:.2f} to "
            f"{result['interval_upper']:.2f}. "
            "Historical coverage "
            f"{calibration['empirical']:.1%} "
            f"({calibration['classification'].replace('_', ' ')})."
        )

        if result["evaluation_season"] == CALIBRATION_SEASON:

            st.caption(
                "2023 is the calibration sample; interval coverage for "
                "this season is in-sample."
            )

    else:

        st.caption(
            "Historical calibration status unavailable for this record."
        )

    st.dataframe(
        [
            {"Field": "Model", "Value": result["model_family"] or "unavailable"},
            {
                "Field": "Model version (artifact SHA-256, first 12)",
                "Value": (
                    result["model_artifact_sha256"][:12]
                    if result["model_artifact_sha256"]
                    else "unavailable"
                ),
            },
            {"Field": "Dataset", "Value": result["dataset_id"]},
            {
                "Field": "Dataset fingerprint (first 12)",
                "Value": str(result["dataset_fingerprint"])[:12],
            },
            {"Field": "Validation tier", "Value": result["validation_tier"]},
            {
                "Field": "Evaluation season",
                "Value": str(result["evaluation_season"]),
            },
            {
                "Field": "Recorded information cutoff",
                "Value": f"{result['information_cutoff']} (not authenticated)",
            },
            {"Field": "Retention", "Value": result["retention"]},
        ],
        hide_index=True,
        width="stretch",
        alt="Stored historical estimate provenance",
    )

    st.caption(" ".join(LIMITATIONS))

    return result


def render_historical_distribution(position, player, target):

    records = load_historical_records()

    history = get_player_target_history(
        records, player["player_id"], target
    )

    st.subheader("Historical observed versus estimated")

    if history.empty:

        st.info(
            "Historical estimate unavailable: no stored records exist for "
            "this player and target."
        )

    else:

        seasons = sorted(history["evaluation_season"].unique())

        st.caption(
            f"{len(history)} stored records, evaluation seasons "
            f"{seasons[0]}-{seasons[-1]}. This population contains only "
            "games with a stored historical record."
        )

        frame = history.set_index("game_id")[
            ["observed", "model_prediction", "baseline_prediction"]
        ].rename(
            columns={
                "observed": "Observed",
                "model_prediction": "Historical estimate",
                "baseline_prediction": "Baseline estimate",
            }
        )

        st.line_chart(frame)

        st.caption("Historical signed error (observed - estimate)")

        st.bar_chart(
            (history["observed"] - history["model_prediction"])
            .rename("Signed error")
            .set_axis(history["game_id"])
        )

    summary = None
    audit = load_model_audit()

    if audit is not None:

        matches = audit[
            (audit["position"] == position) & (audit["target"] == target)
        ]

        if not matches.empty:

            summary = matches.iloc[0]

    st.subheader("Model accuracy and calibration summary")

    if summary is None:

        st.info("Model accuracy summary unavailable for this selection.")

        return

    st.caption(describe_retention(summary))

    calibration = load_calibration_rows()

    rows = []

    if calibration is not None:

        rows = calibration[
            calibration["dataset_id"] == summary["dataset_id"]
        ]

    table = [
        {
            "Evaluation season": int(row["evaluation_season"]),
            "Records": int(row["evaluation_records"]),
            "Nominal coverage": f"{row['nominal_coverage']:.0%}",
            "Empirical coverage": f"{row['empirical_coverage_corrected']:.1%}",
            "Classification": row[
                "acceptance_classification_corrected"
            ].replace("_", " "),
            "Independence": "previously examined, not untouched",
        }
        for _, row in (
            rows.iterrows() if len(rows) else iter(())
        )
    ]

    if table:

        st.dataframe(table, hide_index=True, width="stretch")

    else:

        st.info("Historical calibration summary unavailable.")
