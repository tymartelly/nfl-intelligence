"""Defensive storage preparation and source fingerprints."""

import hashlib
import json

from pathlib import Path

from player_source_fingerprint import (
    build_season_fingerprint,
)

from defensive_feature_dataset import (
    FAMILIES,
    validate_defensive_datasets,
)

VERSION = "1.0.0"

RAW_PATH = Path("data/participation/raw")

ACTUAL_TABLES = {
    family: f"defense_actual_{family}"
    for family in FAMILIES
}

HISTORY_TABLES = {
    family: f"defense_history_{family}"
    for family in FAMILIES
}

CODE_FILES = (
    "defense_position.py",
    "defense_game_context.py",
    "defense_play_source.py",
    "defense_efficiency.py",
    "defense_opponent_adjustment.py",
    "defense_historical_trends.py",
    "defensive_feature_dataset.py",
    "defensive_feature_storage.py",
    "research_pbp.py",
    "prediction_features.py",
    "prediction_pbp_archive.py",
    "team_identity.py",
)

BUILD_MANIFEST = "defense_build_manifest"

SOURCE_MANIFEST = "defense_source_manifest"

REGISTRY_TABLE = "defense_feature_registry"

CONTEXT_TABLE = "defense_feature_context"


def file_sha256(path):

    digest = hashlib.sha256()

    with Path(path).open("rb") as stream:

        for block in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):

            digest.update(block)

    return digest.hexdigest()


def build_defensive_fingerprint(season):

    season = int(season)

    code_hashes = {
        name: file_sha256(name)
        for name in CODE_FILES
    }

    participation = (
        RAW_PATH
        / f"participation_{season}.parquet"
    )

    participation_hash = (
        file_sha256(participation)
        if participation.exists()
        else None
    )

    details = {
        "season": season,
        "fingerprint_version": VERSION,
        "core_source": build_season_fingerprint(
            season
        ),
        "participation_sha256":
            participation_hash,
        "code_hashes": code_hashes,
    }

    payload = json.dumps(
        details,
        sort_keys=True,
        default=str,
        separators=(",", ":"),
    )

    return {
        "season": season,
        "fingerprint_version": VERSION,
        "season_fingerprint": (
            hashlib.sha256(
                payload.encode("utf-8")
            ).hexdigest()
        ),
        "source_details": details,
        "publication_time_verified": False,
        "model_training_eligible": False,
    }


def prepare_defensive_storage(datasets):

    validate_defensive_datasets(datasets)

    tables = {}

    for family, frame in datasets[
        "actuals"
    ].items():

        if not frame.empty:

            tables[
                ACTUAL_TABLES[family]
            ] = frame.copy()

    for family, frame in datasets[
        "history"
    ].items():

        if not frame.empty:

            tables[
                HISTORY_TABLES[family]
            ] = frame.copy()

    tables[CONTEXT_TABLE] = (
        datasets["context"].copy()
    )

    tables[REGISTRY_TABLE] = (
        datasets["registry"].copy()
    )

    return tables
