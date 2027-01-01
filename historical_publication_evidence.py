"""Historical publication evidence classification."""

from datetime import timedelta

from historical_completion_evidence import (
    parse_aware_utc,
)

VERSION = "1.0.0"

PUBLICATION_EVIDENCE_TYPES = (
    "authenticated_public_release",
    "archived_public_snapshot",
    "release_asset_created",
    "release_asset_updated",
    "repository_commit",
    "source_modified",
    "archive_retrieved",
    "documented_update_schedule",
    "missing",
)

VERIFICATION_CANDIDATE_TYPES = (
    "authenticated_public_release",
    "archived_public_snapshot",
)


def assess_publication_evidence(
    source_id,
    source_version,
    evidence_type,
    publication_timestamp=None,
    evidence_record_id=None,
):

    if evidence_type not in PUBLICATION_EVIDENCE_TYPES:
        raise ValueError("Unknown publication evidence type")

    timestamp = parse_aware_utc(
        publication_timestamp
    )

    reasons = []

    if not source_id:
        reasons.append("missing_source_identity")

    if not source_version:
        reasons.append("missing_source_version")

    if not evidence_record_id:
        reasons.append("missing_evidence_record")

    if timestamp is None:
        reasons.append("invalid_publication_timestamp")

    if evidence_type not in VERIFICATION_CANDIDATE_TYPES:
        reasons.append(
            "evidence_does_not_prove_public_availability"
        )

    structurally_valid = not reasons

    reasons.append(
        "publication_authentication_not_implemented"
    )

    return {
        "source_id": source_id,
        "source_version": source_version,
        "evidence_type": evidence_type,
        "evidence_record_id": evidence_record_id,
        "publication_timestamp_utc": timestamp,
        "structurally_valid": structurally_valid,
        "publication_verified": False,
        "training_eligible": False,
        "reasons": tuple(reasons),
        "evidence_version": VERSION,
    }


def assess_publication_chronology(
    source_game_id,
    reference_game_id,
    completion_timestamp,
    publication_timestamp,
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

    publication = parse_aware_utc(
        publication_timestamp
    )

    kickoff = parse_aware_utc(
        reference_kickoff
    )

    reasons = []

    if not source_game_id or not reference_game_id:
        reasons.append("missing_game_identity")

    if source_game_id == reference_game_id:
        reasons.append("current_game_observation")

    cutoff = None

    if any(
        value is None
        for value in (
            completion,
            publication,
            kickoff,
        )
    ):
        reasons.append("missing_or_invalid_timestamp")

    else:

        cutoff = kickoff - timedelta(
            minutes=cutoff_minutes
        )

        if completion > cutoff:
            reasons.append("completion_after_cutoff")

        if publication > cutoff:
            reasons.append("publication_after_cutoff")

        if publication < completion:
            reasons.append("publication_before_completion")

    return {
        "source_game_id": source_game_id,
        "reference_game_id": reference_game_id,
        "reference_cutoff_utc": cutoff,
        "chronological_check_passed": not reasons,
        "reasons": tuple(reasons),
        "publication_verified": False,
        "completion_verified": False,
        "training_eligible": False,
        "evidence_version": VERSION,
    }


def require_verified_publication(*args, **kwargs):

    raise PermissionError(
        "Historical publication has not been authenticated."
    )
