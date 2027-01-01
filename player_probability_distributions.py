"""Empirical and analytical statistical distributions."""

import numpy as np

VERSION = "1.0.0"


def validate_observations(samples):

    values = np.asarray(samples, dtype=float)

    if values.ndim != 1 or len(values) == 0:
        raise ValueError("Invalid observations")

    if not np.isfinite(values).all():
        raise ValueError("Nonfinite observations")

    return values


def validate_value(value):

    value = float(value)

    if not np.isfinite(value):
        raise ValueError("Nonfinite numerical value")

    return value


def empirical_cdf(samples, value):

    values = validate_observations(samples)
    value = validate_value(value)

    return float(np.mean(values <= value))


def empirical_quantile(samples, probability):

    values = validate_observations(samples)

    if not 0 <= probability <= 1:
        raise ValueError("Invalid quantile")

    return float(
        np.quantile(
            values,
            probability,
            method="inverted_cdf",
        )
    )


def build_analytical_distribution(
    distribution,
    parameters,
):

    from scipy import stats

    mean = validate_value(parameters["mean"])

    if distribution in (
        "normal",
        "truncated_normal",
    ):

        std = validate_value(parameters["std"])

        if std <= 0:
            raise ValueError(
                "Standard deviation must be positive"
            )

        if distribution == "normal":

            return stats.norm(
                loc=mean,
                scale=std,
            )

        lower = validate_value(
            parameters["lower"]
        )

        return stats.truncnorm(
            (lower - mean) / std,
            np.inf,
            loc=mean,
            scale=std,
        )

    if distribution == "poisson":

        if mean < 0:
            raise ValueError("Negative count mean")

        return stats.poisson(mu=mean)

    if distribution == "negative_binomial":

        variance = validate_value(
            parameters["variance"]
        )

        if mean <= 0 or variance <= mean:
            raise ValueError(
                "Invalid negative binomial parameters"
            )

        shape = mean ** 2 / (variance - mean)
        probability = mean / variance

        return stats.nbinom(
            shape,
            probability,
        )

    raise ValueError("Unsupported distribution")


def analytical_cdf(
    distribution,
    parameters,
    value,
):

    model = build_analytical_distribution(
        distribution,
        parameters,
    )

    result = float(
        model.cdf(validate_value(value))
    )

    if not np.isfinite(result):
        raise RuntimeError("Invalid CDF result")

    return result


def analytical_quantile(
    distribution,
    parameters,
    probability,
):

    if not 0 < probability < 1:
        raise ValueError(
            "Quantile must be strictly between zero and one"
        )

    model = build_analytical_distribution(
        distribution,
        parameters,
    )

    return float(model.ppf(probability))
