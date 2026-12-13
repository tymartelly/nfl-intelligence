from database import get_connection

CURRENT_SEASON = 2026


def get_roster_teams():
    with get_connection() as conn:
        return conn.execute("""
            SELECT DISTINCT team
            FROM rosters
            WHERE season = ?
            AND team IS NOT NULL
            ORDER BY team
        """, [CURRENT_SEASON]).df()


def get_team_roster(team):
    with get_connection() as conn:
        return conn.execute("""
            SELECT
                full_name AS player,
                position,
                jersey_number,
                status,
                years_exp,
                college,
                headshot_url
            FROM rosters
            WHERE season = ?
            AND team = ?
            ORDER BY position, full_name
        """, [CURRENT_SEASON, team]).df()

def get_player_bio(player_id):
    with get_connection() as conn:
        return conn.execute("""
            SELECT
                full_name,
                team,
                position,
                jersey_number,
                college,
                years_exp,
                birth_date,
                height,
                weight,
                draft_club,
                draft_number,
                rookie_year,
                headshot_url
            FROM rosters
            WHERE gsis_id = ?
            AND season = ?
        """, [player_id, CURRENT_SEASON]).df()