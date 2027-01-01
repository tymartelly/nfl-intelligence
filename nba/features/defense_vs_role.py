"""Experimental defense-versus-role features."""

import pandas as pd

from nba.config import NBA_SEASON


def build_defense_vs_role(
    conn, roles, candidates=None, as_of=None
):

    prospective = candidates is not None

    if prospective:

        if as_of is None:
            raise ValueError("Prospective cutoff required")

        as_of = pd.Timestamp(as_of)

        if as_of.tzinfo is None:
            raise ValueError("Timezone-aware cutoff required")

        if not candidates["season"].eq(NBA_SEASON).all():
            raise ValueError("Unexpected season")

        if candidates.duplicated(
            ["game_id", "player_id"]
        ).any():
            raise ValueError("Duplicate candidate keys")

        if not (
            pd.to_datetime(
                candidates["scheduled_tipoff_utc"],
                utc=True,
            ) > as_of
        ).all():
            raise ValueError("Candidate game already started")

    elif as_of is not None:

        raise ValueError("Unexpected historical cutoff")

    cutoff = as_of.to_pydatetime() if prospective else None

    candidate_source = (
        "_role_candidates"
        if prospective else "games"
    )



    if prospective:

        from nba.features.position_roles import (
            classify_roles,
        )

        roles = classify_roles(
            conn,
            history_as_of=as_of,
        )

        candidates = candidates.drop(
            columns=["estimated_position"],
            errors="ignore",
        ).copy()

        candidate_roles = classify_roles(
            conn,
            candidates=candidates,
            as_of=as_of,
        )

        candidates = candidates.merge(
            candidate_roles[
                ["game_id", "player_id",
                 "estimated_position"]
            ],
            on=["game_id", "player_id"],
            how="left",
            validate="one_to_one",
        )

    if roles.empty:

        raise ValueError("No classified player roles")

    conn.register("_experimental_roles", roles)

    try:

        if prospective:
            conn.register("_role_candidates", candidates)

        return conn.execute(f"""
            WITH cutoff AS (
                SELECT CAST(? AS TIMESTAMPTZ) AS ts
            ),

            games AS (

                SELECT
                    p.game_id,
                    p.player_id,
                    p.team_id,
                    s.game_date,
                    r.estimated_position,

                    CASE
                        WHEN p.team_id = s.home_team_id
                        THEN s.away_team_id
                        ELSE s.home_team_id
                    END AS opponent_id,

                    p.minutes,
                    p.points,
                    p.assists,
                    p.rebounds,
                    p.three_pointers_made,
                    p.steals,
                    p.blocks

                FROM nba_player_game_traditional p

                JOIN nba_schedule s
                  ON p.game_id = s.game_id
                 AND p.season = s.season

                JOIN _experimental_roles r
                  ON p.game_id = r.game_id
                 AND p.player_id = r.player_id
                 AND p.season = r.season

                WHERE p.season = ?
                  AND s.game_status = '3'
                  AND p.participation_status = 'PLAYED'
                  AND p.minutes > 0
                  AND (
                      (SELECT ts FROM cutoff) IS NULL
                      OR (
                          p.retrieved_at <= (SELECT ts FROM cutoff)
                          AND s.retrieved_at <= (SELECT ts FROM cutoff)
                          AND s.game_date < CAST(
                              (SELECT ts FROM cutoff)
                              AT TIME ZONE 'UTC' AS DATE
                          )
                      )
                  )
                  AND r.estimated_position IS NOT NULL
            )

            SELECT
                c.game_id,
                c.player_id,
                c.estimated_position,
                c.opponent_id,

                COUNT(h.player_id)
                    AS dvp_prior_player_games,

                COUNT(DISTINCT h.game_id)
                    AS dvp_prior_games,

                SUM(h.minutes)
                    AS dvp_prior_minutes,

                MAX(h.game_date)
                    AS dvp_latest_history_date,

                36.0 * SUM(h.points)
                    / NULLIF(SUM(h.minutes), 0)
                    AS dvp_points_per36,

                36.0 * SUM(h.assists)
                    / NULLIF(SUM(h.minutes), 0)
                    AS dvp_assists_per36,

                36.0 * SUM(h.rebounds)
                    / NULLIF(SUM(h.minutes), 0)
                    AS dvp_rebounds_per36,

                36.0 * SUM(
                    h.points + h.assists + h.rebounds
                ) / NULLIF(SUM(h.minutes), 0)
                    AS dvp_pra_per36,

                36.0 * SUM(h.three_pointers_made)
                    / NULLIF(SUM(h.minutes), 0)
                    AS dvp_threes_per36,

                36.0 * SUM(h.steals)
                    / NULLIF(SUM(h.minutes), 0)
                    AS dvp_steals_per36,

                36.0 * SUM(h.blocks)
                    / NULLIF(SUM(h.minutes), 0)
                    AS dvp_blocks_per36

            FROM {candidate_source} c

            LEFT JOIN games h
              ON c.opponent_id = h.opponent_id
             AND c.estimated_position =
                 h.estimated_position
             AND h.game_date < c.game_date

            GROUP BY
                c.game_id,
                c.player_id,
                c.estimated_position,
                c.opponent_id

            ORDER BY c.game_id, c.player_id

        """, [cutoff, NBA_SEASON]).df()

    finally:

        conn.unregister("_experimental_roles")

        if prospective:
            conn.unregister("_role_candidates")
