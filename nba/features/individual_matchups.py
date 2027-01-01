"""Chronological individual matchup research features."""

import pandas as pd

from nba.config import NBA_SEASON


def build_matchup_features(conn, candidates, as_of=None):

    required = {
        "game_id",
        "player_id",
        "opponent_id",
        "game_date",
    }

    if not required.issubset(candidates.columns):
        raise ValueError("Missing candidate columns")

    if candidates.duplicated(
        ["game_id", "player_id"]
    ).any():
        raise ValueError("Duplicate candidates")

    if as_of is not None:

        as_of = pd.Timestamp(as_of)

        if as_of.tzinfo is None:
            raise ValueError("Timezone-aware cutoff required")

    conn.register(
        "_matchup_candidates",
        candidates[list(required)],
    )

    try:

        return conn.execute("""
            WITH history AS (

                SELECT
                    m.game_id,
                    m.offensive_player_id AS player_id,
                    m.defensive_player_id,
                    s.game_date,

                    d.team_id AS defender_team_id,

                    m.partial_possessions,
                    m.player_points,
                    m.matchup_assists,
                    m.matchup_turnovers,
                    m.matchup_blocks,
                    m.matchup_field_goals_made,
                    m.matchup_field_goals_attempted,
                    m.matchup_three_pointers_made,
                    m.matchup_three_pointers_attempted

                FROM nba_player_game_matchups m

                JOIN nba_schedule s
                  ON m.game_id = s.game_id
                 AND m.season = s.season

                JOIN nba_player_game_traditional d
                  ON m.game_id = d.game_id
                 AND m.season = d.season
                 AND m.defensive_player_id = d.player_id

                WHERE m.season = ?
                  AND s.game_status = '3'
                  AND m.partial_possessions > 0
                  AND (
                      CAST(? AS TIMESTAMPTZ) IS NULL
                      OR (
                          m.retrieved_at <= CAST(? AS TIMESTAMPTZ)
                          AND d.retrieved_at <= CAST(? AS TIMESTAMPTZ)
                          AND s.retrieved_at <= CAST(? AS TIMESTAMPTZ)
                          AND s.game_date < CAST(
                              CAST(? AS TIMESTAMPTZ)
                              AT TIME ZONE 'UTC' AS DATE
                          )
                      )
                  )
            )

            SELECT
                c.game_id,
                c.player_id,

                COUNT(DISTINCT h.game_id)
                    AS matchup_prior_games,

                COUNT(DISTINCT h.defensive_player_id)
                    AS matchup_prior_defenders,

                MAX(h.game_date)
                    AS matchup_latest_history_date,

                SUM(h.partial_possessions)
                    AS matchup_prior_possessions,

                100.0 * SUM(h.player_points)
                    / NULLIF(
                        SUM(h.partial_possessions), 0
                    )
                    AS matchup_points_per100,

                100.0 * SUM(h.matchup_assists)
                    / NULLIF(
                        SUM(h.partial_possessions), 0
                    )
                    AS matchup_assists_per100,

                100.0 * SUM(h.matchup_turnovers)
                    / NULLIF(
                        SUM(h.partial_possessions), 0
                    )
                    AS matchup_turnovers_per100,

                100.0 * SUM(h.matchup_blocks)
                    / NULLIF(
                        SUM(h.partial_possessions), 0
                    )
                    AS matchup_blocks_per100,

                SUM(h.matchup_field_goals_made)
                    / NULLIF(
                        SUM(h.matchup_field_goals_attempted), 0
                    )
                    AS matchup_fg_percentage,

                SUM(h.matchup_three_pointers_made)
                    / NULLIF(
                        SUM(h.matchup_three_pointers_attempted), 0
                    )
                    AS matchup_three_percentage

            FROM _matchup_candidates c

            LEFT JOIN history h
              ON c.player_id = h.player_id
             AND c.opponent_id = h.defender_team_id
             AND h.game_date < c.game_date

            GROUP BY c.game_id, c.player_id

            ORDER BY c.game_id, c.player_id

        """, [NBA_SEASON] + [as_of] * 5).df()

    finally:

        conn.unregister("_matchup_candidates")
