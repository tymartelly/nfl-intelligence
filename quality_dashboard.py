
import json
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

from validate_data import validate_data
from data_freshness import (
    FRESHNESS_CRITERIA,
    get_dataset_freshness,
    refresh_dataset_freshness,
)

BASE_DIR = Path(__file__).resolve().parent

REPORT_DIR = BASE_DIR / "reports"

LATEST_REPORT = REPORT_DIR / "latest_validation.json"

QUARANTINE_DIR = BASE_DIR / "data" / "quarantine"


def load_validation_report():

    if not LATEST_REPORT.exists():
        return None

    return json.loads(
        LATEST_REPORT.read_text(encoding="utf-8")
    )


def render_quality_dashboard():

    st.title("Data Quality Center")

    st.caption(
        "Database Integrity, Validation & Monitoring"
    )

    if st.button(
        "Run Data Validation",
        type="primary"
    ):

        try:

            with st.spinner(
                "Running database validation..."
            ):
                validate_data()

            st.rerun()

        except Exception as error:

            st.error(
                f"Validation could not run: {error}"
            )

    report = load_validation_report()

    if report is None:

        st.warning(
            "No validation report available."
        )

        return

    st.caption(
        f"Last validation: {report['timestamp']}"
    )

    total = report["total_checks"]
    passed = report["passed"]
    warnings = report["warnings"]
    failed = report["failed"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Checks", total)
    c2.metric("Passed", passed)
    c3.metric("Warnings", warnings)
    c4.metric("Failed", failed)

    if failed > 0:

        st.error(
            "Data integrity failures detected. "
            "Review the validation results."
        )

    elif warnings > 0:

        st.warning(
            "Validation completed with warnings."
        )

    else:

        st.success(
            "All configured validation checks passed."
        )

    pass_rate = passed / total if total else 0

    st.progress(
        pass_rate,
        text=f"Validation pass rate: {pass_rate:.1%}"
    )

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Validation Results",
        "Historical Coverage",
        "Data Freshness",
        "Quarantine",
        "Report History"
    ])

    with tab1:

        st.subheader("Validation Results")

        results = pd.DataFrame(
            report["results"]
        )

        selected = st.multiselect(
            "Filter validation status",
            ["PASS", "WARN", "FAIL"],
            default=["PASS", "WARN", "FAIL"]
        )

        filtered = results[
            results["status"].isin(selected)
        ]

        st.dataframe(
            filtered,
            hide_index=True,
            width="stretch"
        )

        chart_data = pd.DataFrame({
            "Status": ["Passed", "Warnings", "Failed"],
            "Checks": [passed, warnings, failed]
        })

        fig = px.pie(
            chart_data,
            names="Status",
            values="Checks",
            hole=0.65,
            color="Status",
            color_discrete_map={
                "Passed": "#22C55E",
                "Warnings": "#EAB308",
                "Failed": "#EF4444"
            },
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="#0B1120",
            plot_bgcolor="#0B1120",
            height=400
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with tab2:

        st.subheader("Team Statistics Coverage")

        coverage = pd.DataFrame(
            report["season_coverage"]
        )

        st.dataframe(
            coverage,
            hide_index=True,
            width="stretch"
        )

        if not coverage.empty:

            st.bar_chart(
                coverage.set_index("season")["games"]
            )

        st.subheader("Player Statistics Coverage")

        players = pd.DataFrame(
            report["player_coverage"]
        )

        st.dataframe(
            players,
            hide_index=True,
            width="stretch"
        )

        if not players.empty:

            st.bar_chart(
                players.set_index("season")["records"]
            )

    with tab3:

        st.subheader("Database Registry")

        registry = pd.DataFrame(
            report["data_registry"]
        )

        st.metric(
            "Total Database Records",
            f"{registry['row_count'].sum():,}"
        )

        st.dataframe(
            registry,
            hide_index=True,
            width="stretch"
        )

        st.info(
            "Registry timestamps reflect the last "
            "recorded database update. They do not "
            "guarantee source data freshness."
        )

        st.subheader("nflverse Source Freshness")

        if st.button("Refresh Source Status"):
            try:
                refresh_dataset_freshness()
                st.rerun()
            except Exception as error:
                st.error(f"Unable to verify source status: {error}")

        freshness = get_dataset_freshness()

        if freshness:
            st.dataframe(
                pd.DataFrame(freshness),
                hide_index=True,
                width="stretch",
                alt="nflverse dataset freshness and workflow status",
            )
        else:
            st.warning(
                "No source freshness metadata available."
            )

        st.caption(
            "Official nflverse automation status: "
            "https://github.com/nflverse/nflverse-data/actions"
        )

        st.caption(
            "Classification criteria: "
            + " | ".join(
                f"{name}: {description}"
                for name, description
                in FRESHNESS_CRITERIA.items()
            )
        )

    with tab4:

        st.subheader("Quarantined Records")

        files = sorted(
            QUARANTINE_DIR.glob("*.parquet")
        )

        st.metric(
            "Quarantine Files",
            len(files)
        )

        if not files:

            st.info(
                "No quarantine files found."
            )

        else:

            selected_file = st.selectbox(
                "Select quarantine file",
                files,
                format_func=lambda file: file.name
            )

            try:

                quarantined = pd.read_parquet(
                    selected_file
                )

                st.metric(
                    "Quarantined Records in File",
                    len(quarantined)
                )

                st.dataframe(
                    quarantined,
                    hide_index=True,
                    width="stretch"
                )

                st.download_button(
                    "Download Quarantine CSV",
                    data=quarantined.to_csv(index=False),
                    file_name=selected_file.stem + ".csv",
                    mime="text/csv"
                )

            except Exception as error:

                st.error(str(error))

    with tab5:

        st.subheader("Validation Report History")

        history = sorted(
            REPORT_DIR.glob("validation_*.json"),
            reverse=True
        )

        records = []

        for file in history:

            try:

                data = json.loads(
                    file.read_text(encoding="utf-8")
                )

                records.append({
                    "timestamp": data["timestamp"],
                    "passed": data["passed"],
                    "warnings": data["warnings"],
                    "failed": data["failed"]
                })

            except Exception:

                st.warning(
                    f"Unable to read {file.name}"
                )

        st.dataframe(
            pd.DataFrame(records),
            hide_index=True,
            width="stretch"
        )

        st.download_button(
            "Download Latest Validation Report",
            data=json.dumps(
                report,
                indent=4
            ),
            file_name="validation_report.json",
            mime="application/json"
        )
