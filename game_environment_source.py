"""Shared game environment research data loader."""

from pathlib import Path

import duckdb
import pandas as pd

from prediction_features import (
    _feature_play_base_sql,
)

from research_pbp import (
    load_filtered_plays,
)

from team_identity import normalize_team

DB_PATH = Path("data/nfl_intelligence.duckdb")

VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "offense_team",
]

PRIMARY_COLUMNS = (
    "season",
    "game_id",
    "play_id",
    "posteam",
    "defteam",
    "qtr",
    "quarter_seconds_remaining",
    "game_seconds_remaining",
    "score_differential",
    "wp",
    "epa",
    "success",
    "yards_gained",
    "pass_attempt",
    "rush_attempt",
    "qb_dropback",
    "qb_scramble",
    "sack",
    "interception",
    "fumble_lost",
    "complete_pass",
    "pass_touchdown",
    "rush_touchdown",
    "passing_yards",
    "rushing_yards",
)

SUPPLEMENT_COLUMNS = (
    "down",
    "ydstogo",
    "yardline_100",
    "goal_to_go",
    "shotgun",
    "no_huddle",
    "xpass",
    "pass_oe",
)


def load_environment_context(season):

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as con:

        frame = con.execute("""
            SELECT
                season,
                game_id,
                week,
                game_type,
                defense_team AS offense_team,
                opponent_team,
                defense_home AS offense_home,
                game_order_timestamp,
                defense_game_number
                    AS offense_game_number,
                CASE
                    WHEN defense_home
                    THEN home_score
                    ELSE away_score
                END AS team_points,
                points_allowed AS opponent_points
            FROM defense_feature_context
            WHERE season = ?
        """, [season]).fetchdf()

    frame["game_total_points"] = (
        frame["team_points"]
        + frame["opponent_points"]
    )

    frame["final_score_differential"] = (
        frame["team_points"]
        - frame["opponent_points"]
    )

    if frame.duplicated(KEYS).any():
        raise ValueError(
            "Duplicate environment context"
        )

    return frame


def load_full_game_plays(season):

    columns = ", ".join(
        f"p.{column}"
        for column in PRIMARY_COLUMNS
    )

    base_filter = _feature_play_base_sql("p")

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as con:

        frame = con.execute(f"""
            SELECT {columns}
            FROM prediction_pbp_archive p
            INNER JOIN schedules s
                ON p.season = s.season
                AND p.game_id = s.game_id
            WHERE p.season = ?
                AND p.source_file_sha256 = (
                    SELECT m.source_file_sha256
                    FROM prediction_pbp_archive_manifest m
                    WHERE m.season = p.season
                    ORDER BY
                        m.retrieved_at_utc DESC,
                        m.source_file_sha256 DESC
                    LIMIT 1
                )
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND s.game_type = 'REG'
                AND ({base_filter})
        """, [season]).fetchdf()

    return frame


def prepare_environment_plays(frame):

    frame = frame.copy()

    if frame.duplicated(
        ["season", "game_id", "play_id"]
    ).any():

        raise ValueError(
            "Duplicate environment plays"
        )

    frame["offense_team"] = (
        frame["posteam"].map(normalize_team)
    )

    frame["defense_team"] = (
        frame["defteam"].map(normalize_team)
    )

    frame = frame.dropna(
        subset=[
            "offense_team",
            "defense_team",
        ]
    ).copy()

    for column in (
        PRIMARY_COLUMNS
        + SUPPLEMENT_COLUMNS
    ):

        if column not in frame.columns:

            frame[column] = pd.NA

    numeric_columns = [
        column for column in (
            PRIMARY_COLUMNS
            + SUPPLEMENT_COLUMNS
        )
        if column not in (
            "game_id",
            "posteam",
            "defteam",
        )
    ]

    for column in numeric_columns:

        frame[column] = pd.to_numeric(
            frame[column],
            errors="coerce",
        ).astype("Float64")

    frame["is_dropback"] = (
        frame["qb_dropback"].eq(1)
        | frame["pass_attempt"].eq(1)
        | frame["sack"].eq(1)
        | frame["qb_scramble"].eq(1)
    )

    frame["is_designed_rush"] = (
        frame["rush_attempt"].eq(1)
        & frame["qb_scramble"].eq(0)
        & ~frame["is_dropback"]
    )

    frame["is_scramble"] = (
        frame["qb_scramble"].eq(1)
    )

    frame["is_pass_attempt"] = (
        frame["pass_attempt"].eq(1)
    )

    return frame


def load_environment_plays(season):

    full = prepare_environment_plays(
        load_full_game_plays(season)
    )

    filtered_result = load_filtered_plays(
        season,
        columns=(
            PRIMARY_COLUMNS
            + SUPPLEMENT_COLUMNS
        ),
    )

    filtered = prepare_environment_plays(
        filtered_result.plays
    )

    return {
        "full": full,
        "filtered": filtered,
        "source": filtered_result.source,
        "diagnostics": filtered_result.diagnostics,
    }
