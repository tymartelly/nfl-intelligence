"""2026-27 NBA chronological research features."""

from nba.config import NBA_SEASON

TARGETS = (
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td",
)


def calculate_features(conn, prospective=False, as_of=None):

    if prospective and as_of is None:
        raise ValueError("Prospective cutoff required")

    if not prospective and as_of is not None:
        raise ValueError("Unexpected historical cutoff")

    candidate_source = (
        "_shared_candidates"
        if prospective
        else "base"
    )


    rolling = []

    for target in TARGETS + ("minutes",):

        for window in (3, 5, 10):

            rolling.append(f"""
                AVG(
                    CAST(h.{target} AS DOUBLE)
                ) FILTER (
                    WHERE h.recent_rank <= {window}
                ) AS last_{window}_{target}_mean
            """)

        rolling.append(f"""
            AVG(
                CAST(h.{target} AS DOUBLE)
            ) AS season_{target}_mean
        """)

        rolling.append(f"""
            STDDEV_SAMP(
                CAST(h.{target} AS DOUBLE)
            ) AS season_{target}_std
        """)

    rolling_sql = ",\n".join(rolling)

    query = f"""
        WITH cutoff AS (
            SELECT CAST(? AS TIMESTAMPTZ) AS ts
        ),

        base AS (

            SELECT
                p.season,
                p.game_id,
                p.player_id,
                p.team_id,
                s.game_date,
                s.scheduled_tipoff_utc,

                CASE
                    WHEN p.team_id = s.home_team_id
                    THEN s.away_team_id
                    ELSE s.home_team_id
                END AS opponent_id,

                CASE
                    WHEN p.team_id = s.home_team_id
                    THEN 1 ELSE 0
                END AS is_home,

                p.source_position,
                p.minutes,
                y.pts,
                y.ast,
                y.reb,
                y.pra,
                y.fg3m,
                y.stl,
                y.blk,
                y.dd,
                y.td,

                p.field_goals_made,
                p.field_goals_attempted,
                p.three_pointers_attempted,
                p.free_throws_attempted,

                a.usage_percentage,
                a.offensive_rating,
                a.defensive_rating,
                a.true_shooting_percentage,
                a.effective_field_goal_percentage,
                a.assist_percentage,
                a.rebound_percentage,

                tr.touches,
                tr.passes,
                tr.secondary_assists,
                tr.rebound_chances_total,
                tr.rebound_chances_offensive,
                tr.rebound_chances_defensive,

                hu.deflections,
                hu.contested_shots

            FROM nba_player_game_traditional p

            JOIN nba_player_game_outcomes y
              ON p.game_id = y.game_id
             AND p.player_id = y.player_id
             AND p.season = y.season

            JOIN nba_schedule s
              ON p.game_id = s.game_id
             AND p.season = s.season

            LEFT JOIN nba_player_game_advanced a
              ON p.game_id = a.game_id
             AND p.player_id = a.player_id
             AND p.season = a.season
             AND (
                 (SELECT ts FROM cutoff) IS NULL
                 OR a.retrieved_at <= (
                     SELECT ts FROM cutoff
                 )
             )

            LEFT JOIN nba_player_game_tracking tr
              ON p.game_id = tr.game_id
             AND p.player_id = tr.player_id
             AND p.season = tr.season
             AND (
                 (SELECT ts FROM cutoff) IS NULL
                 OR tr.retrieved_at <= (
                     SELECT ts FROM cutoff
                 )
             )

            LEFT JOIN nba_player_game_hustle hu
              ON p.game_id = hu.game_id
             AND p.player_id = hu.player_id
             AND p.season = hu.season
             AND (
                 (SELECT ts FROM cutoff) IS NULL
                 OR hu.retrieved_at <= (
                     SELECT ts FROM cutoff
                 )
             )

            WHERE p.season = ?
              AND s.game_status = '3'
              AND p.participation_status = 'PLAYED'
              AND p.minutes > 0
              AND (
                  (SELECT ts FROM cutoff) IS NULL
                  OR (
                      p.retrieved_at <= (SELECT ts FROM cutoff)
                      AND y.retrieved_at <= (SELECT ts FROM cutoff)
                      AND s.retrieved_at <= (SELECT ts FROM cutoff)
                      AND s.game_date < CAST(
                          (SELECT ts FROM cutoff)
                          AT TIME ZONE 'UTC' AS DATE
                      )
                  )
              )
        ),

        player_history AS (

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

            FROM {candidate_source} c

            JOIN base h
              ON c.player_id = h.player_id
             AND c.season = h.season
             AND h.game_date < c.game_date
        ),

        player_features AS (

            SELECT
                h.candidate_game_id AS game_id,
                h.candidate_player_id AS player_id,

                COUNT(*) AS prior_player_games,
                MAX(h.game_date) AS last_player_game_date,

                {rolling_sql},

                AVG(h.usage_percentage)
                    AS prior_usage_percentage,

                AVG(h.offensive_rating)
                    AS prior_player_offensive_rating,

                AVG(h.defensive_rating)
                    AS prior_player_defensive_rating,

                AVG(h.true_shooting_percentage)
                    AS prior_true_shooting_percentage,

                AVG(h.effective_field_goal_percentage)
                    AS prior_effective_fg_percentage,

                AVG(h.assist_percentage)
                    AS prior_assist_percentage,

                AVG(h.rebound_percentage)
                    AS prior_rebound_percentage,

                AVG(h.field_goals_attempted)
                    AS prior_fga,

                AVG(h.three_pointers_attempted)
                    AS prior_three_attempts,

                AVG(h.free_throws_attempted)
                    AS prior_fta,

                AVG(h.touches) AS prior_touches,
                AVG(h.passes) AS prior_passes,

                AVG(h.secondary_assists)
                    AS prior_secondary_assists,

                AVG(h.rebound_chances_total)
                    AS prior_rebound_chances,

                AVG(h.rebound_chances_offensive)
                    AS prior_offensive_rebound_chances,

                AVG(h.rebound_chances_defensive)
                    AS prior_defensive_rebound_chances,

                AVG(h.deflections)
                    AS prior_deflections,

                AVG(h.contested_shots)
                    AS prior_contested_shots,

                COUNT(*) FILTER (
                    WHERE h.opponent_id =
                          h.candidate_opponent_id
                ) AS prior_opponent_games,

                AVG(h.pts) FILTER (
                    WHERE h.opponent_id =
                          h.candidate_opponent_id
                ) AS prior_opponent_pts,

                AVG(h.ast) FILTER (
                    WHERE h.opponent_id =
                          h.candidate_opponent_id
                ) AS prior_opponent_ast,

                AVG(h.reb) FILTER (
                    WHERE h.opponent_id =
                          h.candidate_opponent_id
                ) AS prior_opponent_reb,

                AVG(h.pra) FILTER (
                    WHERE h.opponent_id =
                          h.candidate_opponent_id
                ) AS prior_opponent_pra

            FROM player_history h

            GROUP BY
                h.candidate_game_id,
                h.candidate_player_id
        ),

        team_history AS (

            SELECT
                t.game_id,
                t.team_id,
                s.game_date,
                t.points,
                t.assists,
                t.rebounds,
                t.field_goals_attempted,
                t.three_pointers_attempted,
                t.total_team_turnovers,

                o.points AS points_allowed,
                o.assists AS assists_allowed,
                o.rebounds AS rebounds_allowed,
                o.three_pointers_made AS threes_allowed,
                o.blocks AS blocks_allowed,
                o.steals AS steals_allowed,

                a.offensive_rating,
                a.defensive_rating,
                a.pace

            FROM nba_team_game_traditional t

            JOIN nba_team_game_traditional o
              ON t.game_id = o.game_id
             AND t.season = o.season
             AND t.team_id != o.team_id

            JOIN nba_schedule s
              ON t.game_id = s.game_id
             AND t.season = s.season

            LEFT JOIN nba_team_game_advanced a
              ON t.game_id = a.game_id
             AND t.team_id = a.team_id
             AND t.season = a.season
             AND (
                 (SELECT ts FROM cutoff) IS NULL
                 OR a.retrieved_at <= (
                     SELECT ts FROM cutoff
                 )
             )

            WHERE t.season = ?
              AND (
                  (SELECT ts FROM cutoff) IS NULL
                  OR (
                      t.retrieved_at <= (SELECT ts FROM cutoff)
                      AND o.retrieved_at <= (SELECT ts FROM cutoff)
                      AND t.turnover_log_retrieved_at <= (
                          SELECT ts FROM cutoff
                      )
                      AND s.retrieved_at <= (SELECT ts FROM cutoff)
                      AND s.game_date < CAST(
                          (SELECT ts FROM cutoff)
                          AT TIME ZONE 'UTC' AS DATE
                      )
                  )
              )
              AND s.game_status = '3'
        ),

        candidates AS (

            SELECT DISTINCT
                game_id,
                team_id,
                opponent_id,
                game_date
            FROM {candidate_source}
        ),

        team_features AS (

            SELECT
                c.game_id,
                c.team_id,

                COUNT(*) AS prior_team_games,

                AVG(h.offensive_rating)
                    AS prior_team_offensive_rating,

                AVG(h.defensive_rating)
                    AS prior_team_defensive_rating,

                AVG(h.pace) AS prior_team_pace,

                AVG(h.points) AS prior_team_points,

                AVG(h.assists) AS prior_team_assists,

                AVG(h.field_goals_attempted)
                    AS prior_team_fga,

                AVG(h.three_pointers_attempted)
                    AS prior_team_three_attempts

            FROM candidates c

            JOIN team_history h
              ON c.team_id = h.team_id
             AND h.game_date < c.game_date

            GROUP BY c.game_id, c.team_id
        ),

        opponent_features AS (

            SELECT
                c.game_id,
                c.team_id,

                COUNT(*) AS prior_opponent_team_games,

                AVG(h.defensive_rating)
                    AS opponent_defensive_rating,

                AVG(h.offensive_rating)
                    AS opponent_offensive_rating,

                AVG(h.pace) AS opponent_pace,

                AVG(h.points_allowed)
                    AS opponent_points_allowed,

                AVG(h.assists_allowed)
                    AS opponent_assists_allowed,

                AVG(h.rebounds_allowed)
                    AS opponent_rebounds_allowed,

                AVG(h.threes_allowed)
                    AS opponent_threes_allowed,

                AVG(h.blocks_allowed)
                    AS opponent_blocks_allowed,

                AVG(h.steals_allowed)
                    AS opponent_steals_allowed,

                AVG(h.total_team_turnovers)
                    AS opponent_total_turnovers

            FROM candidates c

            JOIN team_history h
              ON c.opponent_id = h.team_id
             AND h.game_date < c.game_date

            GROUP BY c.game_id, c.team_id
        )

        SELECT
            b.season,
            b.game_id,
            b.player_id,
            b.team_id,
            b.opponent_id,
            b.game_date,
            b.scheduled_tipoff_utc,
            b.is_home,

            p.* EXCLUDE (game_id, player_id),

            t.* EXCLUDE (game_id, team_id),

            o.* EXCLUDE (game_id, team_id),

            DATE_DIFF(
                'day',
                p.last_player_game_date,
                b.game_date
            ) AS days_since_last_player_game,

            p.last_5_minutes_mean
                AS projected_minutes_baseline,

            CAST(NULL AS VARCHAR)
                AS validated_position,

            CAST(NULL AS DOUBLE)
                AS injury_availability_feature,

            'CHRONOLOGICAL_RESEARCH_ONLY'
                AS validation_status

        FROM {candidate_source} b

        LEFT JOIN player_features p
          ON b.game_id = p.game_id
         AND b.player_id = p.player_id

        LEFT JOIN team_features t
          ON b.game_id = t.game_id
         AND b.team_id = t.team_id

        LEFT JOIN opponent_features o
          ON b.game_id = o.game_id
         AND b.team_id = o.team_id

        ORDER BY
            b.game_date,
            b.game_id,
            b.player_id
    """

    return conn.execute(
        query, [as_of, NBA_SEASON, NBA_SEASON]
    ).df()


def build_historical_features(conn):
    return calculate_features(conn)
