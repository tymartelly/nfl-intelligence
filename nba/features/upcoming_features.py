"""Prospective NBA research features for upcoming games."""

from datetime import datetime, timezone

from nba.config import NBA_SEASON


def _build_upcoming_features(conn, as_of=None):

    if as_of is None:
        as_of = datetime.now(timezone.utc)

    if as_of.tzinfo is None:
        raise ValueError("Timezone-aware cutoff required")

    return conn.execute("""
        WITH settings AS (

            SELECT
                CAST(? AS TIMESTAMPTZ) AS cutoff,
                CAST(? AS DATE) AS history_cutoff
        ),

        upcoming AS (

            SELECT
                s.game_id,
                s.game_date,
                s.scheduled_tipoff_utc,
                s.home_team_id AS team_id,
                s.away_team_id AS opponent_id,
                1 AS is_home

            FROM nba_schedule s
            CROSS JOIN settings x

            WHERE s.season = ?
              AND s.game_status = '1'
              AND s.scheduled_tipoff_utc > x.cutoff
              AND s.retrieved_at <= x.cutoff

            UNION ALL

            SELECT
                s.game_id,
                s.game_date,
                s.scheduled_tipoff_utc,
                s.away_team_id AS team_id,
                s.home_team_id AS opponent_id,
                0 AS is_home

            FROM nba_schedule s
            CROSS JOIN settings x

            WHERE s.season = ?
              AND s.game_status = '1'
              AND s.scheduled_tipoff_utc > x.cutoff
              AND s.retrieved_at <= x.cutoff
        ),

        next_games AS (

            SELECT *

            FROM upcoming

            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY team_id
                ORDER BY scheduled_tipoff_utc, game_id
            ) = 1
        ),


        mutually_eligible_games AS (

            SELECT n.*

            FROM next_games n

            JOIN next_games o
              ON n.game_id = o.game_id
             AND n.team_id = o.opponent_id
             AND n.opponent_id = o.team_id

            CROSS JOIN settings x

            WHERE NOT EXISTS (

                SELECT 1

                FROM nba_schedule pending

                WHERE pending.season = '2026-27'

                  AND (
                      pending.game_status IS NULL
                      OR pending.game_status <> 3
                  )

                  AND pending.game_id <> n.game_id

                  AND (
                      pending.home_team_id IN (
                          n.team_id, n.opponent_id
                      )
                      OR pending.away_team_id IN (
                          n.team_id, n.opponent_id
                      )
                  )

                  AND (
                      pending.scheduled_tipoff_utc IS NULL
                      OR pending.scheduled_tipoff_utc
                         < n.scheduled_tipoff_utc
                      OR (
                          pending.scheduled_tipoff_utc
                          = n.scheduled_tipoff_utc
                          AND pending.game_id < n.game_id
                      )
                  )

            )

        ),

        roster AS (


            SELECT r.*

            FROM nba_roster_snapshots r
            CROSS JOIN settings x

            WHERE r.season = ?
              AND r.retrieved_at <= x.cutoff

            QUALIFY r.retrieved_at = MAX(
                r.retrieved_at
            ) OVER (
                PARTITION BY r.team_id
            )
        ),

        unique_roster AS (

            SELECT *

            FROM roster

            QUALIFY COUNT(*) OVER (
                PARTITION BY player_id
            ) = 1
        ),

        candidates AS (

            SELECT
                g.*,
                r.player_id,
                p.player_name,
                r.source_position,
                r.retrieved_at AS roster_retrieved_at

            FROM mutually_eligible_games g

            JOIN unique_roster r
              ON g.team_id = r.team_id

            JOIN nba_players p
              ON r.player_id = p.player_id
        ),

        history AS (

            SELECT
                y.*,
                s.game_date,

                CASE
                    WHEN y.team_id = s.home_team_id
                    THEN s.away_team_id
                    ELSE s.home_team_id
                END AS historical_opponent_id

            FROM nba_player_game_outcomes y

            JOIN nba_schedule s
              ON y.game_id = s.game_id
             AND y.season = s.season

            CROSS JOIN settings x

            WHERE y.season = ?
              AND s.game_status = '3'
              AND s.game_date < x.history_cutoff
              AND s.retrieved_at <= x.cutoff
              AND y.retrieved_at <= x.cutoff
        ),

        ranked_history AS (

            SELECT
                c.game_id AS candidate_game_id,
                c.player_id AS candidate_player_id,
                c.opponent_id AS candidate_opponent_id,
                h.*,

                ROW_NUMBER() OVER (
                    PARTITION BY c.game_id, c.player_id
                    ORDER BY h.game_date DESC,
                             h.game_id DESC
                ) AS recent_rank

            FROM candidates c

            JOIN history h
              ON c.player_id = h.player_id
             AND h.game_date < c.game_date
        ),

        player_features AS (

            SELECT
                candidate_game_id AS game_id,
                candidate_player_id AS player_id,

                COUNT(*) AS prior_player_games,
                MAX(game_date) AS last_player_game_date,

                AVG(minutes) AS season_minutes_mean,

                AVG(minutes) FILTER (
                    WHERE recent_rank <= 5
                ) AS projected_minutes_baseline,

                AVG(pts) AS season_pts_mean,
                AVG(ast) AS season_ast_mean,
                AVG(reb) AS season_reb_mean,
                AVG(pra) AS season_pra_mean,
                AVG(fg3m) AS season_fg3m_mean,
                AVG(stl) AS season_stl_mean,
                AVG(blk) AS season_blk_mean,
                AVG(CAST(dd AS DOUBLE)) AS season_dd_rate,
                AVG(CAST(td AS DOUBLE)) AS season_td_rate,

                AVG(pts) FILTER (
                    WHERE recent_rank <= 5
                ) AS last_5_pts_mean,

                AVG(ast) FILTER (
                    WHERE recent_rank <= 5
                ) AS last_5_ast_mean,

                AVG(reb) FILTER (
                    WHERE recent_rank <= 5
                ) AS last_5_reb_mean,

                COUNT(*) FILTER (
                    WHERE historical_opponent_id =
                          candidate_opponent_id
                ) AS prior_opponent_games,

                AVG(pts) FILTER (
                    WHERE historical_opponent_id =
                          candidate_opponent_id
                ) AS prior_opponent_pts,

                AVG(ast) FILTER (
                    WHERE historical_opponent_id =
                          candidate_opponent_id
                ) AS prior_opponent_ast,

                AVG(reb) FILTER (
                    WHERE historical_opponent_id =
                          candidate_opponent_id
                ) AS prior_opponent_reb,

                AVG(pra) FILTER (
                    WHERE historical_opponent_id =
                          candidate_opponent_id
                ) AS prior_opponent_pra

            FROM ranked_history

            GROUP BY
                candidate_game_id,
                candidate_player_id
        ),

        team_last_game AS (

            SELECT
                t.team_id,
                MAX(s.game_date) AS last_team_game_date

            FROM nba_team_game_traditional t

            JOIN nba_schedule s
              ON t.game_id = s.game_id
             AND t.season = s.season

            CROSS JOIN settings x

            WHERE t.season = ?
              AND s.game_status = '3'
              AND s.game_date < x.history_cutoff
              AND s.retrieved_at <= x.cutoff
              AND t.retrieved_at <= x.cutoff

            GROUP BY t.team_id
        )

        SELECT
            c.*,

            p.* EXCLUDE (game_id, player_id),

            t.last_team_game_date,
            o.last_team_game_date
                AS last_opponent_game_date,

            DATE_DIFF(
                'day',
                p.last_player_game_date,
                c.game_date
            ) AS days_since_last_player_game,

            DATE_DIFF(
                'day',
                t.last_team_game_date,
                c.game_date
            ) AS days_since_last_team_game,

            DATE_DIFF(
                'day',
                o.last_team_game_date,
                c.game_date
            ) AS days_since_last_opponent_game,

            CAST(NULL AS VARCHAR)
                AS validated_position,

            'UNKNOWN' AS injury_status,

            'RESEARCH_ONLY' AS prediction_status

        FROM candidates c

        LEFT JOIN player_features p
          ON c.game_id = p.game_id
         AND c.player_id = p.player_id

        LEFT JOIN team_last_game t
          ON c.team_id = t.team_id

        LEFT JOIN team_last_game o
          ON c.opponent_id = o.team_id

        ORDER BY
            c.scheduled_tipoff_utc,
            c.team_id,
            c.player_name

    """, [
        as_of,
        as_of.astimezone(timezone.utc).date(),
        NBA_SEASON,
        NBA_SEASON,
        NBA_SEASON,
        NBA_SEASON,
        NBA_SEASON,
    ]).df()


def build_upcoming_features(conn, as_of=None):

    frame = _build_upcoming_features(
        conn, as_of=as_of
    ).copy()

    if not frame["game_id"].astype(str).str.startswith(
        "00226"
    ).all():
        raise ValueError("Unexpected game season")

    if "season" not in frame.columns:
        frame.insert(0, "season", NBA_SEASON)

    if not frame["season"].eq(NBA_SEASON).all():
        raise ValueError("Unexpected candidate season")

    return frame
