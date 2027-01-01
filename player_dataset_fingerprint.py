"""Content fingerprints for historical research datasets."""

import hashlib
import json

from pathlib import Path

import pandas as pd

from player_dataset_config import DATASET_KEYS

VERSION = "1.0.0"

KEYS = list(DATASET_KEYS)

CODE_FILES = (
    "player_dataset_config.py",
    "player_historical_dataset.py",
    "player_dataset_partitions.py",
    "player_dataset_preprocessing.py",
    "player_population_bias.py",
    "player_feature_selection.py",
    "player_dataset_fingerprint.py",
    "player_dataset_pipeline.py",
)


def hash_json(value):

    payload = json.dumps(
        value,
        sort_keys=True,
        default=str,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(
        payload
    ).hexdigest()


def fingerprint_frame(frame):

    if frame.columns.duplicated().any():

        raise ValueError(
            "Duplicate columns in fingerprint input"
        )

    columns = sorted(
        frame.columns.tolist()
    )

    ordered = frame[columns]

    if set(KEYS).issubset(columns):

        if ordered.duplicated(KEYS).any():

            raise ValueError(
                "Duplicate fingerprint identities"
            )

        ordered = ordered.sort_values(
            KEYS
        )

    elif "central_feature_id" in columns:

        ordered = ordered.sort_values(
            "central_feature_id"
        )

    ordered = ordered.reset_index(
        drop=True
    )

    digest = hashlib.sha256()

    schema = [
        (column, str(ordered[column].dtype))
        for column in columns
    ]

    digest.update(
        hash_json(schema).encode("utf-8")
    )

    digest.update(
        str(len(ordered)).encode("utf-8")
    )

    for column in columns:

        values = pd.util.hash_pandas_object(
            ordered[column],
            index=False,
        )

        digest.update(
            values.to_numpy().tobytes()
        )

    return {
        "records": len(ordered),
        "columns": len(columns),
        "sha256": digest.hexdigest(),
    }


def fingerprint_dataset_code():

    records = {}

    for filename in CODE_FILES:

        path = Path(filename)

        if not path.is_file():

            raise FileNotFoundError(filename)

        records[filename] = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

    return {
        "files": records,
        "code_sha256": hash_json(records),
    }


def build_dataset_fingerprint(
    dataset,
    selection=None,
):

    frames = {
        "context": dataset["context"],
        "registry": dataset["registry"],
        "outcomes": dataset["outcomes"],
        "availability": dataset["availability"],
        "outcome_availability": (
            dataset["outcome_availability"]
        ),
    }

    for name, block in (
        dataset["feature_blocks"].items()
    ):

        frames[f"feature_block__{name}"] = block

    components = {
        name: fingerprint_frame(frame)
        for name, frame in sorted(
            frames.items()
        )
    }

    code = fingerprint_dataset_code()

    manifest = {
        "season": dataset["season"],
        "position": dataset["position"],
        "partition": dataset["partition"],
        "dataset_version": dataset["dataset_version"],
        "target_names": list(
            dataset["target_names"]
        ),
        "quarantined_features_included": (
            dataset["quarantined_features_included"]
        ),
        "defensive_categories_included": (
            dataset["defensive_categories_included"]
        ),
        "components": components,
        "code_sha256": code["code_sha256"],
        "pandas_version": pd.__version__,
        "fingerprint_version": VERSION,
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
    }

    if selection is not None:

        manifest["selected_feature_ids"] = list(
            selection["selected_feature_ids"]
        )

        manifest["selection_version"] = (
            selection["selection_version"]
        )

    manifest["dataset_sha256"] = hash_json(
        manifest
    )

    return manifest
