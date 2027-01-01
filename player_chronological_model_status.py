from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[0]


def load_latest_chronological_models():
    base = (
        ROOT
        / "research_models"
        / "chronological_research"
    )
    directories = sorted(
        [
            path
            for path in base.glob("*")
            if path.is_dir()
            and (
                path
                / "chronological_model_results.csv"
            ).exists()
        ],
        key=lambda path: path.name,
    )
    if not directories:
        return pd.DataFrame()

    return pd.read_csv(
        directories[-1]
        / "chronological_model_results.csv"
    )


def load_latest_record_level_summary():
    base = (
        ROOT
        / "research_evaluations"
        / "record_level_walkforward"
    )
    directories = sorted(
        [
            path
            for path in base.glob("*")
            if path.is_dir()
            and (
                path
                / "chronological_record_level_summary.csv"
            ).exists()
        ],
        key=lambda path: path.name,
    )
    if not directories:
        return pd.DataFrame()
    return pd.read_csv(
        directories[-1]
        / "chronological_record_level_summary.csv"
    )


def load_latest_calibration_results():
    base = (
        ROOT
        / "research_models"
        / "formal_calibration"
    )
    directories = sorted(
        [
            path
            for path in base.glob("*")
            if path.is_dir()
            and (
                path
                / "formal_calibration_results.csv"
            ).exists()
        ],
        key=lambda path: path.name,
    )
    if not directories:
        return pd.DataFrame()
    return pd.read_csv(
        directories[-1]
        / "formal_calibration_results.csv"
    )


def render_chronological_model_status():
    st.subheader(
        "Chronological research models"
    )

    models = load_latest_chronological_models()

    if models.empty:
        st.info(
            "No chronological research model "
            "artifacts are available."
        )
        return

    st.caption(
        "Chronological research is distinct from "
        "authenticated strict point-in-time "
        "research."
    )

    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Research models",
        len(models),
    )
    c2.metric(
        "Strict point-in-time approved",
        int(
            models[
                "strict_point_in_time_eligible"
            ].fillna(False).sum()
        ),
    )
    c3.metric(
        "Prediction authorization",
        "Disabled",
    )

    visible = models[
        [
            "position",
            "target",
            "model_family",
            "development_period",
            "validation_period",
            "final_holdout_period",
            "holdout_records",
            "holdout_mae",
            "holdout_rmse",
            "holdout_mean_bias",
            "baseline_holdout_mae",
            "interval_coverage_80pct_proxy",
            "strict_point_in_time_eligible",
            "prediction_authorized",
        ]
    ].copy()

    visible.rename(
        columns={
            "target": "Statistical target",
            "position": "Position",
            "model_family": "Model family",
            "holdout_mae": "Holdout MAE",
            "holdout_rmse": "Holdout RMSE",
            "holdout_mean_bias": "Holdout bias",
            "baseline_holdout_mae":
                "Baseline holdout MAE",
        },
        inplace=True,
    )

    st.dataframe(
        visible,
        hide_index=True,
        width="stretch",
        alt="Chronological research model evaluation status",
    )

    record_summary = load_latest_record_level_summary()
    if not record_summary.empty:
        st.subheader(
            "Record-level walk-forward evaluation"
        )
        st.caption(
            "Individual player-game estimates are chronological "
            "research artifacts, not operational forecasts."
        )
        st.dataframe(
            record_summary[
                [
                    "position",
                    "statistical_target",
                    "evaluation_season",
                    "evaluation_records",
                    "unique_players",
                    "unique_games",
                    "mae",
                    "rmse",
                    "median_absolute_error",
                    "mean_signed_error",
                    "baseline_mae",
                ]
            ],
            hide_index=True,
            width="stretch",
            alt="Record-level chronological walk-forward evaluation",
        )

    calibration = load_latest_calibration_results()
    if not calibration.empty:
        st.subheader(
            "Residual calibration status"
        )
        st.caption(
            "Residual bounds are calibrated for chronological "
            "research only and are not strict point-in-time "
            "prediction intervals."
        )
        st.dataframe(
            calibration[
                [
                    "position",
                    "target",
                    "calibration_season",
                    "calibration_records",
                    "evaluation_season",
                    "evaluation_records",
                    "empirical_80pct_coverage",
                    "mean_interval_width",
                    "calibration_status",
                ]
            ],
            hide_index=True,
            width="stretch",
            alt="Chronological residual calibration results",
        )
