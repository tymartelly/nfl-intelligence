import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


def render_simulation_lab():

    st.title("NFL Simulation Lab")

    st.caption(
        "Statistical Education & Historical Research"
    )

    st.info(
        "Research only. This demonstration uses "
        "synthetic data, not actual player forecasts."
    )

    st.subheader("Simulation Configuration")

    c1, c2 = st.columns(2)

    with c1:

        iterations = st.selectbox(
            "Simulation Iterations",
            [1000, 5000, 10000, 25000],
            index=2
        )

        mean = st.number_input(
            "Example Mean",
            min_value=0.0,
            value=100.0
        )

    with c2:

        deviation = st.number_input(
            "Standard Deviation",
            min_value=0.1,
            value=20.0
        )

        seed = st.number_input(
            "Random Seed",
            min_value=0,
            value=42,
            step=1
        )

    if st.button(
        "Run Statistical Simulation",
        type="primary"
    ):

        rng = np.random.default_rng(int(seed))

        results = rng.normal(
            loc=mean,
            scale=deviation,
            size=iterations
        )

        st.subheader("Simulation Results")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Mean",
            f"{np.mean(results):.1f}"
        )

        c2.metric(
            "Median",
            f"{np.median(results):.1f}"
        )

        c3.metric(
            "Standard Deviation",
            f"{np.std(results, ddof=1):.1f}"
        )

        c4.metric(
            "Iterations",
            f"{iterations:,}"
        )

        fig = px.histogram(
            x=results,
            nbins=40,
            template="plotly_dark",
            title="Simulated Distribution",
            labels={"x": "Simulated Value"}
        )

        fig.update_traces(
            marker_color="#3B82F6",
            marker_line_width=0
        )

        fig.add_vline(
            x=np.mean(results),
            line_dash="dash",
            line_color="#F59E0B",
            annotation_text="Mean"
        )

        fig.update_layout(
            height=450,
            paper_bgcolor="#0B1120",
            plot_bgcolor="#0B1120",
            bargap=0.05,
            showlegend=False,
            yaxis_title="Frequency"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.subheader("Distribution Summary")

        percentiles = [10, 25, 50, 75, 90]

        distribution = pd.DataFrame({
            "Percentile": [
                f"{p}th" for p in percentiles
            ],
            "Simulated Value": [
                round(float(np.percentile(results, p)), 2)
                for p in percentiles
            ]
        })

        st.dataframe(
            distribution,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Simulation Engine V0.1.0 | "
            "Synthetic demonstration | Unvalidated"
        )