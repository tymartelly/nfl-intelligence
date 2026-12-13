
import threading
import streamlit as st
from charts import (
    team_bar_chart,
    player_line_chart,
    team_scatter_chart
)
from team_stats import get_team_statistics
from defense_stats import get_defensive_statistics
from game_center import (
    get_game_weeks,
    get_weekly_games,
    get_game_team_stats,
    get_game_player_stats
)
from player_stats import (
    get_positions,
    get_players,
    get_player_game_logs,
    get_player_season_stats
)
from simulation_lab import render_simulation_lab
from roster_dashboard import render_roster_dashboard
from advanced_stats import (
    get_advanced_statistics,
    get_yards_allowed
)
from data_loader import (
    load_teams,
    load_schedule,
    load_seasons,
    load_completed_games
)
from quality_dashboard import render_quality_dashboard
from database import database_status, DB_PATH, get_connection
from bootstrap import bootstrap_database
st.set_page_config(
    page_title="NFL Intelligence",
    page_icon="🏈",
    layout="wide"
)
from roster_stats import get_player_bio
REQUIRED_TABLES = {
    "teams",
    "schedules",
    "team_stats",
    "player_stats",
    "rosters",
    "data_registry"
}
from efficiency_dashboard import render_efficiency_dashboard

@st.cache_resource
def initialization_lock():
    return threading.Lock()


def missing_database_tables():
    with get_connection() as conn:
        existing = {row[0] for row in conn.execute("SHOW TABLES").fetchall()}
    return REQUIRED_TABLES - existing


def initialize_application():
    with initialization_lock():
        missing = missing_database_tables()
        if missing:
            print(f"Missing database tables: {sorted(missing)}", flush=True)
            bootstrap_database()
            st.cache_data.clear()
        missing = missing_database_tables()
        if missing:
            raise RuntimeError(
                "Bootstrap did not create required tables: " + ", ".join(sorted(missing))
            )


try:
    with st.spinner("Checking NFL Intelligence database..."):
        initialize_application()
except Exception as error:
    st.error(f"Application initialization failed: {error}")
    st.stop()

st.sidebar.title("🏈 NFL Intelligence")
st.sidebar.caption("Version 0.16.0")

try:
    seasons = load_seasons()

    if not seasons:
        st.error("No seasons found in database.")
        st.stop()

    season = st.sidebar.selectbox(
        "NFL Season",
        seasons
    )

    teams = load_teams()
    schedule = load_schedule(season)
    games = load_completed_games(season)

except Exception as error:
    st.error(f"Database error: {error}")
    st.stop()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Game Center",
        "Team Statistics",
        "Advanced Statistics",
        "Defensive Rankings",
        "Player Statistics",
        "NFL Rosters",
        "Simulation Lab",
        "NFL Game Efficiency",
        "Historical Games",
        "Data Center",
        "Data Quality Center"
    ]
)

if page == "Dashboard":

    st.title("NFL Intelligence")
    st.caption("Football Analytics & Statistical Research")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("NFL Teams", 32)
    c2.metric("Historical Seasons", len(seasons))
    c3.metric("Completed Games", len(games))
    c4.metric("Database", "DuckDB")

    st.success("Database connection successful")

    st.divider()
    st.subheader("Historical Game Results")

    st.dataframe(
        games[
            [
                "week",
                "away_team",
                "away_score",
                "home_team",
                "home_score"
            ]
        ],
        hide_index=True,
        width="stretch"
    )

