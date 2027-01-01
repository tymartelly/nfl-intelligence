import hashlib
from pathlib import Path

import pytest

import database
import research_monitoring
import sync_all

PRODUCTION_DB = (
    Path(__file__).resolve().parents[1] / "data" / "nfl_intelligence.duckdb"
)


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def test_writable_connection_rejects_archive_path(monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", database.PROTECTED_ARCHIVE_PATH)
    with pytest.raises(PermissionError):
        database.get_connection()


def test_writable_connection_rejects_path_aliases(monkeypatch):
    archive = database.PROTECTED_ARCHIVE_PATH
    alias = archive.parent / ".." / archive.parent.name / archive.name
    assert database.is_protected_archive(alias)
    monkeypatch.setattr(database, "DB_PATH", alias)
    with pytest.raises(PermissionError):
        database.get_connection()


def test_isolated_database_is_not_protected(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "isolated.duckdb")
    assert not database.is_protected_archive(database.DB_PATH)
    with database.get_connection():
        pass


def test_sync_targets_current_database(tmp_path, monkeypatch):
    archive = tmp_path / "archive.duckdb"
    archive.write_bytes(b"archive-bytes")
    current = tmp_path / "current" / "nfl_current.duckdb"
    monkeypatch.setattr(database, "PROTECTED_ARCHIVE_PATH", archive)
    monkeypatch.setattr(database, "CURRENT_DB_PATH", current)
    monkeypatch.setattr(database, "DB_PATH", archive)

    target = sync_all.require_mutable_target()

    assert target == current
    assert database.DB_PATH == current
    assert current.read_bytes() == b"archive-bytes"
    assert archive.read_bytes() == b"archive-bytes"
    assert not database.is_protected_archive(current)


@pytest.mark.skipif(not PRODUCTION_DB.exists(), reason="no production database")
def test_monitoring_leaves_production_database_byte_identical():
    before = _sha256(PRODUCTION_DB)
    research_monitoring._source_freshness()
    assert _sha256(PRODUCTION_DB) == before
    assert not PRODUCTION_DB.with_name(PRODUCTION_DB.name + ".wal").exists()
