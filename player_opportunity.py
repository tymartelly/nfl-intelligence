
from pathlib import Path

import duckdb
import pandas as pd
from team_identity import normalize_team
from player_usage import (
    build_player_game_usage,
    safe_divide,
)


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

OPPORTUNITY_SCHEMA_VERSION = "1.0.0"


def load_team_opportunity_totals(
    database_path=DEFAULT_DB_PATH,
    start_season=2016,
    end_season=2026,
):
    """Calculate full-game team offensive totals."""

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:
        totals = con.execute("""
            SELECT
                p.game_id,
                p.team,

                SUM(p.attempts)
                    AS team_pass_attempts,

                SUM(p.completions)
                    AS team_completions,

                SUM(p.sacks_suffered)
                    AS team_sacks_suffered,

                SUM(p.carries)
                    AS team_carries,

                SUM(p.targets)
                    AS team_targets,

                SUM(p.receptions)
                    AS team_receptions,

                SUM(p.passing_yards)
                    AS team_gross_passing_yards,

                SUM(p.rushing_yards)
                    AS team_rushing_yards,

                SUM(p.receiving_yards)
                    AS team_receiving_yards,

                SUM(p.receiving_air_yards)
                    AS team_receiving_air_yards,

                SUM(p.passing_tds)
                    AS team_passing_tds,

                SUM(p.rushing_tds)
                    AS team_rushing_tds,

                SUM(p.receiving_tds)
                    AS team_receiving_tds,

                COUNT(*) AS team_player_records

            FROM player_stats p

            INNER JOIN schedules s
                ON p.game_id = s.game_id
                AND p.season = s.season

            WHERE p.season BETWEEN ? AND ?
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND (
    CASE UPPER(TRIM(p.team))
        WHEN 'SD' THEN 'LAC'
        WHEN 'OAK' THEN 'LV'
        ELSE UPPER(TRIM(p.team))
    END
) IN (
    CASE UPPER(TRIM(s.home_team))
        WHEN 'SD' THEN 'LAC'
        WHEN 'OAK' THEN 'LV'
        ELSE UPPER(TRIM(s.home_team))
    END,
    CASE UPPER(TRIM(s.away_team))
        WHEN 'SD' THEN 'LAC'
        WHEN 'OAK' THEN 'LV'
        ELSE UPPER(TRIM(s.away_team))
    END
)

            GROUP BY
                p.game_id,
                p.team

            ORDER BY
                p.game_id,
                p.team

        """, [
            start_season,
            end_season,
        ]).df()

    finally:
        con.close()

    totals["team_touches"] = (
        totals["team_carries"]
        + totals["team_receptions"]
    )

    totals["team_opportunities"] = (
        totals["team_carries"]
        + totals["team_targets"]
    )

    totals["team_scrimmage_yards"] = (
        totals["team_rushing_yards"]
        + totals["team_receiving_yards"]
    )

    totals["team_scrimmage_tds"] = (
        totals["team_rushing_tds"]
        + totals["team_receiving_tds"]
    )

    totals["team_attempts_plus_sacks"] = (
        totals["team_pass_attempts"]
        + totals["team_sacks_suffered"]
    )

    totals["team_statistical_play_volume"] = (
        totals["team_pass_attempts"]
        + totals["team_sacks_suffered"]
        + totals["team_carries"]
    )

    totals["team_pass_volume_rate"] = (
        safe_divide(
            totals["team_attempts_plus_sacks"],
            totals["team_statistical_play_volume"],
        )
    )

    totals["team_rush_volume_rate"] = (
        safe_divide(
            totals["team_carries"],
            totals["team_statistical_play_volume"],
        )
    )

    totals["team_normalized"] = (
    totals["team"].map(normalize_team)
)

    if totals.duplicated(
        ["game_id", "team_normalized"]
    ).any():
        raise ValueError(
            "Duplicate normalized team-game totals"
        )

    return totals


def calculate_opportunity_shares(players):
    """Calculate player involvement relative to team."""

    players = players.copy()

    share_definitions = {
        "pass_attempt_share": (
            "attempts",
            "team_pass_attempts",
        ),
        "passing_opportunity_share": (
            "passing_attempts_plus_sacks",
            "team_attempts_plus_sacks",
        ),
        "carry_share": (
            "carries",
            "team_carries",
        ),
        "calculated_target_share": (
            "targets",
            "team_targets",
        ),
        "reception_share": (
            "receptions",
            "team_receptions",
        ),
        "touch_share": (
            "total_touches",
            "team_touches",
        ),
        "opportunity_share": (
            "total_opportunities",
            "team_opportunities",
        ),
        "passing_yards_share": (
            "passing_yards",
            "team_gross_passing_yards",
        ),
        "rushing_yards_share": (
            "rushing_yards",
            "team_rushing_yards",
        ),
        "receiving_yards_share": (
            "receiving_yards",
            "team_receiving_yards",
        ),
        "calculated_air_yards_share": (
            "receiving_air_yards",
            "team_receiving_air_yards",
        ),
        "scrimmage_yards_share": (
            "scrimmage_yards",
            "team_scrimmage_yards",
        ),
        "passing_td_share": (
            "passing_tds",
            "team_passing_tds",
        ),
        "rushing_td_share": (
            "rushing_tds",
            "team_rushing_tds",
        ),
        "receiving_td_share": (
            "receiving_tds",
            "team_receiving_tds",
        ),
        "scrimmage_td_share": (
            "scrimmage_tds",
            "team_scrimmage_tds",
        ),
    }

    for feature, columns in share_definitions.items():

        numerator, denominator = columns

        players[feature] = safe_divide(
            players[numerator],
            players[denominator],
        )

    players["calculated_wopr"] = (
        1.5 * players["calculated_target_share"]
        + 0.7 * players["calculated_air_yards_share"]
    )

    players["target_share_difference"] = (
        players["calculated_target_share"]
        - players["target_share"]
    )

    players["air_yards_share_difference"] = (
        players["calculated_air_yards_share"]
        - players["air_yards_share"]
    )

    players["opportunity_schema_version"] = (
        OPPORTUNITY_SCHEMA_VERSION
    )

    players["opportunity_source"] = (
        "player_stats_team_aggregation"
    )

    players["pregame_feature_eligible"] = False

    return players


def build_player_opportunity(
    database_path=DEFAULT_DB_PATH,
    start_season=2016,
    end_season=2026,
):
    """Build historical team-relative player usage."""

    players = build_player_game_usage(
        database_path=database_path,
        start_season=start_season,
        end_season=end_season,
    )

    totals = load_team_opportunity_totals(
        database_path=database_path,
        start_season=start_season,
        end_season=end_season,
    )

    players["team_normalized"] = players["team"].map(normalize_team)

    players = players.merge(
        totals.drop(columns="team"),
        on=["game_id", "team_normalized"],
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    if players["_merge"].ne("both").any():
        raise ValueError("Player records missing team opportunity totals")

    players = players.drop(columns="_merge")

    return calculate_opportunity_shares(players)
