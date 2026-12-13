import numpy as np
import plotly.express as px
import streamlit as st
import pandas as pd

from datetime import date
from database import get_connection
from game_center import (
    get_game_weeks,
    get_weekly_games,
    get_game_team_stats,
    get_game_player_stats
)


def get_current_week(season):

    with get_connection() as conn:

        result = conn.execute("""
            SELECT week
            FROM schedules
            WHERE season = ?
              AND game_type = 'REG'
            ORDER BY ABS(
                DATE_DIFF(
                    'day',
                    CAST(gameday AS DATE),
                    CURRENT_DATE
                )
            )
            LIMIT 1
        """, [season]).fetchone()

    return int(result[0]) if result else 1


def render_player_table(data, columns):

    available = [
        col for col in columns
        if col in data.columns
    ]

    st.dataframe(
        data[available],
        hide_index=True,
        width="stretch"
    )


def render_box_score(game):

    home = game["home_team"]
    away = game["away_team"]

    st.divider()

    st.subheader("Historical Box Score")

    left, right = st.columns(2)

    with left:
        st.caption("HOME TEAM")
        st.header(home)
        st.title(str(int(game["home_score"])))

    with right:
        st.caption("AWAY TEAM")
        st.header(away)
        st.title(str(int(game["away_score"])))

    team_data = get_game_team_stats(
        game["game_id"]
    )

    player_data = get_game_player_stats(
        game["game_id"]
    )

    st.divider()

    st.subheader("Team Statistics")

    metrics = {
        "passing_yards": "Passing Yards",
        "rushing_yards": "Rushing Yards",
        "attempts": "Pass Attempts",
        "completions": "Completions",
        "carries": "Rushing Attempts",
        "passing_tds": "Passing Touchdowns",
        "rushing_tds": "Rushing Touchdowns",
        "passing_interceptions": "Interceptions Thrown",
        "def_sacks": "Defensive Sacks",
        "penalties": "Penalties",
        "penalty_yards": "Penalty Yards"
    }

    home_data = team_data[
        team_data["team"] == home
    ]

    away_data = team_data[
        team_data["team"] == away
    ]

    for metric, label in metrics.items():

        if metric not in team_data.columns:
            continue

        home_value = (
            home_data[metric].iloc[0]
            if not home_data.empty
            else None
        )

        away_value = (
            away_data[metric].iloc[0]
            if not away_data.empty
            else None
        )

        c1, c2, c3 = st.columns([1, 2, 1])

        c1.write(
            f"**{home_value:.0f}**"
            if pd.notna(home_value)
            else "MISSING"
        )

        c2.write(label)

        c3.write(
            f"**{away_value:.0f}**"
            if pd.notna(away_value)
            else "MISSING"
        )

    st.divider()

    passing, rushing, receiving, defense = st.tabs([
        "Passing",
        "Rushing",
        "Receiving",
        "Defense"
    ])

    categories = [
        (
            passing,
            "attempts",
            [
                "player",
                "completions",
                "attempts",
                "passing_yards",
                "passing_tds"
            ]
        ),
        (
            rushing,
            "carries",
            [
                "player",
                "carries",
                "rushing_yards",
                "rushing_tds"
            ]
        ),
        (
            receiving,
            "targets",
            [
                "player",
                "targets",
                "receptions",
                "receiving_yards",
                "receiving_tds"
            ]
        ),
        (
            defense,
            None,
            [
                "player",
                "position",
                "def_sacks",
                "def_interceptions"
            ]
        )
    ]

    for tab, activity, columns in categories:

        with tab:

            left, right = st.columns(2)

            for container, team in [
                (left, home),
                (right, away)
            ]:

                with container:

                    st.markdown(f"### {team}")

                    data = player_data[
                        player_data["team"] == team
                    ].copy()

                    if activity in data.columns:
                        data = data[
                            data[activity] > 0
                        ].sort_values(
                            activity,
                            ascending=False
                        )

                    elif activity is None:
                        data = data[
                            (data["def_sacks"] > 0)
                            | (data["def_interceptions"] > 0)
                        ]

                    render_player_table(
                        data,
                        columns
                    )

def render_simulation_experiment():
    st.subheader("Statistical Simulation")
    st.caption("Synthetic Monte Carlo experiment — independent of selected NFL teams")
    iterations = st.selectbox("Simulation Iterations", [1000, 5000, 10000, 25000], index=2, key="lab_iterations")
    seed = st.number_input("Random Seed", min_value=0, value=42, step=1, key="lab_seed")
    config = (int(iterations), int(seed))
    if st.button("Run Simulation", type="primary", key="lab_run"):
        rng = np.random.default_rng(config[1])
        st.session_state["lab_results"] = (config, rng.normal(100, 20, config[0]))
    saved = st.session_state.get("lab_results")
    if saved is not None and saved[0] == config:
        results = saved[1]
        c1, c2, c3 = st.columns(3)
        c1.metric("Mean", f"{results.mean():.1f}")
        c2.metric("Median", f"{np.median(results):.1f}")
        c3.metric("Simulations", f"{len(results):,}")
        fig = px.histogram(x=results, nbins=40, template="plotly_dark", title="Synthetic distribution")
        st.plotly_chart(fig, width="stretch")
    elif saved is not None:
        st.info("Settings changed. Run the simulation again.")


def render_simulation_lab():

    st.title("NFL Simulation Lab")

    st.caption(
        "Weekly Matchups | Historical Football Research"
    )

    render_simulation_experiment()
    st.divider()

    with get_connection() as conn:

        seasons = conn.execute("""
            SELECT DISTINCT season
            FROM schedules
            ORDER BY season DESC
        """).df()["season"].tolist()

    if not seasons:
        st.warning("No seasons available.")
        return

    c1, c2 = st.columns(2)

    with c1:

        season = st.selectbox(
            "Season",
            seasons,
            key="simulation_season"
        )

    weeks = get_game_weeks(season)

    if not weeks:
        st.warning("No weeks available.")
        return

    current_week = get_current_week(season)

    default_index = (
        weeks.index(current_week)
        if current_week in weeks
        else 0
    )

    with c2:

        week = st.selectbox(
            "NFL Week",
            weeks,
            index=default_index,
            format_func=lambda w: f"Week {w}",
            key=f"simulation_week_{season}"
        )

    games = get_weekly_games(season, week)

    if games.empty:
        st.info("No games available.")
        return

    game_options = {
        row.game_id:
        f"{row.away_team} @ {row.home_team}"
        for row in games.itertuples()
    }

    game_id = st.selectbox(
        "Select NFL Matchup",
        list(game_options.keys()),
        format_func=lambda g: game_options[g],
        key=f"simulation_game_{season}_{week}"
    )

    game = games[
        games["game_id"] == game_id
    ].iloc[0]

    st.divider()

    left, right = st.columns(2)

    with left:
        st.caption("HOME")
        st.header(game["home_team"])

    with right:
        st.caption("AWAY")
        st.header(game["away_team"])

    st.caption(
        f"Season {season} | Week {week} | "
        f"{game['gameday']}"
    )

    completed = (
        pd.notna(game["home_score"])
        and pd.notna(game["away_score"])
    )

    if completed:
        render_box_score(game)
    else:
        st.info(
            "Upcoming matchup. Historical box score "
            "will become available after the game "
            "and database synchronization."
        )

    st.divider()

    st.caption(
        "Simulation Lab V0.2.1 | "
        "Historical Research | Data: nflverse"
    )
