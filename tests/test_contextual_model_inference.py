import duckdb
import joblib
import pandas as pd
import pytest

import contextual_model_inference as inference
import database
import player_runtime_evidence
from contextual_candidate_helpers import make_candidate, write_shadow_decision
from contextual_model_inference import (
    ContextualInferenceError,
    infer_contextual_experimental_projection,
    infer_contextual_shadow,
)

GAME = "2026_09_AAA_BBB"
CUTOFF = pd.Timestamp("2026-09-24T23:15:00Z")
KICKOFF = pd.Timestamp("2026-09-25T00:15:00Z")
FEATURES = (
    ("last_3_attempts_mean", None),
    ("opponent_epa_allowed_passing", "last_5"),
    ("team_rest_days", None),
)
FACTS = {name: True for name in (
    "feature_eligibility", "dataset_eligibility", "model_compatibility",
    "artifact_integrity", "temporal_validity", "evidence_completeness",
    "source_freshness", "chronological_validity", "player_eligibility",
)}


def _row(feature_id, window, value, **overrides):
    row = {
        "feature_id": feature_id, "window": window, "value": value, "season": 2026,
        "source_game_ids": ["2026_08_AAA_CCC"], "observation_cutoff_utc": CUTOFF.isoformat(),
        "pregame_feature_eligible": True, "source_dataset": "prediction_pbp_archive",
        "source_timestamp_utc": "2026-09-20T00:00:00+00:00", "feature_group": "x",
    }
    row.update(overrides)
    return row


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    candidate = make_candidate(tmp_path / "models", features=FEATURES)
    decisions = write_shadow_decision(tmp_path / "decisions", [candidate["sha256"]])
    schedule = tmp_path / "current.duckdb"
    with duckdb.connect(str(schedule)) as con:
        con.execute("CREATE TABLE schedules (season INTEGER, game_id VARCHAR, gameday VARCHAR, gametime VARCHAR)")
        con.executemany("INSERT INTO schedules VALUES (?,?,?,?)", [
            (2026, GAME, "2026-09-24", "20:15"),
            (2026, "2026_08_AAA_CCC", "2026-09-17", "20:15"),
            (2025, "2025_09_AAA_BBB", "2025-09-24", "20:15"),
        ])
    monkeypatch.setattr(database, "CURRENT_DB_PATH", schedule)
    state = {"values": {"epa": 0.2, "rest": 7.0, "attempts": 33.0}, "rows": None, "facts": dict(FACTS)}

    def build_rows(game_id, player_id, team, cutoff, *, position, window, season):
        assert season == 2026 and window in ("last_5", "season_to_date")
        rows = state["rows"] if state["rows"] is not None else [
            _row("opponent_epa_allowed_passing", "last_5", state["values"]["epa"]),
            _row("team_rest_days", None, state["values"]["rest"],
                 source_game_ids=["2026_08_AAA_CCC"], source_dataset="schedules"),
        ]
        return {"features": rows}

    monkeypatch.setattr(inference, "build_contextual_research_features", build_rows)
    monkeypatch.setattr(
        inference, "build_pregame_features",
        lambda *args, **kwargs: {"features": {"last_3_attempts_mean": state["values"]["attempts"]}},
    )
    monkeypatch.setattr(
        player_runtime_evidence, "assess_runtime_evidence",
        lambda **kwargs: {"facts": state["facts"], "shadow_readiness": {"scope_authorized": True}},
    )

    def run(**overrides):
        arguments = dict(
            position="QB", outcome="passing_yards", game_id=GAME, player_id="P1", team="AAA",
            cutoff_utc=CUTOFF, kickoff_utc=KICKOFF,
            contract_directory=tmp_path / "models", decision_directory=decisions,
        )
        arguments.update(overrides)
        return infer_contextual_shadow(**arguments)

    return type("Scenario", (), {
        "candidate": candidate, "state": state, "run": staticmethod(run),
        "decisions": decisions, "tmp": tmp_path,
    })


