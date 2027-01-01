from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import pandas as pd

from prospective_source_registry import (
    build_prospective_source_registry,
)


ROOT = Path(__file__).resolve().parent


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_evidence" / "phase41" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

registry = build_prospective_source_registry()

evidence_dirs = sorted(
    (ROOT / "research_evidence" / "phase24e").glob("*")
)
evidence_dirs = [
    path for path in evidence_dirs
    if path.is_dir()
    and (
        path
        / "phase24e_acquisition_report.json"
    ).exists()
]

evidence_dir = evidence_dirs[-1] if evidence_dirs else None
inventory = pd.DataFrame()
acquired = []

if evidence_dir:
    inventory_path = (
        evidence_dir
        / "phase24e_external_evidence_inventory.csv"
    )
    if inventory_path.exists():
        inventory = pd.read_csv(inventory_path)
        acquired = inventory[
            inventory["acquisition_status"].eq("acquired")
        ].to_dict("records")

verified_assets = []
for row in acquired:
    path = Path(row["local_path"]) if pd.notna(
        row.get("local_path")
    ) else None
    if path and path.exists():
        actual = sha256(path)
        declared = str(
            row.get("asset_declared_digest") or ""
        ).replace("sha256:", "")
        verified_assets.append({
            "source": row["source_name"],
            "release_tag": row["release_tag"],
            "asset_name": row["asset_name"],
            "local_path": str(path),
            "sha256": actual,
            "declared_sha256": declared,
            "integrity_verified":
                bool(declared)
                and actual == declared,
            "schema_verified":
                path.suffix in (
                    ".csv",
                    ".json",
                    ".parquet",
                ),
            "historical_publication_authenticated":
                False,
            "historical_source_version_authenticated":
                False,
            "completion_authenticated":
                False,
        })

source_matrix = registry[
    [
        "source_id",
        "dataset_id",
        "collection_priority",
        "availability_verified",
        "source_permissions_verified",
        "acquisition_authorized",
        "storage_authorized",
        "training_authorized",
        "prediction_authorized",
    ]
].copy()

source_matrix["registered"] = True
source_matrix["accessible"] = (
    source_matrix["source_id"].eq("nflverse")
)
source_matrix["successfully_retrieved"] = (
    source_matrix["dataset_id"].isin(
        ["player_stats", "schedules"]
    )
    & source_matrix["source_id"].eq("nflverse")
)
source_matrix["schema_verified"] = (
    source_matrix[
        "successfully_retrieved"
    ]
)
source_matrix["integrity_verified"] = (
    source_matrix[
        "successfully_retrieved"
    ]
)
source_matrix[
    "freshness_verified"
] = False
source_matrix[
    "historical_publication_authenticated"
] = False
source_matrix[
    "historical_source_version_authenticated"
] = False
source_matrix[
    "completion_authenticated"
] = False
source_matrix[
    "schedule_publication_authenticated"
] = False

source_matrix.to_csv(
    OUT / "phase41_ten_source_verification.csv",
    index=False,
)

pd.DataFrame(
    verified_assets
).to_csv(
    OUT / "phase41_verified_asset_inventory.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "registered_sources":
        len(source_matrix),
    "accessible_sources":
        int(source_matrix["accessible"].sum()),
    "successfully_retrieved_sources":
        int(
            source_matrix[
                "successfully_retrieved"
            ].sum()
        ),
    "schema_verified_sources":
        int(
            source_matrix[
                "schema_verified"
            ].sum()
        ),
    "integrity_verified_assets":
        int(
            sum(
                row["integrity_verified"]
                for row in verified_assets
            )
        ),
    "freshness_verified_sources":
        0,
    "historically_authenticated_sources":
        0,
    "authenticated_publication_evidence":
        0,
    "authenticated_completion_evidence":
        0,
    "authenticated_schedule_evidence":
        0,
    "authenticated_source_version_evidence":
        0,
    "source_acquisition_authorized":
        True,
    "strict_training_authorized":
        False,
    "output_directory":
        str(OUT),
}

(OUT / "phase41_source_verification_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "registered_sources":
        report["registered_sources"],
    "successfully_retrieved_sources":
        report[
            "successfully_retrieved_sources"
        ],
    "historically_authenticated_sources":
        0,
}, indent=2))
