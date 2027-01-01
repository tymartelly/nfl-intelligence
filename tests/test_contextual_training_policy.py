import json

import pytest

import contextual_training_policy as policy
from contextual_training_policy import (
    FEATURE_GROUPS, POLICY_ID, RetrospectiveTrainingDenied, assess_retrospective_training,
    owner_decision_template, require_retrospective_training,
)

TARGETS = ["QB:passing_yards", "WR:receptions"]
FACTS = {name: True for name in policy.REQUIRED_FACTS}


def _write(directory, **overrides):
    directory.mkdir(parents=True, exist_ok=True)
    record = {
        "decision_id": "test-training", "scope": "model_training", "decision": "granted",
        "decided_by": "test_owner", "decided_at_utc": "2026-01-01T00:00:00+00:00",
        "rationale": "test", "evidence_references": ["test"],
        "training_kind": "retrospective_research", "policy_id": POLICY_ID,
        "operational_use_authorized": False, "strict_point_in_time_claimed": False,
        "approved_feature_groups": list(FEATURE_GROUPS),
        "approved_targets": TARGETS, "min_training_season": 2026, "max_training_season": 2026,
    }
    record.update(overrides)
    (directory / "model_training.json").write_text(json.dumps(record), encoding="utf-8")
    return directory


def _assess(directory, facts=FACTS, **kwargs):
    return assess_retrospective_training(
        facts, targets=kwargs.get("targets", TARGETS),
        feature_groups=kwargs.get("feature_groups", ["elo", "original_rolling"]),
        training_seasons=kwargs.get("training_seasons", [2026]), decision_directory=directory,
    )


def test_registered_contextual_rolling_and_season_average_groups():
    assert len(FEATURE_GROUPS) == 21
    assert len(set(FEATURE_GROUPS)) == 21

    expected = {
        "opponent_defense",
        "defense_against_positions",
        "defensive_epa",
        "offensive_epa",
        "weather",
        "wind",
        "stadium_and_roof",
        "home_field",
        "expected_snaps",
        "expected_playing_time",
        "starting_role_changes",
        "target_share",
        "red_zone_usage",
        "rest_days",
        "next_gen_stats",
        "historical_matchup",
        "offensive_tendencies",
        "opponent_pressure",
        "elo",
        "original_rolling",
        "season_average",
    }

    assert set(FEATURE_GROUPS) == expected


def test_the_recorded_repository_decision_authorizes_only_the_2026_research_scope():
    from pathlib import Path

    record = json.loads(
        Path("authorization_decisions/model_training.json")
        .read_text(encoding="utf-8-sig")
    )

    groups = record["approved_feature_groups"]
    targets = record["approved_targets"]

    assert record["decision_id"] == (
        "owner-eight-component-2026-20261226_054940_611315"
    )

    assert len(groups) == 8
    assert len(set(groups)) == 8
    assert set(groups) <= set(FEATURE_GROUPS)
    assert targets
    assert len(targets) == len(set(targets))

    assert record["operational_use_authorized"] is False
    assert record["strict_point_in_time_claimed"] is False
    assert record["min_training_season"] == 2026
    assert record["max_training_season"] == 2026

    assessment = assess_retrospective_training(
        FACTS,
        targets=targets,
        feature_groups=groups,
        training_seasons=[2026],
    )

    assert assessment["authorized"], assessment["reasons"]
    assert assessment["decision_id"] == record["decision_id"]
    assert assessment["operational_prediction_authorized"] is False
    assert assessment["strict_point_in_time_eligible"] is False

    # Registered does not mean authorized.
    denied_groups = assess_retrospective_training(
        FACTS,
        targets=targets,
        feature_groups=list(FEATURE_GROUPS),
        training_seasons=[2026],
    )

    assert not denied_groups["authorized"]
    assert (
        "decision_does_not_approve_requested_feature_groups"
        in denied_groups["reasons"]
    )

    # The previous broader target request remains denied.
    previous_targets = [
        "QB:passing_yards",
        "RB:rushing_yards",
        "WR:receptions",
        "TE:targets",
    ]

    denied_targets = assess_retrospective_training(
        FACTS,
        targets=previous_targets,
        feature_groups=groups,
        training_seasons=[2026],
    )

    assert not denied_targets["authorized"]
    assert (
        "decision_does_not_approve_requested_targets"
        in denied_targets["reasons"]
    )

    # Previous seasons remain prohibited.
    for seasons in ([2025], [2025, 2026], [2027], []):
        denied = assess_retrospective_training(
            FACTS,
            targets=targets,
            feature_groups=groups,
            training_seasons=seasons,
        )

        assert not denied["authorized"]
        assert (
            "training_seasons_must_be_2026_only"
            in denied["reasons"]
        )

    with pytest.raises(RetrospectiveTrainingDenied):
        require_retrospective_training(
            FACTS,
            targets=targets,
            feature_groups=groups,
            training_seasons=[2025],
        )


