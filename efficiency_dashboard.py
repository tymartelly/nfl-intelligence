"""Streamlit interface for historical 2026 team efficiency."""

from datetime import datetime, timezone

import pandas as pd
import polars as pl
import streamlit as st

from data_freshness import get_dataset_freshness
from efficiency_provider import get_data_summary, load_historical_plays
from efficiency_stats import (
    get_historical_passing_rushing_csv,
    get_historical_passing_rushing_splits,
    get_historical_team_statistics,
    get_historical_team_statistics_csv,
    get_league_averages,
    get_sample_size_warnings,
)
from team_branding import render_team_branding


STATISTIC_DEFINITIONS: list[dict[str, str]] = [
    {
        "Statistic": "Total plays",
        "Definition": (
            "Count of eligible pass and run plays. A play is attributed "
            "once to its offense and once to its opposing defense."
        ),
        "Denominator": "Count; each eligible play is one play",
    },
    {
        "Statistic": "Passing / rushing plays",
        "Definition": "Eligible plays classified as pass or run.",
        "Denominator": "Count; not a rate",
    },
    {
        "Statistic": "EPA per play",
        "Definition": "Sum of recorded EPA divided by the EPA play count.",
        "Denominator": "Plays with finite, non-missing EPA",
    },
    {
        "Statistic": "Total EPA",
        "Definition": "Sum of finite recorded expected points added.",
        "Denominator": (
            "Unavailable when no eligible play has finite, non-missing EPA"
        ),
    },
    {
        "Statistic": "EPA plays",
        "Definition": "Eligible plays with finite, non-missing EPA.",
        "Denominator": "Count",
    },
    {
        "Statistic": "Success rate",
        "Definition": (
            "Successful plays divided by valid success indicators, "
            "expressed as a percentage."
        ),
        "Denominator": "Plays whose success value is 0 or 1",
    },
    {
        "Statistic": "Successful / success plays",
        "Definition": (
            "Successful plays count valid success values of 1. Success "
            "plays count all valid success values of 0 or 1."
        ),
        "Denominator": (
            "Successful plays are the numerator; success plays are the "
            "denominator for success rate"
        ),
    },
    {
        "Statistic": "Explosive play rate",
        "Definition": (
            "Explosive plays divided by plays with recorded yards, "
            "expressed as a percentage. Explosive: pass gains of 20+ "
            "yards or run gains of 10+ yards."
        ),
        "Denominator": "Eligible plays with finite, non-missing yards gained",
    },
    {
        "Statistic": "Explosive plays",
        "Definition": (
            "Count of explosive pass and run plays using the thresholds above."
        ),
        "Denominator": "Numerator for explosive play rate",
    },
    {
        "Statistic": "Yards plays",
        "Definition": "Eligible plays with finite, non-missing yards gained.",
        "Denominator": "Count",
    },
    {
        "Statistic": "Yards per play",
        "Definition": "Total recorded yards divided by yards plays.",
        "Denominator": "Eligible plays with finite, non-missing yards gained",
    },
    {
        "Statistic": "Total yards",
        "Definition": "Sum of finite recorded yards gained.",
        "Denominator": (
            "Unavailable when no eligible play has finite, non-missing yards"
        ),
    },
    {
        "Statistic": "Passing / rushing yards",
        "Definition": (
            "Sum of recorded yards gained on pass plays or run plays."
        ),
        "Denominator": (
            "Not a rate; null when no yards are recorded for that split"
        ),
    },
    {
        "Statistic": "Passing / rushing yards plays",
        "Definition": (
            "Pass / run plays with finite, non-missing yards gained."
        ),
        "Denominator": "Count contributing to passing / rushing yard totals",
    },
    {
        "Statistic": "Games",
        "Definition": "Distinct completed games represented in the category.",
        "Denominator": "Count",
    },
]


def _format_timestamp(value: object) -> str:
    """Format a provider retrieval time consistently in UTC."""

    if not value:
        return "Unavailable"
    try:
        timestamp = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
    except ValueError:
        return str(value)
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    return timestamp.astimezone(timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )


def _display_value(value: object, precision: int = 2) -> str:
    """Render a finite number or an explicit unavailable marker."""

    if value is None or pd.isna(value):
        return "Unavailable"
    return f"{float(value):,.{precision}f}"


