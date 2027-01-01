
"""Execution scope definitions for statistical player models."""

from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH,
    STRICT_POINT_IN_TIME,
)

VERSION = "1.0.0"

RESEARCH_CHRONOLOGICAL = "research_chronological"
PROSPECTIVE_SHADOW = "prospective_shadow"
OPERATIONAL_PRODUCTION = "operational_production"

EXECUTION_SCOPES = {
    RESEARCH_CHRONOLOGICAL: {
        "validation_tier": CHRONOLOGICAL_RESEARCH,
        "research_only": True,
        "independent_validation_required": False,
        "operational": False,
    },
    PROSPECTIVE_SHADOW: {
        "validation_tier": STRICT_POINT_IN_TIME,
        "research_only": True,
        "independent_validation_required": False,
        "operational": False,
    },
    OPERATIONAL_PRODUCTION: {
        "validation_tier": STRICT_POINT_IN_TIME,
        "research_only": False,
        "independent_validation_required": True,
        "operational": True,
    },
}


def get_execution_scope(scope):
    if scope not in EXECUTION_SCOPES:
        raise ValueError(
            f"Unknown execution scope: {scope}"
        )

    return {
        "scope": scope,
        **EXECUTION_SCOPES[scope],
        "scope_version": VERSION,
    }
