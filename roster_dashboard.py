import streamlit as st

from roster_stats import (
    get_roster_teams,
    get_team_roster
)


def render_roster_dashboard():
    st.title("NFL Rosters")
    st.caption("2026 NFL Season Roster Records")

    try:
        teams = get_roster_teams()
    except Exception:
        st.error("Roster data is currently unavailable.")
        return

    if teams.empty:
        st.warning("No roster data available.")
        return

    selected_team = st.selectbox(
        "Select Team",
        teams["team"].tolist()
    )

    try:
        roster = get_team_roster(selected_team)
    except Exception:
        st.error("Unable to retrieve team roster records.")
        return

    if roster.empty:
        st.warning("No roster records available.")
        return

    st.metric("Roster Records", len(roster))

    positions = sorted(
        roster["position"].dropna().unique()
    )

    selected_position = st.selectbox(
        "Position",
        ["All"] + positions
    )

    if selected_position != "All":
        roster = roster[
            roster["position"] == selected_position
        ]

    st.dataframe(
        roster,
        column_config={
            "headshot_url": st.column_config.ImageColumn(
                "Player Photo"
            ),
            "player": "Player",
            "position": "Position",
            "jersey_number": "Jersey",
            "status": "Recorded Status",
            "years_exp": "Experience",
            "college": "College"
        },
        column_order=[
            "headshot_url",
            "player",
            "position",
            "jersey_number",
            "status",
            "years_exp",
            "college"
        ],
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Season roster records may differ "
        "from current active rosters."
    )