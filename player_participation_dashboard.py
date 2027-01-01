"""Player participation research dashboard."""

import duckdb
import pandas as pd
import streamlit as st

DATABASE_PATH = "data/nfl_intelligence.duckdb"

VIEWS = {
    "Snap Participation": "participation_snap_history",
    "Depth Charts & Roles": "participation_depth_roles",
    "Injury Intelligence": "participation_injury_reports",
    "Play Participation": "participation_play_actuals",
    "Route Analysis": "participation_route_distribution",
    "Teammate Context": "participation_advanced_actuals",
    "Offensive Line": "participation_advanced_actuals",
    "Historical Availability": "participation_availability",
}

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

FLAGS = {
    "research_only",
    "publication_time_verified",
    "pregame_feature_eligible",
    "model_training_eligible",
}


def query(sql, parameters=None):

    with duckdb.connect(
        DATABASE_PATH,
        read_only=True,
    ) as db:

        return db.execute(
            sql,
            parameters or [],
        ).fetchdf()


def load_player_directory(season):

    return query("""
        SELECT
            player_id,
            ARG_MAX(
                player_display_name,
                game_order_timestamp
            ) AS player_name,
            ARG_MAX(
                model_position,
                game_order_timestamp
            ) AS position,
            ARG_MAX(
                team_normalized,
                game_order_timestamp
            ) AS team
        FROM player_feature_context
        WHERE season = ?
        GROUP BY player_id
        ORDER BY player_name
    """, [int(season)])


def load_player_records(table, season, player_id):

    if table not in set(VIEWS.values()) | {
        "participation_route_coverage",
        "participation_lagged_features",
    }:

        raise ValueError("Unsupported research table")

    return query(f"""
        SELECT p.*, s.week AS schedule_week,
               s.gameday AS schedule_gameday
        FROM "{table}" p
        LEFT JOIN schedules s
          ON p.game_id = s.game_id
         AND p.season = s.season
        WHERE p.season = ?
          AND p.player_id = ?
        ORDER BY s.gameday, s.gametime, p.game_id
    """, [int(season), player_id])


def show_metric_history(frame, columns):

    available = [
        column for column in columns
        if column in frame.columns
        and frame[column].notna().any()
    ]

    if not available:

        st.info("No recorded values for these metrics.")
        return

    metric = st.selectbox(
        "Metric",
        available,
        format_func=lambda x: x.replace("_", " ").title(),
        key="participation_metric_selector",
    )

    chart = frame[
        ["schedule_gameday", metric]
    ].dropna().copy()

    chart[metric] = pd.to_numeric(
        chart[metric],
        errors="coerce",
    )

    if not chart.empty:

        st.line_chart(
            chart,
            x="schedule_gameday",
            y=metric,
        )

    st.dataframe(
        frame[
            [
                "schedule_week",
                "schedule_gameday",
                "team_normalized",
            ] + available
        ],
        hide_index=True,
        width="stretch",
    )


def render_routes(frame, season, player_id):

    st.subheader("Targeted Receiver Route Distribution")

    st.caption(
        "Provider-specific primary-route proxy. "
        "This is not a count of all routes run."
    )

    if frame.empty:

        st.info("Route data unavailable for this selection.")
        return

    distribution = (
        frame.groupby("route_type")[
            "route_target_count"
        ].sum().sort_values(ascending=False)
    )

    total = distribution.sum()

    summary = distribution.reset_index()

    summary["target_share_pct"] = (
        summary["route_target_count"]
        / total * 100
    ) if total > 0 else float("nan")

    st.bar_chart(
        summary,
        x="route_type",
        y="route_target_count",
    )

    st.dataframe(
        summary,
        hide_index=True,
        width="stretch",
    )

    coverage = load_player_records(
        "participation_route_coverage",
        season,
        player_id,
    )

    st.subheader("Route Data Coverage")

    st.dataframe(
        coverage.drop(
            columns=list(FLAGS),
            errors="ignore",
        ),
        hide_index=True,
        width="stretch",
    )


def render_quality(season):

    st.subheader("Participation Data Quality")

    tables = sorted(
        set(VIEWS.values()) | {
            "participation_route_coverage",
            "participation_lagged_features",
        }
    )

    records = []

    for table in tables:

        result = query(f"""
            SELECT
                COUNT(*) AS records,
                COUNT(DISTINCT player_id) AS players,
                COUNT(DISTINCT game_id) AS games
            FROM "{table}"
            WHERE season = ?
        """, [int(season)])

        records.append({
            "dataset": table,
            **result.iloc[0].to_dict(),
        })

    st.dataframe(
        pd.DataFrame(records),
        hide_index=True,
        width="stretch",
    )

    registry = query("""
        SELECT *
        FROM participation_feature_registry
        ORDER BY feature_family, feature_name
    """)

    c1, c2, c3 = st.columns(3)

    c1.metric("Registry fields", len(registry))

    c2.metric(
        "Lagged candidates",
        int(
            registry["classification"]
            .eq("lagged_research_candidate")
            .sum()
        ),
    )

    c3.metric(
        "Approved model features",
        int(
            (
                registry["pregame_feature_eligible"]
                & registry["model_training_eligible"]
            ).sum()
        ),
    )

    st.subheader("Feature Registry")

    family = st.selectbox(
        "Feature family",
        ["All"] + sorted(
            registry["feature_family"]
            .unique().tolist()
        ),
        key="participation_registry_family",
    )

    if family != "All":

        registry = registry.loc[
            registry["feature_family"].eq(family)
        ]

    st.caption(
        "Registry coverage counts describe the complete "
        "historical build, not only the selected season."
    )

    st.dataframe(
        registry,
        hide_index=True,
        width="stretch",
    )

    st.subheader("Source Provenance")

    fingerprints = query("""
        SELECT
            season,
            captured_at_utc,
            season_fingerprint,
            fingerprint_version,
            source_lineage_verified
        FROM participation_source_manifest
        WHERE season = ?
        ORDER BY captured_at_utc DESC
    """, [int(season)])

    st.dataframe(
        fingerprints,
        hide_index=True,
        width="stretch",
    )


