import hashlib
import json
from pathlib import Path

import duckdb
import pytest

import public_data.bootstrap as bootstrap
import public_data.publish as publisher
from public_data.common import ASSET_TARGETS
from public_data.publish import (
    _prediction_snapshot,
    _frozen_nfl_snapshot_payload,
    content_digest,
    filtered_copy,
)


def test_filtered_copy_preserves_objects_and_filters_seasons(tmp_path):
    source = tmp_path / "source.duckdb"
    target = tmp_path / "filtered.duckdb"
    with duckdb.connect(str(source)) as con:
        con.execute(
            """
            CREATE TABLE schedules (
                game_id VARCHAR PRIMARY KEY,
                season INTEGER NOT NULL,
                CHECK (season IN (2025, 2026))
            )
            """
        )
        con.executemany(
            "INSERT INTO schedules VALUES (?, ?)",
            [("old", 2025), ("current", 2026)],
        )
        con.execute(
            "CREATE VIEW scheduled_games AS "
            "SELECT game_id, season FROM schedules"
        )
        con.execute(
            "CREATE INDEX schedules_season_idx ON schedules(season)"
        )

    stats = filtered_copy(source, target, ("2026",))

    with duckdb.connect(str(target), read_only=True) as con:
        assert con.execute(
            "SELECT game_id, season FROM schedules"
        ).fetchall() == [("current", 2026)]
        assert con.execute(
            "SELECT game_id, season FROM scheduled_games"
        ).fetchall() == [("current", 2026)]
        assert con.execute(
            "SELECT count(*) FROM duckdb_constraints() "
            "WHERE table_name = 'schedules' AND constraint_type = 'PRIMARY KEY'"
        ).fetchone()[0] == 1
        assert con.execute(
            "SELECT count(*) FROM duckdb_indexes() "
            "WHERE index_name = 'schedules_season_idx'"
        ).fetchone()[0] == 1

    assert stats == {
        "tables": 1,
        "views": 1,
        "indexes": 1,
        "season_filtered_tables": 1,
        "seasons": ["2026"],
    }
    assert content_digest(source) != content_digest(target)


def test_prediction_snapshot_rejects_incomplete_export(tmp_path):
    path = tmp_path / "nfl.json"
    path.write_text(
        json.dumps(
            {
                "sport": "NFL",
                "revision": "current",
                "complete": False,
                "values": {},
                "records": [],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(RuntimeError, match="incomplete"):
        _prediction_snapshot(path, "NFL", "current")


def test_frozen_nfl_snapshot_preserves_original_predictions_and_timestamps():
    records = [{"game_id": "game-1", "projection": 21.5}]
    original = {
        "sport": "NFL",
        "complete": True,
        "published_at": "2027-01-01T05:55:24.629616+00:00",
        "exported_at": "2027-01-01T05:55:36.516662+00:00",
        "records": records,
    }
    values = {"saved-pick": {"projection": 21.5}}
    local = {
        **original,
        "revision": "rebased",
        "values": values,
    }

    frozen = _frozen_nfl_snapshot_payload(original, local)

    assert frozen["records"] == records
    assert frozen["published_at"] == original["published_at"]
    assert frozen["exported_at"] == original["exported_at"]
    assert frozen["revision"]
    assert frozen["values"] == values


def test_frozen_nfl_snapshot_rejects_changed_prediction_records():
    original = {
        "sport": "NFL",
        "complete": True,
        "published_at": "2027-01-01T05:55:24.629616+00:00",
        "records": [{"game_id": "game-1", "projection": 21.5}],
    }
    local = {
        **original,
        "records": [{"game_id": "game-1", "projection": 22.0}],
        "values": {},
    }

    with pytest.raises(RuntimeError, match="differ"):
        _frozen_nfl_snapshot_payload(original, local)


def test_published_nba_core_manifest_matches_ingestion_discovery_pattern():
    manifest_path = ASSET_TARGETS["nba_core_manifest.json"]

    assert manifest_path.startswith("data/nba/manifests/")
    assert Path(manifest_path).name.startswith("core_")
    assert Path(manifest_path).suffix == ".json"


def test_public_bootstrap_rebases_saved_nba_snapshot_without_changing_records(
    tmp_path,
    monkeypatch,
):
    root = tmp_path
    pointer_path = root / "data" / "nba" / "reports" / "nba13_working_database.json"
    preview_path = root / "data" / "nba" / "reports" / "nba13_preview_latest.json"
    snapshot_path = root / "data" / "top_picks" / "shared" / "nba.json"
    for path in (pointer_path, preview_path, snapshot_path):
        path.parent.mkdir(parents=True, exist_ok=True)
    pointer_path.write_text('{"database":"nba_working.duckdb"}', encoding="utf-8")
    preview_path.write_text('{"season":"2026-27"}', encoding="utf-8")
    records = [{"player_name": "Saved Player", "projection": 21.5}]
    snapshot_path.write_text(
        json.dumps(
            {
                "sport": "NBA",
                "complete": True,
                "revision": "local-revision",
                "records": records,
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(bootstrap, "ROOT", root)
    monkeypatch.setattr(bootstrap, "NBA_POINTER", pointer_path)

    bootstrap._rebase_nba_snapshot()

    saved = json.loads(snapshot_path.read_text(encoding="utf-8"))
    expected = hashlib.sha256(
        pointer_path.read_bytes() + preview_path.read_bytes()
    ).hexdigest()
    assert saved["revision"] == expected
    assert saved["records"] == records


def test_public_bootstrap_rewrites_only_a_hash_verified_nba_pointer(
    tmp_path,
    monkeypatch,
):
    database_path = tmp_path / "nba_working.duckdb"
    pointer_path = tmp_path / "nba13_working_database.json"
    database_path.write_bytes(b"filtered database")
    pointer_path.write_text(
        json.dumps(
            {
                "database": "data/nba/staging/nba_working.duckdb",
                "database_sha256": hashlib.sha256(
                    database_path.read_bytes()
                ).hexdigest(),
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(bootstrap, "NBA_TARGET", database_path)
    monkeypatch.setattr(bootstrap, "NBA_POINTER", pointer_path)
    monkeypatch.setattr(bootstrap, "ROOT", tmp_path)

    bootstrap._rewrite_pointer()

    pointer = json.loads(pointer_path.read_text(encoding="utf-8"))
    assert pointer["database"] == str(database_path)
    assert pointer["database_sha256"] == hashlib.sha256(
        database_path.read_bytes()
    ).hexdigest()


def test_publish_restores_previous_manifest_when_upload_fails(
    tmp_path,
    monkeypatch,
):
    manifest_path = tmp_path / "manifest.json"
    previous_manifest = b'{"published_at":"old","assets":{}}\n'
    manifest_path.write_bytes(previous_manifest)
    monkeypatch.setattr(publisher, "EXPORT_DIR", tmp_path)
    monkeypatch.setattr(
        publisher,
        "build_frozen_week16_assets",
        lambda: {"nfl.json": {"sha256": "new"}},
    )

    def fail_upload(names, entries):
        raise RuntimeError("upload failed")

    monkeypatch.setattr(publisher, "upload", fail_upload)

    with pytest.raises(RuntimeError, match="upload failed"):
        publisher.main(frozen_week16=True)

    assert manifest_path.read_bytes() == previous_manifest
