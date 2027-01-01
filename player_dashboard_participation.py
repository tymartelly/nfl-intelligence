"""Player participation and availability research."""

import streamlit as st

from player_dashboard_research import (
    get_matchup_teams,
    load_research_reference,
    build_metric_table,
)

VERSION = "1.0.0"

PARTICIPATION_FAMILIES = {
    "snap": {
        "label": "Snap Share History",
        "table": "participation_snap_history",
        "prefixes": ("snap_",),
        "prior_only": False,
    },
    "lagged": {
        "label": "Participation Trends",
        "table": "participation_lagged_features",
        "prefixes": ("part_",),
        "prior_only": False,
    },
    "roles": {
        "label": "Archived Depth Chart Roles",
        "table": "participation_depth_roles",
        "prefixes": ("role_",),
        "prior_only": True,
    },
    "injuries": {
        "label": "Archived Injury Reports",
        "table": "participation_injury_reports",
        "prefixes": ("injury_",),
        "prior_only": True,
    },
    "plays": {
        "label": "Historical Play Participation",
        "table": "participation_play_actuals",
        "prefixes": ("pp_",),
        "prior_only": True,
    },
    "teammates": {
        "label": "Historical Teammate Context",
        "table": "participation_advanced_actuals",
        "prefixes": ("ctx_",),
        "prior_only": True,
    },
    "routes": {
        "label": "Route Attribution Coverage",
        "table": "participation_route_coverage",
        "prefixes": ("route_",),
        "prior_only": True,
    },
    "usage": {
        "label": "Advanced Player Usage Trends",
        "table": "player_features_rolling",
        "prefixes": (
            "last_3_",
            "last_5_",
            "last_8_",
        ),
        "prior_only": False,
    },
}


def load_participation_research(
    season,
    game,
    player,
    family,
):

    if family not in PARTICIPATION_FAMILIES:

        raise ValueError(
            "Unsupported participation family"
        )

    config = PARTICIPATION_FAMILIES[family]

    team, _ = get_matchup_teams(
        game,
        player,
    )

    result = load_research_reference(
        table=config["table"],
        season=season,
        game=game,
        team=team,
        player_id=player["player_id"],
        prior_only=config["prior_only"],
    )

    result["family"] = family

    result["player_id"] = player["player_id"]

    result["team"] = team

    return result


def render_participation_research(
    season,
    game,
    player,
):

    st.subheader(
        "Participation and Availability Research"
    )

    st.warning(
        "Archived participation research does not "
        "confirm current roster membership, active "
        "status, injury availability or playing time."
    )

    family = st.selectbox(
        "Participation research family",
        list(PARTICIPATION_FAMILIES),
        format_func=lambda value: (
            PARTICIPATION_FAMILIES[value]["label"]
        ),
        key="ppd_participation_family",
    )

    try:

        result = load_participation_research(
            season,
            game,
            player,
            family,
        )

    except Exception as exc:

        st.error(
            f"Participation research unavailable: {exc}"
        )

        return

    if not result["available"]:

        st.info(result["reason"])

        return

    st.caption(
        f'{result["reference_type"]} | '
        f'{result["reference_game_id"]}'
    )

    if family == "injuries":

        st.warning(
            "This is an earlier archived injury "
            "record, not a current injury update."
        )

    if family in ("routes", "plays"):

        st.caption(
            "Targeted-route attribution and "
            "on-field passing participation "
            "are not equivalent to actual routes run."
        )

    if family == "usage":

        st.caption(
            "Stored usage metrics may use different "
            "full-game or filtered-play definitions. "
            "Original metric names are preserved."
        )

    metrics = build_metric_table(
        result,
        prefixes=(
            PARTICIPATION_FAMILIES[family]["prefixes"]
        ),
    )

    if not metrics.empty:

        st.dataframe(
            metrics,
            hide_index=True,
            width="stretch",
        )

    with st.expander(
        "Full participation research record"
    ):

        st.dataframe(
            result["records"],
            hide_index=True,
            width="stretch",
        )

    st.caption(
        "Missing observations remain unavailable. "
        "No pregame eligibility or model authorization "
        "is established by this display."
    )
