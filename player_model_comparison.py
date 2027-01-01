"""Common-population statistical comparison utilities."""

import numpy as np
import pandas as pd

from player_model_metrics import (
    evaluate_point_metrics,
)

VERSION = "1.0.0"


def compare_synthetic_methods(
    actual,
    estimates,
    baseline_name,
):

    if baseline_name not in estimates:

        raise ValueError(
            "Reference baseline unavailable"
        )

    actual = np.asarray(
        actual,
        dtype=float,
    )

    if actual.ndim != 1:

        raise ValueError(
            "Actual values must be one-dimensional"
        )

    if len(actual) == 0:

        raise ValueError(
            "Empty comparison population"
        )

    arrays = {}

    valid = np.isfinite(actual)

    for name, values in estimates.items():

        array = np.asarray(
            values,
            dtype=float,
        )

        if array.shape != actual.shape:

            raise ValueError(
                f"Shape mismatch: {name}"
            )

        arrays[name] = array

        valid &= np.isfinite(array)

    records = []

    for name, array in arrays.items():

        metrics = evaluate_point_metrics(
            actual[valid],
            array[valid],
        )

        metrics.update({
            "method": name,
            "reference_baseline": (
                name == baseline_name
            ),
            "original_population": len(actual),
            "common_population": int(valid.sum()),
            "common_population_coverage_pct": (
                100 * valid.mean()
            ),
            "synthetic_research_only": True,
            "production_validated": False,
            "comparison_version": VERSION,
        })

        records.append(metrics)

    result = pd.DataFrame(records)

    baseline_mae = result.loc[
        result["method"].eq(baseline_name),
        "mae",
    ].iloc[0]

    result["mae_improvement_pct"] = np.nan

    if (
        pd.notna(baseline_mae)
        and baseline_mae > 0
    ):

        result["mae_improvement_pct"] = (
            100
            * (baseline_mae - result["mae"])
            / baseline_mae
        )

    return result.sort_values(
        ["mae", "method"],
        na_position="last",
    ).reset_index(drop=True)


def request_historical_comparison(*args, **kwargs):

    raise PermissionError(
        "Historical model comparisons remain "
        "unauthorized."
    )
