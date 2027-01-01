"""Data source, freshness, availability, and validation views."""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from data_freshness import (
    FRESHNESS_CRITERIA,
    get_dataset_freshness,
    refresh_dataset_freshness,
)
from database import DB_PATH, database_status
from database import get_dataset_availability
from dataset_registry import (
    build_advanced_metric_availability,
    refresh_dataset_registry,
)
from validate_data import validate_data

BASE_DIR = Path(__file__).resolve().parent
REPORT_DIR = BASE_DIR / "reports"
LATEST_REPORT = REPORT_DIR / "latest_validation.json"
QUARANTINE_DIR = BASE_DIR / "data" / "quarantine"
QUALITY_SECTIONS = [
    "Data Sources",
    "Freshness",
    "Availability",
    "Validation",
    "Database Status",
]


def load_validation_report() -> dict | None:
    """Load the latest validation report when one has been recorded."""

    if not LATEST_REPORT.exists():
        return None
    return json.loads(LATEST_REPORT.read_text(encoding="utf-8"))


def _render_data_sources(dataset_registry: pd.DataFrame) -> None:
    st.dataframe(
        dataset_registry,
        hide_index=True,
        alt=(
            "Source providers, licenses, attribution, retrieval time, "
            "workflow status, and known limitations"
        ),
    )
    st.caption(
        "FTN charting data and post-2022 FTN participation are excluded. "
        "Unverified source terms and timestamps remain explicitly identified."
    )
    csv_column, json_column = st.columns(2)
    with csv_column:
        st.download_button(
            "Download source registry CSV",
            data=dataset_registry.to_csv(index=False),
            file_name="dataset_availability.csv",
            mime="text/csv",
            key="quality_sources_csv",
        )
    with json_column:
        st.download_button(
            "Download source registry JSON",
            data=dataset_registry.to_json(
                orient="records",
                indent=2,
                date_format="iso",
            ),
            file_name="dataset_availability.json",
            mime="application/json",
            key="quality_sources_json",
        )


def _render_availability(dataset_registry: pd.DataFrame) -> None:
    metric_availability = pd.DataFrame(
        build_advanced_metric_availability(
            dataset_registry.to_dict(orient="records")
        )
    )
    st.dataframe(
        metric_availability,
        hide_index=True,
        alt=(
            "Advanced metric coverage, source fields, licensing, "
            "freshness, and missing-data limitations"
        ),
    )
    csv_column, json_column = st.columns(2)
    with csv_column:
        st.download_button(
            "Download availability matrix CSV",
            data=metric_availability.to_csv(index=False),
            file_name="advanced_statistics_availability.csv",
            mime="text/csv",
            key="quality_availability_csv",
        )
    with json_column:
        st.download_button(
            "Download availability matrix JSON",
            data=metric_availability.to_json(
                orient="records",
                indent=2,
            ),
            file_name="advanced_statistics_availability.json",
            mime="application/json",
            key="quality_availability_json",
        )


def _render_freshness() -> None:
    if st.button(
        "Refresh source status",
        key="refresh_source_status",
    ):
        try:
            refresh_dataset_freshness()
            st.rerun()
        except Exception as error:
            st.error(f"Unable to verify source status: {error}")

    freshness = get_dataset_freshness()
    if not freshness:
        st.warning("No source freshness metadata is available.")
        return

    freshness_frame = pd.DataFrame(freshness)
    classification_map = {
        "current": "CONFIRMED",
        "delayed": "STALE",
        "stale": "STALE",
        "unavailable": "MISSING",
        "unverified": "MISSING",
    }
    freshness_frame["research_classification"] = (
        freshness_frame["classification"]
        .map(classification_map)
        .fillna("MISSING")
    )
    st.dataframe(
        freshness_frame,
        hide_index=True,
        alt="Source retrieval timestamps and upstream workflow freshness",
    )
    st.caption(
        "Upstream workflow: "
        "https://github.com/nflverse/nflverse-data/actions"
    )
    st.caption(
        " | ".join(
            f"{name}: {description}"
            for name, description in FRESHNESS_CRITERIA.items()
        )
    )


