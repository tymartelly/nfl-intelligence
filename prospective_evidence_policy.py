"""Prospective point-in-time evidence policy."""

import hashlib

from datetime import datetime, timedelta, timezone

from authorization_decisions import load_decision
from historical_completion_evidence import (
    parse_aware_utc,
)

VERSION = "1.0.0"

CUTOFF_MINUTES = 60

REQUIRED_SNAPSHOT_FIELDS = (
    "source_id",
    "dataset_id",
    "source_version",
    "evidence_record_id",
    "reference_game_id",
    "requested_at_utc",
    "retrieved_at_utc",
    "reference_kickoff_utc",
    "content_sha256",
)


def calculate_content_sha256(content):

    if not isinstance(content, bytes):
        raise TypeError("Snapshot content must be bytes")

    return hashlib.sha256(content).hexdigest()


def assess_prospective_snapshot(
    metadata,
    content=None,
):

    reasons = []

    for field in REQUIRED_SNAPSHOT_FIELDS:

        value = metadata.get(field)

        if not isinstance(value, str) or not value.strip():
            reasons.append(f"missing_or_invalid_{field}")

    requested = parse_aware_utc(
        metadata.get("requested_at_utc")
    )

    retrieved = parse_aware_utc(
        metadata.get("retrieved_at_utc")
    )

    kickoff = parse_aware_utc(
        metadata.get("reference_kickoff_utc")
    )

    cutoff = None

    if kickoff is not None:

        cutoff = kickoff - timedelta(
            minutes=CUTOFF_MINUTES
        )

    if requested is None:
        reasons.append("invalid_request_timestamp")

    if retrieved is None:
        reasons.append("invalid_retrieval_timestamp")

    if kickoff is None:
        reasons.append("invalid_kickoff_timestamp")

    if requested is not None and retrieved is not None:

        if requested > retrieved:
            reasons.append("request_after_retrieval")

    if retrieved is not None and cutoff is not None:

        if retrieved > cutoff:
            reasons.append("retrieval_after_cutoff")

    expected_hash = metadata.get("content_sha256")

    hash_format_valid = (
        isinstance(expected_hash, str)
        and len(expected_hash) == 64
        and all(
            character in "0123456789abcdef"
            for character in expected_hash.lower()
        )
    )

    if not hash_format_valid:
        reasons.append("invalid_content_hash")

    hash_verified = False

    if content is None:

        reasons.append("snapshot_content_missing")

    elif not isinstance(content, bytes) or not content:

        reasons.append("invalid_snapshot_content")

    else:

        actual_hash = calculate_content_sha256(
            content
        )

        hash_verified = (
            hash_format_valid
            and actual_hash == expected_hash.lower()
        )

        if not hash_verified:
            reasons.append("content_hash_mismatch")

    return {
        "validation_tier": "prospective",
        "reference_game_id": metadata.get(
            "reference_game_id"
        ),
        "reference_cutoff_utc": cutoff,
        "structural_checks_passed": not reasons,
        "content_hash_verified": hash_verified,
        "reasons": tuple(reasons),
        "capture_timestamp_authenticated": False,
        "source_identity_authenticated": False,
        "schedule_publication_verified": False,
        "source_publication_verified": False,
        "pregame_population_verified": False,
        "observation_lineage_verified": False,
        "snapshot_eligible": False,
        "acquisition_authorized": False,
        "storage_authorized": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "policy_version": VERSION,
    }


def require_prospective_acquisition(*args, **kwargs):

    decision = load_decision("prospective_acquisition")

    if not decision["granted"]:
        raise PermissionError(
            "Prospective acquisition requires an explicit recorded "
            f"decision ({decision['reason']})."
        )

    return decision


def require_prospective_storage(*args, **kwargs):

    decision = load_decision("permanent_storage")

    if not decision["granted"]:
        raise PermissionError(
            "Permanent snapshot storage requires an explicit recorded "
            f"decision ({decision['reason']})."
        )

    return decision


# Each authentication check needs external evidence of one accepted type. A
# local clock reading, a download, a file modification time or a local hash
# never satisfies any of them.
AUTHENTICATION_CHECKS = {
    "capture_timestamp_authenticated": (
        "trusted_time_attestation",
        "attested_at_utc",
    ),
    "source_identity_authenticated": (
        "source_identity_attestation",
        None,
    ),
    "schedule_publication_verified": (
        "provider_publication_record",
        "published_at_utc",
    ),
    "source_publication_verified": (
        "provider_publication_record",
        "published_at_utc",
    ),
    "pregame_population_verified": (
        "pregame_population_record",
        None,
    ),
    "observation_lineage_verified": (
        "observation_lineage_record",
        None,
    ),
}


