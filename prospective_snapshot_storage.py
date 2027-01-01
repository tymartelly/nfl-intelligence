"""Temporary synthetic evidence snapshot storage."""

import json
import re

from pathlib import Path
from tempfile import TemporaryDirectory

from prospective_snapshot import (
    verify_snapshot_package,
    verify_source_snapshot_package,
    canonical_json,
)

VERSION = "1.0.0"


class SyntheticSnapshotStore:

    def __init__(self):

        self._temporary = TemporaryDirectory(
            prefix="nfl_evidence_test_"
        )

        self.root = Path(self._temporary.name)

        self.closed = False

    def __enter__(self):

        return self

    def __exit__(self, exc_type, exc_value, traceback):

        self.close()

    def close(self):

        if not self.closed:

            self._temporary.cleanup()
            self.closed = True

    def _snapshot_path(self, snapshot_id):

        if self.closed:
            raise RuntimeError("Snapshot store is closed")

        if not isinstance(snapshot_id, str):
            raise ValueError("Invalid snapshot identifier")

        if re.fullmatch(
            r"[0-9a-f]{64}",
            snapshot_id,
        ) is None:
            raise ValueError("Invalid snapshot identifier")

        return self.root / snapshot_id

    def save(self, package):

        if not verify_snapshot_package(package):
            raise ValueError("Snapshot verification failed")

        snapshot_id = package["snapshot_id"]

        destination = self._snapshot_path(
            snapshot_id
        )

        if destination.exists():

            existing = self.load(snapshot_id)

            if existing != package:
                raise ValueError("Conflicting snapshot")

            return {
                "snapshot_id": snapshot_id,
                "storage_status": "already_present",
                "permanent_storage": False,
            }

        destination.mkdir(exist_ok=False)

        try:

            (destination / "manifest.json").write_bytes(
                canonical_json(package["manifest"])
            )

            (destination / "content.bin").write_bytes(
                package["content"]
            )

            self.load(snapshot_id)

        except Exception:

            for name in (
                "manifest.json",
                "content.bin",
            ):

                (destination / name).unlink(
                    missing_ok=True
                )

            destination.rmdir()

            raise

        return {
            "snapshot_id": snapshot_id,
            "storage_status": "stored",
            "permanent_storage": False,
        }

    def load(self, snapshot_id):

        directory = self._snapshot_path(
            snapshot_id
        )

        package = {
            "snapshot_id": snapshot_id,
            "manifest": json.loads(
                (directory / "manifest.json").read_text(
                    encoding="utf-8"
                )
            ),
            "content": (
                directory / "content.bin"
            ).read_bytes(),
        }

        if not verify_snapshot_package(package):
            raise ValueError(
                "Stored snapshot integrity failure"
            )

        return package

    def list_snapshot_ids(self):

        if self.closed:
            raise RuntimeError("Snapshot store is closed")

        return sorted(
            path.name
            for path in self.root.iterdir()
            if path.is_dir()
        )


def require_permanent_snapshot_storage(*args, **kwargs):

    raise PermissionError(
        "Permanent snapshot storage is not authorized."
    )


class PermanentSnapshotStore:
    """Append-only on-disk store for genuinely retrieved source snapshots.

    Existing snapshot directories are never modified. A correction is stored
    as a new version that names the snapshot it supersedes.
    """

    def __init__(self, root):

        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, snapshot_id):

        if (
            not isinstance(snapshot_id, str)
            or re.fullmatch(r"[0-9a-f]{64}", snapshot_id) is None
        ):
            raise ValueError("Invalid snapshot identifier")

        return self.root / snapshot_id

    def save(self, package):

        if not verify_source_snapshot_package(package):
            raise ValueError("Snapshot verification failed")

        snapshot_id = package["snapshot_id"]
        destination = self._path(snapshot_id)

        if destination.exists():

            if self.load(snapshot_id) != package:
                raise ValueError("Conflicting snapshot")

            return {
                "snapshot_id": snapshot_id,
                "storage_status": "already_present",
            }

        manifest = package["manifest"]
        previous = manifest["supersedes_snapshot_id"]

        if previous is not None and not self._path(previous).exists():
            raise ValueError("Superseded snapshot is not stored")

        destination.mkdir(exist_ok=False)

        try:

            (destination / "content.bin").write_bytes(package["content"])
            (destination / "manifest.json").write_bytes(
                canonical_json(manifest)
            )
            self.load(snapshot_id)

        except Exception:

            for name in ("manifest.json", "content.bin"):
                (destination / name).unlink(missing_ok=True)

            destination.rmdir()

            raise

        return {"snapshot_id": snapshot_id, "storage_status": "stored"}

    def load(self, snapshot_id):

        directory = self._path(snapshot_id)

        package = {
            "snapshot_id": snapshot_id,
            "manifest": json.loads(
                (directory / "manifest.json").read_text(encoding="utf-8")
            ),
            "content": (directory / "content.bin").read_bytes(),
        }

        if not verify_source_snapshot_package(package):
            raise ValueError("Stored snapshot integrity failure")

        return package

    def list_snapshot_ids(self):

        return sorted(
            path.name
            for path in self.root.iterdir()
            if path.is_dir()
        )

    def list_manifests(self):

        manifests = []

        for snapshot_id in self.list_snapshot_ids():

            manifests.append(
                {
                    "snapshot_id": snapshot_id,
                    **self.load(snapshot_id)["manifest"],
                }
            )

        return manifests

    def next_version(self, source_id, dataset_id):
        """Return (version, id of latest earlier snapshot or None)."""

        earlier = [
            item
            for item in self.list_manifests()
            if item["metadata"]["source_id"] == source_id
            and item["metadata"]["dataset_id"] == dataset_id
        ]

        if not earlier:
            return 1, None

        latest = max(earlier, key=lambda item: item["snapshot_version"])

        return latest["snapshot_version"] + 1, latest["snapshot_id"]
