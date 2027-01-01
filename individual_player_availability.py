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

FAMILIES = {
    "Snap counts and availability": (
        "participation_availability",
        (
            "offense_snaps",
            "defense_snaps",
            "st_snaps",
            "offense_pct",
            "availability_snap_recorded",
            "availability_total_snaps",
            "availability_played",
            "availability_participation_status",
            "availability_zero_recorded_snaps",
            "availability_out_without_play_evidence",
            "availability_out_with_play_evidence",
            "availability_return_after_reported_out",
            "availability_offense_pct_change",
        ),
    ),
    "Depth chart and roster roles": (
        "participation_depth_roles",
        (
            "role_roster_status",
            "role_roster_position",
            "role_roster_matched",
            "role_best_listed_rank",
            "role_worst_listed_rank",
            "role_depth_format",
            "role_depth_matched",
            "role_rank_comparable",
            "role_rank_change",
            "role_promoted",
            "role_demoted",
            "role_roster_status_changed",
            "role_snapshot_age_hours",
        ),
    ),
    "Injury report history": (
        "participation_injury_reports",
        (
            "injury_modified_utc",
            "injury_game_designation",
            "injury_practice_status",
            "injury_report_matched",
            "injury_reported_out",
            "injury_reported_doubtful",
            "injury_reported_questionable",
            "injury_practice_limited",
            "injury_practice_dnp",
            "injury_return_to_full_practice",
            "injury_modified_before_cutoff",
            "injury_availability_status",
        ),
    ),
    "Play participation": (
        "participation_play_actuals",
        (
            "pp_offensive_plays",
            "pp_passing_plays",
            "pp_rushing_plays",
            "pp_recorded_targets",
            "pp_recorded_carries",
            "pp_personnel_coverage",
            "pp_passing_coverage",
            "pp_rushing_coverage",
            "pp_offensive_participation_share",
            "pp_passing_participation_share",
            "pp_rushing_participation_share",
            "pp_targets_per_on_field_passing_play",
            "pp_carries_per_on_field_rushing_play",
            "pp_actual_routes_run",
            "pp_route_participation_rate",
            "pp_targets_per_route_run",
            "pp_yards_per_route_run",
        ),
    ),
    "Route evidence and coverage": (
        "participation_route_coverage",
        (
            "route_attributed_targets",
            "route_recorded_targets",
            "route_missing_targets",
            "route_target_coverage",
            "route_provider",
            "route_data_type",
        ),
    ),
    "Teammate availability": (
        "participation_advanced_actuals",
        (
            "ctx_roster_teammates",
            "ctx_same_position_roster_teammates",
            "ctx_participating_teammates",
            "ctx_same_position_participating_teammates",
            "ctx_unknown_teammates",
            "ctx_reported_out_teammates",
            "ctx_same_position_reported_out_teammates",
            "ctx_teammate_reported_out_prior_targets",
            "ctx_teammate_reported_out_prior_carries",
            "ctx_ol_participating_count",
            "ctx_ol_reported_out_count",
            "ctx_ol_top_five_continuity",
        ),
    ),
    "Workload and role changes": (
        "participation_advanced_actuals",
        (
            "ctx_previous_targets",
            "ctx_change_targets",
            "ctx_previous_carries",
            "ctx_change_carries",
            "ctx_previous_total_touches",
            "ctx_change_total_touches",
            "ctx_previous_total_opportunities",
            "ctx_change_total_opportunities",
            "ctx_previous_calculated_target_share",
            "ctx_change_calculated_target_share",
            "ctx_previous_carry_share",
            "ctx_change_carry_share",
        ),
    ),
}


