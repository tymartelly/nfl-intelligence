import json

import joblib
import pytest

import contextual_model_contract as contract_module
from contextual_model_contract import ContractError, feature_entry, select_contract, validate_contract
from contextual_candidate_helpers import make_candidate


def test_valid_contract_and_artifact_verify_and_select_only_when_owner_pinned(tmp_path):
    candidate = make_candidate(tmp_path)
    validate_contract(candidate["contract"], candidate["artifact"])
    record = select_contract("QB", "passing_yards", {candidate["sha256"]}, tmp_path)
    assert record.contract["contract_id"] == candidate["contract"]["contract_id"]
    assert [e["name"] for e in record.contract["feature_manifest"]] == candidate["names"]
    with pytest.raises(ContractError, match="pinned by an owner decision"):
        select_contract("QB", "passing_yards", {"0" * 64}, tmp_path)
    with pytest.raises(ContractError, match="No contextual candidate contract"):
        select_contract("RB", "rushing_yards", {candidate["sha256"]}, tmp_path)


@pytest.mark.parametrize("feature_id,window", [
    ("expected_offensive_snap_count", None),
    ("forecast_dewpoint_f", None),
    ("ngs_receiving_avg_separation", None),
    ("not_a_feature", None),
    ("team_rest_days", "last_3"),
    ("opponent_epa_allowed_passing", None),
    ("opponent_epa_allowed_passing", "last_2"),
    ("last_3_attempts_mean", "last_3"),
])
def test_placeholders_unknown_features_and_wrong_windows_cannot_enter_a_contract(feature_id, window):
    with pytest.raises(ContractError):
        feature_entry(feature_id, window)


def test_snap_features_are_labeled_as_observed_not_expected_workload():
    entry = feature_entry("prior_offensive_snaps_mean", "last_3")
    assert entry["semantics"] == "observed_prior_workload_not_an_expected_workload_estimate"
    assert feature_entry("team_rest_days")["semantics"] == "observed_statistic"


def _tamper(candidate, **changes):
    contract = json.loads(json.dumps(candidate["contract"]))
    contract.update(changes)
    return contract


@pytest.mark.parametrize("changes,message", [
    ({"target": "passing_tds", "outcome_type": "count"}, "identifier"),
    ({"missing_value_policy": "impute_training_median"}, "reject-on-missing|identifier"),
    ({"strict_point_in_time_eligible": True}, "overstates|identifier"),
    ({"operational_prediction_authorized": True}, "overstates|identifier"),
    ({"independent_validation_established": True}, "overstates|identifier"),
    ({"artifact_file": "..\\evil.joblib"}, "plain file name|identifier"),
    ({"input_season_policy": {"inference_season": 2026, "same_season_windows": True,
                               "previous_season_fallbacks": True}}, "season policy|identifier"),
    ({"model_kind": "other"}, "contextual candidate|identifier"),
])
def test_tampered_contracts_are_rejected(tmp_path, changes, message):
    candidate = make_candidate(tmp_path)
    with pytest.raises(ContractError, match=message):
        validate_contract(_tamper(candidate, **changes))


def test_contract_must_declare_the_same_season_policy_even_with_a_recomputed_identifier(tmp_path):
    candidate = make_candidate(tmp_path)
    contract = _tamper(candidate, input_season_policy={
        "inference_season": 2025, "same_season_windows": True, "previous_season_fallbacks": False})
    contract["contract_id"] = contract_module.expected_contract_id(contract)
    with pytest.raises(ContractError, match="season policy"):
        validate_contract(contract)
    contract = _tamper(candidate, missing_value_policy="impute")
    contract["contract_id"] = contract_module.expected_contract_id(contract)
    with pytest.raises(ContractError, match="reject-on-missing"):
        validate_contract(contract)


def test_feature_manifest_must_match_the_catalog_and_be_unique(tmp_path):
    candidate = make_candidate(tmp_path)
    contract = _tamper(candidate)
    contract["feature_manifest"][1]["group"] = "weather"
    contract["contract_id"] = contract_module.expected_contract_id(contract)
    with pytest.raises(ContractError, match="does not match the catalog"):
        validate_contract(contract)
    contract = _tamper(candidate)
    contract["feature_manifest"].append(dict(contract["feature_manifest"][0]))
    contract["contract_id"] = contract_module.expected_contract_id(contract)
    with pytest.raises(ContractError, match="Duplicate"):
        validate_contract(contract)


def test_artifact_must_match_its_recorded_fingerprint_width_and_order(tmp_path):
    candidate = make_candidate(tmp_path)
    candidate["artifact"].write_bytes(candidate["artifact"].read_bytes() + b"x")
    with pytest.raises(ContractError, match="fingerprint"):
        validate_contract(candidate["contract"], candidate["artifact"])
    reordered = make_candidate(
        tmp_path, run="20261219_000001_000000",
        column_order=list(reversed(make_candidate(tmp_path, run="scratch")["names"])),
    )
    with pytest.raises(ContractError, match="input order"):
        validate_contract(reordered["contract"], reordered["artifact"])
    narrow = make_candidate(tmp_path, run="20261219_000002_000000")
    pipeline = joblib.load(narrow["artifact"])
    assert pipeline.n_features_in_ == 3


def test_contract_directory_discovery_ignores_invalid_files(tmp_path):
    candidate = make_candidate(tmp_path)
    broken = tmp_path / "20261219_000009_000000"
    broken.mkdir()
    (broken / "bad.contract.json").write_text("{not json", encoding="utf-8")
    records, problems = contract_module.discover_contracts(tmp_path)
    assert [r.contract["contract_id"] for r in records] == [candidate["contract"]["contract_id"]]
    assert len(problems) == 1


def test_reference_to_a_frozen_model_is_required(tmp_path):
    candidate = make_candidate(tmp_path)
    contract = _tamper(candidate, frozen_reference={"dataset_id": "x"})
    contract["contract_id"] = contract_module.expected_contract_id(contract)
    with pytest.raises(ContractError, match="Frozen reference"):
        validate_contract(contract)