def _check_external_evidence(
    check,
    evidence,
    content_sha256,
    cutoff,
    verifiers,
):

    required_type, timestamp_field = AUTHENTICATION_CHECKS[check]

    if not isinstance(evidence, dict):
        return f"external_evidence_missing:{check}"

    if evidence.get("type") != required_type:
        return f"external_evidence_wrong_type:{check}"

    if evidence.get("content_sha256") != content_sha256:
        return f"external_evidence_content_mismatch:{check}"

    # A caller-supplied "verified" flag or verifier name proves nothing.
    # Only a verifier registered in code, which re-checks the evidence
    # itself, can establish authentication.
    verifier = verifiers.get(evidence.get("verifier"))

    if not callable(verifier):
        return f"external_evidence_untrusted_verifier:{check}"

    try:
        accepted = verifier(check, evidence, content_sha256) is True
    except Exception:
        accepted = False

    if not accepted:
        return f"external_evidence_rejected_by_verifier:{check}"

    if timestamp_field is not None:

        stamped = parse_aware_utc(evidence.get(timestamp_field))

        if stamped is None:
            return f"external_evidence_invalid_timestamp:{check}"

        if cutoff is not None and stamped > cutoff:
            return f"external_evidence_after_cutoff:{check}"

    return None


# Trusted verifiers are registered in code. No free public source currently
# provides a verifier able to authenticate historical publication state, so
# the registry is intentionally empty.
TRUSTED_VERIFIERS = {}


def assess_evidence_decision(
    metadata,
    content=None,
    external_evidence=None,
    verified_at_utc=None,
    now=None,
    verifiers=None,
):
    """Evidence decision separating structural validity from authentication.

    ``external_evidence`` maps an authentication check name to an
    attestation dict, which is accepted only when it names a verifier in
    ``verifiers`` (default ``TRUSTED_VERIFIERS``, currently empty). Without
    that every authentication check fails and the snapshot remains at most a
    structurally valid candidate. No outcome of this function authorizes
    acquisition, storage, training or prediction.
    """

    base = assess_prospective_snapshot(metadata, content)
    cutoff = base["reference_cutoff_utc"]
    evidence = external_evidence or {}
    registry = TRUSTED_VERIFIERS if verifiers is None else verifiers
    content_sha256 = metadata.get("content_sha256")
    checks = {}
    failures = list(base["reasons"])

    for check in AUTHENTICATION_CHECKS:

        failure = _check_external_evidence(
            check,
            evidence.get(check),
            content_sha256,
            cutoff,
            registry,
        )

        checks[check] = failure is None

        if failure is not None:
            failures.append(failure)

    structural = base["structural_checks_passed"]
    authenticated = structural and all(checks.values())

    if not structural:
        classification = "structurally_invalid"
    elif authenticated:
        classification = "authenticated_prospective_observation"
    else:
        classification = "structurally_valid_prospective_candidate"

    if verified_at_utc is None:
        verified_at_utc = (
            now or datetime.now(timezone.utc)
        ).isoformat()

    return {
        "evidence_id": metadata.get("evidence_record_id"),
        "source_id": metadata.get("source_id"),
        "dataset_id": metadata.get("dataset_id"),
        "source_version": metadata.get("source_version"),
        "content_sha256": content_sha256,
        "evidence_classification": classification,
        "verification_method": (
            "structural_policy+external_attestation_check"
        ),
        "verification_result": (
            "authenticated"
            if authenticated
            else "structural_only"
            if structural
            else "structurally_invalid"
        ),
        "verified_at_utc": verified_at_utc,
        "failure_reasons": tuple(failures),
        "game_ids": (metadata.get("reference_game_id"),),
        "information_cutoff_utc": (
            None if cutoff is None else cutoff.isoformat()
        ),
        "structural_checks_passed": structural,
        "content_hash_verified": base["content_hash_verified"],
        "authentication_checks": checks,
        "authenticated": authenticated,
        "snapshot_eligible_for_evaluation": authenticated,
        "acquisition_authorized": False,
        "storage_authorized": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "policy_version": VERSION,
    }

