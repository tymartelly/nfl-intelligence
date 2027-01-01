
"""Historical completed-game player statistics and descriptive summaries."""

from typing import Iterable

import pandas as pd

from database import get_connection
from database import get_read_connection
from team_aliases import normalized_team_sql

POSITION_METRICS: dict[str, list[str]] = {
    "QB": [
        "completions",
        "attempts",
        "passing_yards",
        "passing_tds",
        "passing_interceptions",
        "carries",
        "rushing_yards",
        "rushing_tds",
    ],
    "RB": [
        "carries",
        "rushing_yards",
        "rushing_tds",
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
    ],
    "FB": [
        "carries",
        "rushing_yards",
        "rushing_tds",
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
    ],
    "WR": [
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
        "carries",
        "rushing_yards",
        "rushing_tds",
    ],
    "TE": [
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
        "carries",
        "rushing_yards",
        "rushing_tds",
    ],
}
DEFENSIVE_METRICS = [
    "def_tackles_solo",
    "def_tackle_assists",
    "def_tackles_for_loss",
    "def_sacks",
    "def_qb_hits",
    "def_interceptions",
    "def_pass_defended",
    "def_fumbles_forced",
    "def_tds",
]
KICKING_METRICS = [
    "fg_made",
    "fg_att",
    "fg_long",
    "fg_pct",
    "pat_made",
    "pat_att",
    "pat_pct",
]
PUNTING_METRICS = [
    "pt_att",
    "pt_long",
    "pt_yards",
    "pt_long",
    "pt_inside_20",
    "pt_net_yards",
]
RETURNING_METRICS = [
    "punt_returns",
    "punt_return_yards",
    "kickoff_returns",
    "kickoff_return_yards",
]
DEFENSIVE_POSITIONS = {
    "CB", "DB", "DE", "DL", "DT", "EDGE", "FS", "ILB", "LB",
    "MLB", "NT", "OLB", "S", "SAF", "SS",
}
SPECIAL_TEAMS_POSITIONS = {"K", "P", "KR", "PR"}
PLAYER_STAT_FIELDS = [
    "completions",
    "attempts",
    "passing_yards",
    "passing_tds",
    "passing_interceptions",
    "carries",
    "rushing_yards",
    "rushing_tds",
    "targets",
    "receptions",
    "receiving_yards",
    "receiving_tds",
    "def_sacks",
    "def_interceptions",
    "def_tackles_solo",
    "def_tackle_assists",
    "def_tackles_for_loss",
    "def_qb_hits",
    "def_pass_defended",
    "def_fumbles_forced",
    "def_tds",
    "fg_made",
    "fg_att",
    "fg_long",
    "fg_pct",
    "pat_made",
    "pat_att",
    "pat_pct",
    "pt_att",
    "pt_yards",
    "pt_inside_20",
    "pt_net_yards",
    "punt_returns",
    "punt_return_yards",
    "kickoff_returns",
    "kickoff_return_yards",
]
PLAYER_SEASON_AGGREGATES = [
    ("completions", "SUM"),
    ("attempts", "SUM"),
    ("passing_yards", "SUM"),
    ("passing_tds", "SUM"),
    ("passing_interceptions", "SUM"),
    ("carries", "SUM"),
    ("rushing_yards", "SUM"),
    ("rushing_tds", "SUM"),
    ("targets", "SUM"),
    ("receptions", "SUM"),
    ("receiving_yards", "SUM"),
    ("receiving_tds", "SUM"),
    ("def_sacks", "SUM"),
    ("def_interceptions", "SUM"),
    ("def_tackles_solo", "SUM"),
    ("def_tackle_assists", "SUM"),
    ("def_tackles_for_loss", "SUM"),
    ("def_qb_hits", "SUM"),
    ("def_pass_defended", "SUM"),
    ("def_fumbles_forced", "SUM"),
    ("def_tds", "SUM"),
    ("fg_made", "SUM"),
    ("fg_att", "SUM"),
    ("fg_long", "MAX"),
    ("pat_made", "SUM"),
    ("pat_att", "SUM"),
    ("pt_att", "SUM"),
    ("pt_long", "MAX"),
    ("pt_yards", "SUM"),
    ("pt_inside_20", "SUM"),
    ("pt_net_yards", "SUM"),
    ("punt_returns", "SUM"),
    ("punt_return_yards", "SUM"),
    ("kickoff_returns", "SUM"),
    ("kickoff_return_yards", "SUM"),
]


