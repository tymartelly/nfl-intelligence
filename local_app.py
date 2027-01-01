
import threading
import pandas as pd
import polars as pl
import streamlit as st

from version import RELEASE_LABEL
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
    DEFENSIVE_POSITIONS,
    get_positions,
    get_players,
    get_player_game_logs,
    get_player_season_stats,
    get_position_stat_columns,
    summarize_player_game_logs,
)
from simulation_lab import render_simulation_lab
from roster_dashboard import render_roster_dashboard
from advanced_stats import (
    get_advanced_statistics,
    get_yards_allowed
)
from data_loader import load_seasons
from quality_dashboard import render_quality_dashboard
from database import DB_PATH, get_read_connection
st.set_page_config(
    page_title="PropTheory",
    page_icon=":material/sports:",
    layout="wide"
)
# PropTheory palette: Midnight Black, Emerald Green accents, Platinum White text.
st.markdown(
    """
    <style>
    .stApp, [data-testid="stHeader"] { background-color: #080D17; color: #F8FAFC; }
    [data-testid="stSidebar"] { background-color: #0F172A; }
    h1, h2, h3, label, p, span { color: #F8FAFC; }
    .stCaption, [data-testid="stCaptionContainer"] { color: #34D399 !important; }
    </style>
    """,
    unsafe_allow_html=True,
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
from efficiency_stats import get_historical_team_statistics
from historical_player_data import (
    get_player_participation,
    get_player_snap_counts,
)
from ngs_stats import (
    NGS_DATA_DICTIONARY_URL,
    NGS_DISPLAY_LABELS,
    NGS_STAT_COLUMNS,
    build_ngs_player_export,
    get_ngs_types_for_position,
    get_player_ngs_stats,
)
from historical_game_center import (
    DISPLAY_COLUMNS,
    get_completed_game_plays,
    get_quarter_scores,
    get_scoring_drives,
    historical_game_json,
    play_by_play_table,
)
from data_freshness import get_dataset_freshness
from research_reporting import historical_research_json
from team_branding import render_team_branding
from matchup_breakdown import render_matchup_breakdown
from forecast_dashboard import render_forecasts_section
from research_tools_dashboard import render_research_tools
from upcoming_game_predictor import render_upcoming_game_predictor


def display_missing_values(data: pd.DataFrame) -> pd.DataFrame:
    """Return a display/export copy with explicit missing-value markers."""

    displayed = data.copy()
    for column in displayed.columns:
        values = data[column]
        if not values.isna().any():
            continue
        if pd.api.types.is_numeric_dtype(values):
            displayed[column] = values.map(
                lambda value: "MISSING" if pd.isna(value) else str(value)
            )
        else:
            displayed[column] = values.astype(object).where(
                values.notna(),
                "MISSING",
            )
    return displayed


def display_metric_value(value: object) -> object:
    """Return a visible missing-data label instead of implying a numeric zero."""

    return "MISSING" if pd.isna(value) else value


def get_local_ingestion_timestamp(table_name: str) -> str | None:
    """Return a table's recorded local ingestion time without guessing."""

    with get_read_connection() as conn:
        row = conn.execute("""
            SELECT updated_at
            FROM data_registry
            WHERE table_name = ?
        """, [table_name]).fetchone()
    return str(row[0]) if row and row[0] is not None else None


def _remember_selected_game(game_id: str) -> None:
    """Keep the selected matchup stable while game details are explored."""

    st.session_state["selected_game_id"] = game_id


def _completed_game(game: pd.Series) -> bool:
    """Return whether both final scores are recorded."""

    return pd.notna(game["home_score"]) and pd.notna(game["away_score"])


def render_games_page(season: int) -> None:
    """Render the weekly schedule and selected game's recorded details."""

    st.title("Games", icon=":material/sports_football:")
    weeks = get_game_weeks(season)
    if not weeks:
        st.warning("No regular-season schedule is available for this season.")
        return

    if st.session_state.get("games_week") not in weeks:
        st.session_state["games_week"] = weeks[0]
    week = st.selectbox(
        "Week",
        weeks,
        key="games_week",
        format_func=lambda value: f"Week {value}",
        persist_state="session",
    )
    weekly_games = get_weekly_games(season, int(week))
    if weekly_games.empty:
        st.info("No games are listed for this week.")
        return

    game_ids = weekly_games["game_id"].astype(str).tolist()
    if st.session_state.get("selected_game_id") not in game_ids:
        st.session_state["selected_game_id"] = game_ids[0]

    st.subheader(f"Week {week}")
    matchup_rows = [
        weekly_games.iloc[start:start + 2]
        for start in range(0, len(weekly_games), 2)
    ]
    for row_group in matchup_rows:
        cards = st.columns(2)
        for card, (_, matchup) in zip(cards, row_group.iterrows()):
            game_id = str(matchup["game_id"])
            selected = game_id == st.session_state["selected_game_id"]
            status = "Final" if _completed_game(matchup) else "Scheduled"
            with card.container(border=True):
                st.caption(
                    f"{matchup['gameday']} · {matchup['gametime']} · {status}"
                )
                st.markdown(
                    f"**{matchup['away_team']} @ {matchup['home_team']}**"
                )
                st.button(
                    "Selected matchup" if selected else "View matchup",
                    key=f"game_card_{game_id}",
                    type="primary" if selected else "secondary",
                    width="stretch",
                    on_click=_remember_selected_game,
                    args=(game_id,),
                )

    selected_game_id = st.session_state["selected_game_id"]
    game = weekly_games.loc[
        weekly_games["game_id"].astype(str) == selected_game_id
    ].iloc[0]
    is_complete = _completed_game(game)

    st.caption(
        f"Season {season} · Week {week} · {game['gameday']} · "
        f"Kickoff {game['gametime']} · "
        f"{'Completed game' if is_complete else 'Scheduled game'}"
    )
    schedule_retrieved_at = get_local_ingestion_timestamp("schedules")
    st.caption(
        "Schedule source: nflverse in DuckDB · "
        f"Retrieved: {schedule_retrieved_at or 'MISSING'}"
    )
    away_column, home_column = st.columns(2)
    with away_column:
        render_team_branding(str(game["away_team"]))
    with home_column:
        render_team_branding(str(game["home_team"]))

    if is_complete:
        score_left, score_right = st.columns(2)
        score_left.metric(str(game["away_team"]), int(game["away_score"]))
        score_right.metric(str(game["home_team"]), int(game["home_score"]))

    (
        overview_tab,
        team_tab,
        player_tab,
        scoring_tab,
        play_tab,
        matchup_tab,
    ) = st.tabs(
        [
            "Overview",
            "Team box score",
            "Player box score",
            "Scoring summary",
            "Play-by-play",
            "Matchup Breakdown",
        ],
        on_change="rerun",
    )

    game_plays: pl.DataFrame | None = None
    game_plays_error: str | None = None
    if is_complete and (overview_tab.open or scoring_tab.open or play_tab.open):
        try:
            with st.spinner("Loading recorded game play-by-play..."):
                game_plays = get_completed_game_plays(
                    selected_game_id,
                    int(season),
                )
        except Exception as error:
            game_plays_error = str(error)
    retrieval_timestamp = None
    if game_plays is not None:
        freshness = get_dataset_freshness(
            "play_by_play" if int(season) == 2026
            else f"play_by_play_{season}"
        )
        retrieval_timestamp = (
            freshness.get("retrieved_at")
            if freshness
            else None
        )

    if overview_tab.open:
        with overview_tab:
            st.subheader("Recorded game efficiency")
            if not is_complete:
                st.info("Efficiency statistics are available after the game is completed.")
            elif game_plays_error:
                st.warning(f"Game efficiency is unavailable: {game_plays_error}")
            elif game_plays is not None:
                efficiency = get_historical_team_statistics(
                    game_plays
                ).to_pandas()
                st.dataframe(
                    display_missing_values(efficiency),
                    hide_index=True,
                    alt="Recorded offensive and defensive efficiency for this game",
                )
                st.caption(
                    "EPA-based metrics are descriptive calculations, not official DVOA."
                )
                st.caption(
                    f"Source: nflverse via nflreadpy · "
                    f"Retrieved: {retrieval_timestamp or 'MISSING'}"
                )

    if team_tab.open:
        with team_tab:
            if not is_complete:
                st.info("Team box scores are available after the game is completed.")
            else:
                team_data = get_game_team_stats(selected_game_id)
                if team_data.empty:
                    st.info("Recorded team box-score statistics are unavailable.")
                else:
                    st.dataframe(
                        display_missing_values(team_data),
                        hide_index=True,
                        alt="Recorded team box-score statistics for the selected game",
                    )
                    team_export = team_data.assign(
                        game_id=selected_game_id,
                        season=int(season),
                        week=int(week),
                        source="nflverse team statistics in DuckDB",
                        retrieval_timestamp=(
                            get_local_ingestion_timestamp("team_stats")
                        ),
                        latest_included_week=int(week),
                    )
                    st.download_button(
                        "Download team box score CSV",
                        data=display_missing_values(
                            team_export
                        ).to_csv(index=False),
                        file_name=f"{selected_game_id}_team_box_score.csv",
                        mime="text/csv",
                        key=f"game_team_export_{selected_game_id}",
                    )

    if player_tab.open:
        with player_tab:
            if not is_complete:
                st.info("Player box scores are available after the game is completed.")
            else:
                player_data = get_game_player_stats(selected_game_id)
                if player_data.empty:
                    st.info("Recorded player box-score statistics are unavailable.")
                else:
                    st.dataframe(
                        display_missing_values(player_data),
                        hide_index=True,
                        alt="Recorded player box-score statistics for the selected game",
                    )
                    player_export = player_data.assign(
                        game_id=selected_game_id,
                        season=int(season),
                        week=int(week),
                        source="nflverse player statistics in DuckDB",
                        retrieval_timestamp=(
                            get_local_ingestion_timestamp("player_stats")
                        ),
                        latest_included_week=int(week),
                    )
                    st.download_button(
                        "Download player box score CSV",
                        data=display_missing_values(
                            player_export
                        ).to_csv(index=False),
                        file_name=f"{selected_game_id}_player_box_score.csv",
                        mime="text/csv",
                        key=f"game_player_export_{selected_game_id}",
                    )

    if scoring_tab.open:
        with scoring_tab:
            if not is_complete:
                st.info("Scoring details are available after the game is completed.")
            elif game_plays_error:
                st.warning(f"Scoring details are unavailable: {game_plays_error}")
            elif game_plays is not None:
                quarter_scores, reconciliation = get_quarter_scores(
                    game_plays,
                    int(game["home_score"]),
                    int(game["away_score"]),
                )
                st.caption(reconciliation)
                if quarter_scores.empty:
                    st.info("Quarter-by-quarter scoring: MISSING")
                else:
                    st.dataframe(
                        display_missing_values(quarter_scores),
                        hide_index=True,
                        alt="Recorded points scored by quarter for this game",
                    )
                scoring_events = get_scoring_drives(game_plays)
                if scoring_events.empty:
                    st.info("Recorded scoring events: MISSING")
                else:
                    st.dataframe(
                        display_missing_values(scoring_events),
                        hide_index=True,
                        alt="Recorded score changes and associated drive identifiers",
                    )
                game_metadata = {
                    key: game[key]
                    for key in (
                        "game_id",
                        "season",
                        "week",
                        "gameday",
                        "gametime",
                        "home_team",
                        "away_team",
                        "home_score",
                        "away_score",
                    )
                    if key in game.index
                }
                game_team_box = get_game_team_stats(selected_game_id)
                game_player_box = get_game_player_stats(selected_game_id)
                missing_fields = [
                    column
                    for column in DISPLAY_COLUMNS
                    if column not in game_plays.columns
                ]
                if game_team_box.empty:
                    missing_fields.append("team_box_score")
                if game_player_box.empty:
                    missing_fields.append("player_box_score")
                scoring_export = pd.concat(
                    [
                        quarter_scores.assign(record_type="quarter_score"),
                        scoring_events.assign(record_type="scoring_event"),
                    ],
                    ignore_index=True,
                    sort=False,
                )
                st.download_button(
                    "Download scoring summary CSV",
                    data=display_missing_values(
                        scoring_export
                    ).to_csv(index=False),
                    file_name=f"{selected_game_id}_scoring_summary.csv",
                    mime="text/csv",
                    key=f"game_scoring_export_{selected_game_id}",
                )
                st.download_button(
                    "Download detailed game research JSON",
                    data=historical_game_json(
                        game_metadata,
                        quarter_scores,
                        scoring_events,
                        play_by_play_table(game_plays),
                        retrieval_timestamp,
                        game_team_box,
                        game_player_box,
                        missing_fields,
                    ),
                    file_name=f"{selected_game_id}_historical_research.json",
                    mime="application/json",
                    key=f"game_research_json_{selected_game_id}",
                )

    if play_tab.open:
        with play_tab:
            if not is_complete:
                st.info("Play-by-play is available after the game is completed.")
            elif game_plays_error:
                st.warning(f"Play-by-play is unavailable: {game_plays_error}")
            elif game_plays is not None:
                pbp = play_by_play_table(game_plays)
                st.dataframe(
                    display_missing_values(pbp),
                    hide_index=True,
                    alt="Recorded play-by-play for the selected completed game",
                )
                missing_pbp_fields = [
                    column
                    for column in DISPLAY_COLUMNS
                    if column not in game_plays.columns
                ]
                if missing_pbp_fields:
                    st.caption(
                        "Unavailable play fields: "
                        + ", ".join(missing_pbp_fields)
                    )
                pbp_export = pbp.assign(
                    game_id=selected_game_id,
                    season=int(season),
                    week=int(week),
                    source="nflverse play-by-play via nflreadpy",
                    retrieval_timestamp=retrieval_timestamp,
                    latest_included_week=int(week),
                )
                st.download_button(
                    "Download play-by-play CSV",
                    data=display_missing_values(
                        pbp_export
                    ).to_csv(index=False),
                    file_name=f"{selected_game_id}_play_by_play.csv",
                    mime="text/csv",
                    key=f"game_pbp_export_{selected_game_id}",
                )

    if matchup_tab.open:
        with matchup_tab:
            render_matchup_breakdown(selected_game_id, int(season))


def render_team_advanced_statistics(season: int) -> None:
    """Render recorded team rate and defensive production statistics."""

    statistics = get_advanced_statistics(int(season))
    if statistics.empty:
        st.info("No completed-game advanced team statistics are available.")
        return

    team_options = ["League-wide"] + sorted(
        statistics["team"].dropna().astype(str).unique().tolist()
    )
    if st.session_state.get("statistics_team") not in team_options:
        st.session_state["statistics_team"] = "League-wide"
    selected_team = st.selectbox(
        "Team view",
        team_options,
        key="statistics_team",
        persist_state="session",
    )
    records = (
        statistics
        if selected_team == "League-wide"
        else statistics.loc[statistics["team"].astype(str) == selected_team]
    )
    columns = [
        "team",
        "games",
        "completion_percentage",
        "yards_per_carry",
        "defensive_sacks",
        "interceptions",
        "forced_fumbles",
        "tackles_for_loss",
        "quarterback_hits",
    ]
    records = records[[column for column in columns if column in records.columns]]
    st.dataframe(
        display_missing_values(records),
        hide_index=True,
        alt="Recorded team completion, rushing, sack, and turnover statistics",
    )
    if selected_team == "League-wide":
        metric_options = [
            column
            for column in (
                "completion_percentage",
                "yards_per_carry",
                "defensive_sacks",
                "interceptions",
                "forced_fumbles",
                "tackles_for_loss",
                "quarterback_hits",
            )
            if column in statistics.columns
        ]
        metric = st.selectbox(
            "Compare advanced statistic",
            metric_options,
            format_func=lambda value: value.replace("_", " ").title(),
            key=f"team_advanced_metric_{season}",
            persist_state="session",
        )
        st.plotly_chart(
            team_bar_chart(
                statistics,
                metric,
                metric.replace("_", " ").title(),
            ),
            width="stretch",
            alt=f"Recorded team comparison for {metric.replace('_', ' ')}",
        )
    retrieved_at = get_local_ingestion_timestamp("team_stats")
    st.caption(
        f"Season: {season} · Source: nflverse team statistics in DuckDB · "
        f"Retrieved: {retrieved_at or 'MISSING'}"
    )
    st.download_button(
        "Download this view as CSV",
        data=display_missing_values(
            records.assign(
                season=int(season),
                source="nflverse team statistics in DuckDB",
                retrieval_timestamp=retrieved_at,
            )
        ).to_csv(index=False),
        file_name=f"{season}_team_advanced_statistics.csv",
        mime="text/csv",
        key=f"team_advanced_csv_{season}",
    )
    st.download_button(
        "Download this view as JSON",
        data=historical_research_json(
            dataset="team_efficiency",
            season=int(season),
            source="nflverse team statistics in DuckDB",
            retrieval_timestamp=retrieved_at,
            latest_included_week=None,
            records=records,
            summary=None,
            missing_fields=[],
        ),
        file_name=f"{season}_team_advanced_statistics.json",
        mime="application/json",
        key=f"team_advanced_json_{season}",
    )
    with st.expander("Metric definitions"):
        st.dataframe(
            pd.DataFrame([
                {
                    "Statistic": "Completion percentage",
                    "Definition": "Completions divided by pass attempts, as a percentage.",
                },
                {
                    "Statistic": "Yards per carry",
                    "Definition": "Rushing yards divided by recorded carries.",
                },
                {
                    "Statistic": "Defensive statistics",
                    "Definition": "Recorded team totals; not adjusted for opponent strength.",
                },
            ]),
            hide_index=True,
            alt="Definitions for the displayed team advanced statistics",
        )


def render_team_offense(season: int) -> None:
    """Render recorded team offensive production and rate statistics."""

    offense = get_advanced_statistics(int(season))
    if offense.empty:
        st.info("No completed-game offensive statistics are available.")
        return

    team_options = ["League-wide"] + sorted(
        offense["team"].dropna().astype(str).unique().tolist()
    )
    if st.session_state.get("statistics_team") not in team_options:
        st.session_state["statistics_team"] = "League-wide"
    selected_team = st.selectbox(
        "Team view",
        team_options,
        key="statistics_team",
        persist_state="session",
    )
    visible = (
        offense
        if selected_team == "League-wide"
        else offense.loc[offense["team"].astype(str) == selected_team]
    )
    columns = [
        "team",
        "games",
        "passing_yards",
        "passing_yards_per_game",
        "passing_tds",
        "rushing_yards",
        "rushing_yards_per_game",
        "rushing_tds",
    ]
    visible = visible[[column for column in columns if column in visible.columns]]
    st.dataframe(
        visible,
        hide_index=True,
        alt="Recorded passing and rushing production by team",
    )
    if selected_team == "League-wide":
        metric_options = [
            column
            for column in (
                "passing_yards_per_game",
                "rushing_yards_per_game",
            )
            if column in offense.columns
        ]
        metric = st.selectbox(
            "Compare offensive statistic",
            metric_options,
            format_func=lambda value: value.replace("_", " ").title(),
            key=f"team_offense_metric_{season}",
            persist_state="session",
        )
        st.plotly_chart(
            team_bar_chart(
                offense,
                metric,
                metric.replace("_", " ").title(),
            ),
            width="stretch",
            alt=f"Recorded team comparison for {metric.replace('_', ' ')}",
        )
        st.plotly_chart(
            team_scatter_chart(offense),
            width="stretch",
            alt="Team passing and rushing production comparison",
        )


def render_team_defense(season: int) -> None:
    """Render scoring defense and recorded passing/rushing yards allowed."""

    defense = get_defensive_statistics(int(season))
    yards_allowed = get_yards_allowed(int(season))
    if defense.empty:
        st.info("No completed-game defensive statistics are available.")
        return

    team_options = ["League-wide"] + sorted(
        defense["team"].dropna().astype(str).unique().tolist()
    )
    if st.session_state.get("statistics_team") not in team_options:
        st.session_state["statistics_team"] = "League-wide"
    selected_team = st.selectbox(
        "Team view",
        team_options,
        key="statistics_team",
        persist_state="session",
    )
    if selected_team != "League-wide":
        defense = defense.loc[defense["team"].astype(str) == selected_team]
        yards_allowed = yards_allowed.loc[
            yards_allowed["team"].astype(str) == selected_team
        ]

    st.dataframe(
        defense,
        hide_index=True,
        alt="Completed-game scoring defense rankings",
    )
    st.dataframe(
        yards_allowed,
        hide_index=True,
        alt="Recorded passing and rushing yards allowed by team",
    )
    if selected_team == "League-wide":
        st.plotly_chart(
            team_bar_chart(
                defense,
                "points_allowed_per_game",
                "Points allowed per game",
                ascending=True,
            ),
            width="stretch",
            alt="Scoring defense ranked from fewest points allowed",
        )
        if not yards_allowed.empty:
            st.bar_chart(
                yards_allowed.set_index("team")[[
                    "passing_yards_allowed_per_game",
                    "rushing_yards_allowed_per_game",
                ]],
                stack=False,
                alt="Passing and rushing yards allowed per game by team",
            )
    st.caption(
        "Rank 1 represents the fewest points allowed per game."
    )


@st.cache_resource
def initialization_lock():
    return threading.Lock()


def missing_database_tables():
    with get_read_connection() as conn:
        existing = {row[0] for row in conn.execute("SHOW TABLES").fetchall()}
    return REQUIRED_TABLES - existing


def initialize_application():
    """Validate the local archive without modifying it."""

    with initialization_lock():
        if not DB_PATH.exists():
            raise RuntimeError(
                "Local database unavailable. "
                "Explicit maintenance is required."
            )
        missing = missing_database_tables()
        if missing:
            raise RuntimeError(
                "Required tables unavailable: "
                + ", ".join(sorted(missing))
                + ". Explicit maintenance is required."
            )




st.sidebar.title(
    "Sports Intelligence",
    icon=":material/sports:"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "NFL Player Predictions",
        "NBA Player Predictions",
        "Top Picks"
    ],
    key="unified_sports_navigation"
)

if page == "Dashboard":

    from sports_dashboard import render_sports_dashboard

    render_sports_dashboard()

elif page == "NFL Player Predictions":

    try:
        with st.spinner("Loading NFL predictions..."):
            initialize_application()

    except Exception as error:
        st.error(
            f"NFL initialization failed: {error}"
        )
        st.stop()

    from player_prediction_dashboard import (
        render_player_prediction_dashboard
    )

    render_player_prediction_dashboard()

elif page == "NBA Player Predictions":

    if "nba_navigation" not in st.session_state:
        st.session_state["nba_navigation"] = "Player Predictions"

    from nba.app import render_nba

    render_nba()



elif page == "Top Picks":
    from top_picks.dashboard import render_top_picks
    render_top_picks()
