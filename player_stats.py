
from database import get_connection
from team_aliases import normalized_team_sql


def get_positions(season):

    with get_connection() as conn:

        return conn.execute(f"""
            SELECT DISTINCT position
            FROM player_stats ps
            JOIN schedules s ON ps.game_id = s.game_id
            WHERE ps.season = ?
                AND ps.season_type = 'REG'
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND position IS NOT NULL
            ORDER BY position
        """, [season]).df()["position"].tolist()


def get_players(season, position):

    with get_connection() as conn:

        return conn.execute(f"""
            SELECT
                player_id,
                MAX(player_display_name) AS player_name,
                MAX(headshot_url) AS headshot_url,
                STRING_AGG(DISTINCT {normalized_team_sql("ps.team")}, ', ') AS teams
            FROM player_stats ps
            JOIN schedules s ON ps.game_id = s.game_id
            WHERE ps.season = ?
                AND ps.position = ?
                AND ps.season_type = 'REG'
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND ps.player_id IS NOT NULL
                AND {normalized_team_sql("ps.team")}
                    IN (
                        {normalized_team_sql("s.home_team")},
                        {normalized_team_sql("s.away_team")}
                    )
            GROUP BY player_id
            ORDER BY player_name
        """, [season, position]).df()


def get_player_game_logs(player_id, season):

    with get_connection() as conn:

        return conn.execute(f"""
            SELECT
                ps.week,
                {normalized_team_sql("ps.team")} AS team,
                {normalized_team_sql("ps.opponent_team")} AS opponent_team,
                ps.completions,
                ps.attempts,
                ps.passing_yards,
                ps.passing_tds,
                ps.passing_interceptions,
                ps.carries,
                ps.rushing_yards,
                ps.rushing_tds,
                ps.targets,
                ps.receptions,
                ps.receiving_yards,
                ps.receiving_tds,
                ps.def_sacks,
                ps.def_interceptions,
                ps.def_tackles_solo,
                ps.def_tackle_assists
            FROM player_stats ps
            JOIN schedules s ON ps.game_id = s.game_id
            WHERE ps.player_id = ?
                AND ps.season = ?
                AND ps.season_type = 'REG'
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND {normalized_team_sql("ps.team")}
                    IN (
                        {normalized_team_sql("s.home_team")},
                        {normalized_team_sql("s.away_team")}
                    )
            ORDER BY ps.week
        """, [player_id, season]).df()


def get_player_season_stats(player_id, season):

    with get_connection() as conn:

        return conn.execute(f"""
            SELECT
                MAX(ps.player_display_name) AS player_name,
                MAX(ps.headshot_url) AS headshot_url,
                MAX(ps.position) AS position,
                STRING_AGG(DISTINCT {normalized_team_sql("ps.team")}, ', ') AS teams,
                COUNT(DISTINCT ps.game_id) AS games,
                SUM(ps.completions) AS completions,
                SUM(ps.attempts) AS attempts,
                SUM(ps.passing_yards) AS passing_yards,
                SUM(ps.passing_tds) AS passing_tds,
                SUM(ps.carries) AS carries,
                SUM(ps.rushing_yards) AS rushing_yards,
                SUM(ps.rushing_tds) AS rushing_tds,
                SUM(ps.targets) AS targets,
                SUM(ps.receptions) AS receptions,
                SUM(ps.receiving_yards) AS receiving_yards,
                SUM(ps.receiving_tds) AS receiving_tds,
                SUM(ps.def_sacks) AS sacks,
                SUM(ps.def_interceptions) AS interceptions
            FROM player_stats ps
            JOIN schedules s ON ps.game_id = s.game_id
            WHERE ps.player_id = ?
                AND ps.season = ?
                AND ps.season_type = 'REG'
                AND s.game_type = 'REG'
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
                AND {normalized_team_sql("ps.team")}
                    IN (
                        {normalized_team_sql("s.home_team")},
                        {normalized_team_sql("s.away_team")}
                    )
        """, [player_id, season]).df()


if __name__ == "__main__":

    print("AVAILABLE POSITIONS")
    print(get_positions(2026))

    print("\nQUARTERBACK DIRECTORY")
    print(get_players(2026, "QB").to_string(index=False))
