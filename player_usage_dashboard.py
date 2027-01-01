
import duckdb
import pandas as pd
import streamlit as st

from player_feature_storage_config import (
    DEFAULT_DB_PATH,
)

from player_feature_reader import (
    load_feature_catalog,
    load_player_features,
)


POSITION_METRICS = {
    "QB": [
        "passing_yards",
        "attempts",
        "completions",
        "passing_tds",
        "passing_attempts_plus_sacks",
        "rushing_yards",
        "carries",
    ],
    "RB": [
        "rushing_yards",
        "carries",
        "rushing_tds",
        "targets",
        "receptions",
        "receiving_yards",
        "total_touches",
        "total_opportunities",
    ],
    "WR": [
        "receiving_yards",
        "targets",
        "receptions",
        "receiving_tds",
        "receiving_air_yards",
        "average_depth_of_target",
    ],
    "TE": [
        "receiving_yards",
        "targets",
        "receptions",
        "receiving_tds",
        "receiving_air_yards",
        "average_depth_of_target",
    ],
}

OPPORTUNITY_METRICS = {
    "QB": [
        "attempts",
        "passing_attempts_plus_sacks",
        "pass_attempt_share",
        "passing_opportunity_share",
        "carries",
        "completion_pct",
    ],
    "RB": [
        "carries",
        "carry_share",
        "targets",
        "calculated_target_share",
        "total_touches",
        "total_opportunities",
        "opportunity_share",
        "yards_per_carry",
        "yards_per_touch",
    ],
    "WR": [
        "targets",
        "calculated_target_share",
        "receptions",
        "reception_share",
        "calculated_air_yards_share",
        "average_depth_of_target",
        "yards_per_target",
        "calculated_wopr",
    ],
    "TE": [
        "targets",
        "calculated_target_share",
        "receptions",
        "reception_share",
        "calculated_air_yards_share",
        "average_depth_of_target",
        "yards_per_target",
        "calculated_wopr",
    ],
}


def format_metric(name):

    return name.replace("_", " ").title()


def display_value(value):

    if pd.isna(value):
        return "N/A"

    if isinstance(value, bool):
        return str(value)

    if isinstance(value, str):
        return value

    return f"{value:,.2f}"


def display_table(frame):

    displayed = frame.copy()

    for column in displayed.columns:

        if pd.api.types.is_numeric_dtype(
            displayed[column]
        ):

            displayed[column] = (
                displayed[column].map(display_value)
            )

    displayed = displayed.astype(object)
    displayed = displayed.where(
        pd.notna(displayed),
        "N/A",
    )

    st.dataframe(
        displayed,
        hide_index=True,
        width="stretch",
    )


def load_player_directory(season, position):

    con = duckdb.connect(
        str(DEFAULT_DB_PATH),
        read_only=True,
    )

    try:

        return con.execute("""
            SELECT
                player_id,
                ARG_MAX(
                    player_display_name,
                    game_order_timestamp
                ) AS player_name,
                ARG_MAX(
                    team_normalized,
                    game_order_timestamp
                ) AS latest_team,
                COUNT(*) AS recorded_games
            FROM player_feature_context
            WHERE season = ?
              AND model_position = ?
            GROUP BY player_id
            ORDER BY player_name, player_id
        """, [
            season,
            position,
        ]).fetchdf()

    finally:
        con.close()


def load_build_information(season):

    con = duckdb.connect(
        str(DEFAULT_DB_PATH),
        read_only=True,
    )

    try:

        return con.execute("""
            SELECT
                b.build_id,
                b.created_at_utc,
                b.storage_mode,
                b.player_records,
                s.season_fingerprint,
                s.fingerprint_version,
                s.source_lineage_verified
            FROM player_feature_manifest b
            LEFT JOIN player_feature_source_manifest s
                ON b.build_id = s.build_id
               AND b.season = s.season
            WHERE b.season = ?
            ORDER BY
                b.created_at_utc DESC,
                b.build_id DESC
            LIMIT 1
        """, [season]).fetchdf()

    finally:
        con.close()


