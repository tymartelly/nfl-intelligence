from pathlib import Path

import duckdb
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def render_stat_chart(
    snapshot, player, game_row,
    predictions, averages, labels
):

    target = st.selectbox(
        "Statistical Prediction",
        list(labels),
        format_func=lambda x: labels[x],
        key="nba_stat_category"
    )

    binary = target in ("dd", "td")
    prediction = predictions.get(target)
    average = averages.get(target)

    def display(value):
        if pd.isna(value):
            return "Unavailable"
        return (
            f"{value:.1%}" if binary
            else f"{value:.2f}"
        )

    left, right = st.columns(2)

    left.metric(
        f"Predicted {labels[target]}",
        display(prediction)
    )

    right.metric(
        "Season occurrence rate"
        if binary else "Season average",
        display(average)
    )

    st.subheader("Recent Performances")

    period = st.selectbox(
        "Game History",
        ["Last 5 Games", "Last 10 Games", "Season"],
        index=1,
        key="nba_stat_history"
    )

    allowed = {
        "pts", "ast", "reb", "pra", "fg3m",
        "stl", "blk", "dd", "td"
    }

    assert target in allowed

    try:
        with duckdb.connect(
            str(snapshot["database"]),
            read_only=True
        ) as conn:

            history = conn.execute(f"""
                SELECT
                    o.game_id,
                    s.game_date,
                    CASE
                        WHEN o.team_id = s.home_team_id
                        THEN s.away_team_id
                        WHEN o.team_id = s.away_team_id
                        THEN s.home_team_id
                    END AS opponent_id,
                    o.{target} AS actual
                FROM nba_player_game_outcomes o
                JOIN nba_schedule s
                    ON o.game_id = s.game_id
                    AND o.season = s.season
                WHERE o.season = '2026-27'
                    AND o.player_id = ?
                    AND s.game_status = 3
                    AND s.game_date < ?
                    AND o.retrieved_at <= ?
                    AND o.{target} IS NOT NULL
                ORDER BY s.game_date, o.game_id
            """, [
                int(player),
                pd.Timestamp(
                    game_row["game_date"]
                ).date(),
                min(
                    pd.Timestamp.now(tz="UTC"),
                    pd.Timestamp(game_row["tipoff"])
                ).to_pydatetime()
            ]).df()

    except Exception as exc:
        st.warning(f"Game history unavailable: {exc}")
        return

    if period == "Last 5 Games":
        history = history.tail(5)
    elif period == "Last 10 Games":
        history = history.tail(10)

    history = history.reset_index(drop=True)

    if history.empty:
        st.info("No eligible historical performances.")
        return

    if pd.isna(prediction):
        st.info("Prediction unavailable.")
        return

    from nba.research_dashboard import team_directory

    teams = team_directory().set_index(
        "team_id"
    )["abbreviation"]

    history["opponent"] = (
        history["opponent_id"].map(teams)
    )

    actual = history["actual"].astype(float)
    values = actual * 100 if binary else actual
    line = float(prediction) * 100 if binary else float(prediction)

    meets = actual.eq(1) if binary else actual.ge(prediction)

    colors = [
        "#22c55e" if hit else "#ef4444"
        for hit in meets
    ]

    dates = pd.to_datetime(
        history["game_date"]
    ).dt.strftime("%b %d, %Y")

    hover = [
        f"{date}<br>Opponent: {opp}"
        for date, opp in zip(
            dates, history["opponent"]
        )
    ]

    bar_labels = (
        ["Yes" if x else "No" for x in meets]
        if binary else
        [f"{x:g}" for x in actual]
    )

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=list(range(len(history))),
        y=values,
        marker_color=colors,
        text=bar_labels,
        textposition="outside",
        customdata=hover,
        hovertemplate=(
            "%{customdata}<br>"
            + labels[target]
            + ": %{text}<extra></extra>"
        ),
        cliponaxis=False,
        showlegend=False
    ))

    fig.add_hline(
        y=line,
        line_color="#eab308",
        line_width=2,
        line_dash="dash",
        annotation_text=(
            f"Prediction: {display(prediction)}"
        ),
        annotation_position="top right",
        annotation_font_color="#eab308"
    )

    # Official opponent logos beneath each bar.
    logo_size = min(
        0.085, 0.85 / len(history)
    )

    for i, record in history.iterrows():

        if pd.isna(record["opponent_id"]):
            continue

        logo_url = (
            "https://cdn.nba.com/logos/nba/"
            f'{int(record["opponent_id"])}'
            "/primary/L/logo.svg"
        )

        fig.add_layout_image(
            dict(
                source=logo_url,
                xref="x",
                yref="paper",
                x=i,
                y=-0.035,
                sizex=0.85,
                sizey=logo_size,
                xanchor="center",
                yanchor="top",
                sizing="contain",
                layer="above"
            )
        )

    fig.update_layout(
        height=420,
        bargap=0.28,
        margin=dict(
            l=35, r=25, t=40, b=80
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            showticklabels=False,
            showgrid=False,
            zeroline=False,
            range=[-0.6, len(history)-0.4],
            fixedrange=True
        ),
        yaxis=dict(
            range=[
                0,
                120 if binary else
                max(values.max(), line, 1)*1.25
            ],
            ticksuffix="%" if binary else "",
            gridcolor="rgba(128,128,128,0.15)",
            zeroline=False
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False}
    )

    a, b = st.columns(2)

    a.metric(
        "Selected games average"
        if not binary else "Occurrence rate",
        display(actual.mean())
    )

    hits = int(meets.sum())
    total = len(history)

    b.metric(
        "Games meeting prediction"
        if not binary else "Games achieved",
        f"{hits}/{total} ({hits/total:.0%})"
    )

    pass

