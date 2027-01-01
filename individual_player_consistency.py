import numpy as np
import pandas as pd
import streamlit as st

from individual_player_config import (
    get_position_metrics,
    ROLLING_WINDOWS,
)

VERSION = "1.0.0"

PERCENTILES = (
    0.05,
    0.10,
    0.25,
    0.50,
    0.75,
    0.90,
    0.95,
)


def get_valid_values(logs, metric):

    return pd.to_numeric(
        logs[metric],
        errors="coerce",
    ).replace(
        [np.inf, -np.inf],
        np.nan,
    )


def summarize_consistency(
    logs,
    metric,
):

    values = get_valid_values(
        logs,
        metric,
    ).dropna()

    count = len(values)

    mean = (
        float(values.mean())
        if count else None
    )

    std = (
        float(values.std(ddof=1))
        if count > 1 else None
    )

    cv = None

    if (
        count > 1
        and mean > 0
        and values.ge(0).all()
    ):

        cv = std / mean

    percentiles = {
        f"P{int(q * 100):02d}":
            float(values.quantile(q))
            if count else None
        for q in PERCENTILES
    }

    return {
        "metric": metric,
        "recorded_games": len(logs),
        "valid_observations": count,
        "missing_observations":
            len(logs) - count,
        "mean": mean,
        "median":
            float(values.median())
            if count else None,
        "standard_deviation": std,
        "coefficient_of_variation": cv,
        "minimum":
            float(values.min())
            if count else None,
        "maximum":
            float(values.max())
            if count else None,
        "interquartile_range":
            percentiles["P75"]
            - percentiles["P25"]
            if count else None,
        "percentiles": percentiles,
        "research_only": True,
        "prediction_authorized": False,
    }


def build_historical_histogram(
    logs,
    metric,
):

    values = get_valid_values(
        logs,
        metric,
    ).dropna()

    if values.empty:

        return pd.DataFrame(
            columns=[
                "Interval",
                "Observations",
            ]
        )

    counts, edges = np.histogram(
        values,
        bins="auto",
    )

    if len(counts) > 30:

        counts, edges = np.histogram(
            values,
            bins=30,
        )

    return pd.DataFrame({
        "Interval": [
            f"{edges[i]:.2f} to {edges[i+1]:.2f}"
            for i in range(len(counts))
        ],
        "Observations": counts,
    })


def build_rolling_variability(
    logs,
    metric,
):

    result = logs.loc[
        logs["reference_kickoff_utc"].notna(),
        [
            "season",
            "game_id",
            "reference_kickoff_utc",
            metric,
        ],
    ].copy()

    result = result.sort_values(
        [
            "reference_kickoff_utc",
            "game_id",
        ]
    ).reset_index(drop=True)

    result[metric] = get_valid_values(
        result,
        metric,
    )

    grouped = result.groupby(
        "season",
        sort=False,
    )[metric]

    for window in ROLLING_WINDOWS:

        result[f"last_{window}_std"] = (
            grouped.transform(
                lambda values: values.rolling(
                    window,
                    min_periods=2,
                ).std(ddof=1)
            )
        )

        result[f"last_{window}_count"] = (
            grouped.transform(
                lambda values: values.rolling(
                    window,
                    min_periods=1,
                ).count()
            )
        )

    result["research_only"] = True

    result["includes_current_record"] = True

    result["prediction_authorized"] = False

    return result


def display_number(value):

    if value is None or pd.isna(value):

        return "N/A"

    return f"{value:,.2f}"


def render_individual_consistency(
    logs,
    position,
):

    st.subheader(
        "Consistency and historical distributions"
    )

    st.caption(
        "Descriptive historical outcomes only. "
        "Percentiles are not forecast intervals."
    )

    if logs.empty:

        st.info("No historical observations.")

        return

    metric = st.selectbox(
        "Consistency metric",
        get_position_metrics(position),
        key=f"ipa_consistency_metric_{position}",
    )

    summary = summarize_consistency(
        logs,
        metric,
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Standard deviation",
        display_number(
            summary["standard_deviation"]
        ),
    )

    c2.metric(
        "Interquartile range",
        display_number(
            summary["interquartile_range"]
        ),
    )

    cv = summary[
        "coefficient_of_variation"
    ]

    c3.metric(
        "Coefficient of variation",
        f"{cv:.1%}"
        if cv is not None else "N/A",
    )

    c4.metric(
        "Valid observations",
        summary["valid_observations"],
    )

    st.caption(
        f"Missing observations: "
        f"{summary['missing_observations']}"
    )

    percentiles = pd.DataFrame({
        "Percentile": list(
            summary["percentiles"]
        ),
        "Historical value": list(
            summary["percentiles"].values()
        ),
    })

    st.dataframe(
        percentiles,
        hide_index=True,
        width="stretch",
    )

    if not summary["valid_observations"]:

        st.info("No valid metric values.")

        return

    if summary["valid_observations"] < 10:

        st.warning(
            "Small historical sample. "
            "Distribution estimates may be unstable."
        )

    st.subheader(
        "Historical outcome histogram"
    )

    histogram = build_historical_histogram(
        logs,
        metric,
    )

    st.bar_chart(
        histogram,
        x="Interval",
        y="Observations",
        sort=False,
    )

    st.subheader(
        "Historical distribution summary"
    )

    st.dataframe(
        pd.DataFrame([{
            "Minimum": summary["minimum"],
            "P25": summary["percentiles"]["P25"],
            "Median": summary["median"],
            "P75": summary["percentiles"]["P75"],
            "Maximum": summary["maximum"],
        }]),
        hide_index=True,
        width="stretch",
    )

    st.subheader(
        "Rolling performance variability"
    )

    rolling = build_rolling_variability(
        logs,
        metric,
    )

    if not rolling.empty:

        st.line_chart(
            rolling.set_index(
                "reference_kickoff_utc"
            )[[
                "last_3_std",
                "last_5_std",
                "last_8_std",
            ]]
        )

    st.caption(
        "Sample standard deviation. Rolling "
        "windows include the displayed game "
        "and reset at season boundaries."
    )

    with st.expander(
        "Rolling variability records"
    ):

        st.dataframe(
            rolling,
            hide_index=True,
            width="stretch",
        )
