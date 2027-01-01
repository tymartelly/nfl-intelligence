"""Read-only Central Feature Engine research dashboard."""

import duckdb
import pandas as pd
import streamlit as st

from central_feature_registry import DB_PATH

VERSION = "1.0.0"

POSITIONS = ["QB", "RB", "WR", "TE"]

ENGINES = [
    "player",
    "participation",
    "defense",
    "environment",
]


def query(sql, params=None):

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as con:

        return con.execute(
            sql,
            params or [],
        ).fetchdf()


def show_table(frame):

    if frame.empty:

        st.info(
            "No records match the selected filters."
        )

        return

    st.dataframe(
        frame,
        width="stretch",
        hide_index=True,
    )


def overview(season):

    totals = query("""
        SELECT
            COUNT(*) AS registry_records,
            COUNT(*) FILTER (
                WHERE candidate_feature
            ) AS candidates,
            COUNT(*) FILTER (
                WHERE model_training_eligible
            ) AS approved
        FROM central_feature_registry
    """).iloc[0]

    coverage = query("""
        SELECT
            COUNT(*) AS player_games,
            COUNT(DISTINCT player_id) AS players,
            COUNT(DISTINCT game_id) AS games
        FROM central_feature_context
        WHERE season = ?
    """, [season]).iloc[0]

    columns = st.columns(4)

    columns[0].metric(
        "Candidate definitions",
        f"{int(totals['candidates']):,}",
    )

    columns[1].metric(
        "Player-game records",
        f"{int(coverage['player_games']):,}",
    )

    columns[2].metric(
        "Unique players",
        f"{int(coverage['players']):,}",
    )

    columns[3].metric(
        "Training-approved features",
        int(totals["approved"]),
    )

    st.subheader("Intelligence engine inventory")

    inventory = query("""
        SELECT
            source_engine,
            COUNT(*) AS candidate_definitions
        FROM central_feature_registry
        WHERE candidate_feature
        GROUP BY source_engine
        ORDER BY candidate_definitions DESC
    """)

    st.bar_chart(
        inventory.set_index("source_engine")
    )

    show_table(inventory)

    st.subheader("Historical player-game coverage")

    history = query("""
        SELECT
            season,
            model_position,
            COUNT(*) AS player_games
        FROM central_feature_context
        GROUP BY season, model_position
        ORDER BY season, model_position
    """)

    chart = history.pivot(
        index="season",
        columns="model_position",
        values="player_games",
    )

    st.bar_chart(chart)

    show_table(
        chart.reset_index()
    )

    st.subheader("Latest central build")

    show_table(query("""
        SELECT
            build_id,
            captured_at_utc,
            start_season,
            end_season,
            season_count,
            table_count
        FROM central_build_manifest
        ORDER BY captured_at_utc DESC
        LIMIT 1
    """))


def feature_explorer():

    st.subheader("Feature Explorer")

    first, second = st.columns(2)

    engine = first.selectbox(
        "Intelligence engine",
        ["All"] + ENGINES,
        key="central_explorer_engine",
    )

    conditions = [
        "candidate_feature = TRUE"
    ]

    params = []

    if engine != "All":

        conditions.append(
            "source_engine = ?"
        )

        params.append(engine)

    where = " AND ".join(conditions)

    families = query(f"""
        SELECT DISTINCT feature_family
        FROM central_feature_registry
        WHERE {where}
        ORDER BY feature_family
    """, params)["feature_family"].tolist()

    family = second.selectbox(
        "Feature family",
        ["All"] + families,
        key="central_explorer_family",
    )

    if family != "All":

        conditions.append(
            "feature_family = ?"
        )

        params.append(family)

    search = st.text_input(
        "Search feature names",
        key="central_explorer_search",
    ).strip()

    if search:

        conditions.append("""
            (
                contains(
                    lower(source_feature_name),
                    lower(?)
                )
                OR contains(
                    lower(central_feature_id),
                    lower(?)
                )
            )
        """)

        params.extend([search, search])

    where = " AND ".join(conditions)

    frame = query(f"""
        SELECT
            central_feature_id,
            source_engine,
            feature_family,
            source_feature_name,
            source_table,
            physical_data_type,
            integration_status,
            current_game_excluded,
            publication_time_verified,
            pregame_feature_eligible,
            model_training_eligible
        FROM central_feature_registry
        WHERE {where}
        ORDER BY source_engine,
                 feature_family,
                 source_feature_name
    """, params)

    st.metric(
        "Matching feature definitions",
        f"{len(frame):,}",
    )

    show_table(frame)

    if not frame.empty:

        st.download_button(
            "Export feature definitions",
            frame.to_csv(index=False),
            file_name="central_feature_definitions.csv",
            mime="text/csv",
            key="central_explorer_export",
        )


