import json

import pytest

import capture_prospective_snapshot as capture
from datetime import datetime, timezone

from authorization_decisions import load_decision
from operational_authorization_assessment import assess_authorization
from player_model_guard import (
    ModelAuthorizationError,
    assess_feature_request,
    get_authorization_status,
    require_prediction_authorization,
    require_training_authorization,
)
from prospective_evaluation import (
    MINIMUM_ELIGIBLE_RECORDS,
    evaluate_records,
    eligibility_reasons,
)
from prospective_evidence_lifecycle import (
    OutcomeEvidenceStore,
    build_evaluation_pairs,
    classify_observation,
    detect_source_correction,
    verify_game_completion,
)
from prospective_evidence_policy import (
    assess_evidence_decision,
    require_prospective_acquisition,
    require_prospective_storage,
)
from prospective_snapshot import build_source_snapshot
from prospective_snapshot_storage import PermanentSnapshotStore

# Historical fixture: 2024 Week 1, BAL @ KC, kickoff 2024-09-06 00:20 UTC.
KICKOFF = "2024-09-06T00:20:00+00:00"
GAME = "2024_01_BAL_KC"
EARLY = "2024-09-04T15:00:00+00:00"
LATE = "2024-09-05T23:50:00+00:00"
AFTER = "2024-09-06T05:00:00+00:00"

FINAL = {"game_id": GAME, "kickoff_utc": KICKOFF, "status": "final", "home_score": 27, "away_score": 20}

ROSTER_V1 = b"gsis_id,team,status\nA,KC,ACT\nB,KC,ACT\n"
ROSTER_V2 = b"gsis_id,team,status\nA,KC,ACT\nB,KC,INA\nC,KC,ACT\n"
OUTCOME_V1 = b"player_id,passing_yards\nA,200\n"
OUTCOME_V2 = b"player_id,passing_yards\nA,202\n"


def _snapshot(retrieved, content=ROSTER_V1, version=1, supersedes=None):
    return build_source_snapshot(
        {
            "source_id": "nflverse",
            "dataset_id": "weekly_rosters",
            "source_version": "fixture",
            "evidence_record_id": "fixture-1",
            "reference_game_id": GAME,
            "requested_at_utc": retrieved,
            "retrieved_at_utc": retrieved,
            "reference_kickoff_utc": KICKOFF,
        },
        content,
        [GAME],
        version=version,
        supersedes=supersedes,
    )


def _record(store, content, observed=AFTER, version="f", game=FINAL, **kw):
    return store.record(
        game_id=GAME, source_id=kw.get("source_id", "nflverse"),
        dataset_id=kw.get("dataset_id", "results"), source_version=version,
        observed_at_utc=observed, content=content, game=game,
    )


def test_pre_and_post_event_classification():
    assert classify_observation(EARLY, KICKOFF) == "pre_event"
    assert classify_observation(LATE, KICKOFF) == "within_cutoff_window"
    assert classify_observation(AFTER, KICKOFF) == "post_event"
    with pytest.raises(ValueError):
        classify_observation("2024-09-04T15:00:00", KICKOFF)


@pytest.mark.parametrize(
    "game,observed,status,final",
    [
        ({"kickoff_utc": KICKOFF}, EARLY, "scheduled", False),
        ({"kickoff_utc": KICKOFF, "status": "live"}, AFTER, "in_progress", False),
        ({"kickoff_utc": KICKOFF, "status": "suspended"}, AFTER, "suspended", False),
        ({"kickoff_utc": KICKOFF, "status": "postponed"}, AFTER, "postponed", False),
        ({"kickoff_utc": KICKOFF, "status": "canceled"}, AFTER, "cancelled", False),
        ({"kickoff_utc": KICKOFF, "status": "final"}, AFTER, "in_progress", False),
        (FINAL, AFTER, "completed", True),
        ({"kickoff_utc": KICKOFF, "home_score": 1, "away_score": 0}, "2024-09-06T00:40:00+00:00", "in_progress", False),
        # elapsed time and scores alone never establish completion
        ({"kickoff_utc": KICKOFF, "home_score": 1, "away_score": 0}, AFTER, "in_progress", False),
        ({"kickoff_utc": KICKOFF, "status": "live", "home_score": 1, "away_score": 0}, "2024-09-09T00:40:00+00:00", "in_progress", False),
        ({"kickoff_utc": KICKOFF, "status": "mystery"}, AFTER, "unknown", False),
    ],
)
def test_game_completion_states(game, observed, status, final):
    result = verify_game_completion(game, observed)
    assert result["status"] == status and result["final"] is final


