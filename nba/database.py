from contextlib import contextmanager

import duckdb

from nba.config import NBA_DATA_DIR, NBA_DB_PATH, NBA_SEASON


@contextmanager
def get_connection(read_only=True):
    if not read_only:
        NBA_DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(
        str(NBA_DB_PATH),
        read_only=read_only,
    )

    try:
        yield connection
    finally:
        connection.close()


def initialize_database():
    with get_connection(read_only=False) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS nba_metadata (
                key VARCHAR PRIMARY KEY,
                value VARCHAR NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS nba_dataset_registry (
                dataset_name VARCHAR PRIMARY KEY,
                season VARCHAR,
                row_count BIGINT,
                source VARCHAR,
                retrieved_at TIMESTAMPTZ,
                status VARCHAR
            )
        """)

        conn.executemany("""
            INSERT INTO nba_metadata VALUES (?, ?)
            ON CONFLICT (key) DO NOTHING
        """, [
            ("sport", "NBA"),
            ("season", NBA_SEASON),
            ("schema_version", "1"),
        ])


def database_status():
    if not NBA_DB_PATH.exists():
        return {
            "connected": False,
            "tables": [],
        }

    with get_connection() as conn:
        tables = conn.execute("SHOW TABLES").fetchall()

        return {
            "connected": True,
            "tables": [row[0] for row in tables],
        }


if __name__ == "__main__":
    initialize_database()
    print(database_status())
