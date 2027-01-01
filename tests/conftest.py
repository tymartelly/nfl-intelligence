from pathlib import Path

import pytest

PRODUCTION_DB = (
    Path(__file__).resolve().parents[1] / "data" / "nfl_intelligence.duckdb"
)


def _signature():
    if not PRODUCTION_DB.exists():
        return None
    stat = PRODUCTION_DB.stat()
    return stat.st_size, stat.st_mtime_ns


@pytest.fixture(scope="session", autouse=True)
def production_database_unchanged():
    """Fail the run if any test modifies the production database."""

    before = _signature()
    wal = PRODUCTION_DB.with_name(PRODUCTION_DB.name + ".wal")
    assert not wal.exists(), "production WAL present before tests"
    yield
    assert _signature() == before, (
        "production database was modified during the test session"
    )
    assert not wal.exists(), "production WAL present after tests"