def test_scores_without_final_status_are_not_final_even_days_later():
    game = {"kickoff_utc": KICKOFF, "home_score": 1, "away_score": 0}
    result = verify_game_completion(game, "2024-09-20T00:00:00+00:00")
    assert result["final"] is False
    assert result["reasons"] == ["explicit_final_status_required"]


def test_outcome_store_versions_preserves_and_verifies(tmp_path):
    out = OutcomeEvidenceStore(tmp_path / "out")
    first = _record(out, OUTCOME_V1)
    assert first["status"] == "recorded" and first["sequence"] == 1
    assert _record(out, OUTCOME_V1)["status"] == "already_recorded"
    fix = _record(out, OUTCOME_V2, observed="2024-09-10T05:00:00+00:00", version="f2")
    assert fix["status"] == "correction_recorded"
    assert fix["previous_content_sha256"] == first["content_sha256"]
    assert out.load_content("nflverse", "results", GAME, 1) == OUTCOME_V1
    assert out.verify("nflverse", "results", GAME) == {
        "versions": 2, "valid": True, "problems": [],
    }
    assert first["publication_time_authenticated"] is False
    # other source/dataset identity is isolated
    _record(out, OUTCOME_V2, source_id="other")
    assert out.latest("nflverse", "results", GAME)["sequence"] == 2
    assert len(out.latest_for_game(GAME)) == 2


def test_outcome_store_rejections_and_tamper_detection(tmp_path):
    out = OutcomeEvidenceStore(tmp_path / "out")
    with pytest.raises(ValueError):
        _record(out, OUTCOME_V1, observed=EARLY, game={"kickoff_utc": KICKOFF})
    with pytest.raises(ValueError):
        _record(out, b"")
    with pytest.raises(ValueError):
        _record(out, OUTCOME_V1, version=" ")
    with pytest.raises(ValueError):
        _record(out, OUTCOME_V1, source_id="../x")
    with pytest.raises(ValueError):
        _record(out, OUTCOME_V1, observed="2024-09-06T05:00:00")
    for bad in ("..", ".hidden", "CON", "nul.txt", "a/b", "a" * 200):
        with pytest.raises(ValueError):
            _record(out, OUTCOME_V1, dataset_id=bad)
    with pytest.raises(ValueError):
        _record(out, OUTCOME_V1, game={**FINAL, "game_id": "2024_01_OTHER"})
    with pytest.raises(ValueError):
        _record(out, OUTCOME_V1, game={"kickoff_utc": KICKOFF, "status": "live"})
    assert out.latest("nflverse", "results", GAME) is None
    _record(out, OUTCOME_V1)
    with pytest.raises(ValueError):
        _record(out, OUTCOME_V2, observed="2024-09-06T04:00:00+00:00")
    path = tmp_path / "out" / "nflverse" / "results" / GAME / "0001.bin"
    path.write_bytes(b"tampered")
    result = out.verify("nflverse", "results", GAME)
    assert not result["valid"] and "fingerprint_mismatch_at_1" in result["problems"]


def test_lifecycle_pairs_only_pre_event_candidates(tmp_path):
    store = PermanentSnapshotStore(tmp_path / "snapshots")
    out = OutcomeEvidenceStore(tmp_path / "out")
    early = _snapshot(EARLY)
    store.save(early)
    store.save(_snapshot(LATE, ROSTER_V2, 2, early["snapshot_id"]))
    assert early["manifest"]["validation_classification"] == "prospective_candidate"
    assert early["manifest"]["capture_timestamp_authenticated"] is False
    assert build_evaluation_pairs(store, out) == []
    _record(out, OUTCOME_V1)
    _record(out, OUTCOME_V2, observed="2024-09-10T05:00:00+00:00", version="f2")
    pairs = build_evaluation_pairs(store, out)
    assert len(pairs) == 1
    assert pairs[0]["snapshot_id"] == early["snapshot_id"]
    assert pairs[0]["outcome_sequence"] == 2
    assert pairs[0]["evidence_tier"] == "prospective_candidate_unauthenticated"
    assert store.load(early["snapshot_id"])["content"] == ROSTER_V1


