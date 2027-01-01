"""Historical game completion evidence classification."""

from datetime import timedelta

import pandas as pd

VERSION = "1.0.0"

COMPLETION_EVIDENCE_TYPES = (
    "actual_completion",
    "actual_start_plus_duration",
    "scheduled_start_plus_estimate",
    "final_score",
    "completed_status",
    "archive_retrieval",
    "missing",
)


def parse_aware_utc(value):

    if value is None:
        return None

    try:
        timestamp = pd.Timestamp(value)
    except (ValueError, TypeError, OverflowError):
        return None

    if pd.isna(timestamp):
        return None

    if timestamp.tzinfo is None:
        return None

    return timestamp.tz_convert("UTC")


def derive_completion_timestamp(
    actual_start,
    duration_minutes,
):

    start = parse_aware_utc(actual_start)

    if start is None:
        raise ValueError(
            "Timezone-aware actual start required"
        )

    duration = float(duration_minutes)

    if not 0 < duration <= 1440:
        raise ValueError("Invalid game duration")

    return start + timedelta(minutes=duration)


def assess_completion_evidence(
    game_id,
    evidence_type,
    completion_timestamp=None,
    source_id=None,
    evidence_record_id=None,
):

    if not isinstance(game_id, str) or not game_id.strip():
        raise ValueError("Game identifier required")

    if evidence_type not in COMPLETION_EVIDENCE_TYPES:
        raise ValueError("Unknown evidence type")

    timestamp = parse_aware_utc(
        completion_timestamp
    )

    reasons = []

    if evidence_type not in (
        "actual_completion",
        "actual_start_plus_duration",
    ):
        reasons.append(
            "evidence_does_not_establish_actual_completion"
        )

    if timestamp is None:
        reasons.append(
            "missing_or_invalid_completion_timestamp"
        )

    if not source_id:
        reasons.append("missing_source_identity")

    if not evidence_record_id:
        reasons.append("missing_evidence_record_identity")

    structurally_valid = not reasons

    reasons.append(
        "source_authentication_not_implemented"
    )

    return {
        "game_id": game_id,
        "source_id": source_id,
        "evidence_record_id": evidence_record_id,
        "evidence_type": evidence_type,
        "completion_timestamp_utc": timestamp,
        "structurally_valid": structurally_valid,
        "completion_verified": False,
        "training_eligible": False,
        "reasons": tuple(reasons),
        "evidence_version": VERSION,
    }


def assess_completion_before_cutoff(
    completion_timestamp,
    reference_kickoff,
    cutoff_minutes=60,
):

    if (
        type(cutoff_minutes) is not int
        or cutoff_minutes < 0
    ):
        raise ValueError("Invalid cutoff")

    completion = parse_aware_utc(
        completion_timestamp
    )

    kickoff = parse_aware_utc(
        reference_kickoff
    )

    if completion is None or kickoff is None:
        return {
            "chronological_check_passed": False,
            "completion_verified": False,
            "reason": "invalid_timestamp",
        }

    cutoff = kickoff - timedelta(
        minutes=cutoff_minutes
    )

    return {
        "reference_cutoff_utc": cutoff,
        "chronological_check_passed": (
            completion <= cutoff
        ),
        "completion_verified": False,
        "training_eligible": False,
        "reason": "chronology_only_not_authentication",
    }