def get_positions(season: int) -> list[str]:
    """Return positions with completed regular-season player records."""

    with get_read_connection() as conn:

        return conn.execute(f"""
            SELECT DISTINCT position
            FROM player_stats ps
            JOIN schedules s ON ps.game_id = s.game_id
            WHERE ps.season = ?
                AND ps.season_type = 'REG'
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND position IS NOT NULL
            ORDER BY position
        """, [season]).df()["position"].tolist()


def get_players(season: int, position: str) -> pd.DataFrame:
    """Return the player directory for one season and position."""

    with get_read_connection() as conn:

        return conn.execute(f"""
            SELECT
                player_id,
                MAX(player_display_name) AS player_name,
                MAX(headshot_url) AS headshot_url,
                STRING_AGG(DISTINCT {normalized_team_sql("ps.team")}, ', ') AS teams
            FROM player_stats ps
            JOIN schedules s ON ps.game_id = s.game_id
            WHERE ps.season = ?
                AND ps.position = ?
                AND ps.season_type = 'REG'
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND ps.player_id IS NOT NULL
                AND {normalized_team_sql("ps.team")}
                    IN (
                        {normalized_team_sql("s.home_team")},
                        {normalized_team_sql("s.away_team")}
                    )
            GROUP BY player_id
            ORDER BY player_name
        """, [season, position]).df()


def get_player_game_logs(
    player_id: str,
    season: int,
) -> pd.DataFrame:
    """Return completed regular-season logs joined by stable player ID."""

    with get_read_connection() as conn:
        available_columns = set(
            conn.execute("DESCRIBE player_stats").df()["column_name"]
        )
        recorded_metrics = ",\n".join(
            (
                f"ps.{field}"
                if field in available_columns
                else f"NULL AS {field}"
            )
            for field in PLAYER_STAT_FIELDS
        )

        return conn.execute(f"""
            SELECT
                ps.game_id,
                ps.week,
                {normalized_team_sql("ps.team")} AS team,
                {normalized_team_sql("ps.opponent_team")} AS opponent_team,
                s.gameday,
                CASE
                    WHEN {normalized_team_sql("ps.team")}
                        = {normalized_team_sql("s.home_team")}
                    THEN 'Home'
                    ELSE 'Away'
                END AS home_away,
                CASE
                    WHEN {normalized_team_sql("ps.team")}
                        = {normalized_team_sql("s.home_team")}
                    THEN s.home_score
                    ELSE s.away_score
                END AS team_score,
                CASE
                    WHEN {normalized_team_sql("ps.team")}
                        = {normalized_team_sql("s.home_team")}
                    THEN s.away_score
                    ELSE s.home_score
                END AS opponent_score,
                CASE
                    WHEN (
                        CASE
                            WHEN {normalized_team_sql("ps.team")}
                                = {normalized_team_sql("s.home_team")}
                            THEN s.home_score
                            ELSE s.away_score
                        END
                    ) > (
                        CASE
                            WHEN {normalized_team_sql("ps.team")}
                                = {normalized_team_sql("s.home_team")}
                            THEN s.away_score
                            ELSE s.home_score
                        END
                    ) THEN 'W'
                    WHEN (
                        CASE
                            WHEN {normalized_team_sql("ps.team")}
                                = {normalized_team_sql("s.home_team")}
                            THEN s.home_score
                            ELSE s.away_score
                        END
                    ) < (
                        CASE
                            WHEN {normalized_team_sql("ps.team")}
                                = {normalized_team_sql("s.home_team")}
                            THEN s.away_score
                            ELSE s.home_score
                        END
                    ) THEN 'L'
                    ELSE 'T'
                END AS result,
                {recorded_metrics}
            FROM player_stats ps
            JOIN schedules s ON ps.game_id = s.game_id
            WHERE ps.player_id = ?
                AND ps.season = ?
                AND ps.season_type = 'REG'
                AND s.season = ps.season
                AND s.week = ps.week
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND {normalized_team_sql("ps.team")}
                    IN (
                        {normalized_team_sql("s.home_team")},
                        {normalized_team_sql("s.away_team")}
                    )
            ORDER BY ps.week
        """, [player_id, season]).df()