def test_estimate_comes_from_the_contextual_model_with_inputs_in_contract_order(scenario):
    result = scenario.run()
    names = scenario.candidate["names"]
    expected = scenario.candidate["pipeline"].predict(
        pd.DataFrame([[33.0, 0.2, 7.0]], columns=names))[0]
    assert result["estimate"] == pytest.approx(float(expected))
    assert [item["name"] for item in result["features_consumed"]] == names
    assert result["groups_consumed"] == ["defensive_epa", "original_rolling", "rest_days"]
    assert result["model_kind"] == "contextual_candidate"
    assert result["artifact_sha256"] == scenario.candidate["contract"]["artifact_sha256"]
    assert result["contract_file_sha256"] == scenario.candidate["sha256"]
    assert result["interval_80"] == [result["estimate"] - 20.0, result["estimate"] + 25.0]
    assert result["input_season"] == 2026
    assert result["research_classification"] == "prospective_shadow_contextual_experimental"
    for flag in ("independent_validation_established", "operational_prediction_authorized",
                 "prediction_authorized"):
        assert result[flag] is False


def test_output_responds_to_each_trained_contextual_input(scenario):
    baseline = scenario.run()["estimate"]
    scenario.state["values"]["epa"] = 0.9
    changed_epa = scenario.run()["estimate"]
    assert changed_epa != pytest.approx(baseline)
    scenario.state["values"]["attempts"] = 20.0
    assert scenario.run()["estimate"] != pytest.approx(changed_epa)
    expected = joblib.load(scenario.candidate["artifact"]).predict(
        pd.DataFrame([[20.0, 0.9, 7.0]], columns=scenario.candidate["names"]))[0]
    assert scenario.run()["estimate"] == pytest.approx(float(expected))


def test_actual_repository_state_denies_contextual_inference():
    with pytest.raises(ContextualInferenceError, match="No contextual contract for QB/passing_yards is pinned"):
        infer_contextual_shadow(
            position="QB", outcome="passing_yards", game_id=GAME, player_id="P1",
            team="PHI", cutoff_utc=CUTOFF, kickoff_utc=KICKOFF,
        )


def test_denied_without_an_active_shadow_decision_or_pinned_contract(scenario):
    (scenario.decisions / "prospective_shadow_estimation.json").unlink()
    with pytest.raises(ContextualInferenceError, match="No active shadow decision"):
        scenario.run()
    write_shadow_decision(scenario.decisions, [])
    with pytest.raises(ContextualInferenceError, match="does not pin any contextual model contract"):
        scenario.run()
    write_shadow_decision(scenario.decisions, ["0" * 64])
    with pytest.raises(ContextualInferenceError, match="pinned by an owner decision"):
        scenario.run()


def test_a_pinned_contract_that_failed_its_eligibility_rule_is_refused(scenario):
    weak = make_candidate(scenario.tmp / "weak", features=FEATURES, inference_eligible=False)
    write_shadow_decision(scenario.decisions, [weak["sha256"]])
    with pytest.raises(ContextualInferenceError, match="eligibility rule"):
        scenario.run(contract_directory=scenario.tmp / "weak")


def test_experimental_projection_allows_technical_inference_without_superiority_gate(scenario):
    weak = make_candidate(scenario.tmp / "weak", features=FEATURES, inference_eligible=False)
    decisions = write_shadow_decision(
        scenario.tmp / "experimental_decisions",
        [weak["sha256"]],
        scope="experimental_statistical_projection",
    )
    scenario.state["rows"] = [
        _row("opponent_epa_allowed_passing", "last_5", 0.2, pregame_feature_eligible=False),
        _row("team_rest_days", None, 7.0, source_game_ids=["2026_08_AAA_CCC"], source_dataset="schedules",
             pregame_feature_eligible=False),
    ]
    result = infer_contextual_experimental_projection(
        position="QB", outcome="passing_yards", game_id=GAME, player_id="P1", team="AAA",
        cutoff_utc=CUTOFF, kickoff_utc=KICKOFF,
        contract_directory=scenario.tmp / "weak", decision_directory=decisions,
    )
    assert result["contract_file_sha256"] == weak["sha256"]
    assert result["statistical_eligibility"] is False
    assert result["authorization_purpose"] == "experimental_projection"
    assert all(item["authenticated_pregame"] is False for item in result["features_consumed"] if item["source"] != "rolling")


