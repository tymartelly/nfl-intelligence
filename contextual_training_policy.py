"""Narrow policy for controlled, 2026-only retrospective contextual model training.

Training is denied unless the owner has recorded a ``model_training`` decision
that accepts this policy, approves the feature groups and targets, fixes the
training seasons to 2026, and disclaims operational and strict point-in-time
use. It does not alter ``operational_authorization_assessment``, the central
dataset gate, or any strict point-in-time or production requirement.

Why a separate policy exists: ``assess_authorization("training", ...)`` forces
``temporal_validity`` to be unsatisfied for the chronological research tier,
which is by definition not point-in-time valid, and also requires independent
validation of a model that does not exist yet. Neither can ever be satisfied.
This policy replaces only those two prerequisites; every other requirement and
the recorded human decision remain mandatory.
"""

from authorization_decisions import DEFAULT_DIRECTORY, load_decision

VERSION = "2.0.0"
POLICY_ID = "contextual-retrospective-2026-only-v1"
TRAINING_KIND = "retrospective_research"
TRAINING_SEASON = 2026

# The 19 requested contextual groups plus the original rolling features.
FEATURE_GROUPS = (
    "opponent_defense", "defense_against_positions", "defensive_epa", "offensive_epa",
    "weather", "wind", "stadium_and_roof", "home_field", "expected_snaps",
    "expected_playing_time", "starting_role_changes", "target_share", "red_zone_usage",
    "rest_days", "next_gen_stats", "historical_matchup", "offensive_tendencies",
    "opponent_pressure", "elo", "original_rolling",
)

FEATURE_GROUPS = type(FEATURE_GROUPS)(
    list(FEATURE_GROUPS) + ['season_average']
)

REQUIRED_FACTS = (
    "feature_eligibility",
    "dataset_eligibility",
    "model_compatibility",
    "artifact_integrity",
    "chronological_validity",
    "source_version_recorded",
    "season_restriction_enforced",
)


class RetrospectiveTrainingDenied(PermissionError):
    pass


def assess_retrospective_training(
    facts, *, targets, feature_groups, training_seasons,
    decision_directory=None, now=None,
):
    """Fail-closed assessment; ``targets`` are "POSITION:target" strings."""
    facts = dict(facts or {})
    reasons = []
    for name in REQUIRED_FACTS:
        if facts.get(name) is not True:
            reasons.append(f"prerequisite_unsatisfied:{name}")
    if sorted(set(training_seasons)) != [TRAINING_SEASON]:
        reasons.append("training_seasons_must_be_2026_only")

    directory = DEFAULT_DIRECTORY if decision_directory is None else decision_directory
    decision = load_decision("model_training", directory, now)
    decision_id = None
    if not decision["granted"]:
        reasons.append(f'human_decision:{decision["reason"]}')
    else:
        record = decision["record"]
        decision_id = record["decision_id"]
        if record.get("policy_id") != POLICY_ID:
            reasons.append("decision_policy_not_accepted")
        if record.get("training_kind") != TRAINING_KIND:
            reasons.append("decision_not_retrospective_research")
        if record.get("operational_use_authorized") is not False:
            reasons.append("decision_must_disclaim_operational_use")
        if record.get("strict_point_in_time_claimed") is not False:
            reasons.append("decision_must_disclaim_strict_point_in_time")
        groups = record.get("approved_feature_groups")
        if not isinstance(groups, list) or not set(feature_groups) <= set(groups):
            reasons.append("decision_does_not_approve_requested_feature_groups")
        if any(group not in FEATURE_GROUPS for group in (groups or [])):
            reasons.append("decision_names_unknown_feature_group")
        approved_targets = record.get("approved_targets")
        if not isinstance(approved_targets, list) or not set(targets) <= set(approved_targets):
            reasons.append("decision_does_not_approve_requested_targets")
        if (
            record.get("min_training_season") != TRAINING_SEASON
            or record.get("max_training_season") != TRAINING_SEASON
            or type(record.get("min_training_season")) is not int
            or type(record.get("max_training_season")) is not int
        ):
            reasons.append("decision_must_restrict_training_to_2026")

    return {
        "policy_id": POLICY_ID,
        "authorized": not reasons,
        "reasons": reasons,
        "decision_id": decision_id,
        "operational_prediction_authorized": False,
        "strict_point_in_time_eligible": False,
        "policy_version": VERSION,
    }


def require_retrospective_training(facts, **kwargs):
    assessment = assess_retrospective_training(facts, **kwargs)
    if not assessment["authorized"]:
        raise RetrospectiveTrainingDenied(
            "Retrospective research training denied: " + "; ".join(assessment["reasons"])
        )
    return assessment


def owner_decision_template(targets):
    """The record the owner creates; placeholders block activation until edited."""
    return {
        "decision_id": "<<OWNER: unique identifier>>",
        "scope": "model_training",
        "decision": "granted",
        "decided_by": "<<OWNER: identity>>",
        "decided_at_utc": "<<OWNER: UTC timestamp of the decision>>",
        "rationale": "<<OWNER: reasons; 2026-only controlled retrospective research>>",
        "evidence_references": ["<<OWNER: reviewed evidence paths>>"],
        "training_kind": TRAINING_KIND,
        "policy_id": POLICY_ID,
        "operational_use_authorized": False,
        "strict_point_in_time_claimed": False,
        "approved_feature_groups": list(FEATURE_GROUPS),
        "approved_targets": sorted(targets),
        "min_training_season": TRAINING_SEASON,
        "max_training_season": TRAINING_SEASON,
        "revoked": False,
        "expires_at_utc": None,
    }
