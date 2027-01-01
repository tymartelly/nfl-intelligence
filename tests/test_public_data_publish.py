import io
import hashlib
import json
import threading
from concurrent.futures import ThreadPoolExecutor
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


def test_nba_database_reupload_follows_pointer_file_hash():
    previous = {
        "assets": {
            "nba_working.duckdb": {"sha256": "old-file", "content_digest": "same"},
            "nfl_current.duckdb": {"sha256": "nfl-old", "size": 1, "content_digest": "nfl-same"},
        }
    }
    entries = {
        "nba_working.duckdb": {"sha256": "new-file", "content_digest": "same"},
        "nfl_current.duckdb": {"sha256": "nfl-new", "content_digest": "nfl-same"},
    }

    assert publisher.changed_assets(entries, previous) == ["nba_working.duckdb"]

    publisher.preserve_unchanged_database_hashes(entries, previous)
    assert entries["nba_working.duckdb"]["sha256"] == "new-file"
    assert entries["nfl_current.duckdb"]["sha256"] == "nfl-old"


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


def test_nba_runtime_assets_are_rebased_without_mutating_sources(
    tmp_path,
    monkeypatch,
):
    source_hash = "a" * 64
    public_hash = "b" * 64
    runtime_dir = tmp_path / "source"
    depth_dir = runtime_dir / "depth"
    depth_dir.mkdir(parents=True)
    depth_files = {
        "player_positions.csv": b"player_id,team_id\n1,2\n",
        "espn_rosters.csv": b"espn_id,team_id\n3,2\n",
        "espn_depth_charts.csv": b"espn_id,position\n3,PG\n",
    }
    for filename, payload in depth_files.items():
        (depth_dir / filename).write_bytes(payload)

    availability_path = runtime_dir / "availability.csv"
    availability_path.write_bytes(b"game_id,status\n1,OUT\n")
    injury_pdf_path = runtime_dir / "injury.pdf"
    injury_pdf_path.write_bytes(b"official injury source")
    dvp_path = runtime_dir / "dvp.csv"
    dvp_path.write_bytes(b"opponent_id,position,target\n1,PG,pts\n")

    depth_report = {
        "database_sha256": source_hash,
        "output_directory": r"C:\local\data\nba\depth_charts\snapshot",
        "position_file_sha256": hashlib.sha256(
            depth_files["player_positions.csv"]
        ).hexdigest(),
    }
    injury_report = {
        "database_sha256": source_hash,
        "directory": r"C:\local\data\nba\automation\injuries",
        "availability_file": r"C:\local\data\nba\automation\availability.csv",
        "availability_sha256": hashlib.sha256(
            availability_path.read_bytes()
        ).hexdigest(),
    }
    injury_download = {
        "pdf": r"C:\local\data\nba\automation\injury.pdf",
        "sha256": hashlib.sha256(injury_pdf_path.read_bytes()).hexdigest(),
    }
    dvp_report = {
        "data_file": r"C:\local\data\nba\defensive_matchups\dvp.csv",
        "data_sha256": hashlib.sha256(dvp_path.read_bytes()).hexdigest(),
        "approved_for_dashboard": False,
    }
    sources = {
        "pointer": {"database_sha256": source_hash},
        "nba_runtime": {
            "depth_chart_report": depth_report,
            "depth_chart_files": {
                name: depth_dir / name for name in depth_files
            },
            "injury_report": injury_report,
            "injury_download": injury_download,
            "availability_path": availability_path,
            "injury_pdf_path": injury_pdf_path,
            "dvp_report": dvp_report,
            "dvp_path": dvp_path,
        },
    }
    export_dir = tmp_path / "public_export"
    export_dir.mkdir()
    monkeypatch.setattr(publisher, "EXPORT_DIR", export_dir)
    entries = {}

    publisher._add_nba_runtime_assets(sources, entries, public_hash)

    exported_depth = json.loads(
        (export_dir / "nba_depth_chart_latest.json").read_text(
            encoding="utf-8"
        )
    )
    assert exported_depth["database_sha256"] == public_hash
    assert exported_depth["source_database_sha256"] == source_hash
    assert exported_depth["output_directory"] == (
        publisher.NBA_DEPTH_CHART_PUBLIC_DIR
    )
    assert exported_depth["position_file_sha256"] == (
        depth_report["position_file_sha256"]
    )
    assert depth_report["database_sha256"] == source_hash

    exported_injuries = json.loads(
        (export_dir / "nba_latest_normalized_injuries.json").read_text(
            encoding="utf-8"
        )
    )
    exported_download = json.loads(
        (export_dir / "nba_latest_injury_download.json").read_text(
            encoding="utf-8"
        )
    )
    exported_dvp = json.loads(
        (export_dir / "nba_full_game_dvp_latest.json").read_text(
            encoding="utf-8"
        )
    )
    assert exported_injuries["database_sha256"] == public_hash
    assert exported_injuries["availability_file"] == ASSET_TARGETS[
        "nba_injury_availability.csv"
    ]
    assert exported_download["pdf"] == ASSET_TARGETS[
        "nba_injury_report_pdf.pdf"
    ]
    assert exported_dvp["data_file"] == ASSET_TARGETS[
        "nba_full_game_dvp.csv"
    ]
    assert exported_dvp["approved_for_dashboard"] is False
    assert (export_dir / "nba_injury_report_pdf.pdf").read_bytes() == (
        injury_pdf_path.read_bytes()
    )
    assert (export_dir / "nba_full_game_dvp.csv").read_bytes() == (
        dvp_path.read_bytes()
    )


