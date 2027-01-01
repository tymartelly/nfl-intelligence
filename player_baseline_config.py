"""Configuration for player statistical baseline research."""

from dataclasses import dataclass, asdict

VERSION = "1.0.0"

ROLLING_WINDOWS = (3, 5, 8)

MINIMUM_OBSERVATIONS = 3

DEFAULT_RECENCY_DECAY = 0.85

DISTRIBUTION_QUANTILES = (
    0.10,
    0.25,
    0.50,
    0.75,
    0.90,
)


@dataclass(frozen=True)
class BaselineDefinition:

    baseline_id: str
    method: str
    window: int | None = None
    decay: float | None = None
    minimum_observations: int = 3
    research_only: bool = True
    training_authorized: bool = False
    prediction_authorized: bool = False


def build_baseline_registry():

    definitions = [
        BaselineDefinition(
            baseline_id="historical_mean",
            method="historical_mean",
        )
    ]

    for window in ROLLING_WINDOWS:

        definitions.append(
            BaselineDefinition(
                baseline_id=f"rolling_mean_{window}",
                method="rolling_mean",
                window=window,
            )
        )

        definitions.append(
            BaselineDefinition(
                baseline_id=(
                    f"weighted_rolling_mean_{window}"
                ),
                method="weighted_rolling_mean",
                window=window,
                decay=DEFAULT_RECENCY_DECAY,
            )
        )

    return tuple(definitions)


def get_baseline_definition(baseline_id):

    for definition in build_baseline_registry():

        if definition.baseline_id == baseline_id:

            return definition

    raise ValueError(
        f"Unknown baseline: {baseline_id}"
    )


def export_baseline_registry():

    return [
        asdict(definition)
        for definition in build_baseline_registry()
    ]