def available_features(names, catalog):

    return [
        name
        for name in dict.fromkeys(names)
        if name in catalog
    ]


def render_player_usage(season):

    st.subheader("Player Usage Intelligence")

    st.caption(
        "Historical player performance, opportunity, "
        "situational usage and role analysis."
    )

    st.warning(
        "Historical research only. These features are "
        "not approved for pregame use or model training."
    )

    st.caption(f"Selected season: {season}")

    try:

        catalog_frame = load_feature_catalog()

        catalog = set(
            catalog_frame["column_name"]
        )

        position = st.selectbox(
            "Position",
            ["QB", "RB", "WR", "TE"],
            key="player_usage_position",
        )

        directory = load_player_directory(
            season,
            position,
        )

        if directory.empty:

            st.info(
                "No recorded players for this "
                "season and position."
            )

            return

        labels = {
            row.player_id: (
                f"{row.player_name} | "
                f"{row.latest_team} | "
                f"{row.recorded_games} games"
            )
            for row in directory.itertuples()
        }

        player_id = st.selectbox(
            "Player",
            directory["player_id"].tolist(),
            format_func=lambda value: labels[value],
            key=f"player_usage_player_{season}_{position}",
        )

        metrics = POSITION_METRICS[position]
        opportunities = OPPORTUNITY_METRICS[position]

        requested = [
            "prior_games_recorded",
            "role_primary_recent_mean",
            "role_primary_baseline_mean",
            "role_primary_absolute_change",
            "role_primary_relative_change",
            "role_primary_comparable",
        ]

        for metric in metrics + opportunities:

            for window in (3, 5, 8):

                requested.extend([
                    f"last_{window}_{metric}_mean",
                    f"last_{window}_{metric}_sample_count",
                ])

            requested.extend([
                f"std_{metric}_mean",
                f"std_{metric}_sample_count",
                f"std_weighted_{metric}",
                f"last_5_{metric}_standard_deviation",
                f"last_8_{metric}_median",
                f"last_8_{metric}_p10",
                f"last_8_{metric}_p25",
                f"last_8_{metric}_p75",
                f"last_8_{metric}_p90",
                f"last_8_{metric}_variability_sample_count",
            ])

        situational = sorted(
            name
            for name in catalog
            if name.startswith("last_5_filtered_")
            and name.endswith("_mean")
            and any(
                token in name
                for token in (
                    "red_zone",
                    "redzone",
                    "inside_10",
                    "inside_5",
                    "goal_to_go",
                )
            )
        )

        requested.extend(situational)

        for name in situational:

            requested.append(
                name.removesuffix("_mean")
                + "_sample_count"
            )

        features = available_features(
            requested,
            catalog,
        )

        if not features:

            st.info(
                "No supported player usage features "
                "are available."
            )

            return

        frame, diagnostics = load_player_features(
            feature_names=features,
            seasons=[season],
            positions=[position],
            player_ids=[player_id],
        )

        if frame.empty:

            st.info("No player feature records found.")

            return

        frame = frame.sort_values(
            "game_order_timestamp"
        ).reset_index(drop=True)

        latest = frame.iloc[-1]

        # -------------------------------------------------
        # 1. PLAYER OVERVIEW
        # -------------------------------------------------

        st.markdown("### Player Overview")

        st.caption(
            "Summary values describe history before "
            "the selected player's latest recorded game."
        )

        columns = st.columns(4)

        columns[0].metric(
            "Player",
            latest["player_display_name"],
        )

        columns[1].metric(
            "Recorded position",
            position,
        )

        columns[2].metric(
            "Latest recorded team",
            latest["team_normalized"],
        )

        columns[3].metric(
            "Recorded games",
            len(frame),
        )

        game_options = frame.index.tolist()

        selected_index = st.selectbox(
            "Historical reference game",
            game_options,
            index=len(game_options) - 1,
            format_func=lambda index: (
                f"Week {frame.loc[index, 'week']} | "
                f"{frame.loc[index, 'season_type']} | "
                f"vs {frame.loc[index, 'opponent_team']}"
                f" | {frame.loc[index, 'game_id']}"
            ),
            key=f"player_usage_game_{season}_{player_id}",
        )

        reference = frame.loc[selected_index]

        history = frame.iloc[
            :selected_index + 1
        ].copy()

        st.caption(
            "Rolling and season-to-date values exclude "
            "the reference game's recorded outcome."
        )

        st.metric(
            "Prior recorded games",
            display_value(
                reference.get("prior_games_recorded")
            ),
        )

        # -------------------------------------------------
        # 2. ROLLING PERFORMANCE
        # -------------------------------------------------

        st.markdown("### Rolling Performance")

        chart_metrics = [
            metric
            for metric in metrics
            if f"last_3_{metric}_mean" in frame.columns
        ]

        if chart_metrics:

            metric = st.selectbox(
                "Performance metric",
                chart_metrics,
                format_func=format_metric,
                key=f"player_usage_metric_{position}",
            )

            chart_columns = [
                f"last_{window}_{metric}_mean"
                for window in (3, 5, 8)
                if (
                    f"last_{window}_{metric}_mean"
                    in frame.columns
                )
            ]

            chart = history.set_index(
                "game_order_timestamp"
            )[chart_columns].copy()

            chart.columns = [
                name.split("_")[1] + "-game average"
                for name in chart_columns
            ]

            if chart.notna().any().any():

                st.line_chart(chart)

            else:

                st.info(
                    "Insufficient prior-game history."
                )

        performance_rows = []

        for metric in metrics:

            row = {
                "Metric": format_metric(metric),
            }

            for window in (3, 5, 8):

                row[f"Last {window}"] = (
                    reference.get(
                        f"last_{window}_{metric}_mean"
                    )
                )

                row[f"L{window} samples"] = (
                    reference.get(
                        f"last_{window}_{metric}_sample_count"
                    )
                )

            row["Season average"] = reference.get(
                f"std_{metric}_mean"
            )

            row["Season samples"] = reference.get(
                f"std_{metric}_sample_count"
            )

            performance_rows.append(row)

        display_table(
            pd.DataFrame(performance_rows)
        )

        # -------------------------------------------------
        # 3. OPPORTUNITY AND USAGE
        # -------------------------------------------------

        st.markdown("### Opportunity and Usage")

        usage_rows = []

        for metric in opportunities:

            usage_rows.append({
                "Metric": format_metric(metric),
                "Last 3": reference.get(
                    f"last_3_{metric}_mean"
                ),
                "Last 5": reference.get(
                    f"last_5_{metric}_mean"
                ),
                "Last 8": reference.get(
                    f"last_8_{metric}_mean"
                ),
                "Season average": reference.get(
                    f"std_{metric}_mean"
                ),
                "Weighted season": reference.get(
                    f"std_weighted_{metric}"
                ),
            })

        display_table(
            pd.DataFrame(usage_rows)
        )

        st.caption(
            "Shares are displayed as decimal ratios "
            "where applicable. Weighted season values "
            "are shown only when supported."
        )

        # -------------------------------------------------
        # 4. SITUATIONAL USAGE
        # -------------------------------------------------

        st.markdown("### Situational Usage")

        st.caption(
            "Prior five-game averages from filtered "
            "regular-season play-by-play. Garbage-time "
            "plays are excluded using the shared filter."
        )

        situational_rows = []

        for name in situational:

            label = name.removeprefix(
                "last_5_filtered_"
            ).removesuffix("_mean")

            situational_rows.append({
                "Metric": format_metric(label),
                "Last 5 average": reference.get(name),
                "Observed games": reference.get(
                    name.removesuffix("_mean")
                    + "_sample_count"
                ),
            })

        if situational_rows:

            display_table(
                pd.DataFrame(situational_rows)
            )

        else:

            st.info(
                "Situational features unavailable."
            )

        # -------------------------------------------------
        # 5. CONSISTENCY AND ROLE TRENDS
        # -------------------------------------------------

        st.markdown("### Consistency and Role Trends")

        variability_rows = []

        for metric in metrics:

            variability_rows.append({
                "Metric": format_metric(metric),
                "L5 standard deviation": reference.get(
                    f"last_5_{metric}_standard_deviation"
                ),
                "L8 median": reference.get(
                    f"last_8_{metric}_median"
                ),
                "L8 P10": reference.get(
                    f"last_8_{metric}_p10"
                ),
                "L8 P25": reference.get(
                    f"last_8_{metric}_p25"
                ),
                "L8 P75": reference.get(
                    f"last_8_{metric}_p75"
                ),
                "L8 P90": reference.get(
                    f"last_8_{metric}_p90"
                ),
                "L8 samples": reference.get(
                    f"last_8_{metric}_variability_sample_count"
                ),
            })

        display_table(
            pd.DataFrame(variability_rows)
        )

        st.caption(
            "Historical percentiles are descriptive "
            "statistics, not forecast intervals."
        )

        primary_metric = {
            "QB": "Passing attempts plus sacks",
            "RB": "Total opportunities",
            "WR": "Targets",
            "TE": "Targets",
        }[position]

        st.markdown(
            f"**Primary role metric: {primary_metric}**"
        )

        comparable = reference.get(
            "role_primary_comparable"
        )

        if (
            pd.notna(comparable)
            and bool(comparable)
        ):

            role_columns = st.columns(3)

            role_columns[0].metric(
                "Recent 3 average",
                display_value(
                    reference.get(
                        "role_primary_recent_mean"
                    )
                ),
            )

            role_columns[1].metric(
                "Preceding 5 average",
                display_value(
                    reference.get(
                        "role_primary_baseline_mean"
                    )
                ),
            )

            role_columns[2].metric(
                "Absolute change",
                display_value(
                    reference.get(
                        "role_primary_absolute_change"
                    )
                ),
            )

        else:

            st.info(
                "Insufficient comparable history "
                "for the primary role trend."
            )

        # -------------------------------------------------
        # 6. DATA QUALITY AND AVAILABILITY
        # -------------------------------------------------

        st.markdown("### Data Quality and Availability")

        selected_values = reference[features]

        observed = int(
            selected_values.notna().sum()
        )

        missing = len(features) - observed

        quality = st.columns(3)

        quality[0].metric(
            "Features retrieved",
            len(features),
        )

        quality[1].metric(
            "Observed values",
            observed,
        )

        quality[2].metric(
            "Missing values",
            missing,
        )

        st.progress(
            observed / len(features)
        )

        st.caption(
            "Coverage describes selected features for "
            "the historical reference game. Missing "
            "values are not replaced with zero."
        )

        st.caption(
            "Source: local DuckDB player feature store."
        )

        st.caption(
            "Full-game statistics and filtered "
            "play-by-play statistics use different "
            "underlying definitions."
        )

        st.caption(
            f"Feature tables loaded: "
            f"{diagnostics['feature_tables_loaded']} | "
            f"Memory: {diagnostics['memory_mib']} MiB"
        )

        with st.expander("Build provenance"):

            build = load_build_information(season)

            if not build.empty:

                display_table(build)

            else:

                st.info(
                    "Build provenance unavailable."
                )

            st.caption(
                "Stored fingerprints identify source "
                "build baselines. They do not prove "
                "historical pregame availability."
            )

        with st.expander("Historical feature records"):

            display_table(history)

        st.info(
            "Pregame eligibility: False | "
            "Model training eligibility: False"
        )

    except (
        duckdb.Error,
        ValueError,
        FileNotFoundError,
        KeyError,
    ) as error:

        st.error(
            f"Player Usage data unavailable: {error}"
        )
