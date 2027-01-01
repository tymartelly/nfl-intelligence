import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

from nba.automation.injury_sync import fingerprint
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


def test_picks_cache_signature_tracks_injury_and_freshness_inputs(tmp_path):
    from top_picks.dashboard import _pick_input_signature

    shared = tmp_path / "data" / "top_picks" / "shared"
    automation = tmp_path / "data" / "nba" / "automation"
    availability = automation / "normalized_injuries" / "availability.csv"
    shared.mkdir(parents=True)
    availability.parent.mkdir(parents=True)
    freshness_path = shared / "nfl_freshness.json"
    injury_path = automation / "latest_normalized_injuries.json"
    (automation / "latest_injury_download.json").write_text(
        '{"sha256":"source-1"}',
        encoding="utf-8",
    )
    freshness_path.write_text('{"status":"FROZEN_WEEK16"}', encoding="utf-8")
    availability.write_text("status\nOUT\n", encoding="utf-8")
    injury_path.write_text(
        json.dumps({"availability_file": str(availability)}),
        encoding="utf-8",
    )

    initial = _pick_input_signature(tmp_path)
    freshness_path.write_text(
        '{"status":"FROZEN_WEEK16","prediction_records_sha256":"new"}',
        encoding="utf-8",
    )
    assert _pick_input_signature(tmp_path) != initial

    initial = _pick_input_signature(tmp_path)
    availability.write_text("status\nAVAILABLE\n", encoding="utf-8")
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


def test_injury_availability_keeps_checksum_checks_with_cached_csv(
    tmp_path,
    monkeypatch,
):
    import nba.automation.availability as availability

    root = tmp_path / "data" / "nba" / "automation"
    root.mkdir(parents=True)
    csv_path = root / "availability.csv"
    csv_bytes = (
        b"game_id,player_id,team_id,identity_status,pregame_eligible,status\n"
        b"game-1,123,456,MATCHED,True,OUT\n"
    )
    csv_path.write_bytes(csv_bytes)
    now = pd.Timestamp.now(tz="UTC")
    report = {
        "season": "2026-27",
        "status": "OFFICIAL_INJURY_NORMALIZATION_PASS",
        "source_sha256": "verified-source",
        "publication_et": (now - pd.Timedelta(minutes=2)).isoformat(),
        "retrieved_at": (now - pd.Timedelta(minutes=1)).isoformat(),
        "availability_file": str(csv_path),
        "availability_sha256": fingerprint(csv_bytes),
    }
    (root / "latest_normalized_injuries.json").write_text(
        json.dumps(report),
        encoding="utf-8",
    )
    (root / "latest_injury_download.json").write_text(
        json.dumps({"sha256": "verified-source"}),
        encoding="utf-8",
    )

    reads = 0
    original_read_csv = availability.pd.read_csv

    def counted_read_csv(*args, **kwargs):
        nonlocal reads
        reads += 1
        return original_read_csv(*args, **kwargs)

    monkeypatch.setattr(availability, "ROOT", root)
    monkeypatch.setattr(
        availability,
        "resolve_portable_path",
        lambda value: Path(value),
    )
    monkeypatch.setattr(availability.pd, "read_csv", counted_read_csv)
    availability._read_availability.cache_clear()

    try:
        assert availability.get_availability("game-1", 123, 456) == "OUT"
        assert availability.get_availability("game-1", 123, 456) == "OUT"
        assert reads == 1

        csv_path.write_bytes(csv_bytes.replace(b",OUT\n", b",OUT \n"))
        with pytest.raises(AssertionError):
            availability.get_availability("game-1", 123, 456)
    finally:
        availability._read_availability.cache_clear()
