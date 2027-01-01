import duckdb
import pytest

from nba.storage.schema import create_schema
from nba.storage.statistical_schema import (
    create_statistical_schema,
    STATISTICAL_TABLES,
)
from nba.storage.outcomes import create_outcome_view


@pytest.fixture
def connection():

    conn = duckdb.connect(":memory:")

    try:
        create_schema(conn)
        create_statistical_schema(conn)
        create_outcome_view(conn)

        yield conn

    finally:
        conn.close()


def insert_player(connection, **overrides):

    values = {
        "season": "2026-27",
        "game_id": "0022600001",
        "team_id": 1,
        "player_id": 100,
        "minutes": 35.0,
        "participation_status": "PLAYED",
        "points": 25,
        "assists": 10,
        "rebounds": 12,
        "steals": 2,
        "blocks": 1,
        "three_pointers_made": 3,
        "three_pointers_attempted": 7,
        "field_goals_made": 9,
        "field_goals_attempted": 18,
        "source_sha256": "test",
    }

    values.update(overrides)

    columns = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)

    connection.execute(
        f"""
        INSERT INTO nba_player_game_traditional (
            {columns}, retrieved_at
        )
        VALUES ({placeholders}, now())
        """,
        list(values.values()),
    )


def test_statistical_tables(connection):

    tables = {
        row[0]
        for row in connection.execute(
            "SHOW TABLES"
        ).fetchall()
    }

    assert STATISTICAL_TABLES.issubset(tables)


def test_statistical_schema_idempotent(connection):
    create_statistical_schema(connection)
    create_outcome_view(connection)


def test_nine_prediction_outcomes(connection):

    insert_player(connection)

    result = connection.execute("""
        SELECT pts, ast, reb, pra, fg3m, stl, blk, dd, td
        FROM nba_player_game_outcomes
    """).fetchone()

    assert result == (
        25, 10, 12, 47, 3, 2, 1, 1, 1
    )


def test_double_double(connection):

    insert_player(connection, assists=5)

    result = connection.execute("""
        SELECT dd, td
        FROM nba_player_game_outcomes
    """).fetchone()

    assert result == (1, 0)


def test_steals_count_toward_double_double(connection):

    insert_player(
        connection,
        assists=2,
        rebounds=4,
        steals=10,
    )

    result = connection.execute("""
        SELECT dd, td
        FROM nba_player_game_outcomes
    """).fetchone()

    assert result == (1, 0)


def test_no_double_double(connection):

    insert_player(
        connection,
        assists=5,
        rebounds=6,
    )

    result = connection.execute("""
        SELECT dd, td
        FROM nba_player_game_outcomes
    """).fetchone()

    assert result == (0, 0)


def test_missing_stats_preserved(connection):

    insert_player(connection, assists=None)

    result = connection.execute("""
        SELECT ast, pra, dd, td
        FROM nba_player_game_outcomes
    """).fetchone()

    assert result == (None, None, None, None)


def test_dnp_excluded(connection):

    insert_player(
        connection,
        minutes=0,
        participation_status="DNP",
    )

    assert connection.execute("""
        SELECT COUNT(*)
        FROM nba_player_game_outcomes
    """).fetchone()[0] == 0


def test_unknown_participation_excluded(connection):

    insert_player(
        connection,
        participation_status="UNKNOWN",
    )

    assert connection.execute("""
        SELECT COUNT(*)
        FROM nba_player_game_outcomes
    """).fetchone()[0] == 0


def test_duplicate_player_game_rejected(connection):

    insert_player(connection)

    with pytest.raises(duckdb.ConstraintException):
        insert_player(connection)


def test_previous_season_rejected(connection):

    with pytest.raises(duckdb.ConstraintException):
        insert_player(connection, season="2025-26")


def test_negative_statistics_rejected(connection):

    with pytest.raises(duckdb.ConstraintException):
        insert_player(connection, points=-1)


def test_invalid_shooting_rejected(connection):

    with pytest.raises(duckdb.ConstraintException):
        insert_player(
            connection,
            three_pointers_made=8,
            three_pointers_attempted=7,
        )


def test_temporal_status_unverified(connection):

    insert_player(connection)

    result = connection.execute("""
        SELECT publication_time, temporal_status
        FROM nba_player_game_outcomes
    """).fetchone()

    assert result == (None, "UNVERIFIED")
