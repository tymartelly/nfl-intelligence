import streamlit as st
from team_branding import render_team_branding
from roster_stats import (
    get_roster_teams,
    get_team_roster
)


def _open_player_statistics(
    season: int,
    player_id: str,
    position: str,
    player_name: str,
) -> None:
    """Carry a roster selection into the matching statistics profile."""

    st.session_state["app_navigation"] = "Statistics"
    st.session_state["statistics_section"] = "Players"
    st.session_state[f"position_selector_{season}"] = position
    st.session_state[f"player_selector_{season}_{position}"] = player_id
    st.session_state[f"player_search_{season}"] = player_name


def render_roster_dashboard(season: int = 2026) -> None:
    """Render a searchable, season-aware roster with a player-statistics link."""

    try:
        teams = get_roster_teams(season)
    except Exception as error:
        st.error(f"Roster data is currently unavailable: {error}")
        return

    if teams.empty:
        st.warning("No roster data available.")
        return

    selected_team = st.selectbox(
        "Team",
        teams["team"].tolist(),
        key=f"roster_team_{season}",
        persist_state="session",
    )
    render_team_branding(selected_team)
    try:
        roster = get_team_roster(selected_team, season)
    except Exception as error:
        st.error(f"Unable to retrieve team roster records: {error}")
        return

    if roster.empty:
        st.warning("No roster records available.")
        return

    positions = sorted(
        roster["position"].dropna().unique()
    )
    position_key = f"roster_position_{season}_{selected_team}"
    position_options = ["All positions", *positions]
    if st.session_state.get(position_key) not in position_options:
        st.session_state[position_key] = "All positions"
    selected_position = st.selectbox(
        "Position",
        position_options,
        key=position_key,
        persist_state="session",
    )

    search = st.text_input(
        "Search roster",
        type="search",
        key=f"roster_search_{season}_{selected_team}",
        persist_state="session",
    )
    if selected_position != "All positions":
        roster = roster[
            roster["position"] == selected_position
        ]
    if search.strip():
        roster = roster[
            roster["player"].fillna("").str.contains(
                search.strip(),
                case=False,
                regex=False,
            )
        ]

    st.caption(f"{season} season roster · {len(roster)} matching players")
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
        width="stretch",
        alt="NFL roster records for the selected team",
    )

    player_rows = roster.dropna(subset=["gsis_id", "position"])
    if not player_rows.empty:
        player_options = {
            str(row.gsis_id): f"{row.player} ({row.position})"
            for row in player_rows.itertuples()
        }
        player_key = f"roster_player_{season}_{selected_team}"
        if st.session_state.get(player_key) not in player_options:
            st.session_state[player_key] = next(iter(player_options))
        selected_player_id = st.selectbox(
            "Open player statistics",
            list(player_options),
            format_func=lambda player_id: player_options[player_id],
            key=player_key,
            persist_state="session",
        )
        selected_player = player_rows.loc[
            player_rows["gsis_id"].astype(str) == selected_player_id
        ].iloc[0]
        st.button(
            "View player statistics",
            key=f"open_player_statistics_{season}_{selected_team}",
            on_click=_open_player_statistics,
            args=(
                season,
                selected_player_id,
                str(selected_player["position"]),
                str(selected_player["player"]),
            ),
        )

    st.caption(
        "Season roster records may differ "
        "from current active rosters."
    )