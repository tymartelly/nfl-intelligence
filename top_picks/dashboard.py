import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from top_picks.snapshot_reader import load_saved_picks

LABELS = {
    "pra": "Points + Rebounds + Assists",
    "three_pointers": "Three-Pointers Made",
}

ROOT = Path(__file__).resolve().parents[1]


def label(target):
    return LABELS.get(
        target,
        target.replace("_", " ").title()
    )


def _pick_input_signature(root=None):
    from nba.config import resolve_portable_path

    base = Path(root) if root is not None else ROOT
    inputs = [
        base / "data" / "top_picks" / "shared" / "nfl.json",
        base / "data" / "top_picks" / "shared" / "nba.json",
        base / "data" / "nba" / "reports"
        / "nba13_working_database.json",
        base / "data" / "nba" / "reports"
        / "nba13_preview_latest.json",
        base / "data" / "top_picks" / "shared"
        / "nfl_freshness.json",
        base / "data" / "nba" / "automation"
        / "latest_normalized_injuries.json",
        base / "data" / "nba" / "automation"
        / "latest_injury_download.json",
        base / "data" / "top_picks" / "existing_projections",
    ]

    pointer = inputs[2]
    if pointer.is_file():
        payload = json.loads(
            pointer.read_text(encoding="utf-8-sig")
        )
        inputs.append(
            resolve_portable_path(
                payload["database"],
                base_dir=base,
            )
        )

    injury_report = inputs[5]
    if injury_report.is_file():
        report = json.loads(
            injury_report.read_text(encoding="utf-8-sig")
        )
        availability_file = report.get("availability_file")
        if availability_file:
            inputs.append(
                resolve_portable_path(
                    availability_file,
                    base_dir=base,
                )
            )

    from database import CURRENT_DB_PATH

    inputs.append(
        resolve_portable_path(
            CURRENT_DB_PATH,
            base_dir=base,
        )
    )

    signature = []
    for path in inputs:
        if path.is_dir():
            files = sorted(path.glob("*.json"))
            signature.append(
                (
                    str(path),
                    tuple(
                        (
                            item.name,
                            item.stat().st_size,
                            item.stat().st_mtime_ns,
                        )
                        for item in files
                    ),
                )
            )
        else:
            try:
                stat = path.stat()
            except FileNotFoundError:
                signature.append((str(path), None))
            else:
                signature.append(
                    (str(path), stat.st_size, stat.st_mtime_ns)
                )

    return tuple(signature)


@st.cache_data(ttl=300, show_spinner=False)
def cached_picks(input_signature):
    return load_saved_picks()



def reset_filters(*keys):
    for key in keys:
        st.session_state[key] = (
            "All Qualifying Picks"
            if key == "tp_hit_rate" else "All"
        )

    st.session_state["tp_page"] = 1


def dropdown(
    title,
    values,
    key,
    formatter=None,
    reset_keys=(),
):
    options = ["All"] + sorted(
        set(str(value) for value in values)
    )

    if st.session_state.get(key) not in options:
        st.session_state[key] = "All"

    return st.selectbox(
        title,
        options,
        key=key,
        format_func=formatter or str,
        on_change=reset_filters,
        args=tuple(reset_keys),
    )


def render_chart(pick):

    values = pick["game_values"]

    colors = [
        "#22c55e" if hit else "#ef4444"
        for hit in pick["game_hits"]
    ]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=list(range(10)),
        y=values,
        marker_color=colors,
        text=[f"{v:g}" for v in values],
        textposition="outside",
        customdata=pick["game_dates"],
        hovertemplate=(
            "%{customdata}<br>"
            "%{y}<extra></extra>"
        ),
        showlegend=False,
        cliponaxis=False,
    ))

    fig.add_hline(
        y=pick["projection"],
        line_color="#3b82f6",
        line_dash="dash",
        annotation_text=(
            f'Projection: {pick["projection"]:.2f}'
        ),
        annotation_position="top right",
    )

    fig.add_hline(
        y=pick["threshold"],
        line_color="#f59e0b",
        line_dash="dash",
        annotation_text=(
            f'Threshold: {pick["threshold"]}+'
        ),
        annotation_position="bottom left",
    )

    fig.update_layout(
        height=340,
        bargap=0.25,
        margin=dict(l=25, r=25, t=40, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            tickmode="array",
            tickvals=list(range(10)),
            ticktext=[
                date[5:]
                for date in pick["game_dates"]
            ],
        ),
        yaxis=dict(
            range=[
                min(0, min(values)) * 1.15,
                max(
                    max(values),
                    pick["projection"],
                    1,
                ) * 1.25,
            ],
        ),
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={"displayModeBar": False},
        key=(
            f'tp_{pick["sport"]}_'
            f'{pick["game_id"]}_'
            f'{pick["player_id"]}_'
            f'{pick["target"]}'
        ),
    )


