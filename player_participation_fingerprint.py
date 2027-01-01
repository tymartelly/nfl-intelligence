"""Phase 5 participation source fingerprints."""

import hashlib
import json

from pathlib import Path
from datetime import datetime, timezone

from player_source_fingerprint import (
    build_season_fingerprint,
)

VERSION = "1.0.0"

RAW_PATH = Path("data/participation/raw")

SEASONAL_SOURCES = (
    "snap_counts",
    "depth_charts",
    "weekly_rosters",
    "injuries",
    "participation",
)

CODE_FILES = (
    "player_participation.py",
    "player_roles.py",
    "player_role_features.py",
    "player_injuries.py",
    "player_availability.py",
    "player_play_participation.py",
    "player_route_analysis.py",
    "player_advanced_context.py",
    "player_participation_dataset.py",
    "player_participation_history.py",
    "player_participation_registry.py",
    "player_participation_storage.py",
    "player_participation_writer.py",
    "player_participation_fingerprint.py",
    "team_identity.py",
    "research_pbp.py",
    "prediction_features.py",
    "prediction_pbp_archive.py",
)

MANIFEST_FILES = (
    "source_manifest.json",
    "depth_roster_manifest.json",
    "injury_source_manifest.json",
    "play_participation_manifest.json",
)


def sha256_file(path):

    digest = hashlib.sha256()

    with path.open("rb") as handle:

        for chunk in iter(
            lambda: handle.read(1024 * 1024),
            b"",
        ):

            digest.update(chunk)

    return digest.hexdigest()


def hash_payload(payload):

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    ).encode("utf-8")

    return hashlib.sha256(encoded).hexdigest()


def describe_file(path):

    if not path.exists():

        return {
            "path": path.as_posix(),
            "available": False,
            "sha256": None,
            "size_bytes": None,
        }

    return {
        "path": path.as_posix(),
        "available": True,
        "sha256": sha256_file(path),
        "size_bytes": path.stat().st_size,
    }


def build_shared_fingerprint():

    code = {
        name: describe_file(Path(name))
        for name in CODE_FILES
    }

    missing_code = [
        name for name, details in code.items()
        if not details["available"]
    ]

    if missing_code:

        raise FileNotFoundError(missing_code)

    identity = describe_file(
        RAW_PATH / "players.parquet"
    )

    if not identity["available"]:

        raise FileNotFoundError(
            "Missing player identity source"
        )

    manifests = {
        name: describe_file(RAW_PATH / name)
        for name in MANIFEST_FILES
    }

    return {
        "code": code,
        "identity": identity,
        "source_manifests": manifests,
        "shared_fingerprint": hash_payload({
            "code": code,
            "identity": identity,
        }),
    }


def build_participation_fingerprint(
    season,
    shared=None,
):

    if shared is None:

        shared = build_shared_fingerprint()

    files = {
        name: describe_file(
            RAW_PATH / f"{name}_{season}.parquet"
        )
        for name in SEASONAL_SOURCES
    }

    required = [
        name for name in SEASONAL_SOURCES
        if name != "participation"
        or season <= 2025
    ]

    missing = [
        name for name in required
        if not files[name]["available"]
    ]

    if missing:

        raise FileNotFoundError(
            f"{season}: {missing}"
        )

    database = build_season_fingerprint(
        season
    )

    if "season_fingerprint" not in database:

        raise ValueError(
            "Unexpected Phase 4 fingerprint schema"
        )

    payload = {
        "season": season,
        "fingerprint_version": VERSION,
        "shared_fingerprint": (
            shared["shared_fingerprint"]
        ),
        "database_fingerprint": (
            database["season_fingerprint"]
        ),
        "seasonal_sources": files,
    }

    return {
        **payload,
        "season_fingerprint": hash_payload(
            payload
        ),
        "captured_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "source_details": {
            "shared": shared,
            "database": database,
            "files": files,
        },
        "source_lineage_verified": False,
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
    }
