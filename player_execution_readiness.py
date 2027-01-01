
"""Scope-specific statistical execution readiness reporting."""

from player_execution_scopes import (
    get_execution_scope,
    RESEARCH_CHRONOLOGICAL,
    PROSPECTIVE_SHADOW,
    OPERATIONAL_PRODUCTION,
)

from research_scope_policy import (
    assess_research_readiness,
)

from operational_authorization_assessment import (
    assess_authorization,
)

VERSION = "1.0.0"


def assess_execution_readiness(scope, facts=None):
    definition = get_execution_scope(scope)
    facts = dict(facts or {})

    research = assess_research_readiness(facts)

    if scope == RESEARCH_CHRONOLOGICAL:
        authorization = None

    elif scope == PROSPECTIVE_SHADOW:
        authorization = assess_authorization(
            "shadow_estimation",
            facts,
            validation_tier=definition["validation_tier"],
        )

    elif scope == OPERATIONAL_PRODUCTION:
        authorization = assess_authorization(
            "prediction",
            facts,
            validation_tier=definition["validation_tier"],
        )

    else:
        raise ValueError("Unsupported execution scope")

    return {
        "scope": scope,
        "definition": definition,
        "research_assessment": research,
        "authorization_assessment": authorization,
        "research_readiness": research["research_readiness"],
        "scope_authorized": (
            authorization is not None
            and authorization["authorized"]
        ),
        "operational_prediction_authorized": (
            scope == OPERATIONAL_PRODUCTION
            and authorization is not None
            and authorization["authorized"]
        ),
        "readiness_version": VERSION,
    }
