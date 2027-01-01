"""Historical validation experiment specifications."""

import pandas as pd

from player_validation_protocol import (
    build_validation_protocol,
)

from player_baseline_engine import (
    build_baseline_target_registry,
)

from player_position_model_engine import (
    build_model_method_catalog,
)

VERSION = "1.0.0"


def build_experiment_registry():

    protocol = build_validation_protocol()

    baselines = build_baseline_target_registry()

    methods = build_model_method_catalog()

    candidates = []

    for baseline in baselines:

        candidates.append({
            "candidate_id": (
                baseline["baseline_target_id"]
            ),
            "model_id": baseline["model_id"],
            "position": baseline["position"],
            "outcome": baseline["outcome"],
            "method": baseline["baseline_id"],
            "candidate_type": "baseline",
            "implementation_status": "implemented",
            "package_available": True,
        })

    for method in methods.to_dict("records"):

        candidates.append({
            "candidate_id": method["model_method_id"],
            "model_id": method["model_id"],
            "position": method["position"],
            "outcome": method["outcome"],
            "method": method["method"],
            "candidate_type": "advanced_estimator",
            "implementation_status": (
                method["implementation_status"]
            ),
            "package_available": (
                method["package_available"]
            ),
        })

    records = []

    for candidate in candidates:

        for fold in protocol["folds"]:

            record = dict(candidate)

            record.update({
                "experiment_id": (
                    f"{candidate['candidate_id']}__"
                    f"{fold.fold_id}"
                ),
                "fold_id": fold.fold_id,
                "development_seasons": ",".join(
                    map(
                        str,
                        fold.development_seasons,
                    )
                ),
                "evaluation_seasons": ",".join(
                    map(
                        str,
                        fold.evaluation_seasons,
                    )
                ),
                "dataset_sha256": None,
                "execution_status": (
                    "blocked_pending_authorization"
                ),
                "experiment_executed": False,
                "research_only": True,
                "training_authorized": False,
                "prediction_authorized": False,
                "experiment_version": VERSION,
            })

            records.append(record)

    registry = pd.DataFrame(records)

    if registry["experiment_id"].duplicated().any():

        raise ValueError(
            "Duplicate experiment identifiers"
        )

    return registry


def summarize_experiments(registry):

    return (
        registry.groupby(
            ["position", "candidate_type"]
        )
        .agg(
            statistical_targets=(
                "model_id", "nunique"
            ),
            experiments=(
                "experiment_id", "size"
            ),
            executed=(
                "experiment_executed", "sum"
            ),
        )
        .reset_index()
    )
