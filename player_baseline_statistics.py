"""Pure statistical functions for baseline research."""

import numpy as np
import pandas as pd

from player_baseline_config import (
    DISTRIBUTION_QUANTILES,
    MINIMUM_OBSERVATIONS,
)

VERSION = "1.0.0"


def normalize_observations(values):

    series = pd.to_numeric(
        pd.Series(values),
        errors="raise",
    ).astype("Float64")

    return series.replace(
        [np.inf, -np.inf],
        pd.NA,
    )


def validate_minimum(minimum_observations):

    if (
        not isinstance(minimum_observations, int)
        or minimum_observations < 1
    ):

        raise ValueError(
            "Invalid minimum observation count"
        )


def historical_mean(
    values,
    minimum_observations=MINIMUM_OBSERVATIONS,
):

    validate_minimum(minimum_observations)

    series = normalize_observations(values)

    observed = series.dropna()

    if len(observed) < minimum_observations:

        return None

    return float(observed.mean())


def rolling_mean(
    values,
    window,
    minimum_observations=MINIMUM_OBSERVATIONS,
):

    validate_minimum(minimum_observations)

    if not isinstance(window, int) or window < 1:

        raise ValueError("Invalid rolling window")

    if minimum_observations > window:

        raise ValueError(
            "Minimum observations exceeds window"
        )

    series = normalize_observations(values)

    return historical_mean(
        series.iloc[-window:],
        minimum_observations,
    )


def weighted_rolling_mean(
    values,
    window,
    decay=0.85,
    minimum_observations=MINIMUM_OBSERVATIONS,
):

    validate_minimum(minimum_observations)

    if not isinstance(window, int) or window < 1:

        raise ValueError("Invalid rolling window")

    if minimum_observations > window:

        raise ValueError(
            "Minimum observations exceeds window"
        )

    if not 0 < decay <= 1:

        raise ValueError("Invalid decay factor")

    series = normalize_observations(
        values
    ).iloc[-window:]

    observed = series.notna().to_numpy()

    if int(observed.sum()) < minimum_observations:

        return None

    weights = np.power(
        decay,
        np.arange(
            len(series) - 1,
            -1,
            -1,
        ),
    )

    numeric = series.to_numpy(
        dtype=float,
        na_value=np.nan,
    )

    return float(
        np.average(
            numeric[observed],
            weights=weights[observed],
        )
    )


def summarize_distribution(values):

    series = normalize_observations(values)

    observed = series.dropna()

    count = len(observed)

    result = {
        "total_records": len(series),
        "observed_records": count,
        "missing_records": len(series) - count,
        "mean": None,
        "median": None,
        "standard_deviation": None,
        "variance": None,
        "minimum": None,
        "maximum": None,
        "interquartile_range": None,
        "coefficient_of_variation": None,
        "research_only": True,
    }

    for quantile in DISTRIBUTION_QUANTILES:

        result[
            f"p{int(quantile * 100)}"
        ] = None

    if count == 0:

        return result

    mean = float(observed.mean())

    result.update({
        "mean": mean,
        "median": float(observed.median()),
        "minimum": float(observed.min()),
        "maximum": float(observed.max()),
    })

    for quantile in DISTRIBUTION_QUANTILES:

        result[
            f"p{int(quantile * 100)}"
        ] = float(
            observed.quantile(quantile)
        )

    result["interquartile_range"] = (
        result["p75"] - result["p25"]
    )

    if count >= 2:

        deviation = float(
            observed.std(ddof=1)
        )

        result["standard_deviation"] = deviation

        result["variance"] = float(
            observed.var(ddof=1)
        )

        if mean != 0:

            result["coefficient_of_variation"] = (
                deviation / abs(mean)
            )

    return result
