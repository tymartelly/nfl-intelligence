import duckdb
import pytest

from nba.storage.schema import (
    create_schema,
    FOUNDATION_TABLES,
)


@pytest.fixture
def connection():
    conn = duckdb.connect(":memory:")

    try:
        create_schema(conn)
        yield conn

    finally:
        conn.close()


def test_foundation_tables(connection):
    tables = {
        row[0]
        for row in connection.execute(
            "SHOW TABLES"
        ).fetchall()
    }

    assert FOUNDATION_TABLES.issubset(tables)


def test_schema_idempotent(connection):
    create_schema(connection)

    tables = {
        row[0]
        for row in connection.execute(
            "SHOW TABLES"
        ).fetchall()
    }

    assert tables == FOUNDATION_TABLES


def test_previous_season_rejected(connection):
    with pytest.raises(duckdb.ConstraintException):
        connection.execute("""
            INSERT INTO nba_player_team_history
            VALUES (
                '2025-26',
                1,
                2,
                '2025-10-22',
                '2025-10-25',
                2
            )
        """)


def test_current_season_accepted(connection):
    connection.execute("""
        INSERT INTO nba_player_team_history
        VALUES (
            '2026-27',
            1,
            2,
            '2026-10-22',
            '2026-10-25',
            2
        )
    """)

    assert connection.execute("""
        SELECT COUNT(*)
        FROM nba_player_team_history
    """).fetchone()[0] == 1


def test_duplicate_player_rejected(connection):
    connection.execute("""
        INSERT INTO nba_players
        VALUES (1, 'Test Player', 'TEST', now())
    """)

    with pytest.raises(duckdb.ConstraintException):
        connection.execute("""
            INSERT INTO nba_players
            VALUES (1, 'Duplicate Player', 'TEST', now())
        """)


def test_invalid_team_history_rejected(connection):
    with pytest.raises(duckdb.ConstraintException):
        connection.execute("""
            INSERT INTO nba_player_team_history
            VALUES (
                '2026-27',
                1,
                2,
                '2026-12-01',
                '2026-11-01',
                2
            )
        """)


def test_same_team_matchup_rejected(connection):
    with pytest.raises(duckdb.ConstraintException):
        connection.execute("""
            INSERT INTO nba_schedule
            VALUES (
                '2026-27',
                '0022600001',
                '2026-10-22',
                now(),
                1,
                1,
                1,
                NULL,
                NULL,
                now(),
                'test'
            )
        """)


def test_nonregular_season_game_rejected(connection):
    with pytest.raises(duckdb.ConstraintException):
        connection.execute("""
            INSERT INTO nba_schedule
            VALUES (
                '2026-27',
                '0012600001',
                '2026-10-10',
                now(),
                1,
                2,
                3,
                100,
                90,
                now(),
                'test'
            )
        """)


def test_publication_time_not_invented(connection):
    connection.execute("""
        INSERT INTO nba_source_lineage (
            dataset_name,
            season,
            source,
            source_path,
            source_sha256,
            retrieved_at,
            row_count
        )
        VALUES (
            'test_dataset',
            '2026-27',
            'TEST',
            'test.json',
            'test',
            now(),
            10
        )
    """)

    result = connection.execute("""
        SELECT publication_time, temporal_status
        FROM nba_source_lineage
    """).fetchone()

    assert result == (None, "UNVERIFIED")
