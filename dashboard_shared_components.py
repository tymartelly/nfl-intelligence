"""Shared research dashboard presentation components."""

import streamlit as st

from dashboard_research_cache import (
    cached_integrated_research,
    clear_research_cache,
    get_cache_policy,
)

from system_research_integration import (
    summarize_integration,
    summarize_integrated_coverage,
    get_integration_policy,
)


VERSION = "1.0.0"


def render_research_notice():

    st.info(
        "Historical research remains read-only. Experimental prospective "
        "shadow estimates may be shown only when their actual runtime "
        "prerequisites are satisfied. Operational production remains "
        "disabled and independently unvalidated."
    )


def render_source_scope_notice():

    st.caption(
        "Source coverage varies by season, position "
        "and game type. Several defensive and "
        "environmental datasets cover regular-season "
        "games only. Missing postseason observations "
        "are not replaced with regular-season values."
    )

    st.caption(
        "Missing observations are not equivalent to "
        "zero. Source availability does not establish "
        "statistical accuracy or publication timing."
    )


def render_cache_controls(key_prefix):

    with st.expander("Research cache and data freshness"):

        st.caption(
            "Repeated historical requests may use "
            "temporary in-memory cached results. "
            "Database metadata changes invalidate "
            "the associated cache keys."
        )

        st.json(get_cache_policy())

        if st.button(
            "Clear historical research cache",
            key=f"{key_prefix}_clear_research_cache",
        ):

            clear_research_cache()

            st.success("Research cache cleared.")


def render_integrated_research_summary(
    player_id,
    position,
    season=None,
    key_prefix="integrated",
):

    st.subheader("Cross-engine research coverage")

    st.caption(
        "Inspect identity alignment and observed "
        "metric coverage across the historical "
        "research engines."
    )

    enabled = st.checkbox(
        "Load integrated research coverage",
        key=f"{key_prefix}_load_coverage",
        value=False,
    )

    if not enabled:
        return

    window = st.selectbox(
        "Historical research window",
        (3, 5, 8),
        index=1,
        key=f"{key_prefix}_window",
    )

    try:

        with st.spinner(
            "Loading integrated historical research..."
        ):

            result = cached_integrated_research(
                player_id,
                position,
                season=season,
                window=window,
            )

    except Exception as error:

        st.warning(
            f"Integrated research unavailable: {error}"
        )

        return

    if result["logs"].empty:

        st.info("No matching historical records.")

        return

    alignment = summarize_integration(result)

    coverage = summarize_integrated_coverage(result)

    columns = st.columns(3)

    columns[0].metric(
        "Historical game records",
        len(result["logs"]),
    )

    columns[1].metric(
        "Aligned source families",
        int(alignment["alignment_passed"].sum()),
    )

    columns[2].metric(
        "Metrics with observations",
        int(coverage["observed_records"].gt(0).sum())
        if not coverage.empty else 0,
    )

    st.dataframe(
        alignment,
        hide_index=True,
        width="stretch",
    )

    if not coverage.empty:

        families = sorted(
            coverage["family"].unique()
        )

        selected = st.selectbox(
            "Coverage family",
            ["All families", *families],
            key=f"{key_prefix}_family",
        )

        displayed = (
            coverage
            if selected == "All families"
            else coverage.loc[
                coverage["family"].eq(selected)
            ]
        )

        st.dataframe(
            displayed,
            hide_index=True,
            width="stretch",
        )

    render_source_scope_notice()

    st.caption(
        "Coverage is descriptive and does not "
        "authorize any feature for prediction."
    )

    with st.expander("Current integration policy"):

        st.json(get_integration_policy())