def load_availability_family(
    logs,
    family,
    database_path=DB_PATH,
):

    if family not in FAMILIES:

        raise ValueError(
            "Unsupported availability family"
        )

    table, columns = FAMILIES[family]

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

    player_ids = base["player_id"].unique()

    if len(player_ids) != 1:

        raise ValueError(
            "Expected one player identity"
        )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        schema = {
            row[0]
            for row in connection.execute(
                f'DESCRIBE "{table}"'
            ).fetchall()
        }

        selected = [
            column
            for column in columns
            if column in schema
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

            result[column] = pd.NA

    result["research_only"] = True
    result["publication_time_verified"] = False
    result["prediction_authorized"] = False

    return result


def load_roster_availability_history(
    player_id,
    seasons,
    database_path=DB_PATH,
):

    seasons = sorted(
        set(map(int, seasons))
    )

    if not seasons:

        return pd.DataFrame()

    placeholders = ", ".join(
        "?" for _ in seasons
    )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        records = connection.execute(
            f"""
            SELECT
                a.season,
                a.week,
                a.game_id,
                a.player_id,
                a.team_normalized,
                a.position,
                a.status,
                a.gameday,
                a.offense_snaps,
                a.defense_snaps,
                a.st_snaps,
                a.offense_pct,
                a.availability_snap_recorded,
                a.availability_played,
                a.availability_participation_status,
                a.injury_game_designation,
                a.injury_practice_status,
                a.availability_injury_report_matched
            FROM participation_availability a
            INNER JOIN schedules s
                ON a.season = s.season
                AND a.game_id = s.game_id
            WHERE a.player_id = ?
                AND a.season IN ({placeholders})
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
            ORDER BY
                a.season,
                a.gameday,
                a.game_id
            """,
            [str(player_id), *seasons],
        ).df()

    if records.duplicated(KEYS).any():

        raise ValueError(
            "Duplicate roster availability keys"
        )

    records["research_only"] = True
    records["prediction_authorized"] = False

    return records


def summarize_availability(records):

    played = records[
        "availability_played"
    ]

    return {
        "recorded_roster_games": len(records),
        "played": int(
            played.eq(True).sum()
        ),
        "recorded_not_played": int(
            played.eq(False).sum()
        ),
        "unknown_participation": int(
            played.isna().sum()
        ),
    }


def summarize_family_coverage(
    records,
    family,
):

    _, columns = FAMILIES[family]

    rows = []

    for column in columns:

        values = records[column]

        rows.append({
            "Metric": column,
            "Observed":
                int(values.notna().sum()),
            "Missing":
                int(values.isna().sum()),
            "Coverage percent":
                float(values.notna().mean() * 100)
                if len(values) else None,
        })

    return pd.DataFrame(rows)


def render_individual_availability(
    logs,
    position,
):

    st.subheader(
        "Participation, roles and availability"
    )

    st.caption(
        "Historical archive evidence only. "
        "Not a current injury report, depth "
        "chart or playing-time forecast."
    )

    if logs.empty:

        st.info("No historical player records.")

        return

    player_id = logs["player_id"].iloc[0]

    seasons = logs["season"].unique()

    roster = load_roster_availability_history(
        player_id,
        seasons,
    )

    summary = summarize_availability(roster)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Roster-game records",
        summary["recorded_roster_games"],
    )

    c2.metric(
        "Recorded played",
        summary["played"],
    )

    c3.metric(
        "Recorded not played",
        summary["recorded_not_played"],
    )

    c4.metric(
        "Unknown participation",
        summary["unknown_participation"],
    )

    st.caption(
        "Roster history covers the seasons "
        "represented in the selected game logs. "
        "It may include games without recorded "
        "offensive statistics and other positions. "
        "It is not a complete career attendance record."
    )

    with st.expander(
        "Roster-associated availability history"
    ):

        st.dataframe(
            roster,
            hide_index=True,
            width="stretch",
        )

    family = st.selectbox(
        "Participation research category",
        list(FAMILIES),
        key="ipa_availability_family",
    )

    records = load_availability_family(
        logs,
        family,
    )

    table, columns = FAMILIES[family]

    st.caption(f"Source: {table}")

    st.metric(
        "Matched historical game records",
        int(
            records["source_match"]
            .eq("both").sum()
        ),
    )

    if family == "Route evidence and coverage":

        st.warning(
            "Route attribution describes "
            "recorded targets, not every route "
            "the player ran."
        )

    if family == "Play participation":

        st.caption(
            "On-field passing plays are not "
            "equivalent to routes run. "
            "Source coverage and units are preserved."
        )

    if family == "Injury report history":

        st.caption(
            "Missing injury reports do not "
            "establish that a player was healthy."
        )

    if family == "Depth chart and roster roles":

        st.caption(
            "Archived listed ranks are not "
            "verified starting assignments."
        )

    st.dataframe(
        summarize_family_coverage(
            records,
            family,
        ),
        hide_index=True,
        width="stretch",
    )

    numeric_columns = []

    for column in columns:

        values = records[column]

        if (
            pd.api.types.is_numeric_dtype(values)
            and not pd.api.types.is_bool_dtype(values)
            and values.notna().any()
        ):

            numeric_columns.append(column)

    if numeric_columns:

        metric = st.selectbox(
            "Historical participation metric",
            numeric_columns,
            key=f"ipa_availability_metric_{family}",
        )

        chart = records.dropna(
            subset=["reference_kickoff_utc"]
        ).set_index(
            "reference_kickoff_utc"
        ).sort_index()

        if not chart.empty:

            st.line_chart(chart[[metric]])

    with st.expander(
        "Historical participation source records"
    ):

        st.dataframe(
            records,
            hide_index=True,
            width="stretch",
        )
