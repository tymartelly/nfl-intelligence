"""Phase 13 storage architecture readiness reporting."""

from player_prediction_storage_config import (
    get_storage_policy,
)

from player_prediction_integrity import (
    require_storage_integrity,
)

from player_model_guard import (
    get_authorization_status,
)

from phase12_readiness_report import (
    build_operational_blocker_registry,
)

VERSION = "1.0.0"

MILESTONES = (
    ("13A", "Storage configuration and schemas"),
    ("13B", "Record identity and version management"),
    ("13C", "Statistical output contracts"),
    ("13D", "Feature and evidence provenance"),
    ("13E", "Model and execution metadata"),
    ("13F", "Transactional storage and retrieval"),
    ("13G", "Actual outcome reconciliation"),
    ("13H", "Historical performance record structure"),
    ("13I", "Storage integrity and authorization"),
    ("13J", "Consolidated validation and handoff"),
)


def build_phase13_milestone_registry():

    return [
        {
            "milestone_id": milestone_id,
            "milestone_name": name,
            "architecture_status": (
                "user_reported_pass"
                if milestone_id not in ("13I", "13J")
                else "pending_local_validation"
            ),
            "production_validated": False,
        }
        for milestone_id, name in MILESTONES
    ]


def build_phase14_handoff():

    return {
        "next_phase": 14,
        "phase_name": "Prediction Dashboard",
        "architecture_development_compatible": True,
        "synthetic_display_testing_compatible": True,
        "read_only_research_display_compatible": True,
        "real_prediction_display_authorized": False,
        "real_prediction_generation_authorized": False,
        "permanent_storage_authorized": False,
        "network_acquisition_authorized": False,
        "training_authorized": False,
        "production_authorized": False,
        "historical_guards_must_be_preserved": True,
        "unavailable_outputs_must_be_labeled": True,
        "separate_phase_approval_required": True,
    }


def build_phase13_readiness_report(store):

    integrity = require_storage_integrity(
        store
    )

    policy = get_storage_policy()

    authorization = get_authorization_status()

    blockers = build_operational_blocker_registry()

    for field in (
        "approved_training_features",
        "approved_pregame_features",
    ):

        if authorization[field] != 0:

            raise PermissionError(
                f"Unexpected feature authorization: {field}"
            )

    for field in (
        "training_authorized",
        "prediction_authorized",
    ):

        if authorization[field]:

            raise PermissionError(
                f"Unexpected authorization: {field}"
            )

    summary = {
        "architecture_milestones": len(MILESTONES),
        "storage_table_definitions": policy["table_count"],
        "position_target_pairs": policy[
            "supported_position_target_pairs"
        ],
        "storage_integrity_passed": integrity[
            "integrity_passed"
        ],
        "synthetic_records_audited": integrity[
            "total_records"
        ],
        "integrity_issues": integrity[
            "issue_count"
        ],
        "unresolved_operational_blockers": int(
            (~blockers["resolved"]).sum()
        ),
        "approved_training_features": 0,
        "approved_pregame_features": 0,
        "historical_validation_complete": False,
        "empirical_calibration_complete": False,
        "permanent_storage_operational": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "production_ready": False,
    }

    return {
        "summary": summary,
        "milestones": build_phase13_milestone_registry(),
        "storage_integrity": integrity,
        "storage_policy": policy,
        "operational_blockers": blockers,
        "phase14_handoff": build_phase14_handoff(),
        "report_version": VERSION,
    }


def require_phase14_execution():

    raise PermissionError(
        "Phase 14 requires separate approval."
    )
