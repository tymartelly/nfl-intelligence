"""Non-operational statistical research readiness policy."""

import json
from pathlib import Path

VERSION = "1.0.0"

ROOT = Path(__file__).resolve().parent

CONSENT_PATH = (
    ROOT / "docs" / "PROSPECTIVE_RESEARCH_SCOPE.json"
)

RESEARCH_REQUIREMENTS = (
    "feature_eligibility",
    "dataset_eligibility",
    "model_compatibility",
    "artifact_integrity",
    "chronological_validity",
    "evidence_completeness",
    "source_freshness",
    "player_eligibility",
)


def load_research_consent():
    try:
        record = json.loads(
            CONSENT_PATH.read_text(encoding="utf-8")
        )
    except (OSError, ValueError):
        return False

    return (
        isinstance(record, dict)
        and record.get("scope")
        == "non_operational_prospective_statistical_research"
        and record.get("owner_consent") is True
        and record.get("model_count") == 25
        and record.get("operational_prediction_authorized") is False
        and record.get("evidence_requirements_waived") is False
    )


def assess_research_readiness(facts=None):
    facts = dict(facts or {})

    consent = load_research_consent()

    requirements = {}

    for name in RESEARCH_REQUIREMENTS:
        value = facts.get(name)

        requirements[name] = (
            "satisfied" if value is True
            else "unsatisfied" if value is False
            else "unknown"
        )

    blockers = [
        name
        for name, status in requirements.items()
        if status != "satisfied"
    ]

    if not consent:
        blockers.append("research_consent_missing")

    return {
        "policy_version": VERSION,
        "scope": "non_operational_research",
        "owner_consent": consent,
        "requirements": requirements,
        "blockers": blockers,
        "research_readiness": not blockers,
        "independent_validation_established": False,
        "operational_prediction_authorized": False,
        "prediction_authorized": False,
        "training_authorized": False,
    }
