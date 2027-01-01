"""Unified validation tier readiness audit."""

from pathlib import Path

import pandas as pd

from validation_tier_policy import (
    build_validation_tier_registry,
)

from historical_eligibility_report import (
    build_historical_eligibility_report,
    build_eligibility_blockers,
    get_approved_historical_features,
)

from retrospective_research_policy import (
    PERMITTED_RESEARCH_TASKS,
    REQUIRED_DISCLOSURES,
)

from prospective_evidence_policy import (
    REQUIRED_SNAPSHOT_FIELDS,
)

VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")


def build_validation_tier_audit(
    database_path=DB_PATH,
):

    tiers = build_validation_tier_registry()

    historical = build_historical_eligibility_report(
        database_path
    )

    blockers = build_eligibility_blockers(
        historical
    )

    approved = get_approved_historical_features()

    if approved:
        raise PermissionError(
            "Unexpected approved historical features"
        )

    if historical["model_training_eligible"].any():
        raise PermissionError(
            "Unexpected historical training eligibility"
        )

    if historical["pregame_feature_eligible"].any():
        raise PermissionError(
            "Unexpected historical pregame eligibility"
        )

    readiness = pd.DataFrame([

        {
            "validation_tier": "retrospective",
            "policy_ready": True,
            "execution_authorized": False,
            "evidence_ready": False,
            "status": "policy_ready_execution_not_authorized",
        },

        {
            "validation_tier": "strict_historical",
            "policy_ready": True,
            "execution_authorized": False,
            "evidence_ready": False,
            "status": "blocked_by_historical_evidence",
        },

        {
            "validation_tier": "prospective",
            "policy_ready": True,
            "execution_authorized": False,
            "evidence_ready": False,
            "status": "awaiting_approved_snapshot_collection",
        },
    ])

    readiness["training_authorized"] = False
    readiness["prediction_authorized"] = False
    readiness["production_authorized"] = False

    return {
        "tier_registry": tiers,
        "readiness": readiness,
        "historical_blockers": blockers,
        "historical_feature_definitions": (
            historical["central_feature_id"].nunique()
        ),
        "historical_feature_season_records": len(
            historical
        ),
        "retrospective_research_tasks": (
            PERMITTED_RESEARCH_TASKS
        ),
        "retrospective_disclosures": (
            REQUIRED_DISCLOSURES
        ),
        "prospective_snapshot_fields": (
            REQUIRED_SNAPSHOT_FIELDS
        ),
        "approved_training_features": 0,
        "approved_pregame_features": 0,
        "training_authorized": False,
        "prediction_authorized": False,
        "audit_version": VERSION,
    }