def test_missing_decision_denies(tmp_path):
    assessment = _assess(tmp_path / "none")
    assert not assessment["authorized"]
    assert "human_decision:no_decision_recorded" in assessment["reasons"]


@pytest.mark.parametrize("override,reason", [
    ({"policy_id": "other"}, "decision_policy_not_accepted"),
    ({"training_kind": "operational"}, "decision_not_retrospective_research"),
    ({"operational_use_authorized": True}, "decision_must_disclaim_operational_use"),
    ({"strict_point_in_time_claimed": True}, "decision_must_disclaim_strict_point_in_time"),
    ({"approved_feature_groups": ["elo"]}, "decision_does_not_approve_requested_feature_groups"),
    ({"approved_feature_groups": ["elo", "original_rolling", "bogus"]}, "decision_names_unknown_feature_group"),
    ({"approved_targets": ["QB:passing_yards"]}, "decision_does_not_approve_requested_targets"),
    ({"min_training_season": 2025}, "decision_must_restrict_training_to_2026"),
    ({"max_training_season": 2027}, "decision_must_restrict_training_to_2026"),
    ({"max_training_season": "2026"}, "decision_must_restrict_training_to_2026"),
])
def test_decision_fields_are_enforced(tmp_path, override, reason):
    assessment = _assess(_write(tmp_path, **override))
    assert not assessment["authorized"] and reason in assessment["reasons"]


@pytest.mark.parametrize("override,reason", [
    ({"revoked": True}, "human_decision:decision_revoked"),
    ({"decision": "denied"}, "human_decision:decision_not_granted"),
    ({"decided_at_utc": "2999-01-01T00:00:00+00:00"}, "human_decision:decision_dated_in_future"),
    ({"expires_at_utc": "2020-01-01T00:00:00+00:00"}, "human_decision:decision_expired"),
    ({"evidence_references": []}, "human_decision:decision_missing_evidence_references"),
])
def test_existing_decision_validation_still_applies(tmp_path, override, reason):
    assessment = _assess(_write(tmp_path, **override))
    assert not assessment["authorized"] and reason in assessment["reasons"]


def test_a_complete_decision_and_facts_authorize(tmp_path):
    assert _assess(_write(tmp_path))["authorized"]


@pytest.mark.parametrize("fact", policy.REQUIRED_FACTS)
def test_every_evidence_prerequisite_remains_mandatory(tmp_path, fact):
    directory = _write(tmp_path)
    assessment = _assess(directory, facts={**FACTS, fact: False})
    assert not assessment["authorized"]
    assert f"prerequisite_unsatisfied:{fact}" in assessment["reasons"]


@pytest.mark.parametrize("seasons", [[2025], [2025, 2026], [2016, 2026], []])
def test_training_seasons_other_than_2026_only_are_denied(tmp_path, seasons):
    assessment = _assess(_write(tmp_path), training_seasons=seasons)
    assert "training_seasons_must_be_2026_only" in assessment["reasons"]


def test_the_owner_template_cannot_be_activated_without_the_owner_editing_it(tmp_path):
    template = owner_decision_template(TARGETS)
    assert template["min_training_season"] == template["max_training_season"] == 2026
    (tmp_path / "model_training.json").write_text(json.dumps(template), encoding="utf-8")
    assessment = _assess(tmp_path)
    assert not assessment["authorized"]
    assert "human_decision:decision_invalid_timestamp" in assessment["reasons"]


def test_the_policy_does_not_change_the_existing_training_gates():
    from dual_validation_tiers import CHRONOLOGICAL_RESEARCH
    from operational_authorization_assessment import assess_authorization

    facts = {name: True for name in (
        "feature_eligibility", "dataset_eligibility", "model_compatibility",
        "artifact_integrity", "temporal_validity", "evidence_completeness",
        "source_freshness", "independent_statistical_validation")}
    assessment = assess_authorization("training", facts, validation_tier=CHRONOLOGICAL_RESEARCH)
    assert not assessment["authorized"]
    assert "chronological_tier_is_research_only" in assessment["reasons"]
