"""Historical player role and depth chart research features."""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from player_roles import (
    load_depth_charts,
    load_weekly_rosters,
    OFFENSIVE_LINE_POSITIONS,
)

from team_identity import normalize_team

DEFAULT_DB_PATH = Path("data/nfl_intelligence.duckdb")

ROLE_FEATURE_VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

WEEK_KEYS = [
    "season",
    "week",
    "game_type",
    "team_normalized",
]

POSITION_MAP = {
    "QB": "QB",
    "RB": "RB",
    "HB": "RB",
    "FB": "RB",
    "WR": "WR",
    "LWR": "WR",
    "RWR": "WR",
    "SWR": "WR",
    "SLWR": "WR",
    "TE": "TE",
}


def load_role_game_context(
    database_path=DEFAULT_DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as db:

        context = db.execute("""
            SELECT
                c.season,
                c.week,
                c.game_id,
                c.player_id,
                c.team_normalized,
                c.model_position,
                s.game_type,
                s.gameday,
                s.gametime
            FROM player_feature_context c
            INNER JOIN schedules s
                ON c.game_id = s.game_id
                AND c.season = s.season
            WHERE s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
        """).fetchdf()

    if context.duplicated(KEYS).any():
        raise ValueError("Duplicate player-game context")

    local_time = pd.to_datetime(
        context["gameday"].astype("string")
        + " "
        + context["gametime"].astype("string"),
        errors="coerce",
    )

    context["kickoff_utc"] = (
        local_time.dt.tz_localize(
            "America/New_York",
            ambiguous="NaT",
            nonexistent="NaT",
        ).dt.tz_convert("UTC")
    )

    context["role_cutoff_utc"] = (
        context["kickoff_utc"]
        - pd.Timedelta(minutes=60)
    )

    return context


def align_weekly_rosters(context, rosters):

    print("Aligning weekly rosters...", flush=True)

    keys = WEEK_KEYS + ["player_id"]

    valid = rosters.loc[
        rosters[keys].notna().all(axis=1)
    ].copy()

    columns = keys + [
        "status",
        "status_description_abbr",
        "depth_chart_position",
    ]

    valid = valid[columns].drop_duplicates()

    conflicts = valid.duplicated(
        keys,
        keep=False,
    )

    print(
        "Conflicting roster records:",
        int(conflicts.sum()),
        flush=True,
    )

    valid = valid.loc[~conflicts]

    valid = valid.rename(columns={
        "status": "role_roster_status",
        "status_description_abbr":
            "role_roster_status_detail",
        "depth_chart_position":
            "role_roster_position",
    })

    result = context.merge(
        valid,
        on=keys,
        how="left",
        validate="many_to_one",
        indicator="roster_merge",
    )

    result["role_roster_matched"] = (
        result["roster_merge"].eq("both")
    )

    result["role_roster_active_listed"] = (
        result["role_roster_status"]
        .astype("string").eq("ACT")
    )

    result["role_roster_inactive_listed"] = (
        result["role_roster_status"]
        .astype("string").eq("INA")
    )

    result["role_roster_reserve_listed"] = (
        result["role_roster_status"]
        .astype("string").eq("RES")
    )

    return result.drop(columns="roster_merge")


def align_depth_assignments(context, depth):

    print("Aligning legacy depth charts...", flush=True)

    legacy = depth.loc[
        depth["depth_format"].eq("historical_weekly")
    ].copy()

    legacy_context = context.loc[
        context["season"].le(2024)
    ]

    assignments = legacy_context.merge(
        legacy,
        on=WEEK_KEYS + ["player_id"],
        how="inner",
        suffixes=("", "_listed"),
    )

    assignments["role_snapshot_age_hours"] = np.nan

    print("Aligning timestamped depth charts...", flush=True)

    modern = depth.loc[
        depth["depth_format"].eq("timestamped")
    ].copy()

    modern["snapshot_utc"] = pd.to_datetime(
        modern["source_timestamp"],
        utc=True,
        errors="coerce",
    )

    modern_context = context.loc[
        context["season"].ge(2025)
        & context["role_cutoff_utc"].notna()
    ].copy()

    team_keys = ["season", "team_normalized"]

    snapshots = modern[
        team_keys + ["snapshot_utc"]
    ].dropna().drop_duplicates()

    game_keys = [
        "season",
        "game_id",
        "team_normalized",
    ]

    games = modern_context[
        game_keys + ["role_cutoff_utc"]
    ].drop_duplicates()

    # Standardize merge keys across DuckDB and Parquet.
    games = games.copy()
    snapshots = snapshots.copy()

    for frame in (games, snapshots):

        frame["season"] = frame["season"].astype("int64")

        frame["team_normalized"] = (
            frame["team_normalized"].astype("string")
        )

    games["role_cutoff_utc"] = (
        games["role_cutoff_utc"]
        .astype("datetime64[ns, UTC]")
    )

    snapshots["snapshot_utc"] = (
        snapshots["snapshot_utc"]
        .astype("datetime64[ns, UTC]")
    )

    selected = pd.merge_asof(
        games.sort_values("role_cutoff_utc"),
        snapshots.sort_values("snapshot_utc"),
        left_on="role_cutoff_utc",
        right_on="snapshot_utc",
        by=team_keys,
        direction="backward",
        tolerance=pd.Timedelta(days=14),
    )

    selected = selected.dropna(
        subset=["snapshot_utc"]
    )

    modern_context = modern_context.merge(
        selected[
            game_keys + ["snapshot_utc"]
        ],
        on=game_keys,
        how="inner",
        validate="many_to_one",
    )

    modern_assignments = modern_context.merge(
        modern.drop(columns=[
            "week",
            "game_type",
        ]),
        on=[
            "season",
            "team_normalized",
            "player_id",
            "snapshot_utc",
        ],
        how="inner",
    )

    modern_assignments["role_snapshot_age_hours"] = (
        (
            modern_assignments["role_cutoff_utc"]
            - modern_assignments["snapshot_utc"]
        ).dt.total_seconds() / 3600
    )

    assert modern_assignments[
        "role_snapshot_age_hours"
    ].ge(0).all()

    assignments = pd.concat(
        [assignments, modern_assignments],
        ignore_index=True,
    )

    assignments["role_position_group"] = (
        assignments["depth_position"]
        .map(POSITION_MAP)
    )

    assignments = assignments.loc[
        assignments["role_position_group"].eq(
            assignments["model_position"]
        ).fillna(False)
    ]

    return assignments


def summarize_depth_assignments(assignments):

    print("Summarizing player depth roles...", flush=True)

    columns = KEYS + [
        "depth_position",
        "formation",
        "position_group",
        "position_slot",
        "depth_rank",
        "depth_format",
        "role_snapshot_age_hours",
    ]

    frame = assignments[columns].drop_duplicates()

    frame["first_rank"] = frame[
        "depth_rank"
    ].eq(1)

    summary = frame.groupby(KEYS).agg(
        role_best_listed_rank=("depth_rank", "min"),
        role_worst_listed_rank=("depth_rank", "max"),
        role_assignment_count=("depth_rank", "size"),
        role_distinct_ranks=("depth_rank", "nunique"),
        role_first_rank_assignments=("first_rank", "sum"),
        role_snapshot_age_hours=(
            "role_snapshot_age_hours", "max"
        ),
        role_depth_format=("depth_format", "first"),
    ).reset_index()

    summary["role_any_first_rank"] = (
        summary["role_best_listed_rank"].eq(1)
    )

    summary["role_multiple_listed_ranks"] = (
        summary["role_distinct_ranks"].gt(1)
    )

    summary["role_rank_range"] = (
        summary["role_worst_listed_rank"]
        - summary["role_best_listed_rank"]
    )

    return summary


def calculate_role_changes(frame):

    print("Calculating historical role changes...", flush=True)

    frame = frame.sort_values([
        "player_id",
        "season",
        "team_normalized",
        "kickoff_utc",
        "game_id",
    ]).reset_index(drop=True)

    grouped = frame.groupby([
        "player_id",
        "season",
        "team_normalized",
    ], sort=False)

    frame["role_previous_listed_rank"] = (
        grouped["role_best_listed_rank"].shift(1)
    )

    frame["role_previous_depth_format"] = (
        grouped["role_depth_format"].shift(1)
    )

    comparable = (
        frame["role_best_listed_rank"].notna()
        & frame["role_previous_listed_rank"].notna()
        & frame["role_depth_format"].eq(
            frame["role_previous_depth_format"]
        ).fillna(False)
        & ~frame["role_multiple_listed_ranks"].fillna(True)
        & ~grouped["role_multiple_listed_ranks"]
            .shift(1).fillna(True)
    )

    frame["role_rank_comparable"] = comparable

    frame["role_rank_change"] = (
        frame["role_previous_listed_rank"]
        - frame["role_best_listed_rank"]
    ).where(comparable)

    frame["role_promoted"] = (
        frame["role_rank_change"]
        .astype("Float64").gt(0)
    )

    frame["role_demoted"] = (
        frame["role_rank_change"]
        .astype("Float64").lt(0)
    )

    frame["role_rank_unchanged"] = (
        frame["role_rank_change"]
        .astype("Float64").eq(0)
    )

    frame["role_previous_roster_status"] = (
        grouped["role_roster_status"].shift(1)
    )

    frame["role_roster_status_changed"] = (
        frame["role_roster_status"].astype("string")
        .ne(
            frame["role_previous_roster_status"]
            .astype("string")
        )
    )

    return frame


def build_player_role_features(
    database_path=DEFAULT_DB_PATH,
):

    context = load_role_game_context(database_path)

    depth = load_depth_charts()
    rosters = load_weekly_rosters()

    frame = align_weekly_rosters(
        context,
        rosters,
    )

    assignments = align_depth_assignments(
        context,
        depth,
    )

    summary = summarize_depth_assignments(
        assignments
    )

    frame = frame.merge(
        summary,
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator="depth_merge",
    )

    frame["role_depth_matched"] = (
        frame["depth_merge"].eq("both")
    )

    frame = frame.drop(columns="depth_merge")

    frame = calculate_role_changes(frame)

    frame["role_schema_version"] = (
        ROLE_FEATURE_VERSION
    )

    frame["role_research_only"] = True
    frame["publication_time_verified"] = False
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return frame


def build_role_feature_catalog(frame):

    excluded = {
        "role_cutoff_utc",
        "role_schema_version",
        "role_research_only",
        "role_depth_format",
        "role_previous_depth_format",
    }

    columns = [
        column for column in frame.columns
        if column.startswith("role_")
        and column not in excluded
    ]

    return pd.DataFrame([
        {
            "feature_name": column,
            "feature_family": "player_roles",
            "schema_version": ROLE_FEATURE_VERSION,
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        }
        for column in columns
    ])
