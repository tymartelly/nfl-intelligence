
from database import get_connection
from database import get_read_connection


def get_game_weeks(season):

    with get_read_connection() as conn:

        return conn.execute("""
            SELECT DISTINCT week
            FROM schedules
            WHERE season = ?
                AND game_type = 'REG'
            ORDER BY week
        """, [season]).df()["week"].tolist()


def get_weekly_games(season, week):

    with get_read_connection() as conn:

        return conn.execute("""
            SELECT
                game_id,
                season,
                week,
                gameday,
                gametime,
                away_team,
                home_team,
                away_score,
                home_score
            FROM schedules
            WHERE season = ?
                AND week = ?
                AND game_type = 'REG'
            ORDER BY gameday, gametime
        """, [season, week]).df()


def get_game_team_stats(game_id):

    with get_read_connection() as conn:

        return conn.execute("""
            SELECT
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
                def_sacks,
                def_interceptions,
                def_fumbles_forced,
                penalties,
                penalty_yards
            FROM team_stats
            WHERE game_id = ?
            ORDER BY team
        """, [game_id]).df()


def get_game_player_stats(game_id):

    with get_read_connection() as conn:

        return conn.execute("""
            SELECT
                player_display_name AS player,
                position,
                team,
                completions,
                attempts,
                passing_yards,
                passing_tds,
                carries,
                rushing_yards,
                rushing_tds,
                targets,
                receptions,
                receiving_yards,
                receiving_tds,
                def_sacks,
                def_interceptions
            FROM player_stats
            WHERE game_id = ?
            ORDER BY team, position, player
        """, [game_id]).df()


if __name__ == "__main__":

    print("AVAILABLE WEEKS")
    print(get_game_weeks(2026))

    print("\nWEEK 1 GAMES")
    print(
        get_weekly_games(2026, 1)
        .to_string(index=False)
    )
