"""Unified statistical model registry and readiness."""

import pandas as pd

from player_position_profiles import (
    build_position_profiles,
)

from player_position_model_engine import (
    build_model_method_catalog,
)

from player_baseline_engine import (
    build_baseline_target_registry,
)

from player_validation_experiments import (
    build_experiment_registry,
)

from player_model_guard import (
    get_authorization_status,
)

VERSION = "1.0.0"

LIFECYCLE_STAGES = (
    "registered",
    "architecture_ready",
    "data_authorized",
    "trained",
    "validated",
    "approved",
    "production",
)


def build_unified_model_registry():

    profiles = build_position_profiles()

    methods = build_model_method_catalog()

    baselines = pd.DataFrame(
        build_baseline_target_registry()
    )

    experiments = build_experiment_registry()

    authorization = get_authorization_status()

    records = []

    for profile in profiles:

        model_methods = methods.loc[
            methods["model_id"].eq(
                profile.model_id
            )
        ]

        model_baselines = baselines.loc[
            baselines["model_id"].eq(
                profile.model_id
            )
        ]

        model_experiments = experiments.loc[
            experiments["model_id"].eq(
                profile.model_id
            )
        ]

        constructible = (
            model_methods["package_available"].eq(True)
            & ~model_methods[
                "implementation_status"
            ].eq("deferred")
        )

        records.append({
            "model_id": profile.model_id,
            "position": profile.position,
            "outcome": profile.outcome,
            "outcome_type": profile.outcome_type,
            "baseline_definitions": len(
                model_baselines
            ),
            "advanced_method_definitions": len(
                model_methods
            ),
            "locally_constructible_methods": int(
                constructible.sum()
            ),
            "planned_experiments": len(
                model_experiments
            ),
            "executed_experiments": 0,
            "approved_training_features": 0,
            "model_artifact_present": False,
            "model_fitted": False,
            "historically_validated": False,
            "lifecycle_stage": "architecture_ready",
            "research_only": True,
            "training_authorized": False,
            "prediction_authorized": False,
            "registry_version": VERSION,
        })

    registry = pd.DataFrame(records)

    if registry["model_id"].duplicated().any():

        raise ValueError(
            "Duplicate model registry identities"
        )

    if authorization["training_authorized"]:

        raise RuntimeError(
            "Unexpected training authorization state"
        )

    if authorization["prediction_authorized"]:

        raise RuntimeError(
            "Unexpected prediction authorization state"
        )

    return registry


def build_model_readiness_report():

    registry = build_unified_model_registry()

    authorization = get_authorization_status()

    blockers = pd.DataFrame([
        {
            "blocker": "Observation lineage",
            "resolved": False,
            "required_for": "training",
        },
        {
            "blocker": "Verified game completion timestamps",
            "resolved": False,
            "required_for": "training",
        },
        {
            "blocker": "Verified source publication timestamps",
            "resolved": False,
            "required_for": "training",
        },
        {
            "blocker": "Verified historical schedule availability",
            "resolved": False,
            "required_for": "training",
        },
        {
            "blocker": "Pregame player population verification",
            "resolved": False,
            "required_for": "training",
        },
        {
            "blocker": "Approved feature allowlist",
            "resolved": False,
            "required_for": "training",
        },
        {
            "blocker": "Fold-specific fitted preprocessing",
            "resolved": False,
            "required_for": "training_pipeline",
        },
        {
            "blocker": "Chronological model evaluation",
            "resolved": False,
            "required_for": "production",
        },
        {
            "blocker": "Explicit production approval",
            "resolved": False,
            "required_for": "production",
        },
    ])

    return {
        "registry": registry,
        "blockers": blockers,
        "registered_models": len(registry),
        "baseline_definitions": int(
            registry["baseline_definitions"].sum()
        ),
        "advanced_method_definitions": int(
            registry[
                "advanced_method_definitions"
            ].sum()
        ),
        "planned_experiments": int(
            registry["planned_experiments"].sum()
        ),
        "approved_training_features": (
            authorization[
                "approved_training_features"
            ]
        ),
        "trained_models": 0,
        "validated_models": 0,
        "production_models": 0,
        "architecture_ready": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "readiness_version": VERSION,
    }


def request_lifecycle_promotion(*args, **kwargs):

    raise PermissionError(
        "Model lifecycle promotion requires "
        "verified evidence and explicit approval."
    )
