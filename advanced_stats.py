
from database import get_connection
from database import get_read_connection
from team_aliases import normalized_team_sql


def get_advanced_statistics(season):

    with get_read_connection() as conn:

        return conn.execute(f"""
            SELECT
                {normalized_team_sql("ts.team")} AS team,
                COUNT(DISTINCT ts.game_id) AS games,

                SUM(ts.passing_yards) AS passing_yards,
                SUM(ts.rushing_yards) AS rushing_yards,

                ROUND(
                    SUM(ts.passing_yards)
                    / NULLIF(COUNT(DISTINCT ts.game_id), 0),
                    2
                )
                    AS passing_yards_per_game,

                ROUND(
                    SUM(ts.rushing_yards)
                    / NULLIF(COUNT(DISTINCT ts.game_id), 0),
                    2
                )
                    AS rushing_yards_per_game,

                SUM(ts.passing_tds) AS passing_tds,
                SUM(ts.rushing_tds) AS rushing_tds,

                ROUND(
                    100.0 * SUM(ts.completions)
                    / NULLIF(SUM(ts.attempts), 0), 2
                ) AS completion_percentage,

                ROUND(
                    SUM(ts.rushing_yards)
                    / NULLIF(SUM(ts.carries), 0), 2
                ) AS yards_per_carry,

                SUM(ts.def_sacks) AS defensive_sacks,
                SUM(ts.def_interceptions) AS interceptions,
                SUM(ts.def_fumbles_forced) AS forced_fumbles,
                SUM(ts.def_tackles_for_loss) AS tackles_for_loss,
                SUM(ts.def_qb_hits) AS quarterback_hits

            FROM team_stats ts
            JOIN schedules s ON ts.game_id = s.game_id

            WHERE ts.season = ?
                AND ts.season_type = 'REG'
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND {normalized_team_sql("ts.team")}
                    IN (
                        {normalized_team_sql("s.home_team")},
                        {normalized_team_sql("s.away_team")}
                    )

            GROUP BY {normalized_team_sql("ts.team")}
            ORDER BY team

        """, [season]).df()


def get_yards_allowed(season):

    with get_read_connection() as conn:

        return conn.execute(f"""
            SELECT
                {normalized_team_sql("ts.opponent_team")} AS team,
                COUNT(DISTINCT ts.game_id) AS games,

                SUM(ts.passing_yards)
                    AS passing_yards_allowed,

                SUM(ts.rushing_yards)
                    AS rushing_yards_allowed,

                ROUND(
                    SUM(ts.passing_yards)
                    / NULLIF(COUNT(DISTINCT ts.game_id), 0),
                    2
                )
                    AS passing_yards_allowed_per_game,

                ROUND(
                    SUM(ts.rushing_yards)
                    / NULLIF(COUNT(DISTINCT ts.game_id), 0),
                    2
                )
                    AS rushing_yards_allowed_per_game

            FROM team_stats ts
            JOIN schedules s ON ts.game_id = s.game_id

            WHERE ts.season = ?
                AND ts.season_type = 'REG'
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND {normalized_team_sql("ts.opponent_team")}
                    IN (
                        {normalized_team_sql("s.home_team")},
                        {normalized_team_sql("s.away_team")}
                    )

            GROUP BY {normalized_team_sql("ts.opponent_team")}
            ORDER BY team

        """, [season]).df()


if __name__ == "__main__":

    print("TEAM PERFORMANCE STATISTICS")
    print(
        get_advanced_statistics(2026)
        .to_string(index=False)
    )

    print("\nTEAM YARDS ALLOWED")
    print(
        get_yards_allowed(2026)
        .to_string(index=False)
    )
