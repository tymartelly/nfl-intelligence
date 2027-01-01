
from collections.abc import Iterable, Mapping
from pathlib import Path

import duckdb
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "nfl_intelligence.duckdb"
PROTECTED_ARCHIVE_PATH = DB_PATH
CURRENT_DB_PATH = DATA_DIR / "current" / "nfl_current.duckdb"


def is_protected_archive(path) -> bool:
    """True when path resolves (aliases, case, symlinks) to the archive."""

    candidate = Path(path)
    archive = PROTECTED_ARCHIVE_PATH
    try:
        if candidate.exists() and archive.exists():
            return candidate.samefile(archive)
    except OSError:
        pass
    return candidate.resolve() == archive.resolve()


def ensure_current_database() -> Path:
    """Create the mutable current-data database from the archive once."""

    import shutil

    if not CURRENT_DB_PATH.exists():
        CURRENT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        staging = CURRENT_DB_PATH.with_suffix(".duckdb.tmp")
        shutil.copyfile(PROTECTED_ARCHIVE_PATH, staging)
        staging.replace(CURRENT_DB_PATH)
    return CURRENT_DB_PATH


def use_current_database() -> Path:
    """Point maintenance operations at the mutable database."""

    global DB_PATH
    DB_PATH = ensure_current_database()
    return DB_PATH


def get_connection():
    """Open a maintenance-capable connection; never the protected archive."""
    if is_protected_archive(DB_PATH):
        raise PermissionError(
            "The protected archive is read-only; writable connections "
            "must target the current-data database."
        )
    return duckdb.connect(str(DB_PATH))


