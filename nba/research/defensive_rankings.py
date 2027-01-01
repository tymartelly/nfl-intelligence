"""Current-season NBA defensive statistical research."""

from nba.config import NBA_SEASON


def defensive_rankings(conn, cutoff):

    return conn.execute("""
        WITH games AS (
            SELECT
                t.team_id,
                o.team_id AS opponent_id,
                t.game_id,
                s.game_date,
                s.scheduled_tipoff_utc,
                o.points AS points_allowed,
                o.assists AS assists_allowed,
                o.rebounds AS rebounds_allowed,
                o.three_pointers_made AS threes_allowed,
                o.steals AS steals_allowed,
                o.blocks AS blocks_allowed,
                t.turnovers AS player_turnovers,
                t.total_team_turnovers,
                o.field_goals_made,
                o.field_goals_attempted,
                o.three_pointers_attempted,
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

            WHERE t.season = ?
              AND s.game_status = '3'
              AND s.game_date <
                  CAST(? AS DATE)
        ),

        aggregates AS (
            SELECT
                team_id,
                COUNT(*) AS games,
                AVG(points_allowed) AS points_allowed,
                AVG(assists_allowed) AS assists_allowed,
                AVG(rebounds_allowed) AS rebounds_allowed,
                AVG(threes_allowed) AS threes_allowed,
                AVG(steals_allowed) AS steals_allowed,
                AVG(blocks_allowed) AS blocks_allowed,
                AVG(player_turnovers) AS player_turnovers,
                AVG(total_team_turnovers) AS total_team_turnovers,
                AVG(defensive_rating) AS defensive_rating,
                AVG(pace) AS pace,

                SUM(field_goals_made) * 1.0
                    / NULLIF(
                        SUM(field_goals_attempted), 0
                    ) AS opponent_fg_pct,

                SUM(threes_allowed) * 1.0
                    / NULLIF(
                        SUM(three_pointers_attempted), 0
                    ) AS opponent_three_pct,

                (
                    SUM(field_goals_made)
                    + 0.5 * SUM(threes_allowed)
                ) / NULLIF(
                    SUM(field_goals_attempted), 0
                ) AS opponent_efg_pct

            FROM games
            GROUP BY team_id
        )

        SELECT
            t.abbreviation,
            t.team_name,
            a.*,

            RANK() OVER (
                ORDER BY defensive_rating ASC
                NULLS LAST
            ) AS defensive_rating_rank,

            RANK() OVER (
                ORDER BY points_allowed ASC
                NULLS LAST
            ) AS points_defense_rank,

            RANK() OVER (
                ORDER BY assists_allowed ASC
                NULLS LAST
            ) AS assists_defense_rank,

            RANK() OVER (
                ORDER BY rebounds_allowed ASC
                NULLS LAST
            ) AS rebounds_defense_rank,

            RANK() OVER (
                ORDER BY threes_allowed ASC
                NULLS LAST
            ) AS threes_defense_rank

        FROM aggregates a
        JOIN nba_teams t
          ON a.team_id = t.team_id

        ORDER BY defensive_rating_rank

    """, [NBA_SEASON, cutoff]).df()


def positional_defense(conn, cutoff):

    return conn.execute("""
        WITH player_games AS (

            SELECT
                o.team_id AS defending_team_id,
                p.player_id,
                p.game_id,

                CASE
                    WHEN UPPER(TRIM(p.source_position))
                        IN ('PG', 'SG', 'SF', 'PF', 'C')
                    THEN UPPER(TRIM(p.source_position))

                    WHEN UPPER(TRIM(p.source_position))
                        IN ('G', 'F')
                    THEN UPPER(TRIM(p.source_position))

                    ELSE 'UNRESOLVED'
                END AS source_position,

                p.minutes,
                p.points,
                p.assists,
                p.rebounds,
                p.three_pointers_made,
                p.steals,
                p.blocks

            FROM nba_player_game_traditional p

            JOIN nba_team_game_traditional o
              ON p.game_id = o.game_id
             AND p.season = o.season
             AND p.team_id != o.team_id

            JOIN nba_schedule s
              ON p.game_id = s.game_id
             AND p.season = s.season

            WHERE p.season = ?
              AND p.participation_status = 'PLAYED'
              AND p.minutes > 0
              AND s.game_status = '3'
              AND s.game_date < CAST(? AS DATE)
        )

        SELECT
            t.abbreviation,
            p.defending_team_id,
            p.source_position,
            COUNT(*) AS player_games,
            COUNT(DISTINCT p.game_id) AS games,
            SUM(p.minutes) AS total_minutes,

            AVG(p.points) AS points_per_player,
            AVG(p.assists) AS assists_per_player,
            AVG(p.rebounds) AS rebounds_per_player,

            36.0 * SUM(p.points)
                / NULLIF(SUM(p.minutes), 0)
                AS points_allowed_per36,

            36.0 * SUM(p.assists)
                / NULLIF(SUM(p.minutes), 0)
                AS assists_allowed_per36,

            36.0 * SUM(p.rebounds)
                / NULLIF(SUM(p.minutes), 0)
                AS rebounds_allowed_per36,

            36.0 * SUM(p.three_pointers_made)
                / NULLIF(SUM(p.minutes), 0)
                AS threes_allowed_per36,

            36.0 * SUM(p.steals)
                / NULLIF(SUM(p.minutes), 0)
                AS steals_allowed_per36,

            36.0 * SUM(p.blocks)
                / NULLIF(SUM(p.minutes), 0)
                AS blocks_allowed_per36

        FROM player_games p

        JOIN nba_teams t
          ON p.defending_team_id = t.team_id

        GROUP BY
            t.abbreviation,
            p.defending_team_id,
            p.source_position

        ORDER BY
            t.abbreviation,
            p.source_position

    """, [NBA_SEASON, cutoff]).df()


def individual_matchups(conn, cutoff):

    return conn.execute("""
        SELECT
            m.offensive_player_id,
            m.defensive_player_id,
            COUNT(DISTINCT m.game_id) AS games,
            SUM(m.matchup_minutes) AS matchup_minutes,
            SUM(m.partial_possessions) AS partial_possessions,
            SUM(m.player_points) AS points,
            SUM(m.matchup_assists) AS assists,
            SUM(m.matchup_turnovers) AS turnovers,
            SUM(m.matchup_blocks) AS blocks,
            SUM(m.matchup_field_goals_made) AS field_goals_made,
            SUM(m.matchup_field_goals_attempted)
                AS field_goals_attempted,

            SUM(m.matchup_field_goals_made) * 1.0
                / NULLIF(
                    SUM(m.matchup_field_goals_attempted), 0
                ) AS matchup_fg_pct

        FROM nba_player_game_matchups m

        JOIN nba_schedule s
          ON m.game_id = s.game_id
         AND m.season = s.season

        WHERE m.season = ?
          AND s.game_status = '3'
          AND s.game_date < CAST(? AS DATE)

        GROUP BY
            m.offensive_player_id,
            m.defensive_player_id

        ORDER BY partial_possessions DESC NULLS LAST

    """, [NBA_SEASON, cutoff]).df()
