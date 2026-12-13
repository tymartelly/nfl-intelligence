
from database import get_connection


def get_positions(season):

    with get_connection() as conn:

        return conn.execute("""
            SELECT DISTINCT position
            FROM player_stats
            WHERE season = ?
                AND season_type = 'REG'
                AND position IS NOT NULL
            ORDER BY position
        """, [season]).df()["position"].tolist()


def get_players(season, position):

    with get_connection() as conn:

        return conn.execute("""
            SELECT
                player_id,
                MAX(player_display_name) AS player_name,
                MAX(headshot_url) AS headshot_url,
                STRING_AGG(DISTINCT team, ', ') AS teams
            FROM player_stats
            WHERE season = ?
                AND position = ?
                AND season_type = 'REG'
                AND player_id IS NOT NULL
            GROUP BY player_id
            ORDER BY player_name
        """, [season, position]).df()


def get_player_game_logs(player_id, season):

    with get_connection() as conn:

        return conn.execute("""
            SELECT
                week,
                team,
                opponent_team,
                completions,
                attempts,
                passing_yards,
                passing_tds,
                passing_interceptions,
                carries,
                rushing_yards,
                rushing_tds,
                targets,
                receptions,
                receiving_yards,
                receiving_tds,
                def_sacks,
                def_interceptions,
                def_tackles_solo,
                def_tackle_assists
            FROM player_stats
            WHERE player_id = ?
                AND season = ?
                AND season_type = 'REG'
            ORDER BY week
        """, [player_id, season]).df()


def get_player_season_stats(player_id, season):

    with get_connection() as conn:

        return conn.execute("""
            SELECT
                MAX(player_display_name) AS player_name,
                MAX(headshot_url) AS headshot_url,
                MAX(position) AS position,
                STRING_AGG(DISTINCT team, ', ') AS teams,
                COUNT(DISTINCT game_id) AS games,
                SUM(completions) AS completions,
                SUM(attempts) AS attempts,
                SUM(passing_yards) AS passing_yards,
                SUM(passing_tds) AS passing_tds,
                SUM(carries) AS carries,
                SUM(rushing_yards) AS rushing_yards,
                SUM(rushing_tds) AS rushing_tds,
                SUM(targets) AS targets,
                SUM(receptions) AS receptions,
                SUM(receiving_yards) AS receiving_yards,
                SUM(receiving_tds) AS receiving_tds,
                SUM(def_sacks) AS sacks,
                SUM(def_interceptions) AS interceptions
            FROM player_stats
            WHERE player_id = ?
                AND season = ?
                AND season_type = 'REG'
        """, [player_id, season]).df()


if __name__ == "__main__":

    print("AVAILABLE POSITIONS")
    print(get_positions(2026))

    print("\nQUARTERBACK DIRECTORY")
    print(get_players(2026, "QB").to_string(index=False))