elif page == "Game Center":

    st.title("NFL Game Center")
    st.caption(f"{season} Regular Season")

    weeks = get_game_weeks(season)

    if not weeks:
        st.warning("No schedule available.")

    else:

        week = st.selectbox(
            "Select NFL Week",
            weeks
        )

        weekly_games = get_weekly_games(
            season,
            week
        )

        if weekly_games.empty:
            st.info("No games available.")

        else:

            st.subheader(f"Week {week} Schedule")

            st.dataframe(
                weekly_games[
                    [
                        "gameday",
                        "gametime",
                        "away_team",
                        "away_score",
                        "home_team",
                        "home_score"
                    ]
                ],
                hide_index=True,
                width="stretch"
            )

            game_options = {
                row.game_id:
                f"{row.away_team} @ {row.home_team}"
                for row in weekly_games.itertuples()
            }

            game_id = st.selectbox(
                "Select Game",
                options=list(game_options.keys()),
                format_func=lambda x: game_options[x]
            )

            game = weekly_games[
                weekly_games["game_id"] == game_id
            ].iloc[0]

            st.divider()

            c1, c2 = st.columns(2)

            c1.metric(
                game["away_team"],
                game["away_score"]
            )

            c2.metric(
                game["home_team"],
                game["home_score"]
            )

            st.caption(
                f'{game["gameday"]} | '
                f'{game["gametime"]}'
            )

            if (
                weekly_games.loc[
                    weekly_games["game_id"] == game_id,
                    ["away_score", "home_score"]
                ].isna().any().any()
            ):

                st.info(
                    "Final score not yet available."
                )

            else:

                st.success("Completed Game")

                team_data = get_game_team_stats(
                    game_id
                )

                player_data = get_game_player_stats(
                    game_id
                )

                tab1, tab2 = st.tabs([
                    "Team Box Score",
                    "Player Box Score"
                ])

                with tab1:

                    if team_data.empty:
                        st.info(
                            "Team statistics unavailable."
                        )

                    else:

                        st.dataframe(
                            team_data,
                            hide_index=True,
                            width="stretch"
                        )

                        st.subheader(
                            "Offensive Yardage"
                        )

                        st.bar_chart(
                            team_data.set_index("team")[
                                [
                                    "passing_yards",
                                    "rushing_yards"
                                ]
                            ],
                            stack=False
                        )

                with tab2:

                    if player_data.empty:
                        st.info(
                            "Player statistics unavailable."
                        )

                    else:

                        st.dataframe(
                            player_data,
                            hide_index=True,
                            width="stretch"
                        )


elif page == "Team Statistics":

    st.title("NFL Team Statistics")
    st.caption(f"{season} Regular Season")

    stats = get_team_statistics(season)

    st.metric("Teams in Dataset", len(stats))

    st.dataframe(
        stats,
        hide_index=True,
        width="stretch"
    )

    st.subheader("Points Scored Per Game")

    st.plotly_chart(
    team_bar_chart(
        stats,
        "points_per_game",
        "Points Scored Per Game"
    ),
    width="stretch"
)

    st.subheader("Points Allowed Per Game")

    st.plotly_chart(
        team_bar_chart(
            stats,
            "points_allowed_per_game",
            "Points Allowed Per Game"
        ),
        width="stretch"
    )
    

elif page == "Advanced Statistics":

    st.title("NFL Advanced Statistics")
    st.caption(f"{season} Regular Season")

    offense = get_advanced_statistics(season)
    defense = get_yards_allowed(season)

    if offense.empty:
        st.warning("No statistics available for this season.")

    else:
        tab1, tab2 = st.tabs([
            "Team Performance",
            "Yards Allowed"
        ])

        with tab1:

            st.subheader("Team Performance Statistics")

            st.dataframe(
                offense,
                hide_index=True,
                width="stretch"
            )

            metric = st.selectbox(
                "Compare team statistics",
                [
                    "passing_yards_per_game",
                    "rushing_yards_per_game",
                    "completion_percentage",
                    "yards_per_carry",
                    "defensive_sacks",
                    "interceptions",
                    "forced_fumbles",
                    "tackles_for_loss",
                    "quarterback_hits"
                ]
            )

            st.plotly_chart(
                team_bar_chart(
                    offense,
                    metric,
                    metric.replace("_", " ").title()
                ),
                width="stretch"
            )

            st.divider()

            st.plotly_chart(
                team_scatter_chart(offense),
                width="stretch"
            )

        with tab2:

            st.subheader("Team Yards Allowed")

            st.dataframe(
                defense,
                hide_index=True,
                width="stretch"
            )

            st.bar_chart(
                defense.set_index("team")[
                    [
                        "passing_yards_allowed_per_game",
                        "rushing_yards_allowed_per_game"
                    ]
                ],
                stack=False
            )