def test_source_correction_details():
    diff = detect_source_correction(ROSTER_V1, ROSTER_V2, ["gsis_id"])
    assert diff["added_keys"] == 1 and diff["removed_keys"] == 0
    assert diff["changed_keys"] == 1 and not diff["identical_content"]
    same = detect_source_correction(ROSTER_V1, ROSTER_V1, ["gsis_id"])
    assert same["identical_bytes"] and same["identical_content"]
    reordered = b"gsis_id,team,status\nB,KC,ACT\nA,KC,ACT\n"
    r = detect_source_correction(ROSTER_V1, reordered, ["gsis_id"])
    assert r["identical_content"] and not r["identical_bytes"] and r["reordered_only"]
    cols = detect_source_correction(
        ROSTER_V1, b"gsis_id,team,status,x\nA,KC,ACT,1\nB,KC,ACT,1\n", ["gsis_id"]
    )
    assert cols["columns_added"] == ["x"] and not cols["identical_content"]
    dup = detect_source_correction(
        ROSTER_V1, b"gsis_id,team,status\nA,KC,ACT\nA,KC,INA\nB,KC,ACT\n", ["gsis_id"]
    )
    assert dup["duplicate_keys_new"] == 1 and dup["conflicting_duplicate_keys_new"] == 1
    assert dup["new_rows"] == 3 and dup["changed_keys"] == 1
    nulls = detect_source_correction(
        ROSTER_V1, b"gsis_id,team,status\n,NYJ,DEV\nA,KC,ACT\nB,KC,ACT\n", ["gsis_id"]
    )
    assert nulls["null_key_groups_new"] == 1
    with pytest.raises(ValueError):
        detect_source_correction(ROSTER_V1, ROSTER_V2, ["nope"])
    with pytest.raises(ValueError):
        detect_source_correction(ROSTER_V1, ROSTER_V2, [])


def test_evidence_decision_separates_structure_from_authentication():
    snap = _snapshot(EARLY)
    meta = snap["manifest"]["metadata"]
    decision = assess_evidence_decision(meta, ROSTER_V1)
    assert decision["structural_checks_passed"] is True
    assert decision["authenticated"] is False
    assert decision["evidence_classification"] == (
        "structurally_valid_prospective_candidate"
    )
    assert any(
        r.startswith("external_evidence_missing")
        for r in decision["failure_reasons"]
    )
    assert not any(
        decision[k]
        for k in ("acquisition_authorized", "storage_authorized",
                  "training_authorized", "prediction_authorized")
    )
    late = assess_evidence_decision(_snapshot(LATE)["manifest"]["metadata"], ROSTER_V1)
    assert late["evidence_classification"] == "structurally_invalid"
    bad = assess_evidence_decision(meta, b"tampered")
    assert bad["evidence_classification"] == "structurally_invalid"


def test_external_evidence_is_checked_but_never_authorizes():
    snap = _snapshot(EARLY)
    meta = snap["manifest"]["metadata"]
    sha = meta["content_sha256"]
    good = {
        "type": "x", "verified": True, "verifier": "provider",
        "content_sha256": sha,
    }
    evidence = {
        "capture_timestamp_authenticated": {
            **good, "type": "trusted_time_attestation", "attested_at_utc": EARLY},
        "source_identity_authenticated": {
            **good, "type": "source_identity_attestation"},
        "schedule_publication_verified": {
            **good, "type": "provider_publication_record", "published_at_utc": EARLY},
        "source_publication_verified": {
            **good, "type": "provider_publication_record", "published_at_utc": EARLY},
        "pregame_population_verified": {
            **good, "type": "pregame_population_record"},
        "observation_lineage_verified": {
            **good, "type": "observation_lineage_record"},
    }
    decision = assess_evidence_decision(meta, ROSTER_V1, evidence)
    # caller-supplied flags and verifier names never authenticate
    assert decision["authenticated"] is False
    assert any("untrusted_verifier" in r for r in decision["failure_reasons"])
    trusted = {"provider": lambda check, ev, digest: True}
    decision = assess_evidence_decision(
        meta, ROSTER_V1, evidence, verifiers=trusted)
    assert decision["authenticated"] is True
    assert decision["prediction_authorized"] is False
    rejecting = {"provider": lambda check, ev, digest: False}
    assert not assess_evidence_decision(
        meta, ROSTER_V1, evidence, verifiers=rejecting)["authenticated"]
    raising = {"provider": lambda check, ev, digest: 1 / 0}
    assert not assess_evidence_decision(
        meta, ROSTER_V1, evidence, verifiers=raising)["authenticated"]
    wrong = dict(evidence)
    wrong["source_publication_verified"] = {
        **evidence["source_publication_verified"], "published_at_utc": AFTER}
    assert not assess_evidence_decision(
        meta, ROSTER_V1, wrong, verifiers=trusted)["authenticated"]
    mismatch = dict(evidence)
    mismatch["source_identity_authenticated"] = {
        **good, "type": "source_identity_attestation", "content_sha256": "0" * 64}
    assert not assess_evidence_decision(
        meta, ROSTER_V1, mismatch, verifiers=trusted)["authenticated"]


