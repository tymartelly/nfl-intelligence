"""Synthetic statistical output record contracts."""

import math

from datetime import timedelta
from numbers import Real

from historical_completion_evidence import (
    parse_aware_utc,
)

from player_prediction_storage_config import (
    CUTOFF_MINUTES,
    SUPPORTED_QUANTILES,
)

from player_prediction_identity import (
    require_text,
    build_logical_record_id,
    build_versioned_record_id,
)

VERSION = "1.0.0"

COUNT_TARGETS = {
    "passing_tds",
    "rushing_tds",
    "receiving_tds",
    "receptions",
    "passing_attempts",
    "passing_completions",
    "passing_interceptions",
    "rushing_attempts",
    "targets",
}


def finite_number(value, field):

    if isinstance(value, bool):

        raise ValueError(f"Invalid {field}")

    if not isinstance(value, Real):

        raise ValueError(f"Invalid {field}")

    value = float(value)

    if not math.isfinite(value):

        raise ValueError(f"Nonfinite {field}")

    return value


def validate_distribution(
    target_name,
    expected_value,
    median_value,
    standard_deviation,
    quantiles,
):

    expected_value = finite_number(
        expected_value,
        "expected_value",
    )

    median_value = finite_number(
        median_value,
        "median_value",
    )

    standard_deviation = finite_number(
        standard_deviation,
        "standard_deviation",
    )

    if standard_deviation < 0:

        raise ValueError(
            "Negative standard deviation"
        )

    if set(quantiles) != set(SUPPORTED_QUANTILES):

        raise ValueError(
            "Unsupported or missing quantiles"
        )

    normalized = {
        probability: finite_number(
            quantiles[probability],
            f"quantile_{probability}",
        )
        for probability in SUPPORTED_QUANTILES
    }

    values = list(normalized.values())

    if any(
        left > right
        for left, right in zip(
            values,
            values[1:],
        )
    ):

        raise ValueError(
            "Quantiles must be nondecreasing"
        )

    if not math.isclose(
        median_value,
        normalized[0.50],
        rel_tol=1e-9,
        abs_tol=1e-9,
    ):

        raise ValueError(
            "Median and 50th percentile disagree"
        )

    if standard_deviation == 0:

        if any(
            not math.isclose(
                value,
                expected_value,
                rel_tol=1e-9,
                abs_tol=1e-9,
            )
            for value in values
        ):

            raise ValueError(
                "Degenerate distribution is inconsistent"
            )

    if target_name in COUNT_TARGETS:

        if expected_value < 0:

            raise ValueError(
                "Negative expected count"
            )

        if any(
            value < 0 or not value.is_integer()
            for value in values
        ):

            raise ValueError(
                "Count quantiles must be nonnegative integers"
            )

    return {
        "expected_value": expected_value,
        "median_value": median_value,
        "standard_deviation": standard_deviation,
        "quantiles": normalized,
    }


def build_synthetic_output_record(
    *,
    game_id,
    player_id,
    position,
    target_name,
    model_id,
    run_id,
    validation_tier,
    created_at_utc,
    reference_kickoff_utc,
    expected_value,
    median_value,
    standard_deviation,
    quantiles,
    record_version=1,
    previous_record=None,
):

    for field, value in (
        ("game_id", game_id),
        ("player_id", player_id),
        ("model_id", model_id),
        ("run_id", run_id),
    ):

        require_text(value, field)

        if not value.startswith("synthetic_"):

            raise PermissionError(
                f"Only synthetic {field} values are allowed"
            )

    logical_id = build_logical_record_id(
        game_id,
        player_id,
        position,
        target_name,
        model_id,
        validation_tier,
    )

    record_id = build_versioned_record_id(
        logical_id,
        record_version,
    )

    created = parse_aware_utc(created_at_utc)

    kickoff = parse_aware_utc(
        reference_kickoff_utc
    )

    if created is None or kickoff is None:

        raise ValueError(
            "Timezone-aware timestamps required"
        )

    cutoff = kickoff - timedelta(
        minutes=CUTOFF_MINUTES
    )

    if created > cutoff:

        raise ValueError(
            "Record created after reference cutoff"
        )

    previous_id = None

    if record_version == 1:

        if previous_record is not None:

            raise ValueError(
                "Initial record cannot have a predecessor"
            )

    else:

        if previous_record is None:

            raise ValueError(
                "Previous record required"
            )

        if previous_record["logical_record_id"] != logical_id:

            raise ValueError(
                "Previous logical identity mismatch"
            )

        if previous_record["record_version"] != record_version - 1:

            raise ValueError(
                "Nonsequential record version"
            )

        previous_id = build_versioned_record_id(
            logical_id,
            record_version - 1,
        )

        if previous_record["record_id"] != previous_id:

            raise ValueError(
                "Previous record ID mismatch"
            )

        previous_created = parse_aware_utc(
            previous_record["created_at_utc"]
        )

        if previous_created is None or created <= previous_created:

            raise ValueError(
                "Revision must follow previous creation time"
            )

    distribution = validate_distribution(
        target_name,
        expected_value,
        median_value,
        standard_deviation,
        quantiles,
    )

    record = {
        "record_id": record_id,
        "logical_record_id": logical_id,
        "record_version": record_version,
        "previous_record_id": previous_id,
        "run_id": run_id,
        "model_id": model_id,
        "game_id": game_id,
        "player_id": player_id,
        "position": position,
        "target_name": target_name,
        "created_at_utc": created.isoformat(),
        "reference_kickoff_utc": kickoff.isoformat(),
        "reference_cutoff_utc": cutoff.isoformat(),
        "expected_value": distribution["expected_value"],
        "median_value": distribution["median_value"],
        "standard_deviation": distribution["standard_deviation"],
        "synthetic": True,
        "research_only": True,
        "pregame_eligible": False,
        "production_eligible": False,
    }

    distribution_records = [

        {
            "record_id": record_id,
            "quantile": probability,
            "quantile_value": value,
        }

        for probability, value in (
            distribution["quantiles"].items()
        )
    ]

    return {
        "record": record,
        "distribution_records": distribution_records,
        "validation_tier": validation_tier,
        "training_authorized": False,
        "prediction_authorized": False,
        "record_contract_version": VERSION,
    }
