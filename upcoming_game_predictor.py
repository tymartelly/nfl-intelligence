"""Local-only predictor placeholder and independent manual decision tools.

The candidate stays disabled until an independently verified walk-forward
backtest can enforce the completed-game cutoff. No forecasts are generated.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import pandas as pd
import streamlit as st

import database
from forecast_dashboard import PRELIMINARY_BANNER
from prediction_pipeline import parse_kickoff_utc

EASTERN = ZoneInfo("America/New_York")


def next_scheduled_week(database_path: Path, now: datetime) -> pd.DataFrame:
    """Return upcoming regular-season games whose pregame cutoff has not passed."""
    columns = ["season", "week", "away_team", "home_team", "kickoff_et"]
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Current time must include a timezone.")
    if not database_path.exists():
        raise FileNotFoundError(f"Local database is missing: {database_path}")
    with duckdb.connect(str(database_path), read_only=True, config={
        "threads": "1", "memory_limit": "64MiB",
    }) as connection:
        tables = {row[0] for row in connection.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'main'"
        ).fetchall()}
        if "schedules" not in tables:
            raise ValueError("The local database has no schedules table.")
        games = connection.execute("""
            SELECT season, week, gameday, gametime, away_team, home_team
            FROM schedules
            WHERE game_type = 'REG' AND home_score IS NULL AND away_score IS NULL
            ORDER BY season, week, gameday, gametime, game_id
        """).fetchdf()

    eligible = []
    cutoff = now.astimezone(timezone.utc) + timedelta(minutes=60)
    for game in games.to_dict("records"):
        kickoff = parse_kickoff_utc(game)
        if kickoff <= cutoff:
            continue
        eligible.append({
            "season": int(game["season"]), "week": int(game["week"]),
            "away_team": str(game["away_team"]), "home_team": str(game["home_team"]),
            "kickoff": kickoff,
        })
    if not eligible:
        return pd.DataFrame(columns=columns)
    first = min(eligible, key=lambda game: game["kickoff"])
    week = [
        game for game in eligible
        if (game["season"], game["week"]) == (first["season"], first["week"])
    ]
    for game in week:
        game["kickoff_et"] = game.pop("kickoff").astimezone(EASTERN).strftime(
            "%Y-%m-%d %I:%M %p ET"
        )
    return pd.DataFrame(week, columns=columns)


def render_upcoming_game_predictor() -> None:
    st.title("Upcoming Game Predictor", icon=":material/sports_football:")
    st.warning(PRELIMINARY_BANNER)
    st.error(
        "Candidate and Elo comparison: N/A. No candidate backtest has been run: "
        "the local historical data does not establish when games completed. "
        "Earlier-week labels alone cannot verify the 60-minute cutoff. "
        "No predictions are generated on this page."
    )
    st.caption(
        "Candidate data version: N/A · Latest completed week used: N/A · "
        "Historical source vintages are unverified."
    )
    try:
        games = next_scheduled_week(database.DB_PATH, datetime.now(timezone.utc))
    except (duckdb.Error, OSError, ValueError, TypeError) as error:
        st.error(f"Local schedule is unavailable: {error}")
    else:
        if games.empty:
            st.info("No eligible upcoming games are available in the local schedule.")
        else:
            st.subheader(
                f"Season {games.iloc[0]['season']} · Week {games.iloc[0]['week']}"
            )
            st.dataframe(
                games, hide_index=True,
                alt="Upcoming local schedule, with kickoff times in US Eastern",
            )
    st.subheader("Research feature status")
    st.info(
        "N/A for the candidate until the cutoff-safe backtest is complete: "
        "success rate, CPOE, aDOT, WEPA-style EPA, PROE, sack/QB-hit pressure "
        "proxy and defense versus position. The local archive contains these "
        "fields, but cannot establish game completion times. QB CPOE requires "
        "at least 100 dropbacks. WEPA-style uses configured weights and is not "
        "the original WEPA. Pressure is a proxy; position labels are preliminary."
    )
    st.caption(
        "Descriptive matchup and hit-rate sheets are under Statistics → Research "
        "Tools; they are not cutoff-verified inputs to a candidate prediction. "
        "DVOA and PFF grades are unavailable and require a licence."
    )
    st.subheader("Contract calculator")
    st.info(
        "The manual contract and bankroll calculator has been disabled. "
        "NFL Intelligence is a research-only system and does not provide "
        "wagering functionality."
    )