def render_live_picks(loader=cached_picks):

    with st.spinner(
        "Loading completed projection snapshots..."
    ):
        if loader is cached_picks:
            picks, warnings = loader(
                _pick_input_signature()
            )
        else:
            picks, warnings = loader()

    now = pd.Timestamp.now(tz="UTC")

    picks = [
        p for p in picks
        if pd.Timestamp(p["start"]) > now
    ]

    a, b, c = st.columns(3)

    a.metric("Total qualifying", len(picks))
    b.metric(
        "NFL",
        sum(p["sport"] == "NFL" for p in picks)
    )
    c.metric(
        "NBA",
        sum(p["sport"] == "NBA" for p in picks)
    )


    # Stable cascading filters.
    filter_columns = st.columns(4)

    with filter_columns[0]:
        sport = dropdown(
            "Sport",
            ["NFL", "NBA"],
            "tp_sport",
            lambda x: "All Sports" if x == "All" else x,
            reset_keys=("tp_game", "tp_target"),
        )

    selected = [
        p for p in picks
        if sport == "All" or p["sport"] == sport
    ]

    with filter_columns[1]:
        game = dropdown(
            "Game",
            [p["matchup"] for p in selected],
            "tp_game",
            lambda x: "All Games" if x == "All" else x,
            reset_keys=("tp_target",),
        )

    selected = [
        p for p in selected
        if game == "All" or p["matchup"] == game
    ]

    with filter_columns[2]:
        target = dropdown(
            "Target",
            [p["target"] for p in selected],
            "tp_target",
            lambda x: "All Targets" if x == "All"
            else label(x),
        )

    selected = [
        p for p in selected
        if target == "All" or p["target"] == target
    ]

    with filter_columns[3]:
        hit_rate = st.selectbox(
            "Historical Hit Rate",
            ["All Qualifying Picks", "10/10", "9/10"],
            key="tp_hit_rate",
            on_change=reset_filters,
        )

    if hit_rate != "All Qualifying Picks":
        selected = [
            p for p in selected
            if str(p["qualification"]).strip() == hit_rate
        ]

    st.caption(
        f"{len(selected)} matching projections"
    )

    if st.button(
        "Reset Filters",
        key="tp_reset_filters",
        on_click=reset_filters,
        args=("tp_sport", "tp_game", "tp_target", "tp_hit_rate"),
    ):
        pass

    if warnings:
        with st.expander("Data availability notices"):
            for warning in warnings[:100]:
                st.caption(warning)

    if not selected:
        st.info(
            "No qualifying projections available "
            "for the selected filters."
        )
        return


    page_size = 10

    page_count = max(
        1,
        (len(selected) + page_size - 1) // page_size
    )

    if "tp_page" not in st.session_state:
        st.session_state["tp_page"] = 1

    if not 1 <= st.session_state["tp_page"] <= page_count:
        st.session_state["tp_page"] = 1

    if page_count > 1:
        page = st.number_input(
            "Results Page",
            min_value=1,
            max_value=page_count,
            step=1,
            key="tp_page",
        )
    else:
        page = 1

    first = (int(page) - 1) * page_size
    last = min(first + page_size, len(selected))

    st.caption(
        f"Showing {first + 1}-{last} "
        f"of {len(selected)} matching projections"
    )

    for pick in selected[first:last]:


        heading = (
            f'{pick["player_name"]} | '
            f'{label(pick["target"])} '
            f'{pick["threshold"]}+ | '
            f'{pick["qualification"]}'
        )

        with st.expander(heading):

            st.caption(
                f'{pick["sport"]} | '
                f'{pick["team"]} | '
                f'{pick["matchup"]}'
            )

            a, b, c = st.columns(3)

            a.metric(
                "Projection",
                f'{pick["projection"]:.2f}'
            )

            b.metric(
                "Rounded threshold",
                f'{pick["threshold"]}+'
            )

            c.metric(
                "Historical hit rate",
                f'{pick["hit_rate"]:.0%}'
            )

            render_chart(pick)

            a, b, c = st.columns(3)

            a.metric(
                "Last 10 average",
                f'{pick["last_10_average"]:.2f}'
            )

            b.metric(
                "Minimum",
                f'{pick["last_10_minimum"]:g}'
            )

            c.metric(
                "Maximum",
                f'{pick["last_10_maximum"]:g}'
            )


def render_top_picks(loader=cached_picks):

    st.title("Top Picks")

    st.caption(
        "Combined NFL and NBA statistical projections"
    )

    freshness_path = Path("data/top_picks/shared/nfl_freshness.json")
    if freshness_path.exists():
        freshness = json.loads(
            freshness_path.read_text(encoding="utf-8-sig")
        )
        st.warning(freshness["notice"])

    st.warning(
        "Experimental research projections. "
        "Historical hit rates are not future "
        "winning probabilities. Independent "
        "prospective validation is not established. "
        "Player availability may be unconfirmed."
    )

    render_live_picks(loader)
