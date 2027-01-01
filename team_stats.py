
from database import get_connection
from database import get_read_connection
from team_aliases import normalized_team_sql


def get_team_statistics(season):
    with get_read_connection() as conn:
        return conn.execute(f"""
            WITH team_games AS (
                SELECT
                    {normalized_team_sql("home_team")} AS team,
                    home_score AS points_for,
                    away_score AS points_against
                FROM schedules
                WHERE season = ?
                    AND game_type = 'REG'
                    AND home_score IS NOT NULL
                    AND away_score IS NOT NULL

                UNION ALL

                SELECT
                    {normalized_team_sql("away_team")} AS team,
                    away_score AS points_for,
                    home_score AS points_against
                FROM schedules
                WHERE season = ?
                    AND game_type = 'REG'
                    AND home_score IS NOT NULL
                    AND away_score IS NOT NULL
            )

            SELECT
                team,
                COUNT(*) AS games,
                SUM(CASE WHEN points_for > points_against
                    THEN 1 ELSE 0 END) AS wins,
                SUM(CASE WHEN points_for < points_against
                    THEN 1 ELSE 0 END) AS losses,
                SUM(CASE WHEN points_for = points_against
                    THEN 1 ELSE 0 END) AS ties,
                SUM(points_for) AS total_points_for,
                SUM(points_against) AS total_points_against,
                ROUND(AVG(points_for), 2) AS points_per_game,
                ROUND(AVG(points_against), 2)
                    AS points_allowed_per_game,
                SUM(points_for - points_against)
                    AS point_differential
            FROM team_games
            GROUP BY team
            ORDER BY wins DESC, point_differential DESC
        """, [season, season]).df()


if __name__ == "__main__":
    print(get_team_statistics(2026).to_string(index=False))
