"""Unified baseline research interface."""

from player_baseline_config import (
    build_baseline_registry,
    get_baseline_definition,
)

from player_baseline_statistics import (
    historical_mean,
    rolling_mean,
    weighted_rolling_mean,
    summarize_distribution,
)

from player_model_registry import (
    build_model_registry,
    get_model_definition,
)

VERSION = "1.0.0"


def build_baseline_target_registry():

    records = []

    for model in build_model_registry():

        for baseline in build_baseline_registry():

            records.append({
                "baseline_target_id": (
                    f"{model.model_id}__"
                    f"{baseline.baseline_id}"
                ),
                "model_id": model.model_id,
                "position": model.position,
                "outcome": model.outcome,
                "outcome_type": model.outcome_type,
                "baseline_id": baseline.baseline_id,
                "method": baseline.method,
                "window": baseline.window,
                "decay": baseline.decay,
                "minimum_observations": (
                    baseline.minimum_observations
                ),
                "research_only": True,
                "training_authorized": False,
                "prediction_authorized": False,
                "baseline_version": VERSION,
            })

    return records


def calculate_synthetic_baseline(
    baseline_id,
    values,
):

    definition = get_baseline_definition(
        baseline_id
    )

    if definition.method == "historical_mean":

        value = historical_mean(
            values,
            definition.minimum_observations,
        )

    elif definition.method == "rolling_mean":

        value = rolling_mean(
            values,
            definition.window,
            definition.minimum_observations,
        )

    elif definition.method == "weighted_rolling_mean":

        value = weighted_rolling_mean(
            values,
            definition.window,
            definition.decay,
            definition.minimum_observations,
        )

    else:

        raise ValueError(
            "Unsupported baseline method"
        )

    return {
        "baseline_id": baseline_id,
        "statistical_value": value,
        "distribution": summarize_distribution(
            values
        ),
        "synthetic_research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
    }


def request_historical_baseline_execution(
    position,
    outcome,
    baseline_id,
):

    get_model_definition(
        position,
        outcome,
    )

    get_baseline_definition(
        baseline_id
    )

    raise PermissionError(
        "Historical baseline execution is blocked "
        "pending temporal evidence and authorization."
    )


def request_baseline_prediction(
    *args,
    **kwargs,
):

    raise PermissionError(
        "NFL baseline prediction generation "
        "is not authorized."
    )
