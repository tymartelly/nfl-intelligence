import hashlib
import json

import pytest

from nba.config import (
    resolve_portable_path,
    resolve_report_database,
    resolve_active_database,
)


def test_resolves_windows_paths_to_repository_data(tmp_path):
    expected = tmp_path / "data" / "nba" / "reports" / "report.json"
    expected.parent.mkdir(parents=True)
    expected.write_text("{}", encoding="utf-8")

    resolved = resolve_portable_path(
        r"C:\old\workspace\data\nba\reports\report.json",
        base_dir=tmp_path,
    )

    assert resolved == expected


def test_picks_cache_signature_tracks_snapshot_changes(tmp_path):
    from top_picks.dashboard import _pick_input_signature

    snapshot = (
        tmp_path / "data" / "top_picks" / "shared" / "nfl.json"
    )
    snapshot.parent.mkdir(parents=True)
    snapshot.write_text("{}", encoding="utf-8")

    initial = _pick_input_signature(tmp_path)
    snapshot.write_text('{"revision": "new"}', encoding="utf-8")

    assert _pick_input_signature(tmp_path) != initial


def test_missing_foundation_database_uses_verified_active_pointer(
    tmp_path,
):
    database = tmp_path / "data" / "nba" / "staging" / "working.duckdb"
    database.parent.mkdir(parents=True)
    database.write_bytes(b"published database fixture")
    checksum = hashlib.sha256(database.read_bytes()).hexdigest().upper()

    pointer = (
        tmp_path / "data" / "nba" / "reports"
        / "nba13_working_database.json"
    )
    pointer.parent.mkdir(parents=True)
    pointer.write_text(
        json.dumps(
            {
                "database": "data/nba/staging/working.duckdb",
                "database_sha256": checksum,
            }
        ),
        encoding="utf-8",
    )

    path, actual_checksum = resolve_report_database(
        {
            "database": (
                r"C:\old\workspace\data\nba\staging"
                r"\nba_foundation_missing.duckdb"
            ),
            "database_sha256": "unavailable-original-checksum",
        },
        base_dir=tmp_path,
    )

    assert path == database
    assert actual_checksum == checksum


def test_active_pointer_checksum_mismatch_is_not_bypassed(tmp_path):
    database = tmp_path / "data" / "nba" / "staging" / "working.duckdb"
    database.parent.mkdir(parents=True)
    database.write_bytes(b"changed database fixture")

    pointer = (
        tmp_path / "data" / "nba" / "reports"
        / "nba13_working_database.json"
    )
    pointer.parent.mkdir(parents=True)
    pointer.write_text(
        json.dumps(
            {
                "database": "data/nba/staging/working.duckdb",
                "database_sha256": "0" * 64,
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="checksum mismatch"):
        resolve_report_database(
            {
                "database": (
                    r"C:\old\workspace\data\nba\staging"
                    r"\nba_foundation_missing.duckdb"
                ),
                "database_sha256": "unavailable-original-checksum",
            },
            base_dir=tmp_path,
        )


def test_missing_active_pointer_uses_verified_published_pointer(tmp_path):
    database = tmp_path / "data" / "nba" / "staging" / "working.duckdb"
    database.parent.mkdir(parents=True)
    database.write_bytes(b"published database fixture")
    checksum = hashlib.sha256(database.read_bytes()).hexdigest().upper()

    pointer = (
        tmp_path / "data" / "public_export"
        / "nba13_working_database.json"
    )
    pointer.parent.mkdir(parents=True)
    pointer.write_text(
        json.dumps(
            {
                "database": "data/nba/staging/working.duckdb",
                "database_sha256": checksum,
            }
        ),
        encoding="utf-8",
    )

    path, actual_checksum = resolve_active_database(
        base_dir=tmp_path,
    )

    assert path == database
    assert actual_checksum == checksum
