
import duckdb
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from database import CURRENT_DB_PATH
from player_dashboard_config import (
    TARGET_LABELS,
    TARGET_SOURCE_COLUMNS,
)

STAT_COLUMNS = {
    "passing_yards": "passing_yards",
    "passing_attempts": "attempts",
    "attempts": "attempts",
    "passing_completions": "completions",
    "completions": "completions",
    "rushing_yards": "rushing_yards",
    "rushing_attempts": "carries",
    "carries": "carries",
    "receiving_yards": "receiving_yards",
    "receptions": "receptions",
    "targets": "targets",
    "receiving_targets": "targets",
    "passing_tds": "passing_tds",
    "rushing_tds": "rushing_tds",
    "receiving_tds": "receiving_tds",
    "passing_interceptions": "passing_interceptions",
}

TEAM_ALIASES = {
    "LA": "lar",
    "LAR": "lar",
    "JAC": "jax",
    "JAX": "jax",
    "WSH": "wsh",
    "WAS": "wsh",
}


def load_nfl_chart_history(
    game, player, target, source_column=None
):

    if int(game["season"]) != 2026:
        raise ValueError("Only 2026 data is supported.")

    column = (
        STAT_COLUMNS.get(target)
        or STAT_COLUMNS.get(source_column)
        or STAT_COLUMNS.get(
            TARGET_SOURCE_COLUMNS.get(target)
        )
    )

    if column is None:
        raise ValueError(
            f"Unsupported statistic: {target}"
        )

    query = f"""
        SELECT
            p.season,
            p.game_id,
            p.player_id,
            p.team,
            p.opponent_team,
            s.week,
            s.gameday,
            s.gametime,
            p."{column}" AS stat_value
        FROM player_stats p
        JOIN schedules s
          ON p.season = s.season
         AND p.game_id = s.game_id
        WHERE p.season = 2026
          AND p.player_id = ?
          AND p.game_id != ?
          AND p.season_type = 'REG'
          AND s.game_type = 'REG'
          AND s.home_score IS NOT NULL
          AND s.away_score IS NOT NULL
        ORDER BY s.gameday, s.gametime, p.game_id
    """

    with duckdb.connect(
        str(CURRENT_DB_PATH),
        read_only=True
    ) as conn:

        history = conn.execute(
            query,
            [
                str(player["player_id"]),
                str(game["game_id"])
            ]
        ).df()

    if history.empty:
        return history

    kickoff = pd.to_datetime(
        history["gameday"].astype(str)
        + " "
        + history["gametime"].astype(str),
        errors="coerce"
    )

    history["kickoff_utc"] = (
        kickoff.dt.tz_localize(
            "America/New_York",
            ambiguous="NaT",
            nonexistent="NaT"
        ).dt.tz_convert("UTC")
    )

    cutoff = min(
        pd.to_datetime(
            game["cutoff_utc"], utc=True
        ),
        pd.Timestamp.now(tz="UTC")
    )

    history = history.loc[
        history["kickoff_utc"].notna()
        & history["kickoff_utc"].lt(cutoff)
    ].copy()

    if history["game_id"].duplicated().any():
        raise ValueError(
            "Duplicate historical game records detected."
        )

    history["stat_value"] = pd.to_numeric(
        history["stat_value"],
        errors="coerce"
    )

    history = history.loc[
        np.isfinite(history["stat_value"])
    ].copy()

    return history.sort_values(
        ["kickoff_utc", "game_id"]
    ).reset_index(drop=True)


def display(value):

    try:
        value = float(value)

        if np.isfinite(value):
            return f"{value:.2f}"

    except (TypeError, ValueError):
        pass

    return "Unavailable"


