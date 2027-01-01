import duckdb
import numpy as np
import pandas as pd
import streamlit as st

from individual_player_config import DB_PATH

VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

USAGE_METRICS = {
    "QB": (
        "attempts",
        "pass_attempt_share",
        "passing_opportunity_share",
        "passing_yards_per_attempt",
        "completion_pct",
        "carries",
        "carry_share",
        "yards_per_carry",
    ),
    "RB": (
        "carries",
        "carry_share",
        "targets",
        "calculated_target_share",
        "receptions",
        "total_touches",
        "total_opportunities",
        "opportunity_share",
        "yards_per_carry",
        "yards_per_target",
        "yards_per_touch",
    ),
    "WR": (
        "targets",
        "calculated_target_share",
        "calculated_air_yards_share",
        "receptions",
        "catch_rate",
        "yards_per_target",
        "yards_per_reception",
        "average_depth_of_target",
    ),
    "TE": (
        "targets",
        "calculated_target_share",
        "calculated_air_yards_share",
        "receptions",
        "catch_rate",
        "yards_per_target",
        "yards_per_reception",
        "average_depth_of_target",
    ),
}

SITUATIONAL_METRICS = (
    "filtered_red_zone_pass_attempts",
    "filtered_red_zone_carries",
    "filtered_red_zone_targets",
    "filtered_red_zone_receptions",
    "filtered_inside_10_carries",
    "filtered_inside_10_targets",
    "filtered_inside_5_carries",
    "filtered_inside_5_targets",
    "filtered_goal_to_go_play_carries",
    "filtered_goal_to_go_play_targets",
    "filtered_third_down_carries",
    "filtered_third_down_targets",
    "filtered_red_zone_carries_share",
    "filtered_red_zone_targets_share",
)

ALLOWED_TABLES = (
    "player_features_rolling",
    "player_features_role",
    "participation_snap_history",
)


def load_usage_family(
    logs,
    table,
    columns,
    database_path=DB_PATH,
):

    if table not in ALLOWED_TABLES:

        raise ValueError(
            "Unsupported usage source"
        )

    base = logs[
        KEYS + [
            "week",
            "reference_kickoff_utc",
        ]
    ].copy()

    if base.duplicated(KEYS).any():

        raise ValueError(
            "Duplicate player-game keys"
        )

    if base.empty:

        return base

    player_ids = base[
        "player_id"
    ].unique()

    if len(player_ids) != 1:

        raise ValueError(
            "Expected one player identity"
        )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        available = {
            row[0]
            for row in connection.execute(
                f'DESCRIBE "{table}"'
            ).fetchall()
        }

        selected = [
            column
            for column in columns
            if column in available
        ]

        quoted = ", ".join(
            f'"{column}"'
            for column in KEYS + selected
        )

        source = connection.execute(
            f"""
            SELECT {quoted}
            FROM "{table}"
            WHERE player_id = ?
            """,
            [str(player_ids[0])],
        ).df()

    if source.duplicated(KEYS).any():

        raise ValueError(
            f"Duplicate source keys: {table}"
        )

    result = base.merge(
        source,
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator="source_match",
    )

    for column in columns:

        if column not in result:

            result[column] = np.nan

        result[column] = (
            pd.to_numeric(
                result[column],
                errors="coerce",
            ).replace(
                [np.inf, -np.inf],
                np.nan,
            )
        )

    result["research_only"] = True

    result["prediction_authorized"] = False

    return result


def load_individual_usage(
    logs,
    position,
    window=3,
    database_path=DB_PATH,
):

    if position not in USAGE_METRICS:

        raise ValueError(
            "Unsupported position"
        )

    if window not in (3, 5, 8):

        raise ValueError(
            "Unsupported rolling window"
        )

    rolling_columns = [
        f"last_{window}_{metric}_mean"
        for metric in USAGE_METRICS[position]
    ]

    situational_columns = [
        f"last_{window}_{metric}_mean"
        for metric in SITUATIONAL_METRICS
    ]

    snap_columns = [
        f"snap_last_{window}_offense_pct_mean",
        f"snap_last_{window}_offense_pct_sample_count",
        f"snap_last_{window}_offense_snaps_mean",
        f"snap_last_{window}_offense_snaps_sample_count",
    ]

    role_columns = [
        f"role_{metric}_{suffix}"
        for metric in USAGE_METRICS[position]
        for suffix in (
            "recent_mean",
            "baseline_mean",
            "absolute_change",
            "relative_change",
        )
    ]

    definitions = {
        "Usage and efficiency": (
            "player_features_rolling",
            rolling_columns,
        ),
        "Filtered situational usage": (
            "player_features_rolling",
            situational_columns,
        ),
        "Snap participation": (
            "participation_snap_history",
            snap_columns,
        ),
        "Role trends": (
            "player_features_role",
            role_columns,
        ),
    }

    result = {}

    for family, (table, columns) in definitions.items():

        result[family] = {
            "source": table,
            "columns": columns,
            "records": load_usage_family(
                logs,
                table,
                columns,
                database_path,
            ),
        }

    return result


def summarize_usage_family(
    records,
    columns,
):

    rows = []

    for column in columns:

        if column not in records:

            continue

        values = records[column].dropna()

        rows.append({
            "Metric": column,
            "Valid observations": len(values),
            "Missing observations":
                len(records) - len(values),
            "Mean archived value":
                float(values.mean())
                if len(values) else None,
        })

    return pd.DataFrame(rows)


def render_individual_usage(
    logs,
    position,
):

    st.subheader(
        "Historical usage and opportunity"
    )

    st.caption(
        "Archived lagged research features. "
        "These are not verified pregame inputs."
    )

    if logs.empty:

        st.info("No historical records.")

        return

    window = st.selectbox(
        "Usage reference window",
        (3, 5, 8),
        key="ipa_usage_window",
    )

    families = load_individual_usage(
        logs,
        position,
        window,
    )

    family = st.selectbox(
        "Usage research category",
        list(families),
        key="ipa_usage_family",
    )

    selected = families[family]

    records = selected["records"]

    columns = selected["columns"]

    st.caption(
        f"Source: {selected['source']}"
    )

    if family == "Filtered situational usage":

        st.caption(
            "Uses the archived shared "
            "garbage-time-filtered play metrics."
        )

    elif family == "Role trends":

        st.caption(
            "Archived recent-versus-baseline "
            "role comparisons; independent "
            "of the selected usage window."
        )

    else:

        st.caption(
            "Archived full-game usage or "
            "participation measurements. "
            "Source units are preserved."
        )

    st.dataframe(
        summarize_usage_family(
            records,
            columns,
        ),
        hide_index=True,
        width="stretch",
    )

    observed = [
        column
        for column in columns
        if records[column].notna().any()
    ]

    if not observed:

        st.info(
            "No observed values for this category."
        )

        return

    metric = st.selectbox(
        "Usage trend metric",
        observed,
        key=f"ipa_usage_metric_{family}_{window}",
    )

    chart = records.dropna(
        subset=["reference_kickoff_utc"]
    ).set_index(
        "reference_kickoff_utc"
    ).sort_index()

    if not chart.empty:

        st.line_chart(chart[[metric]])

    with st.expander(
        "Archived usage records"
    ):

        st.dataframe(
            records,
            hide_index=True,
            width="stretch",
        )
