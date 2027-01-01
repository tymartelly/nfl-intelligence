"""Synthetic distribution visualization contracts."""

import pandas as pd
import streamlit as st

from player_dashboard_outputs import (
    render_synthetic_output_fixture,
)

from player_prediction_records import (
    validate_distribution,
)

VERSION = "1.0.0"


def build_distribution_display(package):

    record = package["record"]

    if record["synthetic"] is not True:

        raise PermissionError(
            "Only synthetic distribution fixtures "
            "are authorized"
        )

    if record["production_eligible"] is not False:

        raise PermissionError(
            "Production outputs are not authorized"
        )

    if package["prediction_authorized"] is not False:

        raise PermissionError(
            "Prediction authorization must remain disabled"
        )

    rows = package["distribution_records"]

    quantiles = {
        row["quantile"]: row["quantile_value"]
        for row in rows
    }

    if len(rows) != len(quantiles):

        raise ValueError("Duplicate quantiles")

    if any(
        row["record_id"] != record["record_id"]
        for row in rows
    ):

        raise ValueError(
            "Distribution record identity mismatch"
        )

    distribution = validate_distribution(
        record["target_name"],
        record["expected_value"],
        record["median_value"],
        record["standard_deviation"],
        quantiles,
    )

    values = distribution["quantiles"]

    quantile_table = pd.DataFrame([
        {
            "Percentile": int(probability * 100),
            "Value": value,
        }
        for probability, value in values.items()
    ])

    interval_table = pd.DataFrame([
        {
            "Range": "Central 50%",
            "Lower": values[0.25],
            "Upper": values[0.75],
        },
        {
            "Range": "Central 80%",
            "Lower": values[0.10],
            "Upper": values[0.90],
        },
        {
            "Range": "Central 90%",
            "Lower": values[0.05],
            "Upper": values[0.95],
        },
    ])

    return {
        "quantiles": quantile_table,
        "intervals": interval_table,
        "synthetic": True,
        "empirically_calibrated": False,
        "prediction_authorized": False,
    }


def render_distribution_section():

    st.subheader(
        "Distribution and Uncertainty"
    )

    st.info(
        "No authorized model distribution "
        "is currently available."
    )

    show_fixture = st.checkbox(
        "Show synthetic interface test",
        value=False,
        key="ppd_synthetic_distribution",
    )

    if not show_fixture:

        return

    package = render_synthetic_output_fixture()

    display = build_distribution_display(
        package
    )

    st.subheader("Synthetic Quantile Curve")

    st.line_chart(
        display["quantiles"].set_index(
            "Percentile"
        )["Value"]
    )

    st.dataframe(
        display["intervals"],
        hide_index=True,
        width="stretch",
    )

    st.caption(
        "These are supplied synthetic quantiles, "
        "not an estimated probability density, "
        "confidence interval, or calibrated forecast."
    )
