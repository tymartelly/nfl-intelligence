from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import duckdb
import pandas as pd

from prospective_source_registry import (
    build_prospective_source_registry,
)
from prospective_snapshot import (
    build_synthetic_snapshot,
)
from prospective_snapshot_storage import (
    SyntheticSnapshotStore,
)


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data/nfl_intelligence.duckdb"


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "source_infrastructure" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

source_registry = build_prospective_source_registry()

with duckdb.connect(str(DB), read_only=True) as con:
    local_counts = {}
    for table in (
        "schedules",
        "team_stats",
        "player_stats",
        "rosters",
    ):
        exists = con.execute(
            "SELECT count(1) "
            "FROM information_schema.tables "
            "WHERE table_name = ?",
            [table],
        ).fetchone()[0]
        if exists:
            local_counts[table] = int(
                con.execute(
                    f"SELECT count(1) FROM {table}"
                ).fetchone()[0]
            )
        else:
            local_counts[table] = 0

source_registry["local_record_count"] = (
    source_registry["dataset_id"].map(
        local_counts
    ).fillna(0).astype("int64")
)
source_registry[
    "historical_publication_verified"
] = False
source_registry[
    "source_freshness_status"
] = "research_archive"

source_registry.to_csv(
    OUT / "source_registry.csv",
    index=False,
)

with SyntheticSnapshotStore() as store:
    package = build_synthetic_snapshot(
        {
            "source_id": "synthetic_source",
            "dataset_id": "synthetic_dataset",
            "source_version": "test-v1",
            "evidence_record_id": "synthetic-evidence-1",
            "reference_game_id": "synthetic_game",
            "requested_at_utc":
                "2029-09-01T12:00:00Z",
            "retrieved_at_utc":
                "2029-09-01T12:30:00Z",
            "reference_kickoff_utc":
                "2029-09-08T20:30:00Z",
            "publication_timestamp_utc": None,
            "game_id": "synthetic_game",
            "player_id": "synthetic_player",
            "schedule_version": None,
            "source_content_type": "text/csv",
        },
        b"synthetic_historical_fixture",
    )
    saved = store.save(package)
    loaded = store.load(
        package["snapshot_id"]
    )
snapshot_status = {
    "snapshot_storage": "synthetic_temp_store",
    "snapshot_saved": True,
    "snapshot_loaded":
        loaded == package,
    "permanent_storage": False,
    "historical_authentication":
        "unresolved",
}

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "source_registry_records":
        len(source_registry),
    "local_record_counts":
        local_counts,
    "source_publication_verified":
        False,
    "snapshot_status":
        snapshot_status,
    "data_monitoring_status":
        "local_registry_only",
    "network_requests":
        0,
    "output_directory":
        str(OUT),
}

(OUT / "phase35_36_source_infrastructure_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "source_registry_records":
        len(source_registry),
    "snapshot_loaded":
        loaded == package,
}, indent=2))