def position_datasets(season):

    st.subheader("Position Datasets")

    position = st.selectbox(
        "Player position",
        POSITIONS,
        key="central_dataset_position",
    )

    coverage = query("""
        SELECT
            COUNT(*) AS player_games,
            COUNT(DISTINCT player_id) AS players,
            COUNT(DISTINCT game_id) AS games
        FROM central_feature_context
        WHERE season = ?
          AND model_position = ?
    """, [season, position]).iloc[0]

    features = query("""
        SELECT COUNT(*) AS features
        FROM central_feature_quality
        WHERE audit_season = ?
          AND model_position = ?
    """, [season, position]).iloc[0]

    columns = st.columns(4)

    columns[0].metric(
        "Player-game records",
        int(coverage["player_games"]),
    )

    columns[1].metric(
        "Unique players",
        int(coverage["players"]),
    )

    columns[2].metric(
        "Games represented",
        int(coverage["games"]),
    )

    columns[3].metric(
        "Profiled feature columns",
        int(features["features"]),
    )

    st.subheader("Feature block inventory")

    show_table(query("""
        SELECT
            audit_block,
            COUNT(*) AS features,
            ROUND(AVG(coverage_pct), 2)
                AS mean_coverage_pct
        FROM central_feature_quality
        WHERE audit_season = ?
          AND model_position = ?
        GROUP BY audit_block
        ORDER BY audit_block
    """, [season, position]))

    st.subheader("Historical player-game identities")

    search = st.text_input(
        "Search player name",
        key="central_dataset_player_search",
    ).strip()

    frame = query("""
        SELECT
            week,
            game_id,
            player_id,
            player_display_name,
            team_normalized,
            opponent_team,
            model_position,
            reference_cutoff_utc,
            matchup_identity_valid
        FROM central_feature_context
        WHERE season = ?
          AND model_position = ?
          AND contains(
              lower(
                  coalesce(player_display_name, '')
              ),
              lower(?)
          )
        ORDER BY week, player_display_name
        LIMIT 1000
    """, [season, position, search])

    show_table(frame)

    st.caption(
        "Identity preview limited to 1,000 records."
    )

    st.subheader("Isolated statistical outcomes")

    show_table(query("""
        SELECT
            outcome_name,
            source_table,
            outcome_type,
            model_training_eligible
        FROM central_outcome_registry
        WHERE model_position = ?
        ORDER BY outcome_name
    """, [position]))

    st.info(
        "Historical outcomes are stored separately "
        "from candidate feature inputs."
    )