def _render_validation(report: dict | None) -> None:
    if st.button(
        "Run data validation",
        type="primary",
        key="run_data_validation",
    ):
        try:
            with st.spinner("Running database validation..."):
                validate_data()
            st.rerun()
        except Exception as error:
            st.error(f"Validation could not run: {error}")
            return

    if report is None:
        st.warning("No validation report is available.")
        return

    st.caption(f"Last validation: {report['timestamp']}")
    total = report["total_checks"]
    passed = report["passed"]
    warnings = report["warnings"]
    failed = report["failed"]
    metric_columns = st.columns(4)
    metric_columns[0].metric("Checks", total)
    metric_columns[1].metric("Passed", passed)
    metric_columns[2].metric("Warnings", warnings)
    metric_columns[3].metric("Failed", failed)

    if failed:
        st.error("Data integrity failures detected. Review the findings.")
    elif warnings:
        st.warning("Validation completed with warnings.")
    else:
        st.success("All configured validation checks passed.")
    st.progress(passed / total if total else 0)

    validation_view = st.segmented_control(
        "Validation detail",
        ["Findings", "Coverage", "Quarantine", "Report history"],
        default="Findings",
        key="quality_validation_detail",
        persist_state="session",
    )

    if validation_view == "Findings":
        results = pd.DataFrame(report["results"])
        if "classification" not in results.columns:
            results["classification"] = results["status"].map({
                "PASS": "CONFIRMED",
                "WARN": "MISSING",
                "FAIL": "CONFLICTED",
            }).fillna("MISSING")
        classifications = [
            "CONFIRMED",
            "ESTIMATED",
            "MISSING",
            "STALE",
            "CONFLICTED",
        ]
        selected = st.multiselect(
            "Data-quality classification",
            classifications,
            default=classifications,
            key="quality_classification_filter",
        )
        st.dataframe(
            results[results["classification"].isin(selected)],
            hide_index=True,
            alt="Validation findings grouped by data-quality classification",
        )
        chart_data = pd.DataFrame({
            "Status": ["Passed", "Warnings", "Failed"],
            "Checks": [passed, warnings, failed],
        })
        figure = px.pie(
            chart_data,
            names="Status",
            values="Checks",
            hole=0.65,
            color="Status",
            color_discrete_map={
                "Passed": "#22C55E",
                "Warnings": "#EAB308",
                "Failed": "#EF4444",
            },
            template="plotly_dark",
        )
        figure.update_layout(
            paper_bgcolor="#0B1120",
            plot_bgcolor="#0B1120",
            height=360,
        )
        st.plotly_chart(
            figure,
            width="stretch",
            alt="Share of validation checks that passed, warned, or failed",
        )
    elif validation_view == "Coverage":
        coverage = pd.DataFrame(report["season_coverage"])
        st.dataframe(
            coverage,
            hide_index=True,
            alt="Completed team-statistics game coverage by season",
        )
        players = pd.DataFrame(report["player_coverage"])
        st.dataframe(
            players,
            hide_index=True,
            alt="Player-statistics records by season",
        )
    elif validation_view == "Quarantine":
        files = sorted(QUARANTINE_DIR.glob("*.parquet"))
        st.metric("Quarantine files", len(files))
        if not files:
            st.info("No quarantine files are present.")
            return
        selected_file = st.selectbox(
            "Quarantine file",
            files,
            format_func=lambda file: file.name,
            key="quality_quarantine_file",
        )
        try:
            quarantined = pd.read_parquet(selected_file)
            st.dataframe(
                quarantined,
                hide_index=True,
                alt="Quarantined records and validation reasons",
            )
            st.download_button(
                "Download quarantine CSV",
                data=quarantined.to_csv(index=False),
                file_name=f"{selected_file.stem}.csv",
                mime="text/csv",
                key="quality_quarantine_csv",
            )
        except Exception as error:
            st.error(f"Unable to read quarantine file: {error}")
    else:
        history = sorted(
            REPORT_DIR.glob("validation_*.json"),
            reverse=True,
        )
        records = []
        for file in history:
            try:
                data = json.loads(file.read_text(encoding="utf-8"))
                records.append({
                    "timestamp": data["timestamp"],
                    "passed": data["passed"],
                    "warnings": data["warnings"],
                    "failed": data["failed"],
                })
            except (OSError, KeyError, json.JSONDecodeError) as error:
                st.warning(f"Unable to read {file.name}: {error}")
        st.dataframe(
            pd.DataFrame(records),
            hide_index=True,
            alt="Historical validation report results",
        )
        st.download_button(
            "Download latest validation report",
            data=json.dumps(report, indent=2),
            file_name="validation_report.json",
            mime="application/json",
            key="quality_latest_report_json",
        )


def _render_database_status(report: dict | None) -> None:
    status = database_status()
    record_count = (
        int(status["row_count"].sum())
        if not status.empty and "row_count" in status.columns
        else 0
    )
    size_text = (
        f"{DB_PATH.stat().st_size / 1024**2:.2f} MB"
        if DB_PATH.exists()
        else "Unavailable"
    )
    left, right = st.columns(2)
    left.metric("Database records", f"{record_count:,}")
    right.metric("Database size", size_text)
    st.dataframe(
        status,
        hide_index=True,
        alt="DuckDB tables, record counts, and local update timestamps",
    )
    if report is not None:
        st.caption(
            f"Last validation: {report['timestamp']} · "
            "Registry timestamps represent local updates, not upstream freshness."
        )


def render_quality_dashboard() -> None:
    """Render the five focused sections of the Data Quality destination."""

    try:
        dataset_registry = get_dataset_availability()
    except Exception as error:
        st.error(f"Dataset source registry could not load: {error}")
        return

    section = st.segmented_control(
        "Data quality section",
        QUALITY_SECTIONS,
        default="Data Sources",
        key="quality_section",
        persist_state="session",
    )

    if section == "Data Sources":
        _render_data_sources(dataset_registry)
    elif section == "Freshness":
        _render_freshness()
    elif section == "Availability":
        _render_availability(dataset_registry)
    elif section == "Validation":
        try:
            report = load_validation_report()
        except (OSError, json.JSONDecodeError) as error:
            st.error(f"Validation report could not be read: {error}")
            return
        _render_validation(report)
    else:
        report = load_validation_report()
        _render_database_status(report)