def render_player_participation(season):

    st.header("Player Participation Intelligence")

    st.caption(
        "Historical research | Local DuckDB | "
        "No approved pregame or model-training inputs"
    )

    view = st.radio(
        "Research view",
        list(VIEWS) + ["Data Quality"],
        horizontal=True,
        key="participation_research_view",
    )

    if view == "Data Quality":

        render_quality(season)
        return

    directory = load_player_directory(season)

    if directory.empty:

        st.info("No player records for this season.")
        return

    positions = sorted(
        directory["position"]
        .dropna().unique().tolist()
    )

    position = st.selectbox(
        "Position",
        ["All"] + positions,
        key="participation_position",
    )

    if position != "All":

        directory = directory.loc[
            directory["position"].eq(position)
        ]

    labels = {
        row.player_id: (
            f"{row.player_name} | "
            f"{row.position} | {row.team}"
        )
        for row in directory.itertuples()
    }

    if not labels:

        st.info("No matching players.")
        return

    player_id = st.selectbox(
        "Player",
        list(labels),
        format_func=lambda x: labels[x],
        key="participation_player",
    )

    frame = load_player_records(
        VIEWS[view],
        season,
        player_id,
    )

    if frame.empty:

        st.info("Data unavailable for this player and season.")
        return

    st.subheader(labels[player_id])

    st.metric(
        "Recorded games",
        frame["game_id"].nunique(),
    )

    if view == "Route Analysis":

        render_routes(frame, season, player_id)
        return

    if view == "Snap Participation":

        st.caption(
            "Prior-game snap trends. The selected "
            "game's snap counts are excluded."
        )

        columns = [
            column for column in frame.columns
            if column.startswith("snap_")
            and (
                "offense_snaps" in column
                or "offense_pct" in column
            )
            and column.endswith("_mean")
        ]

    elif view == "Depth Charts & Roles":

        st.caption(
            "Historical listed roles. Publication "
            "timing is not verified."
        )

        columns = [
            "role_best_listed_rank",
            "role_worst_listed_rank",
            "role_rank_change",
            "role_assignment_count",
            "role_snapshot_age_hours",
        ]

    elif view == "Injury Intelligence":

        st.caption(
            "Historical injury reports are not "
            "verified pregame availability."
        )

        columns = [
            column for column in frame.columns
            if column.startswith("injury_")
            and pd.api.types.is_numeric_dtype(
                frame[column]
            )
        ]

    elif view == "Play Participation":

        st.caption(
            "Historical filtered play participation. "
            "Passing-play involvement is not routes run."
        )

        columns = [
            "pp_offensive_plays",
            "pp_passing_plays",
            "pp_rushing_plays",
            "pp_recorded_targets",
            "pp_recorded_carries",
            "pp_offensive_participation_share",
            "pp_passing_participation_share",
            "pp_rushing_participation_share",
            "pp_personnel_coverage",
        ]

    elif view == "Teammate Context":

        st.caption(
            "Retrospective skill-position teammate "
            "availability and workload changes."
        )

        columns = [
            column for column in frame.columns
            if column.startswith("ctx_")
            and not column.startswith("ctx_ol_")
            and pd.api.types.is_numeric_dtype(
                frame[column]
            )
        ]

    elif view == "Offensive Line":

        st.caption(
            "Top-five snap-count lineup proxy, "
            "not verified simultaneous starting units."
        )

        columns = [
            column for column in frame.columns
            if column.startswith("ctx_ol_")
            and pd.api.types.is_numeric_dtype(
                frame[column]
            )
        ]

    else:

        st.caption(
            "Missing participation evidence does not "
            "establish that a player was inactive."
        )

        columns = [
            "offense_snaps",
            "offense_pct",
            "defense_snaps",
            "st_snaps",
            "availability_offense_pct_change",
        ]

    show_metric_history(frame, columns)

    with st.expander("Complete historical records"):

        st.dataframe(
            frame.drop(
                columns=list(FLAGS),
                errors="ignore",
            ),
            hide_index=True,
            width="stretch",
        )

    with st.expander("Lagged participation research features"):

        history = load_player_records(
            "participation_lagged_features",
            season,
            player_id,
        )

        metrics = [
            column for column in history.columns
            if column.startswith("part_")
            and column.endswith("_mean")
            and history[column].notna().any()
        ]

        if metrics:

            selected = st.selectbox(
                "Historical feature",
                metrics,
                key="participation_lagged_metric",
            )

            st.line_chart(
                history,
                x="schedule_gameday",
                y=selected,
            )

        else:

            st.info("No lagged observations available.")
