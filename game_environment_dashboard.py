"""Read-only Game Environment Intelligence dashboard."""

import duckdb
import pandas as pd
import streamlit as st

from game_environment_storage import (
    DB_PATH,
    ACTUAL_TABLES,
    HISTORY_TABLES,
    CONTEXT_TABLE,
    REGISTRY_TABLE,
    BUILD_MANIFEST,
    SOURCE_MANIFEST,
)

VIEWS = {
    "Overview": None,
    "Pace & Volume": "volume",
    "Offensive Tendencies": "tendencies",
    "Game Script": "script",
    "Scoring Environment": "scoring",
    "Offensive Efficiency": "efficiency",
    "Schedule & Rest": "schedule",
    "Weather Conditions": "weather",
    "Offensive Line": "offensive_line",
    "Personnel Intelligence": "personnel",
    "Opponent Environment": "opponent",
    "Data Quality": None,
}

NOTES = {
    "volume": (
        "Full-game offensive volume is separated "
        "from competitive-play volume."
    ),
    "pace": (
        "Clock-gap measurements are pace proxies, "
        "not exact possession or drive durations."
    ),
    "tendencies": (
        "Competitive-play metrics use the shared "
        "garbage-time filter. Raw PROE and expected "
        "pass probability scales require verification."
    ),
    "script": (
        "Game-script measurements describe historical "
        "play situations, not projected game scripts."
    ),
    "scoring": (
        "Final team scores include all scoring units."
    ),
    "efficiency": (
        "Efficiency metrics use eligible competitive "
        "plays and retain observed sample counts."
    ),
    "schedule": (
        "Short rest means six days or fewer. "
        "Extended rest means ten days or more."
    ),
    "weather": (
        "Historical weather observations are descriptive "
        "and are not verified pregame forecasts."
    ),
    "offensive_line": (
        "Top-five snap participation is a continuity "
        "proxy, not a verified starting lineup."
    ),
    "personnel": (
        "Counts cover matched historical player records. "
        "Missing injury reports do not establish health."
    ),
    "opponent": (
        "Opponent context uses prior-game historical "
        "features, excluding the reference game."
    ),
}

KEYS = [
    "season",
    "game_id",
    "offense_team",
]

EXCLUDED = {
    "season",
    "week",
    "research_only",
    "publication_time_verified",
    "pregame_feature_eligible",
    "model_training_eligible",
    "env_prior_games",
    "offense_game_number",
}


def query(sql, params=None):

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as con:

        return con.execute(
            sql,
            params or [],
        ).fetchdf()


def pretty(name):

    return (
        name.replace("_", " ")
        .replace("epa", "EPA")
        .replace("proe", "PROE")
        .replace("ctx ol", "OL")
        .strip()
        .title()
    )


def load_context(season):

    return query(f"""
        SELECT *
        FROM {CONTEXT_TABLE}
        WHERE season = ?
        ORDER BY game_order_timestamp
    """, [season])


def load_family(table, season, team):

    allowed = (
        set(ACTUAL_TABLES.values())
        | set(HISTORY_TABLES.values())
    )

    if table not in allowed:

        raise ValueError(
            "Unapproved environment table"
        )

    return query(f"""
        SELECT *
        FROM {table}
        WHERE season = ?
          AND offense_team = ?
    """, [season, team])


