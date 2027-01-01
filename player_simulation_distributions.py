"""Synthetic statistical distribution sampling."""

import numpy as np

from player_simulation_config import (
    SimulationConfig,
    SUPPORTED_DISTRIBUTIONS,
)

VERSION = "1.0.0"


def finite_number(value, label):

    value = float(value)

    if not np.isfinite(value):

        raise ValueError(
            f"Invalid {label}"
        )

    return value


def sample_synthetic_distribution(
    distribution,
    parameters,
    config=None,
):

    if config is None:

        config = SimulationConfig()

    if distribution not in SUPPORTED_DISTRIBUTIONS:

        raise ValueError(
            "Unsupported distribution"
        )

    rng = np.random.default_rng(
        config.random_seed
    )

    size = config.simulations

    if distribution in (
        "normal",
        "truncated_normal",
    ):

        mean = finite_number(
            parameters["mean"], "mean"
        )

        std = finite_number(
            parameters["std"], "standard deviation"
        )

        if std < 0:

            raise ValueError(
                "Negative standard deviation"
            )

        if distribution == "normal":

            samples = rng.normal(
                mean, std, size
            )

        else:

            lower = finite_number(
                parameters["lower"],
                "lower boundary",
            )

            if std == 0:

                if mean < lower:

                    raise ValueError(
                        "Degenerate distribution "
                        "outside boundary"
                    )

                samples = np.full(
                    size, mean
                )

            else:

                from scipy.stats import truncnorm

                samples = truncnorm.rvs(
                    (lower - mean) / std,
                    np.inf,
                    loc=mean,
                    scale=std,
                    size=size,
                    random_state=rng,
                )

    elif distribution == "poisson":

        mean = finite_number(
            parameters["mean"], "mean"
        )

        if mean < 0:

            raise ValueError(
                "Negative count mean"
            )

        samples = rng.poisson(
            mean, size
        )

    elif distribution == "negative_binomial":

        mean = finite_number(
            parameters["mean"], "mean"
        )

        variance = finite_number(
            parameters["variance"], "variance"
        )

        if mean <= 0 or variance <= mean:

            raise ValueError(
                "Negative binomial requires "
                "positive mean and variance "
                "greater than mean"
            )

        shape = mean ** 2 / (
            variance - mean
        )

        probability = mean / variance

        samples = rng.negative_binomial(
            shape,
            probability,
            size,
        )

    else:

        observations = np.asarray(
            parameters["observations"],
            dtype=float,
        )

        if observations.ndim != 1:

            raise ValueError(
                "Expected one-dimensional observations"
            )

        observations = observations[
            np.isfinite(observations)
        ]

        if len(observations) == 0:

            raise ValueError(
                "No observed empirical values"
            )

        samples = rng.choice(
            observations,
            size=size,
            replace=True,
        )

    if len(samples) != size:

        raise RuntimeError(
            "Unexpected sample count"
        )

    if not np.isfinite(samples).all():

        raise RuntimeError(
            "Nonfinite simulation output"
        )

    return samples


def request_nfl_distribution_sampling(
    *args, **kwargs
):

    raise PermissionError(
        "NFL distribution sampling is unauthorized."
    )
