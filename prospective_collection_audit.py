"""Prospective evidence collection integrity audit."""

import pandas as pd

from prospective_source_registry import (
    build_prospective_source_registry,
)

VERSION = "1.0.0"


def audit_snapshot_store(store):

    records = []

    for snapshot_id in store.list_snapshot_ids():

        try:

            package = store.load(snapshot_id)

            metadata = package["manifest"]["metadata"]

            records.append({
                "snapshot_id": snapshot_id,
                "source_id": metadata["source_id"],
                "dataset_id": metadata["dataset_id"],
                "integrity_verified": True,
                "integrity_error": None,
                "synthetic": True,
                "capture_authenticated": False,
                "snapshot_eligible": False,
                "training_authorized": False,
                "prediction_authorized": False,
            })

        except (ValueError, OSError, TypeError, KeyError) as exc:

            records.append({
                "snapshot_id": snapshot_id,
                "source_id": None,
                "dataset_id": None,
                "integrity_verified": False,
                "integrity_error": str(exc),
                "synthetic": None,
                "capture_authenticated": False,
                "snapshot_eligible": False,
                "training_authorized": False,
                "prediction_authorized": False,
            })

    return pd.DataFrame(
        records,
        columns=[
            "snapshot_id",
            "source_id",
            "dataset_id",
            "integrity_verified",
            "integrity_error",
            "synthetic",
            "capture_authenticated",
            "snapshot_eligible",
            "training_authorized",
            "prediction_authorized",
        ],
    )


def build_collection_readiness_report(store):

    sources = build_prospective_source_registry()

    snapshots = audit_snapshot_store(store)

    return {
        "registered_sources": len(sources),
        "critical_sources": int(
            sources["collection_priority"]
            .eq("critical").sum()
        ),
        "stored_snapshots": len(snapshots),
        "integrity_verified_snapshots": int(
            snapshots["integrity_verified"]
            .eq(True).sum()
        ),
        "corrupted_snapshots": int(
            snapshots["integrity_verified"]
            .eq(False).sum()
        ),
        "authenticated_snapshots": 0,
        "eligible_snapshots": 0,
        "source_registry": sources,
        "snapshot_audit": snapshots,
        "real_collection_authorized": False,
        "permanent_storage_authorized": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "audit_version": VERSION,
    }
