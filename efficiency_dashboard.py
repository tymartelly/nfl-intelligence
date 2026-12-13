import streamlit as st

from efficiency_provider import load_historical_plays
from efficiency_stats import (
    get_completed_game_statistics,
    get_completed_game_breakdown,
    get_league_averages,
)


def render_efficiency_dashboard():

    st.title("NFL Game Efficiency")

    st.caption(
        "2026 NFL Regular Season | Completed Games | nflverse"
    )

    plays = load_historical_plays()

    games = (
        plays.select(["game_id", "week"])
        .unique()
        .sort(["week", "game_id"])
    )

    weeks = sorted(games["week"].unique().to_list())

    selected_week = st.selectbox(
        "NFL Week",
        weeks,
        index=len(weeks) - 1,
        format_func=lambda week: f"Week {week}",
    )

    game_ids = (
        games.filter(games["week"] == selected_week)
        ["game_id"]
        .to_list()
    )

    selected_game = st.selectbox(
        "Completed Game",
        game_ids,
    )

    st.divider()

    st.subheader("Overall Game Statistics")

    st.dataframe(
        get_completed_game_statistics(selected_game),
        hide_index=True,
        use_container_width=True,
    )

    st.subheader("Passing and Rushing Statistics")

    st.dataframe(
        get_completed_game_breakdown(selected_game),
        hide_index=True,
        use_container_width=True,
    )

    st.divider()

    st.subheader("Recorded NFL League Averages")

    st.dataframe(
        get_league_averages(),
        hide_index=True,
        use_container_width=True,
    )

    st.caption(
        "Statistics reflect recorded eligible plays. "
        "EPA is not official DVOA."
    )