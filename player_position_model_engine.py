"""Integrated position-specific model research architecture."""

import pandas as pd

from player_position_profiles import (
    build_position_profiles,
    get_position_profile,
)

from player_estimator_registry import (
    get_estimator_definition,
    package_available,
)

from player_baseline_config import (
    build_baseline_registry,
)

from player_target_relevance import (
    build_target_relevance_catalog,
)

VERSION = "1.0.0"

BASELINE_METHODS = {
    "historical_mean",
    "rolling_mean",
    "weighted_rolling_mean",
}


def build_model_method_catalog():

    records = []

    for profile in build_position_profiles():

        for method in profile.candidate_methods:

            if method in BASELINE_METHODS:

                continue

            definition = (
                get_estimator_definition(method)
            )

            compatible = (
                profile.outcome_type
                in definition.supported_outcome_types
            )

            if not compatible:

                raise ValueError(
                    f"Incompatible model method: "
                    f"{profile.model_id} / {method}"
                )

            records.append({
                "model_method_id": (
                    f"{profile.model_id}__{method}"
                ),
                "model_id": profile.model_id,
                "position": profile.position,
                "outcome": profile.outcome,
                "outcome_type": profile.outcome_type,
                "method": method,
                "package": definition.package,
                "package_available": (
                    package_available(
                        definition.package
                    )
                ),
                "requires_scaling": (
                    definition.requires_scaling
                ),
                "implementation_status": (
                    definition.implementation_status
                ),
                "research_only": True,
                "training_authorized": False,
                "prediction_authorized": False,
                "engine_version": VERSION,
            })

    catalog = pd.DataFrame(records)

    if catalog[
        "model_method_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate model-method identifiers"
        )

    return catalog


def build_position_model_plan(
    registry,
    position,
    outcome,
):

    profile = get_position_profile(
        position,
        outcome,
    )

    methods = build_model_method_catalog()

    methods = methods.loc[
        methods["model_id"].eq(
            profile.model_id
        )
    ].copy()

    relevance = (
        build_target_relevance_catalog(
            registry,
            position,
            outcome,
        )
    )

    return {
        "model_id": profile.model_id,
        "position": profile.position,
        "outcome": profile.outcome,
        "outcome_type": profile.outcome_type,
        "profile": profile,
        "candidate_methods": methods,
        "feature_relevance": relevance,
        "baseline_ids": tuple(
            baseline.baseline_id
            for baseline in (
                build_baseline_registry()
            )
        ),
        "minimum_development_records": (
            profile.minimum_development_records
        ),
        "approved_training_features": 0,
        "models_fitted": 0,
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "engine_version": VERSION,
    }


def summarize_model_catalog(catalog):

    return (
        catalog.groupby(
            ["position", "outcome_type"]
        )
        .agg(
            statistical_targets=(
                "model_id", "nunique"
            ),
            method_combinations=(
                "model_method_id", "size"
            ),
            locally_available_methods=(
                "package_available", "sum"
            ),
        )
        .reset_index()
    )


def request_position_model_training(
    *args,
    **kwargs,
):

    raise PermissionError(
        "Position model training requires "
        "verified temporal evidence and approval."
    )


def request_position_model_prediction(
    *args,
    **kwargs,
):

    raise PermissionError(
        "Position model prediction is not authorized."
    )
