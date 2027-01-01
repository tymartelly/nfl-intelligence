"""Deterministic statistical output record identity."""

import hashlib
import json

from player_prediction_storage_config import (
    POSITION_TARGETS,
    VALIDATION_TIERS,
)

VERSION = "1.0.0"


def stable_identifier(namespace, payload):

    encoded = json.dumps(
        {
            "namespace": namespace,
            "payload": payload,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")

    return hashlib.sha256(encoded).hexdigest()


def require_text(value, field):

    if not isinstance(value, str) or not value.strip():

        raise ValueError(f"Invalid {field}")

    if value != value.strip():

        raise ValueError(
            f"Unexpected whitespace in {field}"
        )

    return value


def build_logical_record_id(
    game_id,
    player_id,
    position,
    target_name,
    model_id,
    validation_tier,
):

    for field, value in (
        ("game_id", game_id),
        ("player_id", player_id),
        ("model_id", model_id),
    ):

        require_text(value, field)

    if position not in POSITION_TARGETS:

        raise ValueError("Unsupported position")

    if target_name not in POSITION_TARGETS[position]:

        raise ValueError("Unsupported position-target pair")

    if validation_tier not in VALIDATION_TIERS:

        raise ValueError("Unsupported validation tier")

    return stable_identifier(
        "player_statistical_logical_record_v1",
        {
            "game_id": game_id,
            "player_id": player_id,
            "position": position,
            "target_name": target_name,
            "model_id": model_id,
            "validation_tier": validation_tier,
        },
    )


def build_versioned_record_id(
    logical_record_id,
    record_version,
):

    require_text(
        logical_record_id,
        "logical_record_id",
    )

    if type(record_version) is not int:

        raise ValueError("Version must be an integer")

    if record_version < 1:

        raise ValueError("Version must be positive")

    return stable_identifier(
        "player_statistical_record_version_v1",
        {
            "logical_record_id": logical_record_id,
            "record_version": record_version,
        },
    )


def validate_version_chain(records):

    records = list(records)

    if not records:

        return True

    ordered = sorted(
        records,
        key=lambda row: row["record_version"],
    )

    logical_id = ordered[0]["logical_record_id"]

    previous_id = None

    for expected_version, row in enumerate(
        ordered,
        start=1,
    ):

        if row["logical_record_id"] != logical_id:

            raise ValueError(
                "Mixed logical record identities"
            )

        if row["record_version"] != expected_version:

            raise ValueError(
                "Missing or duplicate record version"
            )

        expected_id = build_versioned_record_id(
            logical_id,
            expected_version,
        )

        if row["record_id"] != expected_id:

            raise ValueError(
                "Versioned record identity mismatch"
            )

        if row["previous_record_id"] != previous_id:

            raise ValueError(
                "Broken previous-version reference"
            )

        previous_id = row["record_id"]

    return True
