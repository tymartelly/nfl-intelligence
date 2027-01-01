import duckdb
import pytest

from nba.storage.initialize import (
    initialize_statistical_schema,
    ALL_STATISTICAL_TABLES,
)


@pytest.fixture
def connection():
    conn = duckdb.connect(":memory:")

    try:
        initialize_statistical_schema(conn)
        yield conn
    finally:
        conn.close()


def test_all_statistical_tables(connection):
    tables = {
        row[0]
        for row in connection.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_type = 'BASE TABLE'
              AND table_schema = 'main'
        """).fetchall()
    }

    assert len(ALL_STATISTICAL_TABLES) == 24
    assert tables == ALL_STATISTICAL_TABLES


def test_complete_schema_idempotent(connection):
    initialize_statistical_schema(connection)


def test_outcome_view_exists(connection):
    assert connection.execute("""
        SELECT COUNT(*)
        FROM nba_player_game_outcomes
    """).fetchone()[0] == 0


def test_injury_training_disabled(connection):
    connection.execute("""
        INSERT INTO nba_injury_snapshots (
            season, source, source_player_id,
            retrieved_at, source_sha256
        )
        VALUES (
            '2026-27', 'TEST', '100',
            now(), 'test'
        )
    """)

    result = connection.execute("""
        SELECT historical_training_eligible,
               publication_time, player_id
        FROM nba_injury_snapshots
    """).fetchone()

    assert result == (False, None, None)


def test_unresolved_position_preserved(connection):
    connection.execute("""
        INSERT INTO nba_player_positions (
            season, player_id, source_position,
            classification_method, retrieved_at,
            source, source_sha256
        )
        VALUES (
            '2026-27', 100, 'G',
            'SOURCE_ONLY', now(),
            'TEST', 'test'
        )
    """)

    result = connection.execute("""
        SELECT source_position, inferred_position,
               confidence, temporal_status
        FROM nba_player_positions
    """).fetchone()

    assert result == (
        'G', None, None, 'UNVERIFIED'
    )


def test_invalid_position_rejected(connection):
    with pytest.raises(duckdb.ConstraintException):
        connection.execute("""
            INSERT INTO nba_player_positions (
                season, player_id, inferred_position,
                classification_method, retrieved_at,
                evidence_cutoff, source, source_sha256
            )
            VALUES (
                '2026-27', 100, 'INVALID',
                'TEST', now(), now(),
                'TEST', 'test'
            )
        """)


def test_inferred_position_requires_cutoff(connection):
    with pytest.raises(duckdb.ConstraintException):
        connection.execute("""
            INSERT INTO nba_player_positions (
                season, player_id, inferred_position,
                classification_method, retrieved_at,
                source, source_sha256
            )
            VALUES (
                '2026-27', 100, 'PG',
                'TEST', now(), 'TEST', 'test'
            )
        """)