def feature_quality(season):

    st.subheader("Feature Quality")

    first, second = st.columns(2)

    position = first.selectbox(
        "Position",
        POSITIONS,
        key="central_quality_position",
    )

    engine = second.selectbox(
        "Intelligence engine",
        ["All"] + ENGINES,
        key="central_quality_engine",
    )

    frame = query("""
        SELECT
            central_feature_id,
            source_engine,
            feature_family,
            audit_block,
            total_records,
            observed_records,
            missing_records,
            coverage_pct,
            coverage_class,
            quality_status,
            constant_feature,
            near_constant_feature,
            exact_duplicate,
            nonfinite_records
        FROM central_feature_quality
        WHERE audit_season = ?
          AND model_position = ?
          AND (? = 'All' OR source_engine = ?)
    """, [season, position, engine, engine])

    if frame.empty:

        st.info("No quality metadata available.")

        return

    columns = st.columns(4)

    columns[0].metric(
        "Profiled features",
        f"{len(frame):,}",
    )

    columns[1].metric(
        "Mean coverage",
        f"{frame['coverage_pct'].mean():.1f}%",
    )

    columns[2].metric(
        "Unavailable features",
        int(
            frame["coverage_class"]
            .eq("unavailable").sum()
        ),
    )

    columns[3].metric(
        "Exact duplicates",
        int(frame["exact_duplicate"].sum()),
    )

    st.subheader("Quality classifications")

    distribution = (
        frame["quality_status"]
        .value_counts()
        .rename_axis("classification")
        .reset_index(name="features")
    )

    st.bar_chart(
        distribution.set_index("classification")
    )

    st.subheader("Coverage by feature family")

    summary = (
        frame.groupby([
            "source_engine",
            "feature_family",
        ])
        .agg(
            features=(
                "central_feature_id", "size"
            ),
            mean_coverage_pct=(
                "coverage_pct", "mean"
            ),
            constants=(
                "constant_feature", "sum"
            ),
            duplicates=(
                "exact_duplicate", "sum"
            ),
        )
        .round(2)
        .reset_index()
    )

    show_table(summary)

    classifications = sorted(
        frame["quality_status"]
        .dropna()
        .unique()
        .tolist()
    )

    selected = st.multiselect(
        "Quality classification filter",
        classifications,
        default=classifications,
        key="central_quality_classification",
    )

    filtered = frame.loc[
        frame["quality_status"].isin(selected)
    ].sort_values(
        "coverage_pct"
    )

    show_table(filtered)

    st.download_button(
        "Export quality report",
        filtered.to_csv(index=False),
        file_name=(
            f"central_quality_{season}_{position}.csv"
        ),
        mime="text/csv",
        key="central_quality_export",
    )

    st.caption(
        "Quality classifications are descriptive "
        "research findings, not automatic "
        "feature-removal decisions."
    )


def redundancy_analysis(season):

    st.subheader("Redundancy Analysis")

    position = st.selectbox(
        "Position",
        POSITIONS,
        key="central_redundancy_position",
    )

    duplicates = query("""
        SELECT
            audit_block,
            feature_id,
            duplicate_of,
            relationship,
            observed_records
        FROM central_feature_duplicates
        WHERE season = ?
          AND position = ?
        ORDER BY audit_block, feature_id
    """, [season, position])

    st.metric(
        "Exact duplicate relationships",
        f"{len(duplicates):,}",
    )

    show_table(duplicates)

    st.subheader("High-correlation relationships")

    st.caption(
        "Stored correlation audits cover "
        "quarterback rolling-performance features "
        "only, with at least 50 paired observations."
    )

    if position != "QB":

        st.info(
            "Correlation audits have not been "
            "performed for this position."
        )

        return

    threshold = st.slider(
        "Minimum absolute correlation",
        min_value=0.95,
        max_value=1.0,
        value=0.95,
        step=0.01,
        key="central_correlation_threshold",
    )

    correlations = query("""
        SELECT
            feature_family,
            feature_a,
            feature_b,
            correlation,
            paired_observations,
            relationship
        FROM central_feature_correlations
        WHERE season = ?
          AND position = ?
          AND ABS(correlation) >= ?
        ORDER BY ABS(correlation) DESC
    """, [season, position, threshold])

    st.metric(
        "Matching correlation relationships",
        f"{len(correlations):,}",
    )

    show_table(correlations)

    st.caption(
        "Correlation does not establish "
        "predictive usefulness or causation."
    )


