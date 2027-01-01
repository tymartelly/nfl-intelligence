"""Statistical estimator research specifications."""

from dataclasses import dataclass, asdict

from importlib.util import find_spec

VERSION = "1.0.0"


@dataclass(frozen=True)
class EstimatorDefinition:

    method: str
    supported_outcome_types: tuple
    package: str
    requires_scaling: bool
    supports_quantiles: bool
    parameters: tuple
    implementation_status: str = "specified"
    training_authorized: bool = False
    prediction_authorized: bool = False


def build_estimator_registry():

    return (
        EstimatorDefinition(
            "ridge_regression",
            ("continuous",),
            "sklearn",
            True,
            False,
            (("alpha", 1.0),),
        ),
        EstimatorDefinition(
            "elastic_net",
            ("continuous",),
            "sklearn",
            True,
            False,
            (
                ("alpha", 0.1),
                ("l1_ratio", 0.5),
                ("max_iter", 5000),
            ),
        ),
        EstimatorDefinition(
            "random_forest",
            ("continuous", "count"),
            "sklearn",
            False,
            False,
            (
                ("n_estimators", 200),
                ("max_depth", 8),
                ("min_samples_leaf", 10),
                ("random_state", 42),
                ("n_jobs", 1),
            ),
        ),
        EstimatorDefinition(
            "gradient_boosting",
            ("continuous", "count"),
            "sklearn",
            False,
            False,
            (
                ("max_iter", 200),
                ("learning_rate", 0.05),
                ("max_leaf_nodes", 15),
                ("min_samples_leaf", 20),
                ("random_state", 42),
            ),
        ),
        EstimatorDefinition(
            "quantile_regression",
            ("continuous",),
            "sklearn",
            True,
            True,
            (
                ("alpha", 0.01),
                ("solver", "highs"),
            ),
        ),
        EstimatorDefinition(
            "poisson_regression",
            ("count",),
            "sklearn",
            True,
            False,
            (
                ("alpha", 1.0),
                ("max_iter", 1000),
            ),
        ),
        EstimatorDefinition(
            "negative_binomial_regression",
            ("count",),
            "statsmodels",
            True,
            False,
            (),
            implementation_status="deferred",
        ),
    )


def get_estimator_definition(method):

    for definition in build_estimator_registry():

        if definition.method == method:

            return definition

    raise ValueError(
        f"Unknown estimator method: {method}"
    )


def package_available(package):

    try:

        return find_spec(package) is not None

    except (ImportError, ValueError):

        return False


def export_estimator_registry():

    records = []

    for definition in build_estimator_registry():

        record = asdict(definition)

        record["package_available"] = (
            package_available(
                definition.package
            )
        )

        record["research_only"] = True

        records.append(record)

    return records