SHA_A = "a" * 64
OUTCOME_SHA = __import__("hashlib").sha256(OUTCOME_V1).hexdigest()


def _eval_record(**kw):
    base = {
        "player_id": "p", "game_id": GAME, "position": "QB",
        "target": "passing_yards", "model_id": "m", "model_artifact_sha256": SHA_A,
        "training_cutoff": "2023", "input_evidence_class": (
            "authenticated_prospective_observation"),
        "outcome_source_id": "nflverse", "outcome_dataset_id": "results",
        "outcome_sequence": 1, "outcome_content_sha256": OUTCOME_SHA,
        "sealed_at_utc": EARLY,
        "information_cutoff_utc": LATE, "point_estimate": 200.0,
        "lower": 150.0, "upper": 250.0, "observed": 210.0,
        "baseline_estimate": 190.0, "previously_examined": False,
    }
    base.update(kw)
    return base


def _population(n, covered_fraction, games=40, players=40):
    rows = []
    for i in range(n):
        inside = i < covered_fraction * n
        rows.append(_eval_record(
            player_id=f"p{i}", game_id=GAME,
            observed=210.0 if inside else 400.0,
            target="passing_yards",
        ) | {"game_id": f"g{i % games}"})
    return rows


def test_calibration_requires_coverage_and_sample_not_just_count(tmp_path):
    out = OutcomeEvidenceStore(tmp_path / "out")
    for g in range(40):
        gid = f"g{g}"
        out.record(
            game_id=gid, source_id="nflverse", dataset_id="results",
            source_version="f", observed_at_utc=AFTER, content=OUTCOME_V1,
            game={**FINAL, "game_id": gid},
        )
    good = evaluate_records(_population(MINIMUM_ELIGIBLE_RECORDS, 0.80), out)
    entry = next(iter(good["models"].values()))
    assert entry["calibration_classification"] == "calibration_accepted"
    assert good["independent_calibration_established"] is True
    poor = evaluate_records(_population(MINIMUM_ELIGIBLE_RECORDS, 0.55), out)
    assert next(iter(poor["models"].values()))["calibration_classification"] == (
        "coverage_outside_acceptance_band")
    assert poor["independent_calibration_established"] is False
    small = evaluate_records(_population(60, 0.80), out)
    assert next(iter(small["models"].values()))["calibration_classification"] == (
        "insufficient_sample")
    few_games = evaluate_records(
        _population(MINIMUM_ELIGIBLE_RECORDS, 0.80, games=3), out)
    assert few_games["independent_calibration_established"] is False
    # without a verifiable outcome store provenance is unverified
    unverified = evaluate_records(_population(MINIMUM_ELIGIBLE_RECORDS, 0.80))
    assert unverified["eligible_records"] == 0
    assert "outcome_provenance_unverified" in unverified["ineligible_reasons"]
    # outcome version must exist in the store
    stale = [dict(r, outcome_content_sha256="b" * 64)
             for r in _population(MINIMUM_ELIGIBLE_RECORDS, 0.80)]
    assert "outcome_version_not_found" in evaluate_records(stale, out)["ineligible_reasons"]
    # artifact fingerprint must match the known artifact
    mismatched = evaluate_records(
        _population(MINIMUM_ELIGIBLE_RECORDS, 0.80), out,
        known_artifacts={"m": "c" * 64})
    assert "artifact_fingerprint_mismatch" in mismatched["ineligible_reasons"]


