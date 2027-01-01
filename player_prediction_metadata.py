"""Synthetic model and execution metadata."""

from historical_completion_evidence import (
    parse_aware_utc,
)

from player_prediction_storage_config import (
    SCHEMA_VERSION,
    VALIDATION_TIERS,
)

from player_prediction_identity import (
    require_text,
)

from player_prediction_provenance import (
    require_synthetic_identifier,
)

VERSION = "1.0.0"


def build_synthetic_model_metadata(
    *,
    model_id,
    model_name,
    model_version,
    model_family="synthetic_fixture",
):

    require_synthetic_identifier(
        model_id,
        "model_id",
    )

    for field, value in (
        ("model_name", model_name),
        ("model_version", model_version),
        ("model_family", model_family),
    ):

        require_text(value, field)

    return {
        "model_id": model_id,
        "model_name": model_name,
        "model_version": model_version,
        "model_family": model_family,
        "synthetic": True,
        "fitted": False,
        "empirically_validated": False,
    }


def build_synthetic_run_metadata(
    *,
    run_id,
    created_at_utc,
    validation_tier,
):

    require_synthetic_identifier(
        run_id,
        "run_id",
    )

    if validation_tier not in VALIDATION_TIERS:

        raise ValueError(
            "Unsupported validation tier"
        )

    created = parse_aware_utc(
        created_at_utc
    )

    if created is None:

        raise ValueError(
            "Timezone-aware run timestamp required"
        )

    return {
        "run_id": run_id,
        "created_at_utc": created.isoformat(),
        "validation_tier": validation_tier,
        "schema_version": SCHEMA_VERSION,
        "synthetic": True,
        "training_authorized": False,
        "prediction_authorized": False,
    }


def validate_metadata_alignment(
    package,
    model,
    run,
):

    record = package["record"]

    if record["model_id"] != model["model_id"]:

        raise ValueError(
            "Model identity mismatch"
        )

    if record["run_id"] != run["run_id"]:

        raise ValueError(
            "Run identity mismatch"
        )

    if package["validation_tier"] != run["validation_tier"]:

        raise ValueError(
            "Validation tier mismatch"
        )

    if run["schema_version"] != SCHEMA_VERSION:

        raise ValueError(
            "Schema version mismatch"
        )

    run_created = parse_aware_utc(
        run["created_at_utc"]
    )

    record_created = parse_aware_utc(
        record["created_at_utc"]
    )

    if run_created is None or record_created is None:

        raise ValueError(
            "Invalid execution chronology"
        )

    if run_created > record_created:

        raise ValueError(
            "Output predates its execution record"
        )

    for item in (model, run, record):

        if item["synthetic"] is not True:

            raise PermissionError(
                "Nonsynthetic metadata rejected"
            )

    if model["fitted"] is not False:

        raise PermissionError(
            "Fitted models are not authorized"
        )

    if model["empirically_validated"] is not False:

        raise PermissionError(
            "Empirical validation is not established"
        )

    for field in (
        "training_authorized",
        "prediction_authorized",
    ):

        if run[field] is not False:

            raise PermissionError(
                "Unauthorized execution metadata"
            )

    return True
