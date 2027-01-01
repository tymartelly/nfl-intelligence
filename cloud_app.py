import streamlit as st
import pandas as pd
from cloud_data import (
    load_predictions,
    load_history,
    load_schedule,
    load_coverage
)

st.set_page_config(
    page_title="PropTheory",
    layout="wide"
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
    st.header("Top Picks")
    st.info(
        "Existing Top Picks qualification and performance "
        "charts are pending cloud integration."
    )