def test_evaluation_eligibility_and_metrics(tmp_path):
    out = OutcomeEvidenceStore(tmp_path / "out")
    _record(out, OUTCOME_V1)
    assert eligibility_reasons(_eval_record(), out) == []
    assert "outcome_provenance_unverified" in eligibility_reasons(_eval_record())
    assert "invalid_artifact_fingerprint" in eligibility_reasons(
        _eval_record(model_artifact_sha256="a"))
    assert "input_evidence_not_authenticated" in eligibility_reasons(
        _eval_record(input_evidence_class="prospective_candidate_unauthenticated"))
    assert "estimate_sealed_after_cutoff" in eligibility_reasons(
        _eval_record(sealed_at_utc=AFTER))
    assert "observation_previously_examined" in eligibility_reasons(
        _eval_record(previously_examined=True))
    assert "missing_observed" in eligibility_reasons(_eval_record(observed=None))
    fixtures = evaluate_records(
        [_eval_record(input_evidence_class="historical_fixture")], out)
    assert fixtures["eligible_records"] == 0
    assert fixtures["independent_calibration_established"] is False
    small = evaluate_records([_eval_record()], out)
    entry = next(iter(small["models"].values()))
    assert entry["mae"] == 10.0 and entry["coverage"] == 1.0
    assert entry["calibration_classification"] == "insufficient_sample"
    assert small["independent_calibration_established"] is False
    # one observation repeated many times is still one observation
    repeated = evaluate_records([_eval_record()] * 500, out)
    assert repeated["unique_identities"] == 1
    assert repeated["duplicates_removed"] == 499
    assert repeated["independent_calibration_established"] is False
    conflicting = evaluate_records(
        [_eval_record(), _eval_record(observed=300.0)], out)
    assert conflicting["conflicting_identities_excluded"] == 1
    assert conflicting["eligible_records"] == 0
    assert evaluate_records([])["independent_calibration_established"] is False


def test_outcome_store_interruption_and_correction_history(tmp_path):
    out = OutcomeEvidenceStore(tmp_path / "out")
    first = _record(out, OUTCOME_V1)
    directory = tmp_path / "out" / "nflverse" / "results" / GAME
    # interrupted write: content published, manifest missing
    (directory / "0002.bin").write_bytes(OUTCOME_V2)
    assert out.verify("nflverse", "results", GAME)["problems"] == [
        "orphaned_content:0002.bin"]
    with pytest.raises(ValueError):
        _record(out, OUTCOME_V2, observed="2024-09-10T05:00:00+00:00")
    assert out.latest_for_game(GAME) == []
    (directory / "0002.bin").unlink()
    # leftover temporary file from an interrupted write
    (directory / "0002.json.tmp").write_bytes(b"{")
    assert not out.verify("nflverse", "results", GAME)["valid"]
    assert out.recover("nflverse", "results", GAME) == []
    # incomplete and unreadable manifests are detected
    (directory / "0003.json").write_text("{}", encoding="utf-8")
    assert any(p.startswith("incomplete_manifest")
               for p in out.verify("nflverse", "results", GAME)["problems"])
    (directory / "0003.json").unlink()
    (directory / "0001.json").write_text("{bad", encoding="utf-8")
    assert any(p.startswith("unreadable_manifest")
               for p in out.verify("nflverse", "results", GAME)["problems"])
    (directory / "0001.json").write_text(json.dumps(first), encoding="utf-8")
    # missing content
    (directory / "0001.bin").unlink()
    assert "content_missing_at_1" in out.verify("nflverse", "results", GAME)["problems"]
    (directory / "0001.bin").write_bytes(OUTCOME_V1)
    # original version stays retrievable as of its own time
    _record(out, OUTCOME_V2, observed="2024-09-10T05:00:00+00:00", version="f2")
    assert out.version_as_of(
        "nflverse", "results", GAME, "2024-09-08T00:00:00+00:00")["sequence"] == 1
    assert out.version_as_of(
        "nflverse", "results", GAME, "2024-09-11T00:00:00+00:00")["sequence"] == 2
    assert out.version_as_of(
        "nflverse", "results", GAME, "2024-09-01T00:00:00+00:00") is None


def test_all_authorization_requests_fail_closed(tmp_path):
    for purpose in ("training", "prediction", "shadow_estimation"):
        a = assess_authorization(purpose, {}, decision_directory=tmp_path)
        assert a["authorized"] is False
        assert all(v == "unknown" for v in a["prerequisites"].values())
    # satisfied evidence alone, without a human decision, still denies
    facts = {k: True for k in assess_authorization("training", {})["prerequisites"]}
    a = assess_authorization("training", facts, decision_directory=tmp_path)
    assert a["authorized"] is False and a["restriction_kind"] == "decision_absent"
    # chronological tier is never temporally valid
    a = assess_authorization(
        "training", facts, validation_tier="chronological_research",
        decision_directory=tmp_path)
    assert a["authorized"] is False
    assert a["prerequisites"]["temporal_validity"] == "unsatisfied"


