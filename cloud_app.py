import streamlit as st
import pandas as pd
from cloud_data import (
    load_predictions,
    load_history,
    load_schedule,
    load_coverage
)
from cloud_top_picks import load_cloud_picks
from top_picks.dashboard import render_top_picks

st.set_page_config(
    page_title="PropTheory",
    layout="wide"
)

# PropTheory palette applied only to the public site; config.toml (shared with the local app) is unchanged.
st.markdown(
    """
    <style>
    .stApp, [data-testid="stHeader"] { background-color: #080D17; color: #F8FAFC; }
    [data-testid="stSidebar"] { background-color: #0F172A; }
    h1, h2, h3, label, p, span { color: #F8FAFC; }
    .stCaption, [data-testid="stCaptionContainer"] { color: #34D399 !important; }
    [data-testid="stRadio"] [aria-checked="true"] + div { color: #34D399; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("PropTheory")
st.caption("The Science Behind the Line.")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "NFL Player Predictions",
        "NBA Player Predictions",
        "Top Picks"
    ]
)

def predictions_page(sport):
    frame, published = load_predictions(sport)

    st.header(f"{sport} Player Predictions")
    st.caption(f"Last published: {published} UTC")
    st.caption("Experimental statistical projections")

    if frame.empty:
        st.info("No upcoming predictions available.")
        return

    game = st.selectbox(
        "Matchup",
        sorted(frame["matchup"].unique())
    )

    frame = frame[frame["matchup"] == game]

    position = st.selectbox(
        "Position",
        sorted(frame["position"].unique())
    )

    frame = frame[frame["position"] == position]

    player = st.selectbox(
        "Player",
        sorted(frame["player_name"].unique())
    )

    frame = frame[frame["player_name"] == player]

    st.dataframe(
        frame[["target", "projection"]].rename(
            columns={
                "target": "Statistic",
                "projection": "Projection"
            }
        ),
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Detailed performance charts and matchup "
        "statistics are pending cloud integration."
    )

if page == "Dashboard":
    st.header("Upcoming Games")

    columns = st.columns(2)

    for column, sport in zip(columns, ["NFL", "NBA"]):
        with column:
            frame, published = load_predictions(sport)

            st.subheader(sport)
            st.metric("Upcoming predictions", len(frame))
            st.caption(f"Last published: {published}")

            if not frame.empty:
                games = frame[
                    ["matchup", "start"]
                ].drop_duplicates().sort_values("start")

                games["start"] = (
                    games["start"]
                    .dt.tz_convert("America/New_York")
                    .dt.strftime("%b %d, %I:%M %p ET")
                )

                st.dataframe(
                    games,
                    hide_index=True,
                    use_container_width=True
                )

elif page == "NFL Player Predictions":
    predictions_page("NFL")

elif page == "NBA Player Predictions":
    predictions_page("NBA")

elif page == "Top Picks":
    render_top_picks(load_cloud_picks)
