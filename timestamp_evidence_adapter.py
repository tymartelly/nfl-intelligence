
"""Verify signed content-existence evidence for research."""

import hashlib
import json
from pathlib import Path

from trusted_timestamp import verify_timestamp

VERSION = "1.0.0"


def verify_content_evidence(package_directory, cutoff_utc=None):
    directory = Path(package_directory)

    binding = (directory / "binding.json").read_bytes()
    response = (directory / "response.tsr").read_bytes()
    request = (directory / "request.tsq").read_bytes()

    metadata = json.loads(binding)

    result = verify_timestamp(
        content=binding,
        response=response,
        cutoff_utc=cutoff_utc,
        request=request,
    )

    return {
        "adapter_version": VERSION,
        "evidence_type": metadata.get("evidence_type"),
        "binding_sha256": hashlib.sha256(binding).hexdigest(),
        "content_sha256": metadata.get("content_sha256"),
        "binding_timestamp_verified": result.get("verified") is True,
        "timestamp_utc": result.get("timestamp_utc"),
        "verification_details": result,
        "capture_timestamp_authenticated": False,
        "source_publication_verified": False,
        "prediction_authorized": False,
        "research_only": True,
    }
