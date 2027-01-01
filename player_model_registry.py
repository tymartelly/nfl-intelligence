"""Position-specific statistical research architecture."""

from dataclasses import dataclass, asdict

VERSION = "1.0.0"

CONTINUOUS_METHODS = (
    "historical_mean",
    "rolling_mean",
    "weighted_rolling_mean",
    "ridge_regression",
    "elastic_net",
    "random_forest",
    "gradient_boosting",
    "quantile_regression",
)

COUNT_METHODS = (
    "historical_mean",
    "rolling_mean",
    "weighted_rolling_mean",
    "poisson_regression",
    "negative_binomial_regression",
    "random_forest",
    "gradient_boosting",
)

@dataclass(frozen=True)
class ModelDefinition:

    model_id: str
    position: str
    outcome: str
    outcome_type: str
    candidate_methods: tuple
    evaluation_metrics: tuple

    research_only: bool = True
    training_authorized: bool = False
    prediction_authorized: bool = False
    registry_version: str = VERSION


POSITION_TARGETS = {
    "QB": {
        "passing_yards": "continuous",
        "passing_tds": "count",
        "passing_attempts": "count",
        "passing_completions": "count",
        "passing_interceptions": "count",
        "rushing_yards": "continuous",
        "rushing_attempts": "count",
        "rushing_tds": "count",
    },
    "RB": {
        "rushing_yards": "continuous",
        "rushing_attempts": "count",
        "rushing_tds": "count",
        "receiving_yards": "continuous",
        "receptions": "count",
        "targets": "count",
        "receiving_tds": "count",
    },
    "WR": {
        "receiving_yards": "continuous",
        "receptions": "count",
        "targets": "count",
        "receiving_tds": "count",
        "rushing_yards": "continuous",
        "rushing_attempts": "count",
    },
    "TE": {
        "receiving_yards": "continuous",
        "receptions": "count",
        "targets": "count",
        "receiving_tds": "count",
    },
}


def build_model_registry():

    registry = []

    for position, targets in POSITION_TARGETS.items():

        for outcome, outcome_type in targets.items():

            methods = (
                COUNT_METHODS
                if outcome_type == "count"
                else CONTINUOUS_METHODS
            )

            metrics = (
                "mae",
                "rmse",
                "mean_error",
            )

            if outcome_type == "count":

                metrics += (
                    "poisson_deviance",
                )

            registry.append(
                ModelDefinition(
                    model_id=(
                        f"{position.lower()}__{outcome}"
                    ),
                    position=position,
                    outcome=outcome,
                    outcome_type=outcome_type,
                    candidate_methods=methods,
                    evaluation_metrics=metrics,
                )
            )

    return registry


def get_model_definition(position, outcome):

    position = position.upper()

    for definition in build_model_registry():

        if (
            definition.position == position
            and definition.outcome == outcome
        ):

            return definition

    raise KeyError(
        f"Unsupported target: {position}/{outcome}"
    )


def export_model_registry():

    return [
        asdict(definition)
        for definition in build_model_registry()
    ]


def require_training_authorization():

    raise PermissionError(
        "Model training is disabled. "
        "Feature eligibility and explicit "
        "training authorization are required."
    )


def require_prediction_authorization():

    raise PermissionError(
        "Prediction generation is disabled."
    )