def get_player_season_stats(
    player_id: str,
    season: int,
) -> pd.DataFrame:
    """Return season totals from completed regular-season player records."""

    with get_read_connection() as conn:
        available_columns = set(
            conn.execute("DESCRIBE player_stats").df()["column_name"]
        )
        aggregates = ",\n".join(
            (
                f"{aggregate}(ps.{field}) AS {field}"
                if field in available_columns
                else f"NULL AS {field}"
            )
            for field, aggregate in PLAYER_SEASON_AGGREGATES
        )
        for rate, numerator, denominator in (
            ("fg_pct", "fg_made", "fg_att"),
            ("pat_pct", "pat_made", "pat_att"),
        ):
            if {numerator, denominator}.issubset(available_columns):
                aggregates += (
                    f",\nSUM(ps.{numerator}) * 1.0 "
                    f"/ NULLIF(SUM(ps.{denominator}), 0) AS {rate}"
                )
            else:
                aggregates += f",\nNULL AS {rate}"

        return conn.execute(f"""
            SELECT
                MAX(ps.player_display_name) AS player_name,
                MAX(ps.headshot_url) AS headshot_url,
                MAX(ps.position) AS position,
                STRING_AGG(DISTINCT {normalized_team_sql("ps.team")}, ', ') AS teams,
                COUNT(DISTINCT ps.game_id) AS games,
                {aggregates}
            FROM player_stats ps
            JOIN schedules s ON ps.game_id = s.game_id
            WHERE ps.player_id = ?
                AND ps.season = ?
                AND ps.season_type = 'REG'
                AND s.season = ps.season
                AND s.week = ps.week
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND {normalized_team_sql("ps.team")}
                    IN (
                        {normalized_team_sql("s.home_team")},
                        {normalized_team_sql("s.away_team")}
                    )
        """, [player_id, season]).df()


def get_position_stat_columns(position: str) -> list[str]:
    """Return the descriptive statistics relevant to a player's position."""

    if position in POSITION_METRICS:
        return POSITION_METRICS[position]
    if position in DEFENSIVE_POSITIONS:
        return DEFENSIVE_METRICS
    if position == "K":
        return KICKING_METRICS
    if position == "P":
        return PUNTING_METRICS
    if position in {"KR", "PR"}:
        return RETURNING_METRICS
    return []


def summarize_player_game_logs(
    logs: pd.DataFrame,
    metrics: Iterable[str],
) -> pd.DataFrame:
    """Summarize recorded per-game values without converting missing data to zero."""

    game_count = (
        int(logs["game_id"].nunique())
        if "game_id" in logs.columns
        else len(logs)
    )
    rows = []
    for metric in metrics:
        if metric not in logs.columns:
            values = pd.Series(dtype="float64")
        else:
            values = pd.to_numeric(
                logs[metric],
                errors="coerce",
            ).dropna()

        if values.empty:
            mean = median = total = minimum = maximum = standard_deviation = None
        else:
            mean = float(values.mean())
            median = float(values.median())
            total = float(values.sum(min_count=1))
            minimum = float(values.min())
            maximum = float(values.max())
            deviation = values.std(ddof=1)
            standard_deviation = (
                float(deviation)
                if pd.notna(deviation)
                else None
            )

        rows.append({
            "statistic": metric,
            "mean": mean,
            "median": median,
            "total": total,
            "minimum": minimum,
            "maximum": maximum,
            "standard_deviation": standard_deviation,
            "valid_records": len(values),
            "games_with_stat_records": game_count,
        })

    return pd.DataFrame(rows)


if __name__ == "__main__":

    print("AVAILABLE POSITIONS")
    print(get_positions(2026))

    print("\nQUARTERBACK DIRECTORY")
    print(get_players(2026, "QB").to_string(index=False))
