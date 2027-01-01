
import json
import hashlib
import duckdb
import pandas as pd
import streamlit as st

from pathlib import Path
from nba.config import (
    NBA_DATA_DIR,
    NBA_SEASON,
    resolve_report_paths,
    resolve_portable_path,
)
from nba.research.defensive_rankings import (
    defensive_rankings,
    positional_defense,
    individual_matchups,
)

REPORTS = NBA_DATA_DIR / "reports"

TARGETS = [
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td",
]


def read_report(name):
    return resolve_report_paths(json.loads(
        (REPORTS / name).read_text(encoding="utf-8")
    ))


def fingerprint(path):
    with open(path, "rb") as handle:
        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()


@st.cache_data(show_spinner=False)
def verify_database(path, expected, size, modified):
    assert fingerprint(path) == expected.upper()
    return True


def get_database():
    report = read_report(
        "full_season_research_latest.json"
    )

    path = Path(report["database"])
    stat = path.stat()

    verify_database(
        str(path),
        report["database_sha256"],
        stat.st_size,
        stat.st_mtime_ns,
    )

    return path


def query(sql, params=None):
    with duckdb.connect(
        str(get_database()), read_only=True
    ) as conn:
        return conn.execute(
            sql, params or []
        ).fetchdf()


def show_table(frame):
    st.dataframe(
        frame,
        hide_index=True,
        width="stretch",
    )


def team_directory():
    return query("""
        SELECT team_id, abbreviation, team_name
        FROM nba_teams
        ORDER BY team_name
    """)


def player_directory():
    return query("""
        SELECT player_id, player_name
        FROM nba_players
        ORDER BY player_name
    """)


def schedule():
    return query("""
        SELECT
            s.game_id,
            s.game_date,
            s.scheduled_tipoff_utc,
            h.abbreviation AS home_team,
            a.abbreviation AS away_team,
            s.home_score,
            s.away_score,
            s.game_status,
            s.retrieved_at
        FROM nba_schedule s
        JOIN nba_teams h
            ON h.team_id = s.home_team_id
        JOIN nba_teams a
            ON a.team_id = s.away_team_id
        WHERE s.season = ?
        ORDER BY s.game_date, s.game_id
    """, [NBA_SEASON])


def snapshot_notice():
    st.caption(
        "Historical research snapshot | "
        "2026-27 regular season only"
    )

    st.warning(
        "Data is not automatically refreshed. "
        "Upcoming schedules and rosters may be stale. "
        "Live predictions remain disabled."
    )


def render_dashboard():
    games = schedule()

    completed = games[
        games["game_status"] == 3
    ]

    outcomes = query("""
        SELECT COUNT(*) AS appearances,
               COUNT(DISTINCT player_id) AS players
        FROM nba_player_game_outcomes
        WHERE season = ?
    """, [NBA_SEASON]).iloc[0]

    a, b, c, d = st.columns(4)

    a.metric("NBA Teams", len(team_directory()))
    b.metric("Completed Games", len(completed))
    c.metric(
        "Player Appearances",
        int(outcomes["appearances"])
    )
    d.metric(
        "Registered Players",
        len(player_directory())
    )

    st.subheader("Statistical projection engine")

    a, b, c = st.columns(3)

    a.metric("Statistical Features", 124)
    b.metric("Feature Groups", 15)
    c.metric("Prediction Categories", 9)

    st.subheader("Most recent completed games")

    show_table(
        completed.sort_values(
            "game_date", ascending=False
        ).head(20)
    )

    st.subheader("Snapshot coverage")

    st.write({
        "season": NBA_SEASON,
        "latest_completed_game": str(
            completed["game_date"].max()
        ),
        "schedule_retrieved_at": str(
            games["retrieved_at"].max()
        ),
        "live_predictions_enabled": False,
    })


def render_game_center():
    games = schedule()

    mode = st.radio(
        "Game status",
        ["Scheduled in snapshot", "Completed", "All"],
        horizontal=True,
    )

    if mode == "Scheduled in snapshot":
        games = games[games["game_status"] == 1]

    elif mode == "Completed":
        games = games[games["game_status"] == 3]

    teams = team_directory()["abbreviation"].tolist()

    team = st.selectbox(
        "Team",
        ["All teams"] + teams,
    )

    if team != "All teams":
        games = games[
            (games["home_team"] == team)
            | (games["away_team"] == team)
        ]

    if games.empty:
        st.info("No games match the filters.")
        return

    show_table(games)


