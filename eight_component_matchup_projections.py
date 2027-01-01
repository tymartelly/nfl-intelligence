
import math
import duckdb
import pandas as pd
import streamlit as st
from datetime import datetime, timezone, timedelta
from player_dashboard_players import (
    load_upcoming_sources,
    build_upcoming_player_population,
)
from contextual_model_inference import (
    infer_contextual_experimental_projection,
)
from prediction_pipeline import parse_kickoff_utc

TARGETS = {
    "QB": ["passing_yards", "passing_attempts", "rushing_yards"],
    "RB": ["rushing_yards", "rushing_attempts",
           "receptions", "receiving_yards"],
    "WR": ["receiving_yards", "receptions"],
    "TE": ["receiving_yards", "receptions"],
}

GROUPS = {
    "defense_against_positions",
    "offensive_epa",
    "defensive_epa",
    "opponent_defense",
    "target_share",
    "red_zone_usage",
    "offensive_tendencies",
    "season_average",
}

def render_top_player_projections():
    st.title("Top Player Projections")
    st.subheader("Combined 2026 Statistical Projection")

    st.warning(
        "Experimental projections only. Four of eleven selected models "
        "passed retrospective statistical eligibility. Seven remain "
        "below the threshold. Independent "
        "prospective validation has not been established. "
        "Operational use is not authorized."
    )

    st.caption(
        "2026 only | 8 statistical components | 11 outcome models"
    )

    with duckdb.connect(
        "data/current/nfl_current.duckdb",
        read_only=True
    ) as con:
        games = con.execute(
            """
            SELECT game_id, week, gameday, gametime,
                   away_team, home_team
            FROM schedules
            WHERE season = 2026
            ORDER BY gameday, gametime
            """
        ).fetchdf()

    now = datetime.now(timezone.utc)
    upcoming = []

    for game in games.to_dict("records"):
        try:
            kickoff = parse_kickoff_utc(game)
            if kickoff > now:
                game["kickoff"] = kickoff
                upcoming.append(game)
        except Exception as exc:
            st.caption(
                f"Unavailable schedule: {game['game_id']}: {exc}"
            )

    if not upcoming:
        st.info("No upcoming 2026 matchups available.")
        return

    st.metric("Upcoming NFL games", len(upcoming))

    st.dataframe(
        pd.DataFrame(upcoming)[
            ["week", "away_team", "home_team", "kickoff"]
        ],
        hide_index=True,
        width="stretch",
    )

    for game in upcoming:
        if datetime.now(timezone.utc) >= game["kickoff"]:
            continue

        with st.container(border=True):
            st.header(
                f"Week {game['week']}: "
                f"{game['away_team']} @ {game['home_team']}"
            )
            render_matchup_projections(game)


def render_matchup_projections(game):
    kickoff = game["kickoff"]
    cutoff = min(
        datetime.now(timezone.utc),
        kickoff - timedelta(minutes=60)
    )

    frames, provenance, as_of = load_upcoming_sources(
        2026, cutoff
    )

    rows = []
    blocked = []

    with st.spinner("Generating player projections..."):
        for position, targets in TARGETS.items():

            players = build_upcoming_player_population(
                2026,
                int(game["week"]),
                [game["away_team"], game["home_team"]],
                position,
                frames,
                provenance,
                as_of,
            )

            if players.empty:
                continue

            players = players[
                players["selectable"]
                & players["role"].eq("Projected starter")
            ]

            for _, player in players.iterrows():
                for target in targets:

                    if datetime.now(timezone.utc) >= kickoff:
                        st.error("Kickoff reached. Inference stopped.")
                        return

                    try:
                        result = infer_contextual_experimental_projection(
                            position=position,
                            outcome=target,
                            game_id=str(game["game_id"]),
                            player_id=str(player["player_id"]),
                            team=str(player["team_normalized"]),
                            cutoff_utc=cutoff,
                            kickoff_utc=kickoff,
                        )

                        if datetime.now(timezone.utc) >= kickoff:
                            st.error("Kickoff reached. Inference stopped.")
                            return

                        assert set(result["groups_consumed"]) == GROUPS
                        assert result["input_season"] == 2026
                        assert result["operational_prediction_authorized"] is False

                        estimate = float(result["estimate"])
                        assert math.isfinite(estimate)

                        rows.append({
                            "Player": player["player_display_name"],
                            "Team": player["team_normalized"],
                            "Position": position,
                            "Outcome": target,
                            "Projection": estimate,
                            "Validation": (
                                "Passed retrospective threshold"
                                if result["statistical_eligibility"] is True
                                else "Below statistical threshold"
                            ),
                        })

                    except Exception as exc:
                        blocked.append({
                            "Player": player["player_display_name"],
                            "Position": position,
                            "Outcome": target,
                            "Reason": str(exc),
                        })

    if datetime.now(timezone.utc) >= kickoff:
        st.error("Kickoff reached. Projections not displayed.")
        return

    st.caption(f"Feature cutoff: {cutoff.isoformat()}")
    st.caption("Population: selectable projected starters")

    a, b, c = st.columns(3)
    a.metric("Available projections", len(rows))
    b.metric("Unavailable projections", len(blocked))
    c.metric("Outcome models", 11)

    if rows:
        results = pd.DataFrame(rows)

        st.subheader("Highest projected players by outcome")

        for position, targets in TARGETS.items():
            st.markdown(f"### {position}")

            for target in targets:
                subset = results[
                    (results["Position"] == position)
                    & (results["Outcome"] == target)
                ].sort_values(
                    "Projection", ascending=False
                ).head(5).copy()

                st.markdown(
                    "**" + target.replace("_", " ").title() + "**"
                )

                if subset.empty:
                    st.info("Projection unavailable.")
                    continue

                subset.insert(
                    0, "Rank", range(1, len(subset) + 1)
                )

                subset["Projection"] = (
                    subset["Projection"].round(2)
                )

                st.dataframe(
                    subset[
                        ["Rank", "Player", "Team",
                         "Projection", "Validation"]
                    ],
                    hide_index=True,
                    width="stretch",
                )

        with st.expander("All player projections"):
            st.dataframe(results, hide_index=True)

    else:
        st.warning("No numerical projections available.")

    if blocked:
        with st.expander("Unavailable projections and reasons"):
            st.dataframe(
                pd.DataFrame(blocked),
                hide_index=True
            )
