"""Prospective evidence snapshot packaging."""

import hashlib
import json

from prospective_evidence_policy import (
    assess_prospective_snapshot,
    calculate_content_sha256,
)

VERSION = "1.0.0"


def canonical_json(value):

    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def calculate_manifest_sha256(manifest):

    return hashlib.sha256(
        canonical_json(manifest)
    ).hexdigest()


def build_synthetic_snapshot(metadata, content):

    if not isinstance(content, bytes) or not content:
        raise ValueError("Nonempty bytes required")

    if metadata.get("source_id") != "synthetic_source":
        raise PermissionError(
            "Only synthetic snapshots are authorized."
        )

    metadata = dict(metadata)

    metadata["content_sha256"] = (
        calculate_content_sha256(content)
    )

    assessment = assess_prospective_snapshot(
        metadata,
        content,
    )

    if not assessment["structural_checks_passed"]:
        raise ValueError(
            f"Invalid snapshot: {assessment['reasons']}"
        )

    manifest = {
        "metadata": metadata,
        "content_size_bytes": len(content),
        "content_sha256": metadata["content_sha256"],
        "synthetic": True,
        "research_only": True,
        "snapshot_eligible": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "snapshot_version": VERSION,
    }

    snapshot_id = calculate_manifest_sha256(
        manifest
    )

    return {
        "snapshot_id": snapshot_id,
        "manifest": manifest,
        "content": content,
    }


def verify_snapshot_package(package):

    try:

        manifest = package["manifest"]
        content = package["content"]

        if manifest["synthetic"] is not True:
            return False

        if manifest["research_only"] is not True:
            return False

        if manifest["metadata"]["source_id"] != "synthetic_source":
            return False

        for field in (
            "snapshot_eligible",
            "training_authorized",
            "prediction_authorized",
        ):

            if manifest[field] is not False:
                return False

        if not isinstance(content, bytes) or not content:
            return False

        if len(content) != manifest["content_size_bytes"]:
            return False

        if calculate_content_sha256(content) != (
            manifest["content_sha256"]
        ):
            return False

        if calculate_manifest_sha256(manifest) != (
            package["snapshot_id"]
        ):
            return False

        assessment = assess_prospective_snapshot(
            manifest["metadata"],
            content,
        )

        return bool(
            assessment["structural_checks_passed"]
        )

    except (KeyError, TypeError, ValueError, AttributeError):

        return False


def require_real_snapshot_creation(*args, **kwargs):

    raise PermissionError(
        "Real snapshot creation is not authorized."
    )


REAL_SOURCE_IDS = ("nflverse", "open_meteo")

SNAPSHOT_LOCKED_FLAGS = (
    "training_authorized",
    "prediction_authorized",
)


def build_source_snapshot(
    metadata,
    content,
    applicable_game_ids,
    version=1,
    supersedes=None,
):
    """Package genuinely retrieved source bytes as an immutable snapshot.

    Timestamps are the local retrieval clock; they are not authenticated
    publication evidence, and the package never authorizes training or
    prediction.
    """

    if not isinstance(content, bytes) or not content:
        raise ValueError("Nonempty bytes required")

    if metadata.get("source_id") not in REAL_SOURCE_IDS:
        raise PermissionError("Unregistered source.")

    applicable = sorted({str(item) for item in applicable_game_ids})

    if not applicable:
        raise ValueError("Applicable game identifiers required")

    if not isinstance(version, int) or version < 1:
        raise ValueError("Invalid snapshot version")

    if (version == 1) != (supersedes is None):
        raise ValueError("Only later versions may supersede a snapshot")

    metadata = dict(metadata)
    metadata["content_sha256"] = calculate_content_sha256(content)

    assessment = assess_prospective_snapshot(metadata, content)

    manifest = {
        "metadata": metadata,
        "content_size_bytes": len(content),
        "content_sha256": metadata["content_sha256"],
        "applicable_game_ids": applicable,
        "snapshot_version": version,
        "supersedes_snapshot_id": supersedes,
        "validation_classification": (
            "prospective_candidate"
            if assessment["structural_checks_passed"]
            else "rejected_structural"
        ),
        "rejection_reasons": list(assessment["reasons"]),
        "capture_timestamp_authenticated": False,
        "source_publication_verified": False,
        "synthetic": False,
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "package_version": VERSION,
    }

    return {
        "snapshot_id": calculate_manifest_sha256(manifest),
        "manifest": manifest,
        "content": content,
    }


def verify_source_snapshot_package(package):

    try:

        manifest = package["manifest"]
        content = package["content"]

        if manifest["synthetic"] is not False:
            return False

        if manifest["research_only"] is not True:
            return False

        if manifest["metadata"]["source_id"] not in REAL_SOURCE_IDS:
            return False

        for field in SNAPSHOT_LOCKED_FLAGS:

            if manifest[field] is not False:
                return False

        if not isinstance(content, bytes) or not content:
            return False

        if len(content) != manifest["content_size_bytes"]:
            return False

        if calculate_content_sha256(content) != manifest["content_sha256"]:
            return False

        if calculate_manifest_sha256(manifest) != package["snapshot_id"]:
            return False

        return bool(manifest["applicable_game_ids"])

    except (KeyError, TypeError, ValueError, AttributeError):

        return False
