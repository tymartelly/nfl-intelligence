"""Game environment research dashboard."""

import streamlit as st

from player_dashboard_research import (
    get_matchup_teams,
    load_research_reference,
    build_metric_table,
)

VERSION = "1.0.0"

ENVIRONMENT_FAMILIES = {
    "volume": "Offensive Volume",
    "pace": "Game Pace",
    "tendencies": "Passing and Rushing Tendencies",
    "script": "Game Script",
    "efficiency": "Offensive Efficiency",
    "scoring": "Scoring Environment",
    "schedule": "Schedule and Rest",
    "weather": "Historical Weather",
    "offensive_line": "Offensive Line Context",
    "personnel": "Personnel Context",
}


def load_environment_research(
    season,
    game,
    player,
    family,
    side="Player Team",
):

    if family not in ENVIRONMENT_FAMILIES:

        raise ValueError(
            "Unsupported environment family"
        )

    team, opponent = get_matchup_teams(
        game,
        player,
    )

    if side == "Player Team":

        selected_team = team

    elif side == "Opponent":

        selected_team = opponent

    else:

        raise ValueError(
            "Unsupported team selection"
        )

    result = load_research_reference(
        table=f"environment_history_{family}",
        season=season,
        game=game,
        team=selected_team,
    )

    result["selected_team"] = selected_team

    result["family"] = family

    return result


def render_game_environment(
    season,
    game,
    player,
):

    st.subheader(
        "Game Environment Research"
    )

    st.warning(
        "Archived descriptive research only. "
        "Historical environment records are not "
        "forecasts of the selected matchup."
    )

    columns = st.columns(2)

    with columns[0]:

        side = st.radio(
            "Team context",
            ("Player Team", "Opponent"),
            horizontal=True,
            key="ppd_environment_side",
        )

    with columns[1]:

        family = st.selectbox(
            "Environment research family",
            list(ENVIRONMENT_FAMILIES),
            format_func=ENVIRONMENT_FAMILIES.get,
            key="ppd_environment_family",
        )

    try:

        result = load_environment_research(
            season,
            game,
            player,
            family,
            side,
        )

    except Exception as exc:

        st.error(
            f"Environment research unavailable: {exc}"
        )

        return

    st.caption(
        f'Team: {result["selected_team"]}'
    )

    if not result["available"]:

        st.info(result["reason"])

        return

    st.caption(
        f'{result["reference_type"]} | '
        f'{result["reference_game_id"]}'
    )

    if family == "weather":

        st.warning(
            "Historical weather observations "
            "are not upcoming weather forecasts."
        )

    if family == "offensive_line":

        st.caption(
            "Offensive line context may include "
            "participation proxies rather than "
            "confirmed starting lineups."
        )

    metrics = build_metric_table(
        result,
        prefixes=(
            "env_",
            "last_",
            "season_",
            "opp_",
        ),
    )

    if not metrics.empty:

        st.dataframe(
            metrics,
            hide_index=True,
            width="stretch",
        )

    with st.expander(
        "Full environment research record"
    ):

        st.dataframe(
            result["records"],
            hide_index=True,
            width="stretch",
        )
