"""Simulation uncertainty and convergence diagnostics."""

import numpy as np
import pandas as pd

from player_simulation_config import (
    SUMMARY_QUANTILES,
    CONVERGENCE_SAMPLE_SIZES,
)

VERSION = "1.0.0"


def validate_samples(samples):

    values = np.asarray(
        samples,
        dtype=float,
    )

    if values.ndim != 1 or len(values) < 2:

        raise ValueError(
            "At least two observations required"
        )

    if not np.isfinite(values).all():

        raise ValueError(
            "Nonfinite simulation observations"
        )

    return values


def summarize_simulation(samples):

    values = validate_samples(
        samples
    )

    count = len(values)

    mean = float(values.mean())

    std = float(
        values.std(ddof=1)
    )

    standard_error = std / np.sqrt(
        count
    )

    result = {
        "simulations": count,
        "mean": mean,
        "median": float(
            np.median(values)
        ),
        "standard_deviation": std,
        "variance": float(
            values.var(ddof=1)
        ),
        "minimum": float(values.min()),
        "maximum": float(values.max()),
        "monte_carlo_standard_error": float(
            standard_error
        ),
        "mean_numerical_ci95_lower": float(
            mean - 1.96 * standard_error
        ),
        "mean_numerical_ci95_upper": float(
            mean + 1.96 * standard_error
        ),
        "research_only": True,
        "calibration_verified": False,
        "prediction_authorized": False,
        "summary_version": VERSION,
    }

    for quantile in SUMMARY_QUANTILES:

        result[
            f"p{round(quantile * 100):02d}"
        ] = float(
            np.quantile(values, quantile)
        )

    result["central_80_interval_width"] = (
        result["p90"] - result["p10"]
    )

    result["central_90_interval_width"] = (
        result["p95"] - result["p05"]
    )

    return result


def build_convergence_report(
    samples,
    sample_sizes=CONVERGENCE_SAMPLE_SIZES,
):

    values = validate_samples(
        samples
    )

    sizes = sorted(set(sample_sizes))

    if any(
        not isinstance(size, int)
        or size < 2
        for size in sizes
    ):

        raise ValueError(
            "Invalid convergence sample sizes"
        )

    sizes = [
        size
        for size in sizes
        if size <= len(values)
    ]

    if len(values) not in sizes:

        sizes.append(
            len(values)
        )

    records = []

    previous_mean = None

    for size in sizes:

        summary = summarize_simulation(
            values[:size]
        )

        current_mean = summary["mean"]

        records.append({
            "simulations": size,
            "mean": current_mean,
            "median": summary["median"],
            "standard_deviation": (
                summary["standard_deviation"]
            ),
            "monte_carlo_standard_error": (
                summary[
                    "monte_carlo_standard_error"
                ]
            ),
            "absolute_mean_change": (
                None
                if previous_mean is None
                else abs(
                    current_mean - previous_mean
                )
            ),
            "p10": summary["p10"],
            "p90": summary["p90"],
            "research_only": True,
        })

        previous_mean = current_mean

    return pd.DataFrame(records)
