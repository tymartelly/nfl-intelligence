"""Download the manually published data snapshot for the public website.

Runs only on the hosted Linux deployment (or when PROPTHEORY_BOOTSTRAP=1), so it
never touches the protected local databases on the laptop.
"""

from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
import shutil
import threading
import urllib.request
from pathlib import Path
from uuid import uuid4

from public_data.common import ASSET_TARGETS, MANIFEST_NAME, REPO, RELEASE_TAG, ROOT

BASE_URL = f"https://github.com/{REPO}/releases/download/{RELEASE_TAG}"
MARKER = ROOT / "data" / "public_cache" / "installed.json"
NBA_TARGET = ROOT / ASSET_TARGETS["nba_working.duckdb"]
NBA_POINTER = ROOT / ASSET_TARGETS["nba13_working_database.json"]
_REPLACE_LOCK = threading.Lock()
_BOOTSTRAP_LOCK = threading.Lock()


def _should_run() -> bool:
    return os.name != "nt" or os.environ.get("PROPTHEORY_BOOTSTRAP") == "1"


def _replace(source: Path, destination: Path) -> None:
    with _REPLACE_LOCK:
        source.replace(destination)


@contextmanager
def _installation_lock():
    with _BOOTSTRAP_LOCK:
        if os.name == "nt":
            yield
            return

        import fcntl

        lock_path = MARKER.with_name(".bootstrap.lock")
        lock_path.parent.mkdir(parents=True, exist_ok=True)

        with lock_path.open("a+b") as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def _fetch(name: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(
        f".{dest.name}.{uuid4().hex}.part"
    )
    try:
        with urllib.request.urlopen(
            f"{BASE_URL}/{name}",
            timeout=600,
        ) as response, open(tmp, "wb") as out:
            shutil.copyfileobj(response, out, length=1024 * 1024)
        _replace(tmp, dest)
    finally:
        if tmp.exists():
            tmp.unlink()


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(
        f".{path.name}.{uuid4().hex}.part"
    )
    try:
        temporary.write_text(content, encoding="utf-8")
        _replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _rewrite_pointer() -> None:
    """Point the NBA pointer at the Linux location; the hash check still applies."""
    pointer = json.loads(NBA_POINTER.read_text(encoding="utf-8"))
    if _sha256(NBA_TARGET).lower() != pointer["database_sha256"].lower():
        raise RuntimeError("Published NBA database does not match its pointer hash.")

    database_path = Path(pointer["database"])
    if not database_path.is_absolute():
        database_path = ROOT / database_path
    if database_path.resolve() != NBA_TARGET.resolve():
        pointer["database"] = str(NBA_TARGET)
        _atomic_write(
            NBA_POINTER,
            json.dumps(pointer, indent=2),
        )


def _rebase_nba_snapshot() -> None:
    """Keep saved NBA picks bound to the exported pointer and preview, without recalculating."""
    snapshot_path = ROOT / ASSET_TARGETS["nba.json"]
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8-sig"))
    if snapshot.get("sport") != "NBA" or snapshot.get("complete") is not True:
        raise RuntimeError("Published NBA prediction snapshot is not complete.")

    preview_path = ROOT / ASSET_TARGETS["nba13_preview_latest.json"]
    revision = hashlib.sha256(
        NBA_POINTER.read_bytes() + preview_path.read_bytes()
    ).hexdigest()
    snapshot["revision"] = revision

    _atomic_write(snapshot_path, json.dumps(snapshot))


def ensure_public_data() -> bool:
    """Install the published snapshot if it differs from the installed copy.

    Returns True when a download happened. Files are verified against the manifest
    SHA-256 before replacing any existing file; a failed download keeps the previous
    installed files.
    """
    if not _should_run():
        return False

    with _installation_lock():
        return _install_public_data()


def _install_public_data() -> bool:
    manifest_path = ROOT / "data" / "public_cache" / MANIFEST_NAME
    _fetch(MANIFEST_NAME, manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_digest = _sha256(manifest_path)

    marker_matches = (
        MARKER.exists()
        and json.loads(MARKER.read_text(encoding="utf-8")).get("manifest")
        == manifest_digest
    )
    targets_present = all(
        (ROOT / ASSET_TARGETS[name]).is_file()
        for name in manifest["assets"]
    )
    if marker_matches and targets_present:
        return False

    staged_assets = []
    install_id = uuid4().hex
    try:
        for name, entry in manifest["assets"].items():
            target = ROOT / ASSET_TARGETS[name]
            if target.exists() and _sha256(target) == entry["sha256"]:
                continue
            staged = target.with_name(
                f".{target.name}.{install_id}.download"
            )
            _fetch(name, staged)
            if _sha256(staged) != entry["sha256"]:
                staged.unlink()
                raise RuntimeError(
                    f"Checksum mismatch for published asset {name}"
                )
            staged_assets.append((staged, target))
    except Exception:
        for staged, _ in staged_assets:
            if staged.exists():
                staged.unlink()
        raise

    for staged, target in staged_assets:
        target.parent.mkdir(parents=True, exist_ok=True)
        _replace(staged, target)

    _rewrite_pointer()
    _rebase_nba_snapshot()
    _atomic_write(
        MARKER,
        json.dumps({"manifest": manifest_digest}),
    )
    return True
