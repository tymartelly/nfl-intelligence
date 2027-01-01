import duckdb
import pandas as pd
import streamlit as st

from individual_player_config import (
    DB_PATH,
    get_position_metrics,
    get_individual_analysis_policy,
)

from phase12_readiness_report import (
    build_operational_blocker_registry,
)

VERSION = "1.0.0"

SOURCE_DEFINITIONS = (
    (
        "central_feature_context",
        "Player-game identity",
        "Historical participant context",
    ),
    (
        "player_stats",
        "Historical outcomes",
        "Recorded full-game statistics",
    ),
    (
        "schedules",
        "Schedule and completed-game evidence",
        "Archived schedule and scores",
    ),
    (
        "player_features_rolling",
        "Usage and opportunity",
        "Archived lagged research features",
    ),
    (
        "player_features_role",
        "Role trends",
        "Archived workload comparisons",
    ),
    (
        "participation_snap_history",
        "Snap trends",
        "Archived lagged participation",
    ),
    (
        "defense_history_position",
        "Opponent context",
        "Archived position-specific defense",
    ),
    (
        "environment_actual_schedule",
        "Environmental schedule context",
        "Historical team-game records",
    ),
    (
        "game_weather_history",
        "Weather conditions",
        "Historical reanalysis",
    ),
    (
        "participation_availability",
        "Roster availability",
        "Historical roster-game evidence",
    ),
    (
        "participation_depth_roles",
        "Depth chart roles",
        "Archived listed assignments",
    ),
    (
        "participation_injury_reports",
        "Injury reports",
        "Archived injury designations",
    ),
    (
        "participation_play_actuals",
        "Play participation",
        "Recorded on-field participation",
    ),
    (
        "participation_route_coverage",
        "Route evidence",
        "Target attribution coverage",
    ),
    (
        "participation_advanced_actuals",
        "Personnel and role context",
        "Historical teammate and workload context",
    ),
)


def load_individual_source_catalog(
    database_path=DB_PATH,
):

    rows = []

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        tables = {
            row[0]
            for row in connection.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        for table, purpose, scope in SOURCE_DEFINITIONS:

            available = table in tables

            records = None
            first_season = None
            last_season = None

            if available:

                records = connection.execute(
                    f'SELECT COUNT(*) FROM "{table}"'
                ).fetchone()[0]

                columns = {
                    row[0]
                    for row in connection.execute(
                        f'DESCRIBE "{table}"'
                    ).fetchall()
                }

                if "season" in columns:

                    first_season, last_season = (
                        connection.execute(
                            f"""
                            SELECT
                                MIN(season),
                                MAX(season)
                            FROM "{table}"
                            """
                        ).fetchone()
                    )

            rows.append({
                "Source table": table,
                "Purpose": purpose,
                "Measurement scope": scope,
                "Available": available,
                "Archive records": records,
                "First season": first_season,
                "Last season": last_season,
                "Research only": True,
                "Verified pregame source": False,
                "Training authorized": False,
            })

    return pd.DataFrame(rows)


def build_selected_metric_coverage(
    logs,
    position,
):

    rows = []

    for metric in get_position_metrics(
        position
    ):

        values = logs[metric]

        observed = int(
            values.notna().sum()
        )

        rows.append({
            "Metric": metric,
            "Source": "player_stats",
            "Measurement scope":
                "Full-game historical outcome",
            "Recorded games": len(logs),
            "Observed": observed,
            "Missing": len(logs) - observed,
            "Coverage percent":
                observed / len(logs) * 100
                if len(logs) else None,
        })

    return pd.DataFrame(rows)


def render_individual_provenance(
    logs,
    position,
):

    st.subheader(
        "Data quality and source provenance"
    )

    policy = get_individual_analysis_policy()

    blockers = (
        build_operational_blocker_registry()
    )

    unresolved = int(
        (~blockers["resolved"].eq(True)).sum()
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Approved training features",
        policy["approved_training_features"],
    )

    c2.metric(
        "Approved pregame features",
        policy["approved_pregame_features"],
    )

    c3.metric(
        "Unresolved operational blockers",
        unresolved,
    )

    st.warning(
        "Research architecture only. "
        "Model training, real predictions "
        "and production use remain unauthorized."
    )

    st.subheader(
        "Selected player metric coverage"
    )

    st.dataframe(
        build_selected_metric_coverage(
            logs,
            position,
        ),
        hide_index=True,
        width="stretch",
    )

    with st.expander(
        "Research source catalog"
    ):

        st.caption(
            "Archive-level row counts are not "
            "selected-player coverage counts."
        )

        st.dataframe(
            load_individual_source_catalog(),
            hide_index=True,
            width="stretch",
        )

    with st.expander(
        "Measurement definitions and limitations"
    ):

        st.markdown(
            """
- Historical player outcomes use recorded full-game statistics.
- Filtered situational usage retains the shared garbage-time definition.
- Archived lagged features are not verified pregame inputs.
- Descriptive rolling performance includes the displayed game.
- Historical weather reanalysis is not a verified pregame forecast.
- Route attribution does not establish actual routes run.
- Missing injury reports do not establish player health.
- Recorded roster roles do not establish current starting assignments.
- Missing values remain unavailable rather than being replaced with zero.
- Historical comparisons do not establish causal effects.
            """
        )

    with st.expander(
        "Operational readiness blockers"
    ):

        st.dataframe(
            blockers,
            hide_index=True,
            width="stretch",
        )

    with st.expander(
        "Research authorization policy"
    ):

        st.json(policy)
