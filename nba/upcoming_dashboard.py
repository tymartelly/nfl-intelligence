"""Upcoming experimental NBA projection dashboard."""

import json
import hashlib

from pathlib import Path

import pandas as pd
import streamlit as st

from nba.config import (
    NBA_DATA_DIR,
    NBA_SEASON,
    resolve_portable_path,
    resolve_report_paths,
)

REPORTS = NBA_DATA_DIR / "reports"

LABELS = {
    "pts": "Points",
    "ast": "Assists",
    "reb": "Rebounds",
    "pra": "Points + Rebounds + Assists",
    "fg3m": "Three-Pointers Made",
    "stl": "Steals",
    "blk": "Blocks",
    "dd": "Double-Double",
    "td": "Triple-Double",
}


def load_preview():

    report = resolve_report_paths(json.loads(
        (REPORTS / "nba13_preview_latest.json")
        .read_text(encoding="utf-8")
    ))

    assert report["season"] == NBA_SEASON

    assert report["status"] == (
        "PROSPECTIVE_RESEARCH_PREVIEW_READY"
    )

    directory = resolve_portable_path(report["directory"])

    candidates = pd.read_csv(
        directory / "candidates.csv",
        dtype={"game_id": str},
    )

    projections = pd.read_csv(
        directory / "projections.csv",
        dtype={"game_id": str},
    )

    probabilities = pd.read_csv(
        directory / "probabilities.csv",
        dtype={"game_id": str},
    )

    roles = pd.read_csv(
        directory / "roles.csv",
        dtype={"game_id": str},
    )

    features = pd.read_csv(
        directory / "features.csv",
        dtype={"game_id": str},
    )

    keys = ["game_id", "player_id"]

    assert not candidates.duplicated(keys).any()
    assert not projections.duplicated(keys).any()

    assert len(probabilities) == (
        report["probability_records"]
    )

    players = candidates.merge(
        projections[
            keys + ["prior_player_games"]
        ],
        on=keys,
        how="left",
        validate="one_to_one",
        suffixes=("", "_projection"),
    )

    players = players.merge(
        roles[keys + ["estimated_position"]],
        on=keys,
        how="left",
        validate="one_to_one",
    )

    players["estimated_position"] = (
        players["estimated_position"]
        .fillna("UNRESOLVED")
    )

    players["scheduled_tipoff_utc"] = pd.to_datetime(
        players["scheduled_tipoff_utc"],
        utc=True,
    )

    return report, players, probabilities, features


def render_upcoming_projections():

    st.subheader("Upcoming NBA Player Projections")

    st.warning(
        "Experimental research preview. "
        "Probabilities are uncalibrated and conditional "
        "on the player participating. Injury availability "
        "is not verified. Live inference remains disabled."
    )

    try:

        report, players, probabilities, features = (
            load_preview()
        )

    except Exception as exc:

        st.error(f"Preview unavailable: {exc}")
        return

    now = pd.Timestamp.now(tz="UTC")
    as_of = pd.Timestamp(report["as_of"])

    age_minutes = (
        now - as_of
    ).total_seconds() / 60

    st.caption(
        f"Feature cutoff: {as_of.isoformat()} | "
        f"Snapshot age: {age_minutes:.1f} minutes"
    )

    if age_minutes > 15:

        st.warning(
            "Snapshot exceeds the 15-minute research "
            "freshness threshold. Displayed results are "
            "archived previews, not current live predictions."
        )

    # Never display already-started games as upcoming.

    players = players[
        players["scheduled_tipoff_utc"] > now
    ].copy()

    if players.empty:

        st.info(
            "No future games remain in this preview. "
            "A refreshed prediction snapshot is required."
        )
        return

    eligible_keys = probabilities[
        ["game_id", "player_id"]
    ].drop_duplicates()

    players = players.merge(
        eligible_keys,
        on=["game_id", "player_id"],
        how="inner",
        validate="one_to_one",
    )

    if players.empty:

        st.info("No eligible upcoming players.")
        return

    c1, c2, c3 = st.columns(3)

    c1.metric("Eligible players", len(players))

    c2.metric(
        "Upcoming games",
        players["game_id"].nunique(),
    )

    c3.metric("Statistical categories", 9)

    position = st.selectbox(
        "Position",
        ["All", "PG", "SG", "SF", "PF", "C", "UNRESOLVED"],
        key="nba_upcoming_position",
    )

    if position != "All":

        players = players[
            players["estimated_position"] == position
        ]

    if players.empty:

        st.info("No eligible players in this position.")
        return

    game = st.selectbox(
        "Upcoming game",
        sorted(players["game_id"].unique()),
        key="nba_upcoming_game",
    )

    players = players[
        players["game_id"] == game
    ].sort_values("player_name")

    names = dict(
        zip(
            players["player_id"],
            players["player_name"],
        )
    )

    player = st.selectbox(
        "Player",
        list(names),
        format_func=lambda value: names[value],
        key="nba_upcoming_player",
    )

    row = players[
        players["player_id"] == player
    ].iloc[0]

    st.caption(
        f"Estimated position: "
        f"{row['estimated_position']} | "
        f"Tipoff: {row['scheduled_tipoff_utc']} UTC"
    )

    target = st.selectbox(
        "Statistical category",
        list(LABELS),
        format_func=lambda value: LABELS[value],
        key="nba_upcoming_target",
    )

    lines = probabilities[
        (probabilities["game_id"] == game)
        & (probabilities["player_id"] == player)
        & (probabilities["target"] == target)
    ].sort_values("threshold")

    if lines.empty:

        st.info("No probabilities available.")
        return

    threshold = st.selectbox(
        "Threshold",
        lines["threshold"].tolist(),
        format_func=lambda value: f"{value:g}+",
        key="nba_upcoming_threshold",
    )

    selected = lines[
        lines["threshold"] == threshold
    ].iloc[0]

    c1, c2, c3 = st.columns(3)

    if target in ("dd", "td"):

        c1.metric(
            "Projected event probability",
            f"{selected['simulation_mean']:.1%}",
        )

    else:

        c1.metric(
            "Simulated projection",
            f"{selected['simulation_mean']:.2f}",
        )

    c2.metric(
        "Probability YES",
        f"{selected['probability_yes']:.1%}",
    )

    c3.metric(
        "Probability NO",
        f"{selected['probability_no']:.1%}",
    )

    st.caption(
        "80% simulated interval: "
        f"{selected['interval_80_lower']:.1f} - "
        f"{selected['interval_80_upper']:.1f}"
    )

    feature_row = features[
        (features["game_id"] == game)
        & (features["player_id"] == player)
    ]

    if not feature_row.empty:

        feature_row = feature_row.iloc[0]

        minutes = feature_row.get(
            "projected_minutes_baseline"
        )

        average = feature_row.get(
            f"season_{target}_mean"
        )

        c1, c2 = st.columns(2)

        if pd.notna(minutes):

            c1.metric(
                "Projected minutes",
                f"{minutes:.1f}",
            )

        if pd.notna(average):

            c2.metric(
                "Season average",
                (
                    f"{average:.1%}"
                    if target in ("dd", "td")
                    else f"{average:.2f}"
                ),
            )

    st.subheader("Alternate thresholds")

    display = lines[
        [
            "threshold",
            "probability_yes",
            "probability_no",
        ]
    ].copy()

    for column in (
        "probability_yes",
        "probability_no",
    ):

        display[column] = display[column].map(
            lambda value: f"{value:.1%}"
        )

    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
    )

    if len(lines) > 1:

        st.line_chart(
            lines.set_index("threshold")[
                "probability_yes"
            ]
        )

