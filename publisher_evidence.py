
"""Read-only verification of timestamped publisher assets."""

import hashlib
import json
from pathlib import Path
from datetime import datetime

from timestamp_evidence_adapter import verify_content_evidence

VERSION = "1.0.0"

REQUIRED_DATASETS = (
    "schedules",
    "weekly_rosters",
    "injury_reports",
    "player_stats",
)


def sha256(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_publisher_evidence(
    source_root,
    timestamp_root,
    cutoff_utc,
):
    source_root = Path(source_root)
    timestamp_root = Path(timestamp_root)

    if isinstance(cutoff_utc, str):
        cutoff_utc = datetime.fromisoformat(cutoff_utc)

    if cutoff_utc.tzinfo is None:
        raise ValueError("Cutoff must be timezone-aware")

    results = {}

    for dataset in REQUIRED_DATASETS:

        source = source_root / dataset
        package = timestamp_root / dataset

        try:
            binding = json.loads(
                (package / "binding.json").read_text(
                    encoding="utf-8"
                )
            )

            timestamp = verify_content_evidence(
                package,
                cutoff_utc=cutoff_utc,
            )

            checks = {
                "content_integrity": (
                    sha256(source / "content.csv")
                    == binding.get("content_sha256")
                ),
                "metadata_integrity": (
                    sha256(source / "publisher_metadata.json")
                    == binding.get("publisher_metadata_sha256")
                ),
                "report_integrity": (
                    sha256(source / "verification.json")
                    == binding.get("verification_report_sha256")
                ),
                "timestamp_before_cutoff": (
                    timestamp["binding_timestamp_verified"]
                ),
                "dataset_identity": (
                    binding.get("dataset") == dataset
                ),
                "evidence_type": (
                    binding.get("evidence_type")
                    == "publisher_asset_content_existence"
                ),
            }

            results[dataset] = {
                "verified": all(checks.values()),
                "checks": checks,
                "content_sha256": binding.get("content_sha256"),
                "timestamp_utc": timestamp["timestamp_utc"],
            }

        except Exception as exc:
            results[dataset] = {
                "verified": False,
                "error": str(exc),
            }

    return {
        "version": VERSION,
        "datasets": results,
        "verified_count": sum(
            item["verified"]
            for item in results.values()
        ),
        "all_content_verified": all(
            item["verified"]
            for item in results.values()
        ),
        "capture_timestamp_authenticated": False,
        "source_publication_verified": False,
        "independent_validation_established": False,
        "prediction_authorized": False,
    }