def attach_context(frame, context):

    columns = [
        column
        for column in (
            "week",
            "game_type",
            "game_order_timestamp",
            "opponent_team",
        )
        if column in context.columns
        and column not in frame.columns
    ]

    result = frame.merge(
        context[KEYS + columns],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    return result.sort_values(
        ["game_order_timestamp", "game_id"]
    )


def numeric_metrics(frame):

    return [
        column
        for column in frame.columns
        if column not in EXCLUDED
        and column not in KEYS
        and not column.endswith(
            ("_sample_count", "_observed_plays")
        )
        and pd.api.types.is_numeric_dtype(
            frame[column]
        )
        and not pd.api.types.is_bool_dtype(
            frame[column]
        )
    ]


def display_value(value):

    if pd.isna(value):
        return "N/A"

    return f"{float(value):,.3f}"


def render_overview(season, team, context):

    selected = context.loc[
        context["offense_team"].eq(team)
    ]

    volume = load_family(
        ACTUAL_TABLES["volume"],
        season,
        team,
    )

    efficiency = load_family(
        ACTUAL_TABLES["efficiency"],
        season,
        team,
    )

    scoring = load_family(
        ACTUAL_TABLES["scoring"],
        season,
        team,
    )

    columns = st.columns(4)

    columns[0].metric(
        "Recorded Games",
        len(selected),
    )

    for index, frame, metric, label in (
        (
            1,
            volume,
            "full_game_offensive_plays",
            "Mean Offensive Plays",
        ),
        (
            2,
            efficiency,
            "offensive_epa_per_play",
            "Mean Game EPA / Play",
        ),
        (
            3,
            scoring,
            "team_points",
            "Mean Team Points",
        ),
    ):

        value = (
            frame[metric].mean()
            if metric in frame.columns
            else pd.NA
        )

        columns[index].metric(
            label,
            display_value(value),
        )

    st.caption(
        "Summary averages are unweighted across "
        "recorded games. Coverage may differ by metric."
    )

    records = []

    for family, table in ACTUAL_TABLES.items():

        frame = load_family(
            table,
            season,
            team,
        )

        metrics = numeric_metrics(frame)

        observed = (
            int(
                frame[metrics]
                .notna()
                .any(axis=1)
                .sum()
            )
            if metrics
            else 0
        )

        records.append({
            "Feature Family": pretty(family),
            "Stored Games": len(frame),
            "Games With Numeric Observations":
                observed,
            "Numeric Metrics": len(metrics),
        })

    st.subheader("Environment Coverage")

    st.dataframe(
        pd.DataFrame(records),
        hide_index=True,
        width="stretch",
    )

    with st.expander("Historical Game Context"):

        st.dataframe(
            selected,
            hide_index=True,
            width="stretch",
        )


def render_actual_family(
    family,
    season,
    team,
    context,
):

    actual = load_family(
        ACTUAL_TABLES[family],
        season,
        team,
    )

    history = load_family(
        HISTORY_TABLES[family],
        season,
        team,
    )

    actual = attach_context(
        actual,
        context,
    )

    history = attach_context(
        history,
        context,
    )

    st.caption(NOTES[family])

    metrics = numeric_metrics(actual)

    if not metrics:

        st.info(
            "No numeric metrics are available "
            "for this selection."
        )

    else:

        metric = st.selectbox(
            "Historical metric",
            metrics,
            format_func=pretty,
            key=f"env_metric_{family}",
        )

        values = pd.to_numeric(
            actual[metric],
            errors="coerce",
        )

        observed = values.dropna()

        columns = st.columns(4)

        columns[0].metric(
            "Observed Games",
            len(observed),
        )

        columns[1].metric(
            "Game Average",
            display_value(observed.mean()),
        )

        columns[2].metric(
            "Standard Deviation",
            display_value(observed.std()),
        )

        columns[3].metric(
            "Latest Observed Value",
            display_value(
                observed.iloc[-1]
                if len(observed)
                else pd.NA
            ),
        )

        window = st.selectbox(
            "Historical comparison",
            ["Last 3", "Last 5", "Last 8", "Season"],
            index=1,
            key=f"env_window_{family}",
        )

        prefix = {
            "Last 3": "env_last_3",
            "Last 5": "env_last_5",
            "Last 8": "env_last_8",
            "Season": "env_season",
        }[window]

        mean_column = (
            f"{prefix}_{metric}_mean"
        )

        chart = actual[
            [
                "game_id",
                "game_order_timestamp",
                metric,
            ]
        ].rename(
            columns={
                metric: "Historical Actual"
            }
        )

        if mean_column in history.columns:

            chart = chart.merge(
                history[
                    ["game_id", mean_column]
                ].rename(
                    columns={
                        mean_column:
                        "Prior-Game Average"
                    }
                ),
                on="game_id",
                how="outer",
                validate="one_to_one",
            )

        chart = chart.sort_values(
            "game_order_timestamp"
        )

        chart = chart.set_index(
            "game_order_timestamp"
        ).drop(
            columns=["game_id"]
        )

        if chart.notna().any().any():

            st.line_chart(chart)

        else:

            st.info(
                "No observed values for this metric."
            )

        st.caption(
            "Prior-game averages exclude the "
            "reference game's observations."
        )

        count_column = (
            f"{prefix}_{metric}_sample_count"
        )

        selected_columns = [
            column
            for column in (
                "week",
                "game_id",
                "opponent_team",
                mean_column,
                count_column,
                f"{prefix}_{metric}_std",
                f"{prefix}_{metric}_weighted_mean",
            )
            if column in history.columns
        ]

        st.subheader(
            "Historical Feature Values"
        )

        st.dataframe(
            history[selected_columns],
            hide_index=True,
            width="stretch",
        )

    with st.expander("Historical Actuals"):

        st.dataframe(
            actual,
            hide_index=True,
            width="stretch",
        )

    with st.expander("Lagged Feature Records"):

        st.dataframe(
            history,
            hide_index=True,
            width="stretch",
        )


def render_opponent(season, team, context):

    frame = load_family(
        HISTORY_TABLES["opponent"],
        season,
        team,
    )

    frame = attach_context(
        frame,
        context,
    )

    st.caption(NOTES["opponent"])

    metrics = [
        column
        for column in frame.columns
        if column.startswith("opp_")
        and column.endswith("_mean")
    ]

    if not metrics:

        st.info(
            "No opponent features available."
        )

        return

    metric = st.selectbox(
        "Opponent historical metric",
        metrics,
        format_func=pretty,
        key="env_opponent_metric",
    )

    observed = frame[metric].dropna()

    columns = st.columns(3)

    columns[0].metric(
        "Reference Games",
        len(frame),
    )

    columns[1].metric(
        "Observed Games",
        len(observed),
    )

    columns[2].metric(
        "Historical Mean",
        display_value(observed.mean()),
    )

    if len(observed):

        st.line_chart(
            frame.set_index(
                "game_order_timestamp"
            )[[metric]]
        )

    st.dataframe(
        frame[
            [
                "week",
                "game_id",
                "opponent_team",
                metric,
            ]
        ],
        hide_index=True,
        width="stretch",
    )

    with st.expander(
        "All Opponent Environment Features"
    ):

        st.dataframe(
            frame,
            hide_index=True,
            width="stretch",
        )


def render_quality(season):

    registry = query(f"""
        SELECT *
        FROM {REGISTRY_TABLE}
        ORDER BY feature_family, feature_name
    """)

    columns = st.columns(3)

    columns[0].metric(
        "Registered Features",
        len(registry),
    )

    columns[1].metric(
        "Pregame Eligible",
        int(
            registry[
                "pregame_feature_eligible"
            ].sum()
        ),
    )

    columns[2].metric(
        "Training Eligible",
        int(
            registry[
                "model_training_eligible"
            ].sum()
        ),
    )

    st.subheader("Feature Registry")

    summary = registry.groupby(
        "feature_family"
    ).size().rename(
        "registered_features"
    ).reset_index()

    st.dataframe(
        summary,
        hide_index=True,
        width="stretch",
    )

    records = []

    for layer, tables in (
        ("Actuals", ACTUAL_TABLES),
        ("History", HISTORY_TABLES),
    ):

        for family, table in tables.items():

            count = query(f"""
                SELECT COUNT(*) AS records
                FROM {table}
                WHERE season = ?
            """, [season])

            records.append({
                "Layer": layer,
                "Family": pretty(family),
                "Records": int(
                    count.iloc[0]["records"]
                ),
            })

    st.subheader("Season Coverage")

    st.dataframe(
        pd.DataFrame(records),
        hide_index=True,
        width="stretch",
    )

    st.subheader("Build Provenance")

    st.dataframe(
        query(f"""
            SELECT
                build_id,
                captured_at_utc,
                storage_version,
                season_count,
                total_records
            FROM {BUILD_MANIFEST}
        """),
        hide_index=True,
        width="stretch",
    )

    st.subheader("Source Fingerprints")

    st.dataframe(
        query(f"""
            SELECT
                season,
                captured_at_utc,
                season_fingerprint,
                publication_time_verified,
                model_training_eligible
            FROM {SOURCE_MANIFEST}
            WHERE season = ?
        """, [season]),
        hide_index=True,
        width="stretch",
    )

    with st.expander(
        "Complete Feature Registry"
    ):

        st.dataframe(
            registry,
            hide_index=True,
            width="stretch",
        )

    st.warning(
        "Historical publication timing is not verified. "
        "Environment features remain research-only."
    )


def render_game_environment(season):

    st.header(
        "Game Environment Intelligence"
    )

    st.caption(
        "Historical offensive environment, external "
        "conditions and prior-game statistical context."
    )

    st.info(
        "Research only. No forecasts or model "
        "predictions are generated by this dashboard."
    )

    context = load_context(season)

    if context.empty:

        st.info(
            "No completed games are available "
            "for the selected season."
        )

        return

    view = st.radio(
        "Environment analysis",
        list(VIEWS),
        horizontal=True,
        key="environment_analysis_view",
    )

    if view == "Data Quality":

        render_quality(season)
        return

    teams = sorted(
        context["offense_team"]
        .dropna()
        .unique()
        .tolist()
    )

    team = st.selectbox(
        "Team",
        teams,
        key="environment_team",
    )

    if view == "Overview":

        render_overview(
            season,
            team,
            context,
        )

    elif view == "Opponent Environment":

        render_opponent(
            season,
            team,
            context,
        )

    elif view == "Pace & Volume":

        family = st.radio(
            "Measurement",
            ["volume", "pace"],
            format_func=lambda value: {
                "volume": "Offensive Volume",
                "pace": "Offensive Pace",
            }[value],
            horizontal=True,
            key="environment_pace_volume",
        )

        render_actual_family(
            family,
            season,
            team,
            context,
        )

    else:

        render_actual_family(
            VIEWS[view],
            season,
            team,
            context,
        )