def temporal_validation():

    st.subheader("Temporal Validation")

    summary = query("""
        SELECT
            temporal_validation_status,
            COUNT(*) AS features
        FROM central_temporal_catalog
        GROUP BY temporal_validation_status
        ORDER BY features DESC
    """)

    show_table(summary)

    totals = query("""
        SELECT
            COUNT(*) FILTER (
                WHERE publication_time_verified
            ) AS publication_verified,
            COUNT(*) FILTER (
                WHERE pregame_feature_eligible
            ) AS pregame_approved,
            COUNT(*) FILTER (
                WHERE model_training_eligible
            ) AS training_approved
        FROM central_temporal_catalog
    """).iloc[0]

    columns = st.columns(3)

    columns[0].metric(
        "Publication verified",
        int(totals["publication_verified"]),
    )

    columns[1].metric(
        "Pregame approved",
        int(totals["pregame_approved"]),
    )

    columns[2].metric(
        "Training approved",
        int(totals["training_approved"]),
    )

    statuses = summary[
        "temporal_validation_status"
    ].tolist()

    status = st.selectbox(
        "Temporal status",
        ["All"] + statuses,
        key="central_temporal_status",
    )

    show_table(query("""
        SELECT
            central_feature_id,
            source_engine,
            feature_family,
            temporal_validation_status,
            current_game_excluded,
            lineage_verified,
            source_completion_verified,
            source_publication_verified,
            model_training_eligible
        FROM central_temporal_catalog
        WHERE (
            ? = 'All'
            OR temporal_validation_status = ?
        )
        ORDER BY central_feature_id
        LIMIT 2000
    """, [status, status]))

    st.caption(
        "Temporal feature preview limited "
        "to 2,000 records."
    )

    st.warning(
        "Historical publication timing and "
        "observation-level lineage remain "
        "unverified. No candidate features "
        "are authorized for model training."
    )


def synchronization():

    st.subheader("Synchronization")

    st.caption(
        "Stored manifests describe the latest "
        "completed central metadata build. "
        "They do not establish current source freshness."
    )

    builds = query("""
        SELECT
            build_id,
            captured_at_utc,
            build_version,
            start_season,
            end_season,
            season_count,
            table_count,
            backup_sha256
        FROM central_build_manifest
        ORDER BY captured_at_utc DESC
    """)

    show_table(builds)

    st.subheader("Latest season fingerprints")

    sources = query("""
        SELECT
            season,
            build_id,
            captured_at_utc,
            fingerprint_version,
            season_fingerprint,
            source_lineage_verified
        FROM central_source_manifest
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY season
            ORDER BY captured_at_utc DESC,
                     build_id DESC
        ) = 1
        ORDER BY season
    """)

    show_table(sources)

    if st.button(
        "Check current source fingerprints",
        key="central_sync_check",
    ):

        from sync_central_features import (
            build_sync_plan,
        )

        with st.spinner(
            "Checking all historical seasons..."
        ):

            plan = build_sync_plan(
                range(2016, 2027)
            )

        show_table(plan)

        unchanged = int(
            plan["action"].eq("skip").sum()
        )

        st.metric(
            "Unchanged seasons",
            unchanged,
        )

        if unchanged == len(plan):

            st.success(
                "All season fingerprints match."
            )

        else:

            st.warning(
                "Source changes require review. "
                "No rebuild has been executed."
            )

    st.info(
        "Synchronization planning is read-only. "
        "Automated permanent rebuild execution "
        "is not enabled."
    )


def render_central_feature_engine(season):

    season = int(season)

    st.header("Central Feature Engine")

    st.caption(
        f"Historical research infrastructure | "
        f"Season {season} | Version {VERSION}"
    )

    st.info(
        "Research-only datasets. "
        "No model training or predictions "
        "are executed by this dashboard."
    )

    section = st.radio(
        "Central Feature Engine section",
        [
            "Overview",
            "Feature Explorer",
            "Position Datasets",
            "Feature Quality",
            "Redundancy Analysis",
            "Temporal Validation",
            "Synchronization",
        ],
        horizontal=True,
        key="central_feature_engine_section",
    )

    if section == "Overview":

        overview(season)

    elif section == "Feature Explorer":

        feature_explorer()

    elif section == "Position Datasets":

        position_datasets(season)

    elif section == "Feature Quality":

        feature_quality(season)

    elif section == "Redundancy Analysis":

        redundancy_analysis(season)

    elif section == "Temporal Validation":

        temporal_validation()

    elif section == "Synchronization":

        synchronization()
