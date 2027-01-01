"""Synthetic correlated statistical sampling."""

import numpy as np
import pandas as pd

from player_simulation_config import (
    SimulationConfig,
)

VERSION = "1.0.0"


def validate_correlation_matrix(matrix):

    matrix = np.asarray(
        matrix,
        dtype=float,
    )

    if (
        matrix.ndim != 2
        or matrix.shape[0] != matrix.shape[1]
        or matrix.shape[0] == 0
    ):

        raise ValueError(
            "Correlation matrix must be square"
        )

    if not np.isfinite(matrix).all():

        raise ValueError(
            "Nonfinite correlation values"
        )

    if not np.allclose(
        matrix, matrix.T, atol=1e-10
    ):

        raise ValueError(
            "Correlation matrix is not symmetric"
        )

    if not np.allclose(
        np.diag(matrix), 1.0, atol=1e-10
    ):

        raise ValueError(
            "Correlation diagonal must equal one"
        )

    if np.any(
        np.abs(matrix) > 1.0 + 1e-10
    ):

        raise ValueError(
            "Correlation outside valid range"
        )

    eigenvalues = np.linalg.eigvalsh(
        matrix
    )

    if eigenvalues.min() < -1e-10:

        raise ValueError(
            "Correlation matrix is not "
            "positive semidefinite"
        )

    return matrix


def sample_synthetic_correlated_normal(
    variable_names,
    means,
    standard_deviations,
    correlation_matrix,
    config=None,
):

    if config is None:

        config = SimulationConfig()

    names = list(variable_names)

    if not names or len(names) != len(set(names)):

        raise ValueError(
            "Invalid variable names"
        )

    means = np.asarray(
        means, dtype=float
    )

    std = np.asarray(
        standard_deviations,
        dtype=float,
    )

    correlation = validate_correlation_matrix(
        correlation_matrix
    )

    dimensions = len(names)

    if (
        means.shape != (dimensions,)
        or std.shape != (dimensions,)
        or correlation.shape != (
            dimensions, dimensions
        )
    ):

        raise ValueError(
            "Incompatible simulation dimensions"
        )

    if (
        not np.isfinite(means).all()
        or not np.isfinite(std).all()
        or np.any(std < 0)
    ):

        raise ValueError(
            "Invalid distribution parameters"
        )

    covariance = (
        np.outer(std, std)
        * correlation
    )

    rng = np.random.default_rng(
        config.random_seed
    )

    samples = rng.multivariate_normal(
        means,
        covariance,
        size=config.simulations,
        check_valid="raise",
    )

    return pd.DataFrame(
        samples,
        columns=names,
    )


def summarize_sample_correlation(samples):

    return samples.corr(
        method="pearson"
    )
