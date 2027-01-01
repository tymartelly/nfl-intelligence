"""Reproducible, synthetic Monte Carlo experiment summaries and exports."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from version import VERSION

EXPERIMENT_MODEL_VERSION = "normal-experiment-v1"
EXPERIMENT_MEAN = 100.0
EXPERIMENT_STANDARD_DEVIATION = 20.0


def run_statistical_experiment(
    iterations: int,
    seed: int,
) -> tuple[np.ndarray, dict[str, object]]:
    """Generate an IID normal sample and summarize simulation precision."""

    if isinstance(iterations, bool) or not isinstance(iterations, int):
        raise TypeError("iterations must be an integer.")
    if iterations < 1:
        raise ValueError("iterations must be positive.")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer.")
    if seed < 0:
        raise ValueError("seed cannot be negative.")

    samples = np.random.default_rng(seed).normal(
        EXPERIMENT_MEAN,
        EXPERIMENT_STANDARD_DEVIATION,
        iterations,
    )
    sample_std = (
        float(np.std(samples, ddof=1))
        if iterations > 1
        else None
    )
    standard_error = (
        sample_std / np.sqrt(iterations)
        if sample_std is not None
        else None
    )
    summary: dict[str, object] = {
        "mean": float(np.mean(samples)),
        "median": float(np.median(samples)),
        "standard_deviation": sample_std,
        "monte_carlo_standard_error_of_mean": (
            float(standard_error)
            if standard_error is not None
            else None
        ),
        "mean_95_percent_monte_carlo_interval": (
            [
                float(np.mean(samples) - 1.96 * standard_error),
                float(np.mean(samples) + 1.96 * standard_error),
            ]
            if standard_error is not None
            else None
        ),
        "percentiles": {
            f"p{percentile}": float(np.percentile(samples, percentile))
            for percentile in (10, 25, 50, 75, 90)
        },
    }
    metadata: dict[str, object] = {
        "simulation_type": "synthetic",
        "simulation_count": iterations,
        "random_seed": seed,
        "distribution": (
            "IID normal draws with mean 100 and standard deviation 20"
        ),
        "dependency_assumptions": "Independent synthetic draws.",
        "model_version": EXPERIMENT_MODEL_VERSION,
        "software_version": VERSION,
        "summary": summary,
        "precision_note": (
            "Monte Carlo standard error describes numerical sampling "
            "precision, not real-world predictive accuracy."
        ),
    }
    return samples, metadata


def statistical_experiment_csv(samples: np.ndarray) -> str:
    """Export synthetic sample values as CSV."""

    return pd.DataFrame({
        "iteration": np.arange(1, len(samples) + 1),
        "synthetic_value": samples,
    }).to_csv(index=False)


def statistical_experiment_json(metadata: dict[str, object]) -> str:
    """Export summary and reproducibility metadata as valid JSON."""

    return json.dumps(metadata, indent=2, allow_nan=False)