def render_team_statistics():
    frame = query("""
        SELECT
            t.abbreviation AS team,
            COUNT(*) AS games,
            AVG(p.points) AS points,
            AVG(p.assists) AS assists,
            AVG(p.rebounds) AS rebounds,
            AVG(p.steals) AS steals,
            AVG(p.blocks) AS blocks,
            AVG(p.three_pointers_made) AS threes,
            AVG(p.total_team_turnovers) AS turnovers,
            SUM(p.field_goals_made)::DOUBLE
                / NULLIF(SUM(p.field_goals_attempted),0)
                AS fg_pct,
            SUM(p.three_pointers_made)::DOUBLE
                / NULLIF(SUM(p.three_pointers_attempted),0)
                AS three_pct
        FROM nba_team_game_traditional p
        JOIN nba_teams t ON t.team_id = p.team_id
        WHERE p.season = ?
        GROUP BY t.abbreviation
        ORDER BY points DESC
    """, [NBA_SEASON])

    st.caption(
        "Per-game averages; shooting percentages "
        "weighted by attempts."
    )

    show_table(frame.round(3))

    metric = st.selectbox(
        "Compare teams",
        [
            "points", "assists", "rebounds",
            "steals", "blocks", "threes", "turnovers",
        ],
    )

    st.bar_chart(
        frame.set_index("team")[metric]
    )


def render_advanced_statistics():
    mode = st.radio(
        "Statistical level",
        ["Teams", "Players"],
        horizontal=True,
    )

    dataset = st.selectbox(
        "Advanced dataset",
        [
            "Efficiency", "Tracking", "Hustle",
            "Scoring", "Four Factors",
        ],
    )

    suffix = {
        "Efficiency": "advanced",
        "Tracking": "tracking",
        "Hustle": "hustle",
        "Scoring": "scoring",
        "Four Factors": "four_factors",
    }[dataset]

    level = "team" if mode == "Teams" else "player"

    table = f"nba_{level}_game_{suffix}"

    frame = query(
        f"SELECT * FROM {table} WHERE season = ?",
        [NBA_SEASON],
    )

    if "minutes" in frame.columns:
        frame = frame[frame["minutes"] > 0]

    if frame.empty:
        st.info("No eligible statistical records.")
        return

    identity = (
        "team_id" if mode == "Teams" else "player_id"
    )

    metrics = [
        column
        for column in frame.select_dtypes(
            include="number"
        ).columns
        if column not in [
            "team_id", "player_id", "minutes"
        ]
    ]

    if not metrics:
        st.info("No numerical statistics available.")
        return

    grouped = frame.groupby(identity)

    summary = grouped[metrics].mean().reset_index()

    summary["games"] = grouped.size().values

    directory = (
        team_directory()
        if mode == "Teams"
        else player_directory()
    )

    summary = summary.merge(
        directory, on=identity, how="left"
    )

    label = (
        "abbreviation"
        if mode == "Teams"
        else "player_name"
    )

    metric = st.selectbox(
        "Rank by", metrics
    )

    minimum = st.number_input(
        "Minimum appearances",
        min_value=1,
        max_value=50,
        value=5,
    )

    summary = summary[
        summary["games"] >= minimum
    ]

    st.caption(
        "Descriptive game-level averages. "
        "Efficiency ratings are not possession-weighted."
    )

    show_table(
        summary[
            [label, "games"] + metrics
        ].sort_values(
            metric, ascending=False
        ).round(3)
    )


