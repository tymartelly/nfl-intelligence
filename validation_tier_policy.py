"""Independent statistical validation tier policies."""

from dataclasses import dataclass, asdict

import pandas as pd

VERSION = "1.0.0"

CUTOFF_MINUTES = 60

DEVELOPMENT_SEASONS = tuple(range(2016, 2023))
VALIDATION_SEASONS = (2023, 2024)
HOLDOUT_SEASONS = (2025, 2026)


@dataclass(frozen=True)
class ValidationTier:

    tier_id: str
    display_name: str
    descriptive_research_permitted: bool
    historical_publication_required: bool
    historical_version_required: bool
    pregame_population_required: bool
    prospective_capture_required: bool

    current_game_exclusion_required: bool = True
    chronological_separation_required: bool = True
    cutoff_minutes: int = CUTOFF_MINUTES
    training_authorized: bool = False
    prediction_authorized: bool = False
    production_authorized: bool = False
    policy_version: str = VERSION


TIERS = (

    ValidationTier(
        "retrospective",
        "Retrospective Research",
        True,
        False,
        False,
        False,
        False,
    ),

    ValidationTier(
        "strict_historical",
        "Strict Point-in-Time Historical Validation",
        False,
        True,
        True,
        True,
        False,
    ),

    ValidationTier(
        "prospective",
        "Prospective Validation",
        False,
        True,
        True,
        True,
        True,
    ),
)


def get_validation_tier(tier_id):

    for tier in TIERS:

        if tier.tier_id == tier_id:
            return tier

    raise KeyError(tier_id)


def build_validation_tier_registry():

    return pd.DataFrame([
        asdict(tier)
        for tier in TIERS
    ])


def require_training_authorization(tier_id):

    get_validation_tier(tier_id)

    raise PermissionError(
        "Training is not authorized in any validation tier."
    )


def require_prediction_authorization(tier_id):

    get_validation_tier(tier_id)

    raise PermissionError(
        "Prediction generation is not authorized."
    )


def require_production_authorization(tier_id):

    get_validation_tier(tier_id)

    raise PermissionError(
        "Production authorization has not been granted."
    )