def test_decision_file_validation(tmp_path):
    assert load_decision("model_training", tmp_path)["reason"] == "no_decision_recorded"
    path = tmp_path / "model_training.json"
    path.write_text("{bad", encoding="utf-8")
    assert not load_decision("model_training", tmp_path)["granted"]
    record = {
        "decision_id": "d1", "scope": "model_training", "decision": "granted",
        "decided_by": "h", "decided_at_utc": AFTER, "rationale": "r",
        "evidence_references": ["docs/evidence.md"],
    }
    path.write_text(json.dumps(record), encoding="utf-8")
    assert load_decision("model_training", tmp_path)["granted"]
    for change, reason in [
        ({"scope": "other"}, "decision_scope_mismatch"),
        ({"rationale": ""}, "decision_missing_rationale"),
        ({"decision_id": ""}, "decision_missing_decision_id"),
        ({"evidence_references": []}, "decision_missing_evidence_references"),
        ({"decided_at_utc": "2999-01-01T00:00:00+00:00"}, "decision_dated_in_future"),
        ({"expires_at_utc": "2024-09-07T00:00:00+00:00"}, "decision_expired"),
        ({"decision": "denied"}, "decision_not_granted"),
        ({"revoked": True}, "decision_revoked"),
    ]:
        path.write_text(json.dumps({**record, **change}), encoding="utf-8")
        result = load_decision("model_training", tmp_path)
        assert not result["granted"] and result["reason"] == reason
    # a granted decision for one scope never grants another
    path.write_text(json.dumps(record), encoding="utf-8")
    assert load_decision("operational_prediction", tmp_path)["reason"] == (
        "no_decision_recorded")
    with pytest.raises(ValueError):
        load_decision("bogus", tmp_path)


def test_prerequisites_are_assessed_individually(tmp_path):
    facts = {"feature_eligibility": True, "artifact_integrity": False}
    a = assess_authorization("prediction", facts, decision_directory=tmp_path)
    assert a["prerequisites"]["feature_eligibility"] == "satisfied"
    assert a["prerequisites"]["artifact_integrity"] == "unsatisfied"
    assert a["prerequisites"]["source_freshness"] == "unknown"
    assert a["authorized"] is False
    assert "prerequisite_unsatisfied:artifact_integrity" in a["reasons"]
    assert "prerequisite_unknown:source_freshness" in a["reasons"]
    with pytest.raises(ValueError):
        assess_authorization("bogus", {})
    # a fully satisfied fixture with a valid decision file in a temporary
    # directory is recognized, but the repository's own guard is unaffected
    (tmp_path / "operational_prediction.json").write_text(json.dumps({
        "decision_id": "d", "scope": "operational_prediction",
        "decision": "granted", "decided_by": "h", "decided_at_utc": AFTER,
        "rationale": "r", "evidence_references": ["e"],
    }), encoding="utf-8")
    all_true = {k: True for k in a["prerequisites"]}
    assert assess_authorization(
        "prediction", all_true, decision_directory=tmp_path)["authorized"] is True
    with pytest.raises(ModelAuthorizationError):
        require_prediction_authorization("QB", "passing_yards")


def test_guard_still_denies_everything_and_reports_reasons():
    with pytest.raises(ModelAuthorizationError):
        require_prediction_authorization("QB", "passing_yards")
    with pytest.raises(ModelAuthorizationError):
        require_training_authorization("QB", "passing_yards", ["x"])
    with pytest.raises(PermissionError):
        require_prospective_acquisition()
    with pytest.raises(PermissionError):
        require_prospective_storage()
    status = get_authorization_status()
    assert status["training_authorized"] is False
    assert status["prediction_authorized"] is False
    result = assess_feature_request([])
    assert "empty_feature_selection" in result["authorization_reasons"]
    assert result["training_authorized"] is False
    assert result["feature_selection_valid"] is False


def test_capture_uses_actual_retrieval_clock_and_records_game_ids(tmp_path):
    store = PermanentSnapshotStore(tmp_path)
    schedule = (
        b"game_id,season,gameday,gametime,home_score,away_score\n"
        b"f1,2026,2026-12-20,13:00,,\n"
    )
    now = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)
    results = capture.capture_snapshots(
        store,
        lambda url: (schedule if url.endswith("games.csv") else b"x,y\n1,2\n", "v"),
        now,
    )
    assert all(r["applicable_games"] == 1 for r in results)
    for manifest in store.list_manifests():
        assert manifest["applicable_game_ids"] == ["f1"]
        retrieved = manifest["metadata"]["retrieved_at_utc"]
        assert retrieved.startswith("2026-12-")
        assert not retrieved.startswith("2026-12-17T12:00:00")
