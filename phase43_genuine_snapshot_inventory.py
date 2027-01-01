from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import socket

import pandas as pd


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
OUT = ROOT / "research_evidence" / "phase43" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

evidence_dirs = sorted(
    (ROOT / "research_evidence" / "phase24e").glob("*")
)
evidence_dirs = [
    path for path in evidence_dirs
    if path.is_dir()
    and (
        path
        / "phase24e_external_evidence_inventory.csv"
    ).exists()
]
if not evidence_dirs:
    raise RuntimeError("No staged evidence")

SOURCE = evidence_dirs[-1]
inventory = pd.read_csv(
    SOURCE
    / "phase24e_external_evidence_inventory.csv"
)

snapshots = []
for row in inventory[
    inventory["acquisition_status"].eq("acquired")
].itertuples(index=False):
    source_path = Path(row.local_path)
    if not source_path.exists():
        continue
    destination = OUT / (
        str(row.release_tag)
        + "__"
        + source_path.name
    )
    shutil.copy2(
        source_path,
        destination,
    )
    snapshots.append({
        "snapshot_type":
            "genuine_retrieved_public_asset",
        "source_name":
            row.source_name,
        "release_tag":
            row.release_tag,
        "asset_name":
            row.asset_name,
        "source_url":
            row.asset_url,
        "release_published_at":
            row.release_published_at,
        "asset_created_at":
            row.asset_created_at,
        "retrieval_timestamp_utc":
            row.retrieval_timestamp_utc,
        "local_snapshot_path":
            str(destination),
        "sha256":
            sha256(destination),
        "historical_publication_authenticated":
            False,
        "source_version_authenticated":
            False,
        "source_completion_authenticated":
            False,
        "schedule_publication_authenticated":
            False,
        "strict_snapshot_eligible":
            False,
    })

snapshot_frame = pd.DataFrame(
    snapshots
)
snapshot_frame.to_csv(
    OUT / "genuine_source_snapshot_inventory.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "genuine_source_snapshots":
        len(snapshots),
    "authenticated_source_snapshots":
        0,
    "authenticated_publication_evidence":
        0,
    "authenticated_completion_evidence":
        0,
    "authenticated_schedule_evidence":
        0,
    "authenticated_source_version_evidence":
        0,
    "synthetic_snapshots":
        "separate temporary test infrastructure",
    "strict_snapshot_eligible":
        False,
    "output_directory":
        str(OUT),
}

(OUT / "phase43_genuine_snapshot_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "genuine_source_snapshots":
        len(snapshots),
    "authenticated_source_snapshots":
        0,
}, indent=2))
