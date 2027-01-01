"""Opponent defensive matchup research dashboard."""

import streamlit as st

from player_dashboard_research import (
    get_matchup_teams,
    load_research_reference,
    build_metric_table,
)

VERSION = "1.0.0"

DEFENSIVE_FAMILIES = {
    "position": "Defense by Position",
    "passing": "Passing Defense",
    "rushing": "Rushing Defense",
    "explosive": "Explosive Plays",
    "coverage": "Coverage Research",
    "front": "Defensive Front",
    "situational": "Situational Defense",
    "source_coverage": "Source Coverage",
    "adjusted": "Opponent-Adjusted Defense",
}


def load_defensive_matchup(
    season,
    game,
    player,
    position,
    family,
):

    if family not in DEFENSIVE_FAMILIES:

        raise ValueError(
            "Unsupported defensive family"
        )

    team, opponent = get_matchup_teams(
        game,
        player,
    )

    result = load_research_reference(
        table=f"defense_history_{family}",
        season=season,
        game=game,
        team=opponent,
        position=(
            position
            if family == "position"
            else None
        ),
    )

    result["player_team"] = team

    result["defensive_team"] = opponent

    result["family"] = family

    return result


def render_defensive_matchup(
    season,
    game,
    player,
    position,
):

    st.subheader("Defensive Matchup Research")

    team, opponent = get_matchup_teams(
        game,
        player,
    )

    columns = st.columns(3)

    columns[0].metric(
        "Player Team",
        team,
    )

    columns[1].metric(
        "Opponent",
        opponent,
    )

    columns[2].metric(
        "Player Position",
        position,
    )

    st.warning(
        "Retrospective defensive research only. "
        "These records are not validated pregame "
        "inputs or predicted player outcomes."
    )

    family = st.selectbox(
        "Defensive research family",
        list(DEFENSIVE_FAMILIES),
        format_func=DEFENSIVE_FAMILIES.get,
        key="ppd_defensive_family",
    )

    try:

        result = load_defensive_matchup(
            season,
            game,
            player,
            position,
            family,
        )

    except Exception as exc:

        st.error(
            f"Defensive research unavailable: {exc}"
        )

        return

    if not result["available"]:

        st.info(result["reason"])

        return

    st.caption(
        f'{result["reference_type"]} | '
        f'{result["reference_game_id"]}'
    )

    records = result["records"]

    st.caption(
        f"Source: {result['table']} | "
        f"Records: {len(records)}"
    )

    metrics = build_metric_table(
        result,
        prefixes=(
            "def_",
            "defense_",
            "last_",
            "season_",
            "adjusted_",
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
        "Full defensive research record"
    ):

        st.dataframe(
            records,
            hide_index=True,
            width="stretch",
        )

    st.caption(
        "Source metric names are retained. "
        "Coverage and pressure proxies must not "
        "be interpreted as proprietary charting grades."
    )
