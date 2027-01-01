import duckdb
import pytest

from nba.storage.schema import create_schema

from nba.storage.statistical_schema import (
    create_statistical_schema,
)

from nba.storage.extended_schema import (
    create_extended_schema,
    EXTENDED_TABLES,
    DATASETS,
)


@pytest.fixture
def connection():

    conn = duckdb.connect(":memory:")

    try:
        create_schema(conn)
        create_statistical_schema(conn)
        create_extended_schema(conn)

        yield conn

    finally:
        conn.close()


def test_extended_table_count(connection):

    tables = {
        row[0]
        for row in connection.execute(
            "SHOW TABLES"
        ).fetchall()
    }

    assert len(EXTENDED_TABLES) == 12
    assert EXTENDED_TABLES.issubset(tables)
    assert len(tables) == 22


def test_extended_schema_idempotent(connection):

    create_extended_schema(connection)


@pytest.mark.parametrize(
    "dataset",
    list(DATASETS)
)
def test_player_team_tables(connection, dataset):

    for level in ("player", "team"):

        table = f"nba_{level}_game_{dataset}"

        columns = {
            row[0]
            for row in connection.execute(
                f"DESCRIBE {table}"
            ).fetchall()
        }

        assert {
            "season",
            "game_id",
            "team_id",
            "source_sha256",
            "retrieved_at",
            "publication_time",
            "temporal_status",
        }.issubset(columns)

        if level == "player":
            assert "player_id" in columns


def test_tracking_missing_values(connection):

    connection.execute("""
        INSERT INTO nba_player_game_tracking (
            season,
            game_id,
            team_id,
            player_id,
            source_sha256,
            retrieved_at
        )
        VALUES (
            '2026-27',
            '0022600001',
            1,
            100,
            'test',
            now()
        )
    """)

    result = connection.execute("""
        SELECT
            touches,
            passes,
            rebound_chances_total,
            publication_time,
            temporal_status
        FROM nba_player_game_tracking
    """).fetchone()

    assert result == (
        None, None, None, None, "UNVERIFIED"
    )


def test_matchup_raw_field_preserved(connection):

    columns = {
        row[0]
        for row in connection.execute("""
            DESCRIBE nba_player_game_matchups
        """).fetchall()
    }

    assert "matchup_potential_assists_raw" in columns
    assert "matchup_potential_assists" not in columns


def test_matchup_same_player_rejected(connection):

    with pytest.raises(duckdb.ConstraintException):

        connection.execute("""
            INSERT INTO nba_player_game_matchups (
                season,
                game_id,
                source_team_id,
                offensive_player_id,
                defensive_player_id,
                source_sha256,
                retrieved_at
            )
            VALUES (
                '2026-27',
                '0022600001',
                1,
                100,
                100,
                'test',
                now()
            )
        """)


def test_play_by_play_preserves_source_rows(connection):

    for row_number in (1, 2):

        connection.execute("""
            INSERT INTO nba_play_by_play (
                season,
                game_id,
                source_row_number,
                action_id,
                source_sha256,
                retrieved_at
            )
            VALUES (
                '2026-27',
                '0022600001',
                ?,
                10,
                'test',
                now()
            )
        """, [row_number])

    assert connection.execute("""
        SELECT COUNT(*)
        FROM nba_play_by_play
    """).fetchone()[0] == 2


@pytest.mark.parametrize(
    "table",
    sorted(EXTENDED_TABLES)
)
def test_season_constraint(connection, table):

    columns = {
        row[0]
        for row in connection.execute(
            f"DESCRIBE {table}"
        ).fetchall()
    }

    values = {
        "season": "2025-26",
        "game_id": "0022600001",
        "source_sha256": "test",
    }

    optional_ids = {
        "team_id": 1,
        "player_id": 100,
        "source_team_id": 1,
        "offensive_player_id": 100,
        "defensive_player_id": 200,
        "source_row_number": 1,
    }

    for name, value in optional_ids.items():

        if name in columns:
            values[name] = value

    names = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)

    with pytest.raises(duckdb.ConstraintException):

        connection.execute(
            f"""
            INSERT INTO {table} (
                {names}, retrieved_at
            )
            VALUES ({placeholders}, now())
            """,
            list(values.values())
        )
