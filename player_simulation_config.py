"""Statistical simulation research configuration."""

from dataclasses import dataclass, asdict

VERSION = "1.0.0"

DEFAULT_SIMULATIONS = 10_000
MINIMUM_SIMULATIONS = 100
MAXIMUM_SIMULATIONS = 100_000

DEFAULT_RANDOM_SEED = 42

SUPPORTED_DISTRIBUTIONS = (
    "normal",
    "truncated_normal",
    "poisson",
    "negative_binomial",
    "empirical",
)

SUMMARY_QUANTILES = (
    0.05,
    0.10,
    0.25,
    0.50,
    0.75,
    0.90,
    0.95,
)

CONVERGENCE_SAMPLE_SIZES = (
    1000,
    2500,
    5000,
    10000,
)


@dataclass(frozen=True)
class SimulationConfig:

    simulations: int = DEFAULT_SIMULATIONS
    random_seed: int = DEFAULT_RANDOM_SEED
    research_only: bool = True
    nfl_execution_authorized: bool = False
    prediction_authorized: bool = False
    config_version: str = VERSION

    def __post_init__(self):

        if (
            not isinstance(self.simulations, int)
            or isinstance(self.simulations, bool)
            or not MINIMUM_SIMULATIONS
            <= self.simulations
            <= MAXIMUM_SIMULATIONS
        ):

            raise ValueError(
                "Invalid simulation count"
            )

        if (
            not isinstance(self.random_seed, int)
            or isinstance(self.random_seed, bool)
            or self.random_seed < 0
        ):

            raise ValueError(
                "Invalid random seed"
            )

        if (
            not self.research_only
            or self.nfl_execution_authorized
            or self.prediction_authorized
        ):

            raise PermissionError(
                "Unauthorized simulation configuration"
            )


def export_simulation_config(config=None):

    if config is None:

        config = SimulationConfig()

    return asdict(config)