def test_public_bootstrap_fetch_is_safe_for_concurrent_writes(
    tmp_path,
    monkeypatch,
):
    barrier = threading.Barrier(2)
    payload = b"published asset"

    class SynchronizedResponse(io.BytesIO):
        def read(self, size=-1):
            barrier.wait(timeout=5)
            return super().read(size)

    monkeypatch.setattr(
        bootstrap.urllib.request,
        "urlopen",
        lambda url, timeout: SynchronizedResponse(payload),
    )
    destination = tmp_path / "asset.bin"

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(
                lambda _: bootstrap._fetch("asset.bin", destination),
                range(2),
            )
        )

    assert results == [None, None]
    assert destination.read_bytes() == payload


def test_public_bootstrap_concurrent_installs_are_serialized(
    tmp_path,
    monkeypatch,
):
    root = tmp_path
    target_path = root / "data" / "asset.bin"
    payload = b"published asset"
    manifest = {
        "assets": {
            "asset.bin": {
                "sha256": hashlib.sha256(payload).hexdigest(),
            },
        },
    }
    manifest_bytes = json.dumps(manifest).encode("utf-8")
    downloaded = []
    download_lock = threading.Lock()

    def fake_fetch(name, destination):
        destination.parent.mkdir(parents=True, exist_ok=True)
        with download_lock:
            downloaded.append(name)
        if name == "manifest.json":
            destination.write_bytes(manifest_bytes)
            return
        destination.write_bytes(payload)

    monkeypatch.setattr(bootstrap, "_should_run", lambda: True)
    monkeypatch.setattr(bootstrap, "ROOT", root)
    monkeypatch.setattr(bootstrap, "MANIFEST_NAME", "manifest.json")
    monkeypatch.setattr(
        bootstrap,
        "ASSET_TARGETS",
        {"asset.bin": "data/asset.bin"},
    )
    monkeypatch.setattr(
        bootstrap,
        "MARKER",
        root / "data" / "public_cache" / "installed.json",
    )
    monkeypatch.setattr(bootstrap, "_fetch", fake_fetch)
    monkeypatch.setattr(bootstrap, "_rewrite_pointer", lambda: None)
    monkeypatch.setattr(bootstrap, "_rebase_nba_snapshot", lambda: None)

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(
                lambda _: bootstrap.ensure_public_data(),
                range(2),
            )
        )

    assert results.count(True) == 1
    assert results.count(False) == 1
    assert downloaded.count("manifest.json") == 2
    assert downloaded.count("asset.bin") == 1
    assert target_path.read_bytes() == payload
    assert not list(target_path.parent.glob(".*.download"))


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