def test_artifact_changed_after_approval_is_refused(scenario):
    artifact = scenario.candidate["artifact"]
    artifact.write_bytes(artifact.read_bytes() + b"tamper")
    with pytest.raises(ContextualInferenceError, match="fingerprint"):
        scenario.run()


def test_only_2026_games_with_matching_kickoff_are_accepted(scenario):
    with pytest.raises(ContextualInferenceError, match="2026-season"):
        scenario.run(game_id="2025_09_AAA_BBB")
    with pytest.raises(ContextualInferenceError, match="kickoff does not match"):
        scenario.run(kickoff_utc=KICKOFF + pd.Timedelta(hours=1))
    with pytest.raises(ContextualInferenceError, match="Unknown or non-unique"):
        scenario.run(game_id="nope")
    with pytest.raises(ContextualInferenceError, match="before kickoff"):
        scenario.run(cutoff_utc=KICKOFF)
    with pytest.raises(ContextualInferenceError, match="Timezone-aware"):
        scenario.run(cutoff_utc="2026-09-24T23:15:00")


def test_unverified_runtime_evidence_blocks_the_estimate(scenario):
    scenario.state["facts"]["temporal_validity"] = False
    scenario.state["facts"]["evidence_completeness"] = False
    with pytest.raises(ContextualInferenceError, match="denied"):
        scenario.run()


@pytest.mark.parametrize("rows,message", [
    ([("team_rest_days", None, 7.0, {})], "opponent_epa_allowed_passing__last_5: not produced"),
    ([("opponent_epa_allowed_passing", "last_5", None, {}), ("team_rest_days", None, 7.0, {})], "missing"),
    ([("opponent_epa_allowed_passing", "last_5", float("nan"), {}), ("team_rest_days", None, 7.0, {})], "missing"),
    ([("opponent_epa_allowed_passing", "last_5", 0.2, {"season": 2025}), ("team_rest_days", None, 7.0, {})], "not a 2026 observation"),
    ([("opponent_epa_allowed_passing", "last_5", 0.2, {"source_game_ids": ["2025_09_AAA_BBB"]}), ("team_rest_days", None, 7.0, {})], "outside prior same-season games"),
    ([("opponent_epa_allowed_passing", "last_5", 0.2, {"source_game_ids": [GAME]}), ("team_rest_days", None, 7.0, {})], "outside prior same-season games"),
    ([("opponent_epa_allowed_passing", "last_5", 0.2, {"pregame_feature_eligible": False}), ("team_rest_days", None, 7.0, {})], "unauthenticated"),
    ([("opponent_epa_allowed_passing", "last_5", 0.2, {"observation_cutoff_utc": "2026-09-25T01:00:00+00:00"}), ("team_rest_days", None, 7.0, {})], "after the pregame cutoff"),
])
def test_inputs_must_be_present_same_season_prior_and_authenticated(scenario, rows, message):
    scenario.state["rows"] = [_row(name, window, value, **extra) for name, window, value, extra in rows]
    with pytest.raises(ContextualInferenceError, match=message):
        scenario.run()


def test_the_scheduled_home_indicator_may_cite_the_target_game_but_no_statistic_may(scenario, tmp_path):
    candidate = make_candidate(
        tmp_path / "home", features=(("last_3_attempts_mean", None), ("home_indicator", None)),
        run="20261219_000010_000000")
    decisions = write_shadow_decision(tmp_path / "home_decisions", [candidate["sha256"]])
    scenario.state["rows"] = [_row("home_indicator", None, 1.0, source_game_ids=[GAME], source_dataset="schedules")]
    result = infer_contextual_shadow(
        position="QB", outcome="passing_yards", game_id=GAME, player_id="P1", team="AAA",
        cutoff_utc=CUTOFF, kickoff_utc=KICKOFF,
        contract_directory=tmp_path / "home", decision_directory=decisions)
    assert [e["name"] for e in result["features_consumed"]] == ["last_3_attempts_mean", "home_indicator"]
