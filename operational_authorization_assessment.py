"""Fail-closed assessment of operational authorization prerequisites.

Each prerequisite is ``satisfied``, ``unsatisfied`` or ``unknown``. Unknown
is treated as unsatisfied. Authorization requires every evidence prerequisite
and an explicit recorded human decision. Satisfied evidence alone never
authorizes anything, and no decision file exists in the repository.

Circular dependency: independent prospective validation requires sealed
pre-event estimates, which require prediction generation, which this
assessment denies until validation exists. The only way out is a separately
and explicitly recorded decision for the non-operational scope
``prospective_shadow_estimation``; it is a human decision and is not made here.
"""

from authorization_decisions import load_decision
from dual_validation_tiers import STRICT_POINT_IN_TIME, CHRONOLOGICAL_RESEARCH

VERSION = "1.0.0"

SATISFIED = "satisfied"
UNSATISFIED = "unsatisfied"
UNKNOWN = "unknown"

PREREQUISITES = (
    "feature_eligibility",
    "dataset_eligibility",
    "model_compatibility",
    "artifact_integrity",
    "temporal_validity",
    "evidence_completeness",
    "source_freshness",
    "independent_statistical_validation",
)

DECISION_SCOPES = {
    "training": "model_training",
    "prediction": "operational_prediction",
    "shadow_estimation": "prospective_shadow_estimation",
    "experimental_projection": "experimental_statistical_projection",
}


def _status(value):
    if value is True:
        return SATISFIED
    if value is False:
        return UNSATISFIED
    return UNKNOWN


def assess_authorization(
    purpose,
    facts=None,
    validation_tier=STRICT_POINT_IN_TIME,
    decision_directory=None,
):
    """Assess ``purpose`` ('training', 'prediction', 'shadow_estimation', 'experimental_projection').

    ``facts`` maps prerequisite names to True/False; missing means unknown.
    """

    if purpose not in DECISION_SCOPES:
        raise ValueError(f"Unknown purpose: {purpose}")

    facts = dict(facts or {})
    prerequisites = {}
    reasons = []

    if purpose == "shadow_estimation":
        applicable_prerequisites = tuple(
            name for name in PREREQUISITES
            if name != "independent_statistical_validation"
        )
    elif purpose == "experimental_projection":
        applicable_prerequisites = (
            "feature_eligibility",
            "dataset_eligibility",
            "model_compatibility",
            "artifact_integrity",
            "source_freshness",
            "chronological_validity",
            "player_eligibility",
        )
    else:
        applicable_prerequisites = PREREQUISITES

    for name in applicable_prerequisites:
        status = _status(facts.get(name))

        if name == "temporal_validity" and validation_tier == CHRONOLOGICAL_RESEARCH:
            # Chronological research tier is not point-in-time valid.
            status = UNSATISFIED
            reasons.append("chronological_tier_is_research_only")

        prerequisites[name] = status

        if status != SATISFIED:
            reasons.append(f"prerequisite_{status}:{name}")

    decision = (
        load_decision(DECISION_SCOPES[purpose], decision_directory)
        if decision_directory is not None
        else load_decision(DECISION_SCOPES[purpose])
    )

    if purpose in {"shadow_estimation", "experimental_projection"}:
        from research_scope_policy import load_research_consent

        if not load_research_consent():
            reasons.append(
                "owner_consent:research_consent_missing"
            )
            decision = {
                "granted": False,
                "reason": "owner_consent_missing",
            }

    if not decision["granted"]:
        reasons.append(f"human_decision:{decision['reason']}")

    authorized = (
        all(s == SATISFIED for s in prerequisites.values())
        and decision["granted"]
    )

    return {
        "purpose": purpose,
        "authorized": authorized,
        "prerequisites": prerequisites,
        "human_decision": decision["reason"],
        "restriction_kind": (
            "none"
            if authorized
            else "evidence_unsatisfied"
            if any(s != SATISFIED for s in prerequisites.values())
            else "decision_absent"
        ),
        "reasons": reasons,
        "assessment_version": VERSION,
    }
