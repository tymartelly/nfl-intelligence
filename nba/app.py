import streamlit as st

from nba.config import (
    NBA_SEASON,
    NBA_POSITIONS,
    NBA_TARGETS,
    NBA_PAGES,
)

from nba.database import database_status


def render_nba():
    st.sidebar.title("NBA Intelligence")

    st.sidebar.caption(
        f"{NBA_SEASON} Regular Season"
    )

    page = st.sidebar.radio(
        "NBA Navigation",
        NBA_PAGES,
        key="nba_navigation",
    )

    if page == "Player Predictions":
        from nba.prediction_dashboard import render_player_predictions
        render_player_predictions()
        return

    if page == "Prediction Performance":
        from nba.prediction_dashboard import render_prediction_performance
        render_prediction_performance()
        return

    from nba.research_dashboard import render_research_page
    render_research_page(page)
    return

    st.title(page)
    st.caption(f"NBA Intelligence | {NBA_SEASON}")

    status = database_status()

    if status["connected"]:
        st.sidebar.success("NBA Database Connected")
    else:
        st.sidebar.error("NBA Database Not Initialized")

    if page == "Dashboard":
        render_dashboard(status)

    elif page == "Player Predictions":
        render_player_predictions()

    elif page == "Data Center":
        st.subheader("NBA Database")
        st.write(status)

    else:
        st.info(
            f"{page} is pending implementation "
            "under the NBA development roadmap."
        )


def render_dashboard(status):
    st.header("NBA Intelligence Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Target League Teams", 30)
    col2.metric("Player Positions", len(NBA_POSITIONS))
    col3.metric("Prediction Categories", len(NBA_TARGETS))
    col4.metric(
        "Position-Target Combinations",
        len(NBA_POSITIONS) * len(NBA_TARGETS),
    )

    st.subheader("Development Status")

    st.info(
        "NBA infrastructure is being developed. "
        "Statistical projections are not active."
    )

    st.subheader("Database Status")
    st.write(status)


def render_player_predictions():
    st.subheader("Player Prediction Dashboard")

    st.selectbox(
        "Position",
        NBA_POSITIONS,
        key="nba_prediction_position",
    )

    st.selectbox(
        "Prediction Category",
        list(NBA_TARGETS),
        format_func=lambda key: NBA_TARGETS[key],
        key="nba_prediction_target",
    )

    st.warning(
        "Predictions are unavailable until data "
        "collection, training, and validation "
        "are completed."
    )
