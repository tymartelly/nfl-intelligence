"""Current-season chronological NBA game-context features."""

import pandas as pd

from nba.config import NBA_SEASON

CONTEXT_FEATURES = (
    "days_since_last_team_game",
    "days_since_last_opponent_game",
    "player_back_to_back",
    "team_back_to_back",
    "opponent_back_to_back",
    "team_rest_advantage",
    "player_games_last_7_days",
    "team_games_last_7_days",
    "opponent_games_last_7_days",
)


def build_game_context(conn, candidates, as_of=None):

    required = {
        "season",
        "game_id",
        "player_id",
        "team_id",
        "opponent_id",
        "game_date",
        "scheduled_tipoff_utc",
    }

    missing = required - set(candidates.columns)

    if missing:
        raise ValueError(f"Missing candidate columns: {missing}")

    candidates = candidates[list(sorted(required))].copy()

    if candidates.empty:
        raise ValueError("No candidates")

    if candidates.isna().any().any():
        raise ValueError("Missing candidate identity")

    if not candidates["season"].eq(NBA_SEASON).all():
        raise ValueError("Unexpected season")

    if not candidates["game_id"].astype(str).str.startswith(
        "00226"
    ).all():
        raise ValueError("Unexpected game identifiers")

    keys = ["game_id", "player_id"]

    if candidates.duplicated(keys).any():
        raise ValueError("Duplicate candidate keys")

    cutoff = None

    if as_of is not None:

        as_of = pd.Timestamp(as_of)

        if as_of.tzinfo is None:
            raise ValueError("Timezone-aware cutoff required")

        if not (
            pd.to_datetime(
                candidates["scheduled_tipoff_utc"],
                utc=True,
            ) > as_of
        ).all():
            raise ValueError("Candidate game already started")

        cutoff = as_of.to_pydatetime()

    conn.register("_context_candidates", candidates)

    try:

        result = conn.execute("""
            WITH settings AS (
                SELECT CAST(? AS TIMESTAMPTZ) AS cutoff
            ),

            completed_games AS (

                SELECT
                    s.game_id,
                    s.game_date,
                    s.home_team_id,
                    s.away_team_id

                FROM nba_schedule s
                CROSS JOIN settings x

                WHERE s.season = ?
                  AND s.game_status = '3'
                  AND (
                      x.cutoff IS NULL
                      OR (
                          s.retrieved_at <= x.cutoff
                          AND s.game_date < CAST(
                              x.cutoff AT TIME ZONE 'UTC'
                              AS DATE
                          )
                      )
                  )
            ),

            team_games AS (

                SELECT
                    game_id,
                    game_date,
                    home_team_id AS team_id
                FROM completed_games

                UNION ALL

                SELECT
                    game_id,
                    game_date,
                    away_team_id AS team_id
                FROM completed_games
            ),

            player_games AS (

                SELECT
                    p.player_id,
                    p.game_id,
                    g.game_date

                FROM nba_player_game_traditional p

                JOIN completed_games g
                  ON p.game_id = g.game_id

                CROSS JOIN settings x

                WHERE p.season = ?
                  AND p.participation_status = 'PLAYED'
                  AND p.minutes > 0
                  AND (
                      x.cutoff IS NULL
                      OR p.retrieved_at <= x.cutoff
                  )
            ),

            player_context AS (

                SELECT
                    c.game_id,
                    c.player_id,

                    MAX(h.game_date)
                        AS context_last_player_game_date,

                    COUNT(DISTINCT h.game_id) FILTER (
                        WHERE h.game_date >=
                              CAST(c.game_date AS DATE)
                              - INTERVAL '7 days'
                    ) AS player_games_last_7_days

                FROM _context_candidates c

                LEFT JOIN player_games h
                  ON c.player_id = h.player_id
                 AND h.game_date < c.game_date

                GROUP BY c.game_id, c.player_id
            ),

            team_context AS (

                SELECT
                    c.game_id,
                    c.player_id,

                    MAX(h.game_date)
                        AS context_last_team_game_date,

                    COUNT(DISTINCT h.game_id) FILTER (
                        WHERE h.game_date >=
                              CAST(c.game_date AS DATE)
                              - INTERVAL '7 days'
                    ) AS team_games_last_7_days

                FROM _context_candidates c

                LEFT JOIN team_games h
                  ON c.team_id = h.team_id
                 AND h.game_date < c.game_date

                GROUP BY c.game_id, c.player_id
            ),

            opponent_context AS (

                SELECT
                    c.game_id,
                    c.player_id,

                    MAX(h.game_date)
                        AS context_last_opponent_game_date,

                    COUNT(DISTINCT h.game_id) FILTER (
                        WHERE h.game_date >=
                              CAST(c.game_date AS DATE)
                              - INTERVAL '7 days'
                    ) AS opponent_games_last_7_days

                FROM _context_candidates c

                LEFT JOIN team_games h
                  ON c.opponent_id = h.team_id
                 AND h.game_date < c.game_date

                GROUP BY c.game_id, c.player_id
            ),

            rest AS (

                SELECT
                    c.game_id,
                    c.player_id,

                    p.context_last_player_game_date,
                    t.context_last_team_game_date,
                    o.context_last_opponent_game_date,

                    p.player_games_last_7_days,
                    t.team_games_last_7_days,
                    o.opponent_games_last_7_days,

                    DATE_DIFF(
                        'day',
                        p.context_last_player_game_date,
                        c.game_date
                    ) AS context_player_rest,

                    DATE_DIFF(
                        'day',
                        t.context_last_team_game_date,
                        c.game_date
                    ) AS days_since_last_team_game,

                    DATE_DIFF(
                        'day',
                        o.context_last_opponent_game_date,
                        c.game_date
                    ) AS days_since_last_opponent_game

                FROM _context_candidates c

                JOIN player_context p
                  USING (game_id, player_id)

                JOIN team_context t
                  USING (game_id, player_id)

                JOIN opponent_context o
                  USING (game_id, player_id)
            )

            SELECT
                *,

                CAST(context_player_rest = 1 AS INTEGER)
                    AS player_back_to_back,

                CAST(days_since_last_team_game = 1 AS INTEGER)
                    AS team_back_to_back,

                CAST(days_since_last_opponent_game = 1 AS INTEGER)
                    AS opponent_back_to_back,

                days_since_last_team_game
                    - days_since_last_opponent_game
                    AS team_rest_advantage

            FROM rest

            ORDER BY game_id, player_id

        """, [
            cutoff,
            NBA_SEASON,
            NBA_SEASON,
        ]).df()

    finally:

        conn.unregister("_context_candidates")

    if len(result) != len(candidates):
        raise RuntimeError("Context row count mismatch")

    if result.duplicated(keys).any():
        raise RuntimeError("Duplicate context records")

    return result
