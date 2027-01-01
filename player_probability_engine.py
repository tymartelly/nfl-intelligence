"""Integrated synthetic probability research."""

from player_probability_config import (
    ProbabilityConfig,
    export_probability_config,
)

from player_probability_distributions import (
    validate_observations,
    validate_value,
    empirical_cdf,
    empirical_quantile,
    analytical_cdf,
)

from player_probability_uncertainty import (
    wilson_interval,
)

from player_simulation_engine import (
    run_synthetic_simulation,
)

from player_simulation_config import (
    SimulationConfig,
)

VERSION = "1.0.0"


def summarize_synthetic_distribution(
    samples,
    config=None,
):

    config = config or ProbabilityConfig()

    if not isinstance(config, ProbabilityConfig):
        raise TypeError("Invalid configuration")

    values = validate_observations(samples)

    if len(values) < config.minimum_sample_size:
        raise ValueError("Insufficient observations")

    return {
        "observations": len(values),
        "quantiles": {
            f"p{round(p * 100):02d}":
                empirical_quantile(values, p)
            for p in (
                0.05, 0.10, 0.25, 0.50,
                0.75, 0.90, 0.95,
            )
        },
        "configuration": export_probability_config(
            config
        ),
        "research_only": True,
        "calibration_verified": False,
        "prediction_authorized": False,
        "engine_version": VERSION,
    }


def inspect_synthetic_cdf(
    distribution,
    parameters,
    value,
    simulation_config=None,
    probability_config=None,
):

    simulation_config = (
        simulation_config or SimulationConfig()
    )

    probability_config = (
        probability_config or ProbabilityConfig()
    )

    if not isinstance(
        probability_config,
        ProbabilityConfig,
    ):
        raise TypeError("Invalid probability configuration")

    value = validate_value(value)

    simulation = run_synthetic_simulation(
        distribution,
        parameters,
        simulation_config,
    )

    samples = simulation["samples"]

    if len(samples) < probability_config.minimum_sample_size:
        raise ValueError("Insufficient observations")

    observed_count = int(
        (samples <= value).sum()
    )

    empirical = empirical_cdf(
        samples, value
    )

    analytical = (
        analytical_cdf(
            distribution,
            parameters,
            value,
        )
        if distribution != "empirical"
        else None
    )

    uncertainty = wilson_interval(
        observed_count,
        len(samples),
        probability_config.confidence_level,
    )

    return {
        "distribution": distribution,
        "numerical_value": value,
        "empirical_cdf": empirical,
        "analytical_cdf": analytical,
        "absolute_sampling_difference": (
            abs(empirical - analytical)
            if analytical is not None
            else None
        ),
        "sampling_uncertainty": uncertainty,
        "distribution_summary": (
            summarize_synthetic_distribution(
                samples,
                probability_config,
            )
        ),
        "simulation_manifest": simulation["manifest"],
        "synthetic_research_only": True,
        "nfl_execution_authorized": False,
        "prediction_authorized": False,
        "engine_version": VERSION,
    }


def request_nfl_probability_execution(
    *args, **kwargs
):

    raise PermissionError(
        "NFL probability execution requires "
        "authorized models and validated inputs."
    )