elif page == "Defensive Rankings":

    st.title("NFL Defensive Rankings")

    st.caption(f"{season} Regular Season")

    defense = get_defensive_statistics(season)

    if defense.empty:

        st.info("No completed games available.")

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Teams Ranked",
            len(defense)
        )

        c2.metric(
            "Lowest Points Allowed",
            defense.iloc[0]["team"]
        )

        c3.metric(
            "Points Allowed Per Game",
            f'{defense.iloc[0]["points_allowed_per_game"]:.2f}'
        )

        st.divider()

        st.subheader("Scoring Defense Rankings")

        st.dataframe(
            defense,
            hide_index=True,
            width="stretch"
        )

        st.subheader("Points Allowed Comparison")

        st.plotly_chart(
            team_bar_chart(
                defense,
                "points_allowed_per_game",
                "Points Allowed Per Game",
                ascending=True
            ),
            width="stretch"
        )

        st.caption(
            "Rank 1 represents the lowest points "
            "allowed per game. Points allowed "
            "includes all opponent scoring."
        )

elif page == "Player Statistics":

    st.title("NFL Player Statistics")
    st.caption(f"{season} Regular Season")

    available_positions = get_positions(season)

    positions = [
        position
        for position in ["QB", "RB", "WR", "TE"]
        if position in available_positions
    ]

    if not positions:
        st.warning("No player statistics available.")

    else:

        position = st.selectbox(
            "Select Position",
            positions,
            key=f"position_selector_{season}"
        )

        players = get_players(season, position)

        if players.empty:
            st.warning("No players found.")

        else:

            player_options = {
                str(row.player_id):
                f"{row.player_name} ({row.teams})"
                for row in players.itertuples()
            }

            player_ids = sorted(
                player_options,
                key=lambda pid: (
                    player_options[pid].casefold(),
                    pid
                )
            )

            player_id = st.selectbox(
                "Search or Select Player",
                options=player_ids,
                format_func=lambda pid: player_options[pid],
                key=f"player_selector_{season}_{position}"
            )

            summary = get_player_season_stats(
                player_id,
                season
            )
            logs = get_player_game_logs(
                player_id,
                season
            )

            if logs.empty:
                st.info("No game logs available.")

            else:

                player = summary.iloc[0]
                bio = get_player_bio(player_id)
                st.divider()

                photo_col, info_col = st.columns([1, 4])

                with photo_col:

                    headshot = player.get("headshot_url")

                    if (
                        isinstance(headshot, str)
                        and headshot.startswith("https://")
                    ):
                        st.image(headshot, width=150)

                    else:
                        st.caption("Headshot unavailable")

                with info_col:

                    st.title(player["player_name"])

                    position_names = {
                        "QB": "Quarterback",
                        "RB": "Running Back",
                        "WR": "Wide Receiver",
                        "TE": "Tight End"
                    }

                    st.markdown(
                        f"**{position_names.get(position, position)}**"
                        f" | {player['teams']}"
                    )

                    st.caption(f"{season} NFL Season")
                    if not bio.empty and len(bio) == 1:
                        details = bio.iloc[0]

                        st.write("College:", details["college"])
                        st.write("NFL Experience:", details["years_exp"])
                        st.write("Jersey Number:", details["jersey_number"])
                        st.write("Draft Pick:", details["draft_number"])
                        st.write("Rookie Year:", details["rookie_year"])
                    else:
                        st.caption("Unique biography unavailable.")
                st.divider()

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Games with Records",
                    int(player["games"])
                )

                if position == "QB":

                    c2.metric(
                        "Passing Yards",
                        player["passing_yards"]
                    )

                    c3.metric(
                        "Passing Touchdowns",
                        player["passing_tds"]
                    )

                    c4.metric(
                        "Rushing Yards",
                        player["rushing_yards"]
                    )

                elif position == "RB":

                    c2.metric(
                        "Rushing Yards",
                        player["rushing_yards"]
                    )

                    c3.metric(
                        "Rushing Touchdowns",
                        player["rushing_tds"]
                    )

                    c4.metric(
                        "Receiving Yards",
                        player["receiving_yards"]
                    )

                else:

                    c2.metric(
                        "Receiving Yards",
                        player["receiving_yards"]
                    )

                    c3.metric(
                        "Receptions",
                        player["receptions"]
                    )

                    c4.metric(
                        "Receiving Touchdowns",
                        player["receiving_tds"]
                    )

                st.divider()
                position_metrics = {
                    "QB": [
                        "passing_yards",
                        "passing_tds",
                        "passing_interceptions",
                        "completions",
                        "attempts",
                        "rushing_yards",
                        "rushing_tds",
                        "carries"
                    ],
                    "RB": [
                        "rushing_yards",
                        "rushing_tds",
                        "carries",
                        "receiving_yards",
                        "receiving_tds",
                        "receptions",
                        "targets"
                    ],
                    "WR": [
                        "receiving_yards",
                        "receiving_tds",
                        "receptions",
                        "targets",
                        "rushing_yards",
                        "rushing_tds",
                        "carries"
                    ],
                    "TE": [
                        "receiving_yards",
                        "receiving_tds",
                        "receptions",
                        "targets",
                        "rushing_yards",
                        "rushing_tds",
                        "carries"
                    ]
                }

                selected_metrics = position_metrics[position]

                summary_columns = [
                    "player_name",
                    "position",
                    "teams",
                    "games"
                ] + selected_metrics

                log_columns = [
                    "week",
                    "team",
                    "opponent_team"
                ] + selected_metrics

                filtered_summary = summary[
                    [
                        col for col in summary_columns
                        if col in summary.columns
                    ]
                ]

                filtered_logs = logs[
                    [
                        col for col in log_columns
                        if col in logs.columns
                    ]
                ]

                st.subheader("Season Statistics")

                st.dataframe(
                    filtered_summary,
                    hide_index=True,
                    width="stretch"
                )

                st.subheader("Weekly Performance")

                metric = st.selectbox(
                    "Select Statistic",
                    options=[
                        col for col in selected_metrics
                        if col in logs.columns
                    ],
                    format_func=lambda col: (
                        col.replace("_", " ").title()
                    ),
                    key=f"weekly_metric_{season}_{position}"
                )

                st.plotly_chart(
                    player_line_chart(logs, metric),
                    width="stretch"
                )

                st.subheader("Individual Game Logs")

                st.dataframe(
                    filtered_logs,
                    hide_index=True,
                    width="stretch"
                )