def render_defensive_rankings():
    games = schedule()

    cutoff = (
        pd.Timestamp(
            games.loc[
                games["game_status"] == 3,
                "game_date"
            ].max()
        ) + pd.Timedelta(days=1)
    ).date()

    mode = st.radio(
        "Defensive analysis",
        [
            "Team defense",
            "Source-position defense",
            "Individual matchups",
        ],
        horizontal=True,
    )

    with duckdb.connect(
        str(get_database()), read_only=True
    ) as conn:

        if mode == "Team defense":
            frame = defensive_rankings(
                conn, cutoff
            )

        elif mode == "Source-position defense":
            frame = positional_defense(
                conn, cutoff
            )

        else:
            frame = individual_matchups(
                conn, cutoff
            )

    if "team_id" in frame.columns:
        frame = frame.merge(
            team_directory(),
            on="team_id",
            how="left",
        )

    for column in [
        "offensive_player_id",
        "defensive_player_id",
    ]:
        if column in frame.columns:
            names = player_directory().rename(
                columns={
                    "player_id": column,
                    "player_name": column.replace(
                        "_id", "_name"
                    ),
                }
            )

            frame = frame.merge(
                names, on=column, how="left"
            )

    st.caption(
        f"Completed games before {cutoff}. "
        "Source positions may be broad or unresolved."
    )

    show_table(frame)


def render_player_statistics():
    players = player_directory()

    history = query("""
        SELECT
            o.*,
            s.game_date,
            t.abbreviation AS team
        FROM nba_player_game_outcomes o
        JOIN nba_schedule s
            ON s.game_id = o.game_id
        JOIN nba_teams t
            ON t.team_id = o.team_id
        WHERE o.season = ?
    """, [NBA_SEASON])

    mode = st.radio(
        "Player statistics",
        ["League leaders", "Individual player"],
        horizontal=True,
    )

    target = st.selectbox(
        "Statistic", TARGETS
    )

    if mode == "League leaders":
        grouped = history.groupby("player_id")

        summary = grouped[
            ["minutes"] + TARGETS
        ].mean().reset_index()

        summary["games"] = grouped.size().values

        summary = summary.merge(
            players, on="player_id", how="left"
        )

        minimum = st.number_input(
            "Minimum games",
            min_value=1,
            max_value=50,
            value=5,
        )

        summary = summary[
            summary["games"] >= minimum
        ]

        show_table(
            summary.sort_values(
                target, ascending=False
            ).round(3)
        )

        return

    names = players.set_index(
        "player_id"
    )["player_name"].to_dict()

    player = st.selectbox(
        "Player",
        list(names),
        format_func=lambda value: names[value],
    )

    frame = history[
        history["player_id"] == player
    ].sort_values("game_date")

    if frame.empty:
        st.info("No completed appearances.")
        return

    a, b, c = st.columns(3)

    a.metric(
        "Season Average",
        f"{frame[target].mean():.2f}"
    )

    b.metric(
        "Last 5 Average",
        f"{frame.tail(5)[target].mean():.2f}"
    )

    c.metric("Games Played", len(frame))

    st.line_chart(
        frame.set_index("game_date")[target]
    )

    show_table(
        frame[
            ["game_date", "team", "minutes"] + TARGETS
        ].sort_values(
            "game_date", ascending=False
        )
    )


def render_matchup_research():
    teams = team_directory()

    names = teams.set_index(
        "team_id"
    )["team_name"].to_dict()

    home = st.selectbox(
        "First team",
        list(names),
        format_func=lambda value: names[value],
    )

    away = st.selectbox(
        "Second team",
        [key for key in names if key != home],
        format_func=lambda value: names[value],
    )

    frame = query("""
        SELECT
            s.game_date,
            h.abbreviation AS home_team,
            a.abbreviation AS away_team,
            s.home_score,
            s.away_score
        FROM nba_schedule s
        JOIN nba_teams h
            ON h.team_id = s.home_team_id
        JOIN nba_teams a
            ON a.team_id = s.away_team_id
        WHERE s.season = ?
          AND s.game_status = 3
          AND (
            (s.home_team_id = ? AND s.away_team_id = ?)
            OR
            (s.home_team_id = ? AND s.away_team_id = ?)
          )
        ORDER BY s.game_date DESC
    """, [NBA_SEASON, home, away, away, home])

    st.subheader("Current-season head-to-head games")

    if frame.empty:
        st.info("No completed head-to-head games.")
    else:
        show_table(frame)

    st.subheader("Team efficiency comparison")

    comparison = query("""
        SELECT
            t.team_name,
            COUNT(*) AS games,
            AVG(a.offensive_rating) AS offensive_rating,
            AVG(a.defensive_rating) AS defensive_rating,
            AVG(a.net_rating) AS net_rating,
            AVG(a.pace) AS pace,
            AVG(a.true_shooting_percentage) AS true_shooting
        FROM nba_team_game_advanced a
        JOIN nba_teams t ON t.team_id = a.team_id
        WHERE a.season = ?
          AND a.team_id IN (?, ?)
        GROUP BY t.team_name
    """, [NBA_SEASON, home, away])

    show_table(comparison.round(3))

    st.caption(
        "Descriptive season averages, "
        "not prospective matchup predictions."
    )


