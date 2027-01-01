from database import get_read_connection as get_connection
from roster_stats import get_roster_teams, get_team_roster


def test_roster_table_exists():
    with get_connection() as conn:
        tables = conn.execute("SHOW TABLES").df()
    assert "rosters" in tables["name"].tolist()


def test_roster_team_count():
    teams = get_roster_teams()
    assert len(teams) == 32


def test_roster_records():
    roster = get_team_roster("KC")
    assert not roster.empty


def test_roster_player_names():
    with get_connection() as conn:
        count = conn.execute("""
            SELECT COUNT(*)
            FROM rosters
            WHERE full_name IS NULL
        """).fetchone()[0]
    assert count == 0


def test_duplicate_roster_records():
    with get_connection() as conn:
        duplicates = conn.execute("""
            SELECT gsis_id, team, COUNT(*)
            FROM rosters
            WHERE gsis_id IS NOT NULL
            GROUP BY gsis_id, team
            HAVING COUNT(*) > 1
        """).fetchall()
    assert len(duplicates) == 0