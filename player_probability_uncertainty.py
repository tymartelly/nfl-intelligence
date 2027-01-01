"""Statistical proportion uncertainty."""

import numpy as np

from scipy.stats import norm

VERSION = "1.0.0"


def wilson_interval(
    observed_events,
    total_observations,
    confidence_level=0.95,
):

    if (
        type(observed_events) is not int
        or type(total_observations) is not int
        or total_observations <= 0
        or not 0 <= observed_events
        <= total_observations
    ):

        raise ValueError("Invalid observation counts")

    if not 0 < confidence_level < 1:

        raise ValueError("Invalid confidence level")

    n = total_observations
    p = observed_events / n

    z = float(
        norm.ppf(
            0.5 + confidence_level / 2
        )
    )

    denominator = 1 + z ** 2 / n

    center = (
        p + z ** 2 / (2 * n)
    ) / denominator

    margin = (
        z * np.sqrt(
            p * (1 - p) / n
            + z ** 2 / (4 * n ** 2)
        )
        / denominator
    )

    lower = max(0.0, center - margin)
    upper = min(1.0, center + margin)

    return {
        "observed_events": observed_events,
        "total_observations": n,
        "observed_proportion": p,
        "confidence_level": confidence_level,
        "lower": float(lower),
        "upper": float(upper),
        "interval_width": float(upper - lower),
        "method": "wilson",
        "research_only": True,
        "calibration_verified": False,
    }