def render_historical_games():
    games = schedule()

    games = games[
        games["game_status"] == 3
    ].sort_values(
        "game_date", ascending=False
    )

    labels = {
        row.game_id:
            f"{row.game_date:%Y-%m-%d} | "
            f"{row.away_team} @ {row.home_team}"
        for row in games.itertuples()
    }

    if not labels:
        st.info("No completed games.")
        return

    game = st.selectbox(
        "Completed game",
        list(labels),
        format_func=lambda value: labels[value],
    )

    show_table(
        games[games["game_id"] == game]
    )

    box = query("""
        SELECT
            p.player_name,
            t.abbreviation AS team,
            o.minutes,
            o.pts, o.ast, o.reb, o.pra,
            o.fg3m, o.stl, o.blk, o.dd, o.td
        FROM nba_player_game_outcomes o
        JOIN nba_players p
            ON p.player_id = o.player_id
        JOIN nba_teams t
            ON t.team_id = o.team_id
        WHERE o.season = ?
          AND o.game_id = ?
        ORDER BY team, pts DESC
    """, [NBA_SEASON, game])

    st.subheader("Player box score")

    show_table(box)

    if st.checkbox("Show play-by-play"):

        show_table(query("""
            SELECT *
            FROM nba_play_by_play
            WHERE season = ?
              AND game_id = ?
            ORDER BY source_row_number
        """, [NBA_SEASON, game]))


def render_data_center():
    st.subheader("Verified research database")

    st.code(str(get_database()))

    st.success(
        "Foundation database fingerprint verified."
    )

    frame = query("""
        SELECT
            dataset_name,
            source,
            COUNT(*) AS source_records,
            SUM(row_count) AS reported_rows,
            MIN(retrieved_at) AS earliest_retrieval,
            MAX(retrieved_at) AS latest_retrieval
        FROM nba_source_lineage
        WHERE season = ?
        GROUP BY dataset_name, source
        ORDER BY dataset_name
    """, [NBA_SEASON])

    show_table(frame)

    st.info(
        "Automatic synchronization is disabled. "
        "This page does not modify any database."
    )


def render_data_quality():
    st.subheader("Validation gates")

    st.warning(
        "Strict point-in-time validation has not passed. "
        "Experimental research is not production approval."
    )

    reports = [
        "full_season_temporal_validation.json",
        "nba07_source_availability.json",
        "nba07_permanent_validation.json",
        "data_quality_restrictions.json",
        "participation_exception.json",
    ]

    for name in reports:
        with st.expander(name):
            st.json(read_report(name))

    research = read_report(
        "full_season_research_latest.json"
    )

    coverage = pd.read_csv(
        resolve_portable_path(research["output_directory"])
        / "feature_coverage.csv"
    )

    st.subheader("Statistical feature coverage")

    show_table(coverage)

    injuries = query("""
        SELECT COUNT(*) AS records
        FROM nba_injury_snapshots
        WHERE season = ?
    """, [NBA_SEASON]).iloc[0]["records"]

    st.metric(
        "Foundation Injury Records",
        int(injuries)
    )

    st.warning(
        "Injury availability is unverified. "
        "Missing injury records do not establish health."
    )


PAGES = {
    "Dashboard": render_dashboard,
    "Game Center": render_game_center,
    "Team Statistics": render_team_statistics,
    "Advanced Statistics": render_advanced_statistics,
    "Defensive Rankings": render_defensive_rankings,
    "Player Statistics": render_player_statistics,
    "Matchup Research": render_matchup_research,
    "Historical Games": render_historical_games,
    "Data Center": render_data_center,
    "Data Quality Center": render_data_quality,
}


def render_research_page(page):
    st.title(page)
    snapshot_notice()
    PAGES[page]()