def _display_table(data: pl.DataFrame) -> pd.DataFrame:
    """Convert null table values to an explicit unavailable label."""

    frame = data.to_pandas()
    return frame.astype(object).where(pd.notna(frame), "Unavailable")


def _render_definitions() -> None:
    """Display formulas and denominators for the dashboard's statistics."""

    st.subheader("Statistical definitions")
    st.dataframe(
        pd.DataFrame(STATISTIC_DEFINITIONS),
        hide_index=True,
        alt="Definitions and denominators for historical efficiency statistics",
    )
    st.caption(
        "EPA-based metrics are recorded nflverse EPA, not official DVOA. "
        "League reference rates are calculated from all eligible plays "
        "through the selected week, rather than averaging team rates."
    )


def render_efficiency_dashboard(season: int = 2026) -> None:
    """Render completed-game selection and team efficiency for one season."""

    st.subheader("Game efficiency")
    st.caption(
        f"{season} NFL regular season · completed games only · "
        "nflverse play-by-play via nflreadpy"
    )

    try:
        plays = load_historical_plays(season)
    except Exception as error:
        st.error(f"Unable to load {season} historical data: {error}")
        return

    if plays.is_empty():
        st.warning(
            f"No completed {season} regular-season records are available."
        )
        return

    summary = get_data_summary(plays)
    freshness_name = (
        "play_by_play" if season == 2026 else f"play_by_play_{season}"
    )
    freshness = get_dataset_freshness(freshness_name)
    retrieval_timestamp = (
        summary["loaded_at"]
        or (freshness.get("retrieved_at") if freshness else None)
    )
    weeks = sorted(int(week) for week in plays["week"].unique().to_list())
    if not weeks:
        st.warning("No completed-game weeks are available in this dataset.")
        return

    filter_columns = st.columns(3)
    with filter_columns[0]:
        through_week = st.selectbox(
            "Include completed games through week",
            weeks,
            index=len(weeks) - 1,
            key=f"efficiency_through_week_{season}",
            persist_state="session",
        )

    historical_plays = plays.filter(pl.col("week") <= through_week)
    if historical_plays.is_empty():
        st.warning("No completed-game records are available through that week.")
        return

    games = (
        historical_plays.select(["game_id", "week"])
        .unique()
        .sort(["week", "game_id"])
    )
    game_weeks = {
        row["game_id"]: int(row["week"])
        for row in games.to_dicts()
    }

    with filter_columns[1]:
        selected_game = st.selectbox(
            "Completed game",
            list(game_weeks),
            format_func=lambda game_id: (
                f"Week {game_weeks[game_id]} · {game_id}"
            ),
            key=f"efficiency_game_{season}",
            persist_state="session",
        )

    team_statistics = get_historical_team_statistics(historical_plays)
    teams = sorted(team_statistics["team"].unique().to_list())
    with filter_columns[2]:
        selected_team = st.selectbox(
            "Historical team",
            teams,
            key=f"efficiency_team_{season}",
            persist_state="session",
        )

    latest_week = int(historical_plays["week"].max())
    freshness_label = (
        freshness.get("classification", "unverified")
        if freshness
        else "unverified"
    )
    st.caption(
        f"Season: {summary['season']} · Latest included week: {latest_week} "
        f"· Source: {summary['source']} · "
        f"Retrieved: {_format_timestamp(retrieval_timestamp)} · "
        f"Freshness: {freshness_label}"
    )

    selected_statistics = team_statistics.filter(
        pl.col("team") == selected_team
    )
    render_team_branding(selected_team)
    st.subheader(f"{selected_team} season-to-date performance")

    profile_columns = st.columns(2)
    for column, side in zip(profile_columns, ("Offense", "Defense")):
        row = selected_statistics.filter(pl.col("side") == side)
        if row.is_empty():
            continue
        values = row.row(0, named=True)
        with column:
            st.markdown(f"**{side}**")
            metrics = st.columns(3)
            metrics[0].metric("Total plays", f"{values['total_plays']:,}")
            metrics[1].metric(
                "EPA per play",
                _display_value(values["epa_per_play"], 3),
            )
            metrics[2].metric(
                "Success rate",
                (
                    f"{_display_value(values['success_rate'])}%"
                    if values["success_rate"] is not None
                    else "Unavailable"
                ),
            )

    for warning in get_sample_size_warnings(
        team_statistics,
        selected_team,
    ):
        st.warning(warning, title="Small sample")

    game_plays = historical_plays.filter(
        pl.col("game_id") == selected_game
    )
    game_statistics = get_historical_team_statistics(game_plays)
    game_splits = get_historical_passing_rushing_splits(game_plays)
    selected_splits = get_historical_passing_rushing_splits(
        historical_plays
    ).filter(pl.col("team") == selected_team)
    league_averages = get_league_averages(historical_plays)
    game_export = game_statistics.with_columns([
        pl.lit(summary["season"]).alias("season"),
        pl.lit(latest_week).alias("latest_included_week"),
        pl.lit(game_weeks[selected_game]).alias("game_week"),
    ]).select([
        "season",
        "latest_included_week",
        "game_week",
        *game_statistics.columns,
    ])

    tab_overview, tab_game, tab_splits, tab_league, tab_export = st.tabs([
        "All teams",
        "Selected game",
        "Passing and rushing",
        "League averages",
        "CSV export",
    ])

    with tab_overview:
        st.dataframe(
            _display_table(team_statistics),
            hide_index=True,
            alt=(
                f"{season} completed-game offensive and defensive efficiency "
                "for every team through the selected week"
            ),
        )

    with tab_game:
        st.subheader(f"Completed game · Week {game_weeks[selected_game]}")
        st.dataframe(
            _display_table(game_statistics),
            hide_index=True,
            alt=(
                "Offensive and defensive statistics for both teams in "
                "the selected completed game"
            ),
        )
        st.dataframe(
            _display_table(game_splits),
            hide_index=True,
            alt=(
                "Passing and rushing statistics for each offense and "
                "defense in the selected completed game"
            ),
        )
        offensive_yards = (
            game_statistics.filter(pl.col("side") == "Offense")
            .select(["team", "total_yards"])
            .to_pandas()
        )
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis"},
                "dataset": {"source": offensive_yards},
                "xAxis": {"type": "category"},
                "yAxis": {"type": "value", "name": "Yards"},
                "series": [{
                    "type": "bar",
                    "encode": {"x": "team", "y": "total_yards"},
                }],
            },
            alt="Recorded offensive yards by team in the selected completed game",
        )

    with tab_splits:
        st.dataframe(
            _display_table(selected_splits),
            hide_index=True,
            alt=(
                f"Historical passing and rushing efficiency for "
                f"{selected_team} through week {latest_week}"
            ),
        )

    with tab_league:
        st.dataframe(
            _display_table(league_averages),
            hide_index=True,
            alt=(
                f"{season} league-wide overall, passing, and rushing "
                "reference statistics through the selected week"
            ),
        )

    with tab_export:
        st.download_button(
            "Download all team efficiency statistics",
            data=get_historical_team_statistics_csv(
                historical_plays
            ),
            file_name=(
                f"{season}_historical_team_efficiency_through_week_"
                f"{latest_week}.csv"
            ),
            mime="text/csv",
            key="efficiency_team_csv",
        )
        st.download_button(
            "Download passing and rushing splits",
            data=get_historical_passing_rushing_csv(
                historical_plays
            ),
            file_name=(
                f"{season}_historical_passing_rushing_through_week_"
                f"{latest_week}.csv"
            ),
            mime="text/csv",
            key="efficiency_splits_csv",
        )
        st.download_button(
            "Download selected game statistics",
            data=game_export.write_csv(),
            file_name=f"{selected_game}_efficiency.csv",
            mime="text/csv",
            key="efficiency_game_csv",
        )

    with st.expander("Statistical definitions and denominators"):
        _render_definitions()

    st.caption(
        "Small-sample guidance: fewer than 150 eligible plays for either "
        "the selected team's offense or defense. Missing or invalid source "
        "values remain unavailable and are excluded from the relevant "
        "denominator. This historical dashboard does not produce "
        "predictions or wagering recommendations."
    )
