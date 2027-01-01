
"""Reusable Streamlit presentation for NFL team identity and branding."""

from typing import Any

import streamlit as st

from database import get_connection
from database import get_read_connection


def get_team_branding(team_abbr: str) -> dict[str, Any]:
    """Return one team's available names, colors, and logo URLs."""

    with get_read_connection() as conn:

        result = conn.execute("""
            SELECT
                team_abbr,
                team_name,
                team_nick,
                team_conf,
                team_division,
                team_color,
                team_color2,
                team_logo_espn,
                team_logo_wikipedia,
                team_wordmark
            FROM teams
            WHERE team_abbr = ?
            LIMIT 1
        """, [team_abbr]).df()

    if result.empty:
        return {
            "team_abbr": team_abbr,
            "team_name": team_abbr,
        }

    return result.iloc[0].to_dict()


def render_team_branding(team_abbr: str) -> None:
    """Render a team's logo and conference/division identity."""

    team = get_team_branding(team_abbr)

    logo = (
        team.get("team_logo_espn")
        or team.get("team_logo_wikipedia")
    )

    logo_col, info_col = st.columns([1, 4])

    with logo_col:

        if isinstance(logo, str) and logo.startswith("https://"):
            st.image(
                logo,
                width=80,
                alt=f"{team.get('team_name', team_abbr)} team logo",
            )

    with info_col:

        st.subheader(
            team.get("team_name", team_abbr)
        )

        conference = team.get("team_conf") or ""
        division = team.get("team_division") or ""

        st.caption(
            f"{conference} | {division}"
        )
