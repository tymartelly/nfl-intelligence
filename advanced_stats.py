
from database import get_connection


def get_advanced_statistics(season):

    with get_connection() as conn:

        return conn.execute("""
            SELECT
                team,
                COUNT(DISTINCT game_id) AS games,

                SUM(passing_yards) AS passing_yards,
                SUM(rushing_yards) AS rushing_yards,

                ROUND(AVG(passing_yards), 2)
                    AS passing_yards_per_game,

                ROUND(AVG(rushing_yards), 2)
                    AS rushing_yards_per_game,

                SUM(passing_tds) AS passing_tds,
                SUM(rushing_tds) AS rushing_tds,

                ROUND(
                    100.0 * SUM(completions)
                    / NULLIF(SUM(attempts), 0), 2
                ) AS completion_percentage,

                ROUND(
                    SUM(rushing_yards)
                    / NULLIF(SUM(carries), 0), 2
                ) AS yards_per_carry,

                SUM(def_sacks) AS defensive_sacks,
                SUM(def_interceptions) AS interceptions,
                SUM(def_fumbles_forced) AS forced_fumbles,
                SUM(def_tackles_for_loss) AS tackles_for_loss,
                SUM(def_qb_hits) AS quarterback_hits

            FROM team_stats

            WHERE season = ?
                AND season_type = 'REG'

            GROUP BY team
            ORDER BY team

        """, [season]).df()


def get_yards_allowed(season):

    with get_connection() as conn:

        return conn.execute("""
            SELECT
                opponent_team AS team,
                COUNT(DISTINCT game_id) AS games,

                SUM(passing_yards)
                    AS passing_yards_allowed,

                SUM(rushing_yards)
                    AS rushing_yards_allowed,

                ROUND(AVG(passing_yards), 2)
                    AS passing_yards_allowed_per_game,

                ROUND(AVG(rushing_yards), 2)
                    AS rushing_yards_allowed_per_game

            FROM team_stats

            WHERE season = ?
                AND season_type = 'REG'

            GROUP BY opponent_team
            ORDER BY opponent_team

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
