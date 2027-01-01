"""Statistical probability research configuration."""

from dataclasses import dataclass, asdict

VERSION = "1.0.0"

DEFAULT_CONFIDENCE_LEVEL = 0.95
DEFAULT_CALIBRATION_BINS = 10
MINIMUM_SAMPLE_SIZE = 100

SUPPORTED_DISTRIBUTIONS = (
    "normal",
    "truncated_normal",
    "poisson",
    "negative_binomial",
    "empirical",
)

CALIBRATION_METRICS = (
    "brier_score",
    "log_loss",
    "expected_calibration_error",
    "maximum_calibration_error",
)


@dataclass(frozen=True)
class ProbabilityConfig:

    confidence_level: float = 0.95
    calibration_bins: int = 10
    minimum_sample_size: int = 100
    research_only: bool = True
    nfl_execution_authorized: bool = False
    prediction_authorized: bool = False

    def __post_init__(self):

        if not 0 < self.confidence_level < 1:
            raise ValueError("Invalid confidence level")

        if (
            type(self.calibration_bins) is not int
            or not 2 <= self.calibration_bins <= 100
        ):
            raise ValueError("Invalid calibration bins")

        if (
            type(self.minimum_sample_size) is not int
            or self.minimum_sample_size < 2
        ):
            raise ValueError("Invalid sample size")

        if (
            not self.research_only
            or self.nfl_execution_authorized
            or self.prediction_authorized
        ):
            raise PermissionError(
                "Unauthorized probability configuration"
            )


def export_probability_config(config=None):

    return asdict(
        config or ProbabilityConfig()
    )