elif page == "NFL Rosters":
    render_roster_dashboard()
elif page == "Simulation Lab":

    render_simulation_lab()

elif page == "Historical Games":

    st.title("Historical NFL Games")

    weeks = sorted(games["week"].unique())

    if weeks:
        week = st.selectbox("Select Week", weeks)

        st.dataframe(
            games[games["week"] == week],
            hide_index=True,
            width="stretch"
        )
    else:
        st.info("No completed games available.")

elif page == "Data Quality Center":

    render_quality_dashboard()

elif page == "NFL Game Efficiency":
    render_efficiency_dashboard()

elif page == "Data Center":

    st.title("Data Center")

    c1, c2, c3 = st.columns(3)

    c1.metric("Historical Seasons", len(seasons))
    c2.metric("Team Records", len(teams))
    c3.metric(
        "Database Size",
        f"{DB_PATH.stat().st_size / 1024**2:.2f} MB"
    )

    st.subheader("Database Registry")

    st.dataframe(
        database_status(),
        hide_index=True,
        width="stretch"
    )

    st.subheader("System Information")

    st.write("Data provider: nflverse")
    st.write("Storage engine: DuckDB")
    st.write("Website framework: Streamlit")
    st.write("Cache duration: 5 minutes")

    if st.button("Refresh Local Data"):
        st.cache_data.clear()
        st.rerun()

else:

    st.title(page)
    st.info("This module is under development.")

st.sidebar.divider()
st.sidebar.success("Database Connected")
st.sidebar.caption("NFL Intelligence V0.16.0")
