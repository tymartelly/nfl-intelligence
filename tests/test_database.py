
from database import (
    get_read_connection as get_connection,
    get_available_seasons,
    database_status,
    DB_PATH
)


def test_database_exists():
    assert DB_PATH.exists()


def test_database_connection():
    with get_connection() as conn:
        result = conn.execute(
            "SELECT 1"
        ).fetchone()

        assert result[0] == 1


def test_required_tables():
    with get_connection() as conn:

        tables = conn.execute("""
            SHOW TABLES
        """).df()

        required = {
            "teams",
            "schedules",
            "team_stats",
            "player_stats",
            "data_registry"
        }

        assert required.issubset(
            set(tables["name"])
        )


def test_historical_seasons():
    seasons = get_available_seasons()

    assert set(range(2016, 2027)).issubset(
        set(seasons)
    )


def test_database_registry():
    registry = database_status()

    assert not registry.empty

    assert (registry["row_count"] > 0).all()


def test_registry_accuracy():
    registry = database_status()

    tables = [
        "teams",
        "schedules",
        "team_stats",
        "player_stats"
    ]

    with get_connection() as conn:

        for table in tables:

            actual = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            recorded = registry.loc[
                registry["table_name"] == table,
                "row_count"
            ].iloc[0]

            assert actual == recorded
