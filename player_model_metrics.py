"""Statistical evaluation metrics."""

import numpy as np

VERSION = "1.0.0"


def as_vector(values):

    array = np.asarray(
        values,
        dtype=float,
    )

    if array.ndim != 1:

        raise ValueError(
            "Expected one-dimensional values"
        )

    return array


def paired_values(actual, estimated):

    actual = as_vector(actual)
    estimated = as_vector(estimated)

    if actual.shape != estimated.shape:

        raise ValueError(
            "Actual and estimated lengths differ"
        )

    valid = (
        np.isfinite(actual)
        & np.isfinite(estimated)
    )

    return (
        actual[valid],
        estimated[valid],
        len(actual),
    )


def evaluate_point_metrics(
    actual,
    estimated,
):

    actual, estimated, total = paired_values(
        actual,
        estimated,
    )

    count = len(actual)

    result = {
        "total_records": total,
        "evaluated_records": count,
        "excluded_records": total - count,
        "mae": None,
        "rmse": None,
        "mean_error": None,
        "median_absolute_error": None,
        "r_squared": None,
        "metrics_version": VERSION,
    }

    if count == 0:

        return result

    errors = estimated - actual

    result.update({
        "mae": float(
            np.mean(np.abs(errors))
        ),
        "rmse": float(
            np.sqrt(np.mean(errors ** 2))
        ),
        "mean_error": float(
            np.mean(errors)
        ),
        "median_absolute_error": float(
            np.median(np.abs(errors))
        ),
    })

    total_variance = float(
        np.sum(
            (actual - actual.mean()) ** 2
        )
    )

    if count >= 2 and total_variance > 0:

        result["r_squared"] = float(
            1
            - np.sum(errors ** 2)
            / total_variance
        )

    return result


def pinball_loss(
    actual,
    estimated_quantile,
    quantile,
):

    if not 0 < quantile < 1:

        raise ValueError(
            "Quantile must be between 0 and 1"
        )

    actual, estimated, total = paired_values(
        actual,
        estimated_quantile,
    )

    if len(actual) == 0:

        return None

    errors = actual - estimated

    return float(
        np.mean(
            np.maximum(
                quantile * errors,
                (quantile - 1) * errors,
            )
        )
    )


def evaluate_intervals(
    actual,
    lower,
    upper,
):

    actual = as_vector(actual)
    lower = as_vector(lower)
    upper = as_vector(upper)

    if not (
        actual.shape
        == lower.shape
        == upper.shape
    ):

        raise ValueError(
            "Interval input lengths differ"
        )

    valid_bounds = (
        np.isfinite(lower)
        & np.isfinite(upper)
    )

    if np.any(
        lower[valid_bounds]
        > upper[valid_bounds]
    ):

        raise ValueError(
            "Invalid interval boundaries"
        )

    valid = (
        np.isfinite(actual)
        & valid_bounds
    )

    total = len(actual)

    actual = actual[valid]
    lower = lower[valid]
    upper = upper[valid]

    count = len(actual)

    result = {
        "total_records": total,
        "evaluated_records": count,
        "excluded_records": total - count,
        "interval_coverage": None,
        "mean_interval_width": None,
        "below_interval_rate": None,
        "above_interval_rate": None,
    }

    if count == 0:

        return result

    covered = (
        (actual >= lower)
        & (actual <= upper)
    )

    result.update({
        "interval_coverage": float(
            covered.mean()
        ),
        "mean_interval_width": float(
            np.mean(upper - lower)
        ),
        "below_interval_rate": float(
            (actual < lower).mean()
        ),
        "above_interval_rate": float(
            (actual > upper).mean()
        ),
    })

    return result
