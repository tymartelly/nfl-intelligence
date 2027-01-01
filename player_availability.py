"""Historical roster, injury and participation research."""

import duckdb
import pandas as pd

from player_roles import load_weekly_rosters

from player_participation import load_snap_counts

from player_injuries import (
    load_injury_reports,
    resolve_weekly_reports,
)

from team_identity import normalize_team

GAME_KEYS = [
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

VERSION = "1.0.0"


def load_completed_team_games():

    with duckdb.connect(
        "data/nfl_intelligence.duckdb",
        read_only=True,
    ) as db:

        games = db.execute("""
            SELECT
                season,
                week,
                game_type,
                game_id,
                gameday,
                gametime,
                home_team,
                away_team
            FROM schedules
            WHERE home_score IS NOT NULL
              AND away_score IS NOT NULL
        """).fetchdf()

    frames = []

    for team_column in (
        "home_team",
        "away_team",
    ):

        frame = games.copy()

        frame["team_normalized"] = (
            frame[team_column].map(normalize_team)
        )

        frames.append(frame)

    games = pd.concat(
        frames,
        ignore_index=True,
    )

    games["game_order_timestamp"] = (
        pd.to_datetime(
            games["gameday"].astype("string")
            + " "
            + games["gametime"].astype("string"),
            errors="coerce",
        )
    )

    games = games.sort_values([
        "season",
        "team_normalized",
        "game_order_timestamp",
        "game_id",
    ])

    games["team_game_number"] = (
        games.groupby([
            "season",
            "team_normalized",
        ]).cumcount() + 1
    )

    return games


def build_roster_game_universe():

    print(
        "Building historical roster-game universe...",
        flush=True,
    )

    rosters = load_weekly_rosters()
    games = load_completed_team_games()

    keys = WEEK_KEYS + ["player_id"]

    columns = keys + [
        "full_name",
        "position",
        "status",
    ]

    rosters = rosters[columns].dropna(
        subset=keys
    ).drop_duplicates()

    conflicts = rosters.duplicated(
        keys,
        keep=False,
    )

    print(
        "Conflicting roster assignments:",
        int(conflicts.sum()),
    )

    rosters = rosters.loc[~conflicts]

    frame = rosters.merge(
        games,
        on=WEEK_KEYS,
        how="inner",
        validate="many_to_one",
    )

    if frame.duplicated(GAME_KEYS).any():
        raise ValueError(
            "Duplicate roster-game identifiers"
        )

    return frame


def attach_participation(frame):

    print(
        "Attaching actual snap participation...",
        flush=True,
    )

    snaps = load_snap_counts()

    snaps = snaps.loc[
        snaps["participation_record_valid"]
    ].copy()

    columns = GAME_KEYS + [
        "offense_snaps",
        "defense_snaps",
        "st_snaps",
        "offense_pct",
    ]

    snaps = snaps[columns]

    if snaps.duplicated(GAME_KEYS).any():
        raise ValueError(
            "Duplicate participation identifiers"
        )

    frame = frame.merge(
        snaps,
        on=GAME_KEYS,
        how="left",
        validate="one_to_one",
        indicator="snap_merge",
    )

    frame["availability_snap_recorded"] = (
        frame["snap_merge"].eq("both")
    )

    counts = [
        "offense_snaps",
        "defense_snaps",
        "st_snaps",
    ]

    frame["availability_total_snaps"] = (
        frame[counts].sum(
            axis=1,
            min_count=3,
        )
    )

    frame["availability_played"] = (
        frame["availability_total_snaps"]
        .astype("Float64").gt(0)
    )

    frame["availability_zero_recorded_snaps"] = (
        frame["availability_total_snaps"]
        .astype("Float64").eq(0)
    )

    frame["availability_participation_status"] = (
        "unknown"
    )

    frame.loc[
        frame["availability_played"].fillna(False),
        "availability_participation_status",
    ] = "recorded_participation"

    frame.loc[
        frame[
            "availability_zero_recorded_snaps"
        ].fillna(False),
        "availability_participation_status",
    ] = "recorded_zero_snaps"

    return frame.drop(columns="snap_merge")


def attach_injury_context(frame):

    print(
        "Attaching historical injury designations...",
        flush=True,
    )

    reports, quarantine = resolve_weekly_reports(
        load_injury_reports()
    )

    keys = WEEK_KEYS + ["player_id"]

    columns = keys + [
        "injury_game_designation",
        "injury_practice_status",
        "injury_modified_utc",
    ]

    frame = frame.merge(
        reports[columns],
        on=keys,
        how="left",
        validate="one_to_one",
        indicator="injury_merge",
    )

    frame["availability_injury_report_matched"] = (
        frame["injury_merge"].eq("both")
    )

    reported_out = (
        frame["injury_game_designation"]
        .eq("OUT")
        .fillna(False)
    )

    frame["availability_out_without_play_evidence"] = (
        reported_out
        & ~frame["availability_played"]
            .fillna(False)
    )

    frame["availability_out_with_play_evidence"] = (
        reported_out
        & frame["availability_played"]
            .fillna(False)
    )

    return frame.drop(columns="injury_merge")


def calculate_return_history(frame):

    print(
        "Calculating historical return context...",
        flush=True,
    )

    frame = frame.sort_values([
        "player_id",
        "season",
        "team_normalized",
        "game_order_timestamp",
        "game_id",
    ]).reset_index(drop=True)

    groups = [
        "player_id",
        "season",
        "team_normalized",
    ]

    grouped = frame.groupby(
        groups,
        sort=False,
    )

    previous_game = grouped[
        "team_game_number"
    ].shift(1)

    consecutive = (
        frame["team_game_number"]
        .sub(previous_game)
        .eq(1)
    )

    previous_out = grouped[
        "availability_out_without_play_evidence"
    ].shift(1)

    frame["availability_return_after_reported_out"] = (
        frame["availability_played"]
        & previous_out.astype("boolean")
    ).where(consecutive)

    frame["availability_previous_offense_pct"] = (
        grouped["offense_pct"].shift(1)
    ).where(consecutive)

    frame["availability_offense_pct_change"] = (
        frame["offense_pct"]
        - frame["availability_previous_offense_pct"]
    )

    for window in (3, 5, 8):

        print(
            f"Calculating prior {window}-game history...",
            flush=True,
        )

        prior = grouped[
            "availability_played"
        ].shift(1).astype("Float64")

        rolling = prior.groupby(
            [frame[column] for column in groups],
            sort=False,
        ).rolling(
            window,
            min_periods=1,
        )

        frame[
            f"availability_last_{window}_played_count"
        ] = (
            rolling.sum()
            .reset_index(
                level=[0, 1, 2],
                drop=True,
            )
            .reindex(frame.index)
        )

        frame[
            f"availability_last_{window}_known_count"
        ] = (
            rolling.count()
            .reset_index(
                level=[0, 1, 2],
                drop=True,
            )
            .reindex(frame.index)
        )

    frame["availability_schema_version"] = VERSION
    frame["research_only"] = True
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return frame


def build_historical_availability():

    frame = build_roster_game_universe()

    frame = attach_participation(frame)

    frame = attach_injury_context(frame)

    return calculate_return_history(frame)
