"""Unfitted statistical estimator construction."""

from player_estimator_registry import (
    get_estimator_definition,
    package_available,
)

VERSION = "1.0.0"


def construct_unfitted_estimator(
    method,
    outcome_type,
    *,
    quantile=0.50,
):

    definition = get_estimator_definition(
        method
    )

    if outcome_type not in (
        definition.supported_outcome_types
    ):

        raise ValueError(
            "Estimator and outcome type incompatible"
        )

    if definition.implementation_status == "deferred":

        raise NotImplementedError(
            f"{method} implementation deferred"
        )

    if not package_available(
        definition.package
    ):

        raise ModuleNotFoundError(
            f"Required local package unavailable: "
            f"{definition.package}"
        )

    parameters = dict(
        definition.parameters
    )

    if method == "ridge_regression":

        from sklearn.linear_model import Ridge

        estimator = Ridge(
            **parameters
        )

    elif method == "elastic_net":

        from sklearn.linear_model import ElasticNet

        estimator = ElasticNet(
            **parameters
        )

    elif method == "random_forest":

        from sklearn.ensemble import (
            RandomForestRegressor,
        )

        estimator = RandomForestRegressor(
            **parameters
        )

    elif method == "gradient_boosting":

        from sklearn.ensemble import (
            HistGradientBoostingRegressor,
        )

        parameters["loss"] = (
            "poisson"
            if outcome_type == "count"
            else "squared_error"
        )

        estimator = HistGradientBoostingRegressor(
            **parameters
        )

    elif method == "quantile_regression":

        from sklearn.linear_model import (
            QuantileRegressor,
        )

        if not 0 < quantile < 1:

            raise ValueError(
                "Invalid quantile"
            )

        estimator = QuantileRegressor(
            quantile=quantile,
            **parameters,
        )

    elif method == "poisson_regression":

        from sklearn.linear_model import (
            PoissonRegressor,
        )

        estimator = PoissonRegressor(
            **parameters
        )

    else:

        raise NotImplementedError(method)

    return estimator


def inspect_estimator_configuration(
    method,
    outcome_type,
    *,
    quantile=0.50,
):

    estimator = construct_unfitted_estimator(
        method,
        outcome_type,
        quantile=quantile,
    )

    return {
        "method": method,
        "outcome_type": outcome_type,
        "estimator_class": (
            type(estimator).__name__
        ),
        "parameters": estimator.get_params(),
        "estimator_fitted": False,
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "factory_version": VERSION,
    }


def request_estimator_training(*args, **kwargs):

    raise PermissionError(
        "NFL estimator training remains unauthorized."
    )


def request_estimator_prediction(*args, **kwargs):

    raise PermissionError(
        "NFL estimator prediction remains unauthorized."
    )