def get_read_connection():
    """Open the existing database without write access."""
    return duckdb.connect(str(DB_PATH), read_only=True)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS data_registry (
                table_name VARCHAR PRIMARY KEY,
                row_count BIGINT,
                updated_at TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dataset_freshness (
                dataset_name VARCHAR PRIMARY KEY,
                retrieved_at VARCHAR,
                provider_updated_at VARCHAR,
                workflow_status VARCHAR,
                latest_season INTEGER,
                latest_week INTEGER,
                row_count BIGINT,
                classification VARCHAR,
                checked_at VARCHAR,
                details VARCHAR
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dataset_availability (
                dataset_name VARCHAR PRIMARY KEY,
                original_provider VARCHAR,
                license VARCHAR,
                attribution_requirements VARCHAR,
                commercial_use_restrictions VARCHAR,
                available_seasons VARCHAR,
                latest_available_week INTEGER,
                retrieval_timestamp VARCHAR,
                provider_updated_at VARCHAR,
                update_frequency VARCHAR,
                workflow_status VARCHAR,
                missing_fields VARCHAR,
                availability_classification VARCHAR,
                approved_fallback VARCHAR,
                blocked_components VARCHAR,
                source_url VARCHAR,
                license_review_status VARCHAR,
                local_record_count BIGINT,
                updated_at TIMESTAMP
            )
        """)


def save_dataset_availability(
    records: Iterable[Mapping[str, object]],
) -> None:
    """Persist dataset source, availability, license, and freshness metadata."""

    columns = [
        "dataset_name",
        "original_provider",
        "license",
        "attribution_requirements",
        "commercial_use_restrictions",
        "available_seasons",
        "latest_available_week",
        "retrieval_timestamp",
        "provider_updated_at",
        "update_frequency",
        "workflow_status",
        "missing_fields",
        "availability_classification",
        "approved_fallback",
        "blocked_components",
        "source_url",
        "license_review_status",
        "local_record_count",
    ]

    with get_connection() as conn:
        conn.executemany(
            f"""
            INSERT OR REPLACE INTO dataset_availability (
                {", ".join(columns)}, updated_at
            )
            VALUES ({", ".join(["?"] * len(columns))}, CURRENT_TIMESTAMP)
            """,
            [
                [record.get(column) for column in columns]
                for record in records
            ],
        )


def get_dataset_availability() -> pd.DataFrame:
    """Return persisted dataset source and availability metadata."""

    with get_read_connection() as conn:
        return conn.execute("""
            SELECT *
            FROM dataset_availability
            ORDER BY dataset_name
        """).df()


def save_table(table_name, dataframe):
    allowed_tables = {
        "teams",
        "schedules",
        "team_stats",
        "player_stats",
        "rosters"
    }

    if table_name not in allowed_tables:
        raise ValueError("Unsupported table name")

    with get_connection() as conn:
        conn.register("incoming_data", dataframe)

        conn.execute("BEGIN TRANSACTION")

        try:
            conn.execute(f"""
                CREATE OR REPLACE TABLE {table_name}
                AS SELECT * FROM incoming_data
            """)

            conn.execute("""
                INSERT OR REPLACE INTO data_registry
                VALUES (?, ?, CURRENT_TIMESTAMP)
            """, [table_name, len(dataframe)])

            conn.execute("COMMIT")

        except Exception:
            conn.execute("ROLLBACK")
            raise


def database_status():
    with get_read_connection() as conn:
        return conn.execute("""
            SELECT * FROM data_registry
            ORDER BY table_name
        """).df()

def get_teams():
    with get_read_connection() as conn:
        return conn.execute("""
            SELECT * FROM teams
        """).df()


def get_available_seasons():
    with get_read_connection() as conn:
        return conn.execute("""
            SELECT DISTINCT season
            FROM schedules
            ORDER BY season DESC
        """).df()["season"].tolist()


def get_schedule(season):
    with get_read_connection() as conn:
        return conn.execute("""
            SELECT *
            FROM schedules
            WHERE season = ?
            ORDER BY week
        """, [season]).df()


def get_completed_games(season):
    with get_read_connection() as conn:
        return conn.execute("""
            SELECT *
            FROM schedules
            WHERE season = ?
            AND game_type = 'REG'
            AND home_score IS NOT NULL
            AND away_score IS NOT NULL
            ORDER BY week DESC
        """, [season]).df()

def update_season_schedule(season, dataframe):
    if dataframe.empty:
        raise ValueError("Downloaded schedule is empty.")

    if not dataframe["season"].eq(season).all():
        raise ValueError("Season mismatch in downloaded data.")

    if dataframe["game_id"].duplicated().any():
        raise ValueError("Duplicate game IDs detected.")

    with get_connection() as conn:
        conn.register("incoming_schedule", dataframe)
        conn.execute("BEGIN TRANSACTION")

        try:
            conn.execute("""
                DELETE FROM schedules
                WHERE season = ?
            """, [season])

            conn.execute("""
                INSERT INTO schedules BY NAME
                SELECT * FROM incoming_schedule
            """)

            conn.execute("""
                INSERT OR REPLACE INTO data_registry
                SELECT
                    'schedules',
                    COUNT(*),
                    CURRENT_TIMESTAMP
                FROM schedules
            """)

            conn.execute("COMMIT")

        except Exception:
            conn.execute("ROLLBACK")
            raise

def update_season_statistics(table_name, season, dataframe):

    allowed_tables = {
        "team_stats",
        "player_stats"
    }

    if table_name not in allowed_tables:
        raise ValueError("Unsupported statistics table.")

    if dataframe.empty:
        raise ValueError("Downloaded dataset is empty.")

    if not dataframe["season"].eq(season).all():
        raise ValueError("Season mismatch.")

    keys = ["game_id", "team"]

    if table_name == "player_stats":
        keys.append("player_id")

    if dataframe[keys].isna().any().any():
        raise ValueError("Missing record identifiers.")

    if dataframe.duplicated(subset=keys).any():
        raise ValueError("Duplicate records detected.")

    with get_connection() as conn:

        conn.register("incoming_stats", dataframe)

        conn.execute("BEGIN TRANSACTION")

        try:

            conn.execute(
                f"DELETE FROM {table_name} WHERE season = ?",
                [season]
            )

            conn.execute(f"""
                INSERT INTO {table_name} BY NAME
                SELECT * FROM incoming_stats
            """)

            conn.execute(f"""
                INSERT OR REPLACE INTO data_registry
                SELECT
                    ?,
                    COUNT(*),
                    CURRENT_TIMESTAMP
                FROM {table_name}
            """, [table_name])

            conn.execute("COMMIT")

        except Exception:

            conn.execute("ROLLBACK")
            raise