def render_nfl_stat_chart(
    position,
    target,
    game,
    player,
    prediction,
    season_average=None,
    source_column=None,
):

    label = TARGET_LABELS.get(target, target)

    try:

        history = load_nfl_chart_history(
            game,
            player,
            target,
            source_column
        )

    except Exception as exc:

        st.metric(
            "Prediction",
            display(prediction)
        )

        st.warning(
            f"Recent performance unavailable: {exc}"
        )

        return

    a, b = st.columns(2)

    a.metric(
        "Prediction",
        display(prediction)
    )

    b.metric(
        "Season average",
        display(history["stat_value"].mean())
        if not history.empty
        else "Unavailable"
    )

    if history.empty:

        st.info(
            "No completed prior games available."
        )

        return

    window = st.radio(
        "Recent performance",
        ["Last 5", "Last 10", "Season"],
        horizontal=True,
        key=(
            f'nfl_chart_window_{game["game_id"]}_'
            f'{player["player_id"]}_{target}'
        )
    )

    if window == "Last 5":
        history = history.tail(5)

    elif window == "Last 10":
        history = history.tail(10)

    history = history.reset_index(drop=True)

    actual = history["stat_value"].to_numpy(
        dtype=float
    )

    try:

        line = float(prediction)
        has_prediction = np.isfinite(line)

    except (TypeError, ValueError):

        line = 0.0
        has_prediction = False

    meets = (
        actual >= line
        if has_prediction
        else np.zeros(len(actual), dtype=bool)
    )

    colors = (
        [
            "#22c55e" if hit else "#ef4444"
            for hit in meets
        ]
        if has_prediction
        else ["#64748b"] * len(actual)
    )

    hover = []

    for _, row in history.iterrows():

        hover.append(
            f'Week {row["week"]} | '
            f'{row["team"]} vs '
            f'{row["opponent_team"]} | '
            f'{row["gameday"]}'
        )

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=list(range(len(history))),
        y=actual,
        marker_color=colors,
        text=[f"{x:g}" for x in actual],
        textposition="outside",
        customdata=hover,
        hovertemplate=(
            "%{customdata}<br>"
            + label
            + ": %{y}<extra></extra>"
        ),
        cliponaxis=False,
        showlegend=False
    ))

    if has_prediction:

        fig.add_hline(
            y=line,
            line_color="#eab308",
            line_width=2,
            line_dash="dash",
            annotation_text=(
                f"Prediction: {line:.2f}"
            ),
            annotation_position="top right",
            annotation_font_color="#eab308"
        )

    logo_size = min(
        0.085,
        0.85 / len(history)
    )

    tick_labels = []

    for i, row in history.iterrows():

        opponent = (
            str(row["opponent_team"]).upper()
            if pd.notna(row["opponent_team"])
            else ""
        )

        tick_labels.append(
            f'W{row["week"]} {opponent}'
        )

        if not opponent:
            continue

        abbreviation = TEAM_ALIASES.get(
            opponent,
            opponent.lower()
        )

        logo_url = (
            "https://a.espncdn.com/i/teamlogos/"
            f"nfl/500/{abbreviation}.png"
        )

        fig.add_layout_image(dict(
            source=logo_url,
            xref="x",
            yref="paper",
            x=i,
            y=-0.075,
            sizex=0.85,
            sizey=logo_size,
            xanchor="center",
            yanchor="top",
            sizing="contain",
            layer="above"
        ))

    lower = min(
        float(actual.min()),
        line if has_prediction else 0,
        0
    )

    upper = max(
        float(actual.max()),
        line if has_prediction else 0,
        1
    )

    fig.update_layout(
        height=420,
        bargap=0.28,
        margin=dict(
            l=35, r=25, t=40, b=100
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            tickmode="array",
            tickvals=list(range(len(history))),
            ticktext=tick_labels,
            showgrid=False,
            zeroline=False,
            range=[-0.6, len(history)-0.4],
            fixedrange=True
        ),
        yaxis=dict(
            range=[
                lower*1.15,
                upper*1.25
            ],
            gridcolor="rgba(128,128,128,0.15)",
            zeroline=False
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False},
        key=(
            f'nfl_performance_{game["game_id"]}_'
            f'{player["player_id"]}_{target}'
        )
    )

    a, b = st.columns(2)

    a.metric(
        "Selected games average",
        display(actual.mean())
    )

    hits = int(meets.sum())
    total = len(history)

    b.metric(
        "Games meeting prediction",
        f"{hits}/{total} ({hits/total:.0%})"
        if has_prediction
        else "Unavailable"
    )
