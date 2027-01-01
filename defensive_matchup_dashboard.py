"""Read-only defensive matchup research dashboard."""

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

DB_PATH = Path("data/nfl_intelligence.duckdb")

VIEWS = {
    "Defensive Overview": "passing",
    "Defense vs. Position": "position",
    "Passing Defense": "passing",
    "Rushing Defense": "rushing",
    "Coverage Intelligence": "coverage",
    "Defensive Fronts": "front",
    "Pressure & Explosive Plays": "explosive",
    "Situational Defense": "situational",
    "Opponent-Adjusted Defense": "adjusted",
}

CATEGORY_COLUMNS = {
    "position": ["model_position"],
    "adjusted": ["model_position"],
    "coverage": [
        "coverage_category",
        "coverage_label",
    ],
    "front": ["box_category"],
    "explosive": ["explosive_definition"],
    "situational": [
        "situation",
        "play_category",
    ],
}

PREFERRED_METRICS = {
    "position": [
        "passing_yards_allowed",
        "rushing_yards_allowed",
        "receiving_yards_allowed",
        "receptions_allowed",
        "targets_allowed",
        "scrimmage_yards_allowed",
    ],
    "passing": [
        "epa_allowed",
        "success_rate_allowed",
        "passing_yards_per_attempt",
        "completion_rate_allowed",
        "pressure_rate",
        "sack_rate",
        "cpoe_allowed",
        "adot_allowed",
    ],
    "rushing": [
        "epa_allowed",
        "success_rate_allowed",
        "rushing_yards_per_carry",
        "rushing_td_rate_allowed",
    ],
    "coverage": [
        "epa_allowed",
        "success_rate_allowed",
        "completion_rate_allowed",
        "passing_yards_per_attempt",
    ],
    "front": [
        "epa_allowed",
        "success_rate_allowed",
        "yards_per_play_allowed",
    ],
    "explosive": [
        "explosive_rate",
        "explosive_plays",
        "observed_plays",
    ],
    "situational": [
        "epa_allowed",
        "success_rate_allowed",
        "yards_per_play_allowed",
    ],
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


def load_defensive_table(
    season,
    family,
    layer="actual",
    team=None,
):

    allowed = set(VIEWS.values()) | {
        "source_coverage",
    }

    if family not in allowed:
        raise ValueError("Invalid defensive family")

    if layer not in ("actual", "history"):
        raise ValueError("Invalid data layer")

    table = f"defense_{layer}_{family}"

    sql = f"""
        SELECT d.*,
               c.game_order_timestamp
                   AS dashboard_game_timestamp
        FROM {table} d
        LEFT JOIN defense_feature_context c
          ON d.season = c.season
         AND d.game_id = c.game_id
         AND d.defense_team = c.defense_team
        WHERE d.season = ?
    """

    params = [int(season)]

    if team is not None:

        sql += " AND d.defense_team = ?"

        params.append(team)

    sql += """
        ORDER BY dashboard_game_timestamp,
                 d.defense_team
    """

    return query(sql, params)


def format_name(value):

    return value.replace(
        "_", " "
    ).title()


def select_categories(frame, family):

    selected = {}

    for column in CATEGORY_COLUMNS.get(
        family, []
    ):

        if column not in frame.columns:
            continue

        options = sorted(
            frame[column].dropna().unique()
        )

        if not options:
            continue

        choice = st.selectbox(
            format_name(column),
            options,
            key=f"def_category_{family}_{column}",
        )

        selected[column] = choice

        frame = frame.loc[
            frame[column].eq(choice)
        ].copy()

    return frame, selected


def filter_categories(frame, selected):

    for column, value in selected.items():

        if column in frame.columns:

            frame = frame.loc[
                frame[column].eq(value)
            ].copy()

    return frame


def metric_options(frame, family):

    preferred = [
        column for column in
        PREFERRED_METRICS.get(family, [])
        if column in frame.columns
    ]

    if family == "adjusted":

        return [
            column for column in frame.columns
            if column.startswith("adj_")
        ]

    excluded = {
        "season",
        "week",
        "defense_game_number",
        "home_score",
        "away_score",
    }

    remaining = [
        column for column in frame.columns
        if pd.api.types.is_numeric_dtype(
            frame[column]
        )
        and not pd.api.types.is_bool_dtype(
            frame[column]
        )
        and column not in excluded
        and not column.endswith(
            (
                "_sample_count",
                "_known_records",
                "_complete",
            )
        )
        and column not in preferred
    ]

    return preferred + remaining


def show_data_quality(season):

    coverage = load_defensive_table(
        season,
        "source_coverage",
    )

    context = query("""
        SELECT *
        FROM defense_feature_context
        WHERE season = ?
    """, [season])

    registry = query("""
        SELECT feature_family,
               COUNT(*) AS features,
               COUNT(*) FILTER (
                   WHERE pregame_feature_eligible
               ) AS pregame_eligible,
               COUNT(*) FILTER (
                   WHERE model_training_eligible
               ) AS training_eligible
        FROM defense_feature_registry
        GROUP BY feature_family
        ORDER BY feature_family
    """)

    st.subheader("Defensive Data Quality")

    cols = st.columns(3)

    cols[0].metric(
        "Registered Features",
        int(registry["features"].sum()),
    )

    cols[1].metric(
        "Pregame Eligible",
        int(registry["pregame_eligible"].sum()),
    )

    cols[2].metric(
        "Training Eligible",
        int(registry["training_eligible"].sum()),
    )

    st.dataframe(
        registry,
        hide_index=True,
        width="stretch",
    )

    st.subheader("Source Coverage")

    st.caption(
        "Play-by-play defensive metrics use "
        "regular-season games only."
    )

    regular = context.loc[
        context["game_type"].eq("REG")
    ]

    keys = [
        "season",
        "game_id",
        "defense_team",
    ]

    gaps = regular[keys].merge(
        coverage[keys],
        on=keys,
        how="left",
        indicator=True,
    )

    gaps = gaps.loc[
        gaps["_merge"].eq("left_only"),
        keys,
    ]

    st.metric(
        "Missing Source-Coverage Records",
        len(gaps),
    )

    if not gaps.empty:

        st.warning(
            "Missing coverage is not treated "
            "as zero defensive production."
        )

        st.dataframe(
            gaps,
            hide_index=True,
            width="stretch",
        )

    if not coverage.empty:

        coverage_columns = [
            column for column in coverage.columns
            if column.endswith("_coverage")
        ]

        if coverage_columns:

            st.dataframe(
                coverage[
                    ["game_id", "defense_team"]
                    + coverage_columns
                ],
                hide_index=True,
                width="stretch",
            )

    st.subheader("Source Provenance")

    provenance = query("""
        SELECT season,
               captured_at_utc,
               season_fingerprint,
               fingerprint_version,
               publication_time_verified
        FROM defense_source_manifest
        WHERE season = ?
    """, [season])

    st.dataframe(
        provenance,
        hide_index=True,
        width="stretch",
    )


def show_pressure(season, team):

    frame = load_defensive_table(
        season,
        "passing",
        team=team,
    )

    columns = [
        column for column in (
            "pressure_rate",
            "sack_rate",
            "qb_hit_rate",
            "mean_pass_rushers",
            "mean_time_to_throw",
        )
        if column in frame.columns
    ]

    st.subheader("Defensive Pressure")

    if frame.empty or not columns:

        st.info("Pressure data unavailable.")
        return

    available = [
        column for column in columns
        if frame[column].notna().any()
    ]

    if not available:

        st.info(
            "Advanced pressure observations "
            "are unavailable for this season."
        )

    else:

        metric = st.selectbox(
            "Pressure Metric",
            available,
            format_func=format_name,
            key="def_pressure_metric",
        )

        st.line_chart(
            frame.set_index(
                "dashboard_game_timestamp"
            )[[metric]]
        )

    st.dataframe(
        frame[
            ["game_id", "defense_team"]
            + columns
        ],
        hide_index=True,
        width="stretch",
    )


def show_overview(season, team):

    st.subheader("Defensive Efficiency Overview")

    for family in ("passing", "rushing"):

        frame = load_defensive_table(
            season,
            family,
            team=team,
        )

        st.markdown(
            f"**{format_name(family)} Defense**"
        )

        if frame.empty:

            st.info("No observations available.")
            continue

        columns = [
            column for column in (
                "epa_allowed",
                "success_rate_allowed",
                "yards_per_play_allowed",
            )
            if column in frame.columns
        ]

        cols = st.columns(len(columns))

        for container, metric in zip(
            cols, columns
        ):

            values = frame[metric].dropna()

            container.metric(
                format_name(metric),
                (
                    f"{values.mean():.3f}"
                    if not values.empty
                    else "N/A"
                ),
            )

        st.caption(
            "Unweighted mean across observed "
            "completed games."
        )


def render_defensive_matchups(season):

    season = int(season)

    st.header("Defensive Matchup Intelligence")

    st.caption(
        "Historical defensive research. "
        "Not a verified pregame forecast."
    )

    view = st.radio(
        "Defensive Analysis",
        list(VIEWS) + ["Data Quality"],
        horizontal=True,
        key="defensive_analysis_view",
    )

    if view == "Data Quality":

        show_data_quality(season)
        return

    teams = query("""
        SELECT DISTINCT defense_team
        FROM defense_feature_context
        WHERE season = ?
        ORDER BY defense_team
    """, [season])

    if teams.empty:

        st.info("No defensive data available.")
        return

    team = st.selectbox(
        "Defensive Team",
        teams["defense_team"].tolist(),
        key="defensive_matchup_team",
    )

    family = VIEWS[view]

    if view == "Defensive Overview":

        show_overview(season, team)

    if view == "Pressure & Explosive Plays":

        show_pressure(season, team)

    actuals = load_defensive_table(
        season,
        family,
        team=team,
    )

    if actuals.empty:

        st.info(
            "This defensive data family is "
            "unavailable for the selected season."
        )

        return

    actuals, selected = select_categories(
        actuals,
        family,
    )

    metrics = metric_options(
        actuals,
        family,
    )

    if not metrics:

        st.info("No supported metrics available.")
        return

    metric = st.selectbox(
        "Defensive Metric",
        metrics,
        format_func=format_name,
        key=f"def_metric_{family}",
    )

    history = load_defensive_table(
        season,
        family,
        layer="history",
        team=team,
    )

    history = filter_categories(
        history,
        selected,
    )

    st.subheader("Historical Game Performance")

    observed = actuals[metric].dropna()

    cols = st.columns(3)

    cols[0].metric(
        "Observed Games",
        len(observed),
    )

    cols[1].metric(
        "Mean",
        (
            f"{observed.mean():.3f}"
            if not observed.empty
            else "N/A"
        ),
    )

    cols[2].metric(
        "Standard Deviation",
        (
            f"{observed.std():.3f}"
            if len(observed) >= 2
            else "N/A"
        ),
    )

    if not observed.empty:

        st.line_chart(
            actuals.set_index(
                "dashboard_game_timestamp"
            )[[metric]]
        )

    else:

        st.info(
            "No observed values for this metric."
        )

    st.subheader("Lagged Defensive Trends")

    window = st.radio(
        "Historical Window",
        ["Last 3", "Last 5", "Last 8", "Season"],
        horizontal=True,
        key=f"def_window_{family}",
    )

    prefix = {
        "Last 3": "def_last_3",
        "Last 5": "def_last_5",
        "Last 8": "def_last_8",
        "Season": "def_season",
    }[window]

    trend_columns = [
        f"{prefix}_{metric}_mean",
        f"{prefix}_{metric}_std",
        f"{prefix}_{metric}_sample_count",
        f"{prefix}_{metric}_weighted_mean",
        f"{prefix}_{metric}_observed_plays",
    ]

    available = [
        column for column in trend_columns
        if column in history.columns
    ]

    if available and not history.empty:

        mean_column = (
            f"{prefix}_{metric}_mean"
        )

        if mean_column in available:

            st.line_chart(
                history.set_index(
                    "dashboard_game_timestamp"
                )[[mean_column]]
            )

        st.dataframe(
            history[
                ["game_id", "defense_team"]
                + available
            ],
            hide_index=True,
            width="stretch",
        )

    else:

        st.info(
            "Lagged history unavailable "
            "for this selection."
        )

    st.caption(
        "Lagged features exclude the reference "
        "game. Historical source publication "
        "timing remains unverified."
    )

    with st.expander("Historical Actual Records"):

        st.dataframe(
            actuals,
            hide_index=True,
            width="stretch",
        )

    with st.expander("Historical Feature Records"):

        st.dataframe(
            history,
            hide_index=True,
            width="stretch",
        )

    st.caption(
        "Source: local DuckDB defensive "
        "research tables. Missing values "
        "remain unavailable, not zero."
    )
