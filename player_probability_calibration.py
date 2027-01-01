"""Synthetic probability calibration diagnostics."""

import numpy as np
import pandas as pd

VERSION = "1.0.0"


def validate_calibration_inputs(
    observed,
    probabilities,
):

    observed = np.asarray(
        observed, dtype=float
    )

    probabilities = np.asarray(
        probabilities, dtype=float
    )

    if (
        observed.ndim != 1
        or observed.shape != probabilities.shape
        or len(observed) == 0
    ):
        raise ValueError("Invalid input dimensions")

    if (
        not np.isfinite(observed).all()
        or not np.isfinite(probabilities).all()
    ):
        raise ValueError("Nonfinite inputs")

    if not np.isin(observed, [0, 1]).all():
        raise ValueError("Binary outcomes required")

    if np.any(
        (probabilities < 0)
        | (probabilities > 1)
    ):
        raise ValueError("Invalid probabilities")

    return observed, probabilities


def build_reliability_table(
    observed,
    probabilities,
    bins=10,
):

    observed, probabilities = (
        validate_calibration_inputs(
            observed,
            probabilities,
        )
    )

    if type(bins) is not int or not 2 <= bins <= 100:
        raise ValueError("Invalid bin count")

    indices = np.minimum(
        np.floor(probabilities * bins).astype(int),
        bins - 1,
    )

    records = []

    for index in range(bins):

        mask = indices == index
        count = int(mask.sum())

        estimated = (
            float(probabilities[mask].mean())
            if count else None
        )

        actual = (
            float(observed[mask].mean())
            if count else None
        )

        records.append({
            "bin": index + 1,
            "lower_boundary": index / bins,
            "upper_boundary": (index + 1) / bins,
            "observations": count,
            "mean_probability": estimated,
            "observed_frequency": actual,
            "absolute_calibration_error": (
                abs(estimated - actual)
                if count else None
            ),
            "population_share": count / len(observed),
            "research_only": True,
        })

    return pd.DataFrame(records)


def evaluate_synthetic_calibration(
    observed,
    probabilities,
    bins=10,
):

    observed, probabilities = (
        validate_calibration_inputs(
            observed,
            probabilities,
        )
    )

    epsilon = 1e-15

    clipped = np.clip(
        probabilities,
        epsilon,
        1 - epsilon,
    )

    brier = np.mean(
        (probabilities - observed) ** 2
    )

    log_loss = -np.mean(
        observed * np.log(clipped)
        + (1 - observed) * np.log1p(-clipped)
    )

    reliability = build_reliability_table(
        observed,
        probabilities,
        bins,
    )

    populated = reliability.loc[
        reliability["observations"] > 0
    ]

    ece = (
        populated["population_share"]
        * populated["absolute_calibration_error"]
    ).sum()

    mce = populated[
        "absolute_calibration_error"
    ].max()

    return {
        "observations": len(observed),
        "brier_score": float(brier),
        "log_loss": float(log_loss),
        "expected_calibration_error": float(ece),
        "maximum_calibration_error": float(mce),
        "populated_bins": len(populated),
        "reliability_table": reliability,
        "synthetic_research_only": True,
        "production_calibration_verified": False,
        "prediction_authorized": False,
        "calibration_version": VERSION,
    }


def request_nfl_calibration(*args, **kwargs):

    raise PermissionError(
        "NFL calibration execution is unauthorized."
    )
