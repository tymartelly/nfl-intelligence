"""Unified Phase 12 validation readiness reporting."""

from pathlib import Path

import pandas as pd

from validation_tier_audit import (
    build_validation_tier_audit,
)

from prospective_source_registry import (
    build_prospective_source_registry,
)

from historical_eligibility_report import (
    build_historical_eligibility_report,
    summarize_historical_eligibility,
)

from player_model_lifecycle import (
    build_model_readiness_report,
)

from player_model_guard import (
    get_authorization_status,
)

VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")

MILESTONES = (
    ("12A", "Historical evidence audit"),
    ("12B", "External source investigation"),
    ("12C", "Game completion evidence infrastructure"),
    ("12D", "Source publication evidence infrastructure"),
    ("12E", "Candidate observation lineage"),
    ("12F", "Historical player population"),
    ("12G", "Feature eligibility reassessment"),
    ("12H", "Three-tier validation framework"),
    ("12I", "Synthetic prospective collection infrastructure"),
    ("12J", "Unified validation readiness reporting"),
)


def build_phase12_milestone_registry():

    return pd.DataFrame([
        {
            "milestone_id": milestone_id,
            "milestone_name": name,
            "architecture_status": (
                "pending_local_validation"
                if milestone_id == "12J"
                else "user_reported_pass"
            ),
            "operational_validation_complete": False,
            "training_authorized": False,
            "prediction_authorized": False,
        }
        for milestone_id, name in MILESTONES
    ])


def build_operational_blocker_registry():

    definitions = (

        (
            "historical_completion",
            "Authenticated historical game completion",
            "strict_historical",
        ),

        (
            "historical_publication",
            "Authenticated historical source publication",
            "strict_historical",
        ),

        (
            "historical_schedule",
            "Historical schedule availability",
            "strict_historical",
        ),

        (
            "observation_lineage",
            "Exact feature observation lineage",
            "all",
        ),

        (
            "pregame_population",
            "Authenticated pregame player population",
            "all",
        ),

        (
            "prospective_source_permissions",
            "Prospective source permissions and availability",
            "prospective",
        ),

        (
            "prospective_adapters",
            "Approved real source acquisition adapters",
            "prospective",
        ),

        (
            "durable_evidence_storage",
            "Authorized permanent evidence storage",
            "prospective",
        ),

        (
            "capture_authentication",
            "Authenticated prospective capture timestamps",
            "prospective",
        ),

        (
            "feature_approval",
            "Explicit feature eligibility approval",
            "all",
        ),

        (
            "model_training",
            "Authorized model fitting",
            "all",
        ),

        (
            "historical_evaluation",
            "Chronological empirical model evaluation",
            "all",
        ),

        (
            "probability_calibration",
            "Empirical probability calibration",
            "all",
        ),

        (
            "production_approval",
            "Explicit production authorization",
            "all",
        ),
    )

    return pd.DataFrame([
        {
            "blocker_id": blocker_id,
            "description": description,
            "validation_tier": tier,
            "resolved": False,
        }
        for blocker_id, description, tier
        in definitions
    ])


def build_phase13_handoff():

    return {
        "next_phase": 13,
        "phase_name": "Prediction Storage Infrastructure",
        "architecture_development_compatible": True,
        "synthetic_record_testing_compatible": True,
        "real_prediction_storage_authorized": False,
        "permanent_database_writes_authorized": False,
        "network_acquisition_authorized": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "production_authorized": False,
        "historical_guards_must_be_preserved": True,
        "separate_phase_approval_required": True,
    }


def build_phase12_readiness_report(
    database_path=DB_PATH,
):

    database_path = Path(database_path)

    tiers = build_validation_tier_audit(
        database_path
    )

    historical = build_historical_eligibility_report(
        database_path
    )

    sources = build_prospective_source_registry()

    model_readiness = build_model_readiness_report()

    authorization = get_authorization_status()

    if authorization["approved_training_features"] != 0:

        raise PermissionError(
            "Unexpected approved training features"
        )

    if authorization["approved_pregame_features"] != 0:

        raise PermissionError(
            "Unexpected approved pregame features"
        )

    if authorization["training_authorized"]:

        raise PermissionError(
            "Unexpected training authorization"
        )

    if authorization["prediction_authorized"]:

        raise PermissionError(
            "Unexpected prediction authorization"
        )

    if historical["model_training_eligible"].any():

        raise PermissionError(
            "Unexpected historical eligibility"
        )

    if historical["pregame_feature_eligible"].any():

        raise PermissionError(
            "Unexpected pregame eligibility"
        )

    candidates = historical.loc[
        historical["candidate_feature"].eq(True)
    ]

    priority_counts = (
        historical["research_priority"]
        .value_counts()
        .to_dict()
    )

    summary = {

        "validation_tiers": len(
            tiers["tier_registry"]
        ),

        "feature_definitions": int(
            historical["central_feature_id"].nunique()
        ),

        "candidate_feature_definitions": int(
            candidates["central_feature_id"].nunique()
        ),

        "feature_season_assessments": len(
            historical
        ),

        "candidate_feature_season_assessments": len(
            candidates
        ),

        "core_evidence_priority_assessments": int(
            priority_counts.get(
                "core_evidence_priority", 0
            )
        ),

        "registered_prospective_sources": len(
            sources
        ),

        "critical_prospective_sources": int(
            sources["collection_priority"]
            .eq("critical").sum()
        ),

        "approved_training_features": int(
            authorization["approved_training_features"]
        ),

        "approved_pregame_features": int(
            authorization["approved_pregame_features"]
        ),

        "historical_validation_complete": False,

        "empirical_calibration_complete": False,

        "prospective_collection_operational": False,

        "production_ready": False,

        "training_authorized": False,

        "prediction_authorized": False,
    }

    return {

        "summary": summary,

        "milestones": (
            build_phase12_milestone_registry()
        ),

        "validation_tier_registry": (
            tiers["tier_registry"]
        ),

        "validation_tier_readiness": (
            tiers["readiness"]
        ),

        "historical_feature_summary": (
            summarize_historical_eligibility(
                historical
            )
        ),

        "historical_blockers": (
            tiers["historical_blockers"]
        ),

        "operational_blockers": (
            build_operational_blocker_registry()
        ),

        "prospective_source_registry": sources,

        "model_readiness": model_readiness,

        "phase13_handoff": build_phase13_handoff(),

        "report_version": VERSION,
    }


def require_operational_validation():

    raise PermissionError(
        "Operational validation remains incomplete."
    )


def require_phase13_execution():

    raise PermissionError(
        "Phase 13 requires separate approval."
    )
