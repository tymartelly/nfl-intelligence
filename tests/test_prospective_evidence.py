from datetime import datetime, timezone

import pytest
from streamlit.testing.v1 import AppTest

import capture_prospective_snapshot as capture
import research_monitoring
from player_model_guard import (
    ModelAuthorizationError,
    require_prediction_authorization,
)
from prospective_snapshot import build_source_snapshot
from prospective_snapshot_storage import PermanentSnapshotStore

NOW = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)

SCHEDULE = (
    b"game_id,season,gameday,gametime,home_score,away_score\n"
    b"played,2026,2026-12-10,20:15,10,7\n"
    b"started,2026,2026-12-17,07:00,,\n"
    b"future_a,2026,2026-12-20,13:00,,\n"
    b"future_b,2026,2026-12-21,20:15,,\n"
)


def _metadata(retrieved="2026-12-17T12:00:00+00:00"):
    return {
        "source_id": "nflverse",
        "dataset_id": "schedules",
        "source_version": "v",
        "evidence_record_id": "r1",
        "reference_game_id": "future_a",
        "requested_at_utc": "2026-12-17T11:59:00+00:00",
        "retrieved_at_utc": retrieved,
        "reference_kickoff_utc": "2026-12-20T18:00:00+00:00",
    }


def test_source_snapshot_is_immutable_and_versioned(tmp_path):
    store = PermanentSnapshotStore(tmp_path)
    first = build_source_snapshot(_metadata(), b"one", ["future_a"])
    assert first["manifest"]["validation_classification"] == "prospective_candidate"
    assert store.save(first)["storage_status"] == "stored"
    assert store.save(first)["storage_status"] == "already_present"

    number, earlier = store.next_version("nflverse", "schedules")
    assert (number, earlier) == (2, first["snapshot_id"])
    second = build_source_snapshot(
        _metadata(), b"two", ["future_a"], version=2, supersedes=earlier
    )
    store.save(second)
    assert store.load(first["snapshot_id"])["content"] == b"one"

    orphan = build_source_snapshot(
        _metadata(), b"three", ["future_a"], version=2, supersedes="0" * 64
    )
    with pytest.raises(ValueError):
        store.save(orphan)

    (tmp_path / first["snapshot_id"] / "content.bin").write_bytes(b"tampered")
    with pytest.raises(ValueError):
        store.load(first["snapshot_id"])


def test_late_retrieval_is_not_a_prospective_candidate_and_authorization_locked():
    late = build_source_snapshot(
        _metadata("2026-12-20T17:30:00+00:00"), b"x", ["future_a"]
    )
    manifest = late["manifest"]
    assert manifest["validation_classification"] == "rejected_structural"
    assert "retrieval_after_cutoff" in manifest["rejection_reasons"]
    assert manifest["prediction_authorized"] is False
    assert manifest["training_authorized"] is False
    with pytest.raises(PermissionError):
        build_source_snapshot(
            {**_metadata(), "source_id": "unregistered"}, b"x", ["future_a"]
        )


def test_capture_stores_each_source_once_and_versions_changes(tmp_path):
    store = PermanentSnapshotStore(tmp_path)
    calls = []

    def fetch(url):
        calls.append(url)
        content = SCHEDULE if url.endswith("games.csv") else b"data," + url.encode()
        return content, "version-1"

    first = capture.capture_snapshots(store, fetch, NOW)
    assert [item["status"] for item in first] == ["stored"] * 3
    assert all(item["applicable_games"] == 2 for item in first)

    again = capture.capture_snapshots(store, fetch, NOW)
    assert [item["status"] for item in again] == ["unchanged"] * 3
    assert len(store.list_snapshot_ids()) == 3

    changed = capture.capture_snapshots(
        store,
        lambda url: (SCHEDULE + b"\n", "version-2")
        if url.endswith("games.csv")
        else fetch(url),
        NOW,
    )
    assert changed[0]["status"] == "stored" and changed[0]["version"] == 2


def test_prediction_authorization_is_denied_unconditionally():
    with pytest.raises(ModelAuthorizationError):
        require_prediction_authorization("QB", "passing_yards")


def test_monitoring_reports_actual_evidence():
    status = research_monitoring.build_research_monitoring_status()
    assert status["artifact_hash_matches"] == status["model_artifacts_total"] == 25
    assert status["historical_calibration_within_band"] == 50
    assert status["independent_calibration_established"] is False
    assert status["prospective_observed_outcomes_evaluated"] == 0


def test_upcoming_mode_distinguishes_shadow_from_operational():
    script = """
import streamlit as st
from player_dashboard_quality import render_operational_status
render_operational_status()
"""
    at = AppTest.from_string(script).run(timeout=120)
    assert not at.exception
    assert any(
        "Experimental prospective-shadow estimates"
        in item.value
        for item in at.info
    )
    assert any(
        "Operational production remains" in item.value
        or "Operational-production authorization" in item.value
        for item in at.caption
    )
    assert any("Unresolved requirements" in item.value for item in at.markdown)
