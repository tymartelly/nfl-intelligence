
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from player_identity import (
    load_player_game_identities,
)


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

USAGE_SCHEMA_VERSION = "1.0.0"

COUNT_COLUMNS = [
    "attempts",
    "completions",
    "passing_yards",
    "passing_tds",
    "passing_interceptions",
    "sacks_suffered",
    "passing_air_yards",
    "passing_first_downs",
    "carries",
    "rushing_yards",
    "rushing_tds",
    "rushing_first_downs",
    "targets",
    "receptions",
    "receiving_yards",
    "receiving_tds",
    "receiving_air_yards",
    "receiving_yards_after_catch",
    "receiving_first_downs",
]

ADVANCED_COLUMNS = [
    "passing_epa",
    "passing_cpoe",
    "rushing_epa",
    "receiving_epa",
    "target_share",
    "air_yards_share",
    "wopr",
    "pacr",
    "racr",
]


def safe_divide(numerator, denominator):
    """Return missing values for undefined ratios."""

    numerator = pd.to_numeric(
        numerator,
        errors="coerce",
    )

    denominator = pd.to_numeric(
        denominator,
        errors="coerce",
    )

    return numerator.div(
        denominator.where(denominator.ne(0))
    ).replace(
        [np.inf, -np.inf],
        np.nan,
    )


def load_player_usage_source(
    database_path=DEFAULT_DB_PATH,
    start_season=2016,
    end_season=2026,
):
    """Load official player-game statistical totals."""

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    columns = [
        "game_id",
        "player_id",
        "team",
        *COUNT_COLUMNS,
        *ADVANCED_COLUMNS,
    ]

    try:
        stats = con.execute(
            f"""
            SELECT {", ".join(columns)}
            FROM player_stats
            WHERE season BETWEEN ? AND ?
            AND position IN (
                'QB', 'RB', 'WR', 'TE', 'FB'
            )
            """,
            [
                start_season,
                end_season,
            ],
        ).df()

    finally:
        con.close()

    keys = [
        "game_id",
        "player_id",
        "team",
    ]

    if stats.duplicated(keys).any():
        raise ValueError(
            "Duplicate player usage source records"
        )

    return stats


def calculate_player_usage(players):
    """Calculate game-level usage and efficiency."""

    players = players.copy()

    for column in (
        COUNT_COLUMNS + ADVANCED_COLUMNS
    ):
        players[column] = pd.to_numeric(
            players[column],
            errors="coerce",
        )

    players["total_touches"] = (
        players["carries"]
        + players["receptions"]
    )

    players["total_opportunities"] = (
        players["carries"]
        + players["targets"]
    )

    players["scrimmage_yards"] = (
        players["rushing_yards"]
        + players["receiving_yards"]
    )

    players["scrimmage_tds"] = (
        players["rushing_tds"]
        + players["receiving_tds"]
    )

    players["passing_attempts_plus_sacks"] = (
        players["attempts"]
        + players["sacks_suffered"]
    )

    players["completion_pct"] = (
        safe_divide(
            players["completions"],
            players["attempts"],
        ) * 100
    )

    players["passing_yards_per_attempt"] = (
        safe_divide(
            players["passing_yards"],
            players["attempts"],
        )
    )

    players["passing_td_rate"] = (
        safe_divide(
            players["passing_tds"],
            players["attempts"],
        )
    )

    players["interception_rate"] = (
        safe_divide(
            players["passing_interceptions"],
            players["attempts"],
        )
    )

    players["sack_rate"] = (
        safe_divide(
            players["sacks_suffered"],
            players["passing_attempts_plus_sacks"],
        )
    )

    players["yards_per_carry"] = (
        safe_divide(
            players["rushing_yards"],
            players["carries"],
        )
    )

    players["catch_rate"] = (
        safe_divide(
            players["receptions"],
            players["targets"],
        )
    )

    players["yards_per_target"] = (
        safe_divide(
            players["receiving_yards"],
            players["targets"],
        )
    )

    players["yards_per_reception"] = (
        safe_divide(
            players["receiving_yards"],
            players["receptions"],
        )
    )

    players["average_depth_of_target"] = (
        safe_divide(
            players["receiving_air_yards"],
            players["targets"],
        )
    )

    players["yac_per_reception"] = (
        safe_divide(
            players["receiving_yards_after_catch"],
            players["receptions"],
        )
    )

    players["yards_per_touch"] = (
        safe_divide(
            players["scrimmage_yards"],
            players["total_touches"],
        )
    )

    players["receiving_td_rate"] = (
        safe_divide(
            players["receiving_tds"],
            players["targets"],
        )
    )

    players["rushing_td_rate"] = (
        safe_divide(
            players["rushing_tds"],
            players["carries"],
        )
    )

    players["offensive_opportunity_count"] = (
        players["attempts"]
        + players["carries"]
        + players["targets"]
    )

    players["has_offensive_opportunity"] = (
        players["offensive_opportunity_count"]
        .gt(0)
        .astype("boolean")
    )

    players["missing_usage_values"] = (
        players[COUNT_COLUMNS]
        .isna()
        .sum(axis=1)
    )

    players["usage_schema_version"] = (
        USAGE_SCHEMA_VERSION
    )

    players["usage_source"] = "player_stats"

    players["usage_data_type"] = (
        "historical_game_actual"
    )

    players["pregame_feature_eligible"] = False

    return players


def build_player_game_usage(
    database_path=DEFAULT_DB_PATH,
    start_season=2016,
    end_season=2026,
):
    """Build historical player-game usage records."""

    identities = load_player_game_identities(
        database_path=database_path,
        start_season=start_season,
        end_season=end_season,
    )

    identities = identities.loc[
        identities["identity_valid"]
    ].copy()

    stats = load_player_usage_source(
        database_path=database_path,
        start_season=start_season,
        end_season=end_season,
    )

    keys = [
        "game_id",
        "player_id",
        "team",
    ]

    players = identities.merge(
        stats,
        on=keys,
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    if players["_merge"].ne("both").any():
        raise ValueError(
            "Player identities missing usage statistics"
        )

    players = players.drop(
        columns="_merge"
    )

    players = calculate_player_usage(players)

    return players.sort_values(
        [
            "season",
            "gameday",
            "gametime",
            "player_id",
        ]
    ).reset_index(drop=True)
