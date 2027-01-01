"""Historical population validation diagnostics."""

import pandas as pd

from historical_player_population import (
    KEYS,
    summarize_historical_population,
)

VERSION = "1.0.0"


def validate_population_structure(population):

    required = set(KEYS) | {
        "roster_record_present",
        "statistics_record_present",
        "population_classification",
        "pregame_population_verified",
        "model_training_eligible",
    }

    if not required.issubset(population.columns):
        raise ValueError("Missing population columns")

    if population.empty:
        raise ValueError("Empty historical population")

    if population.duplicated(KEYS).any():
        raise ValueError("Duplicate population identities")

    if population[KEYS].isna().any().any():
        raise ValueError("Missing population identities")

    if population[
        "pregame_population_verified"
    ].any():
        raise PermissionError(
            "Unexpected verified population records"
        )

    if population[
        "model_training_eligible"
    ].any():
        raise PermissionError(
            "Unexpected training eligibility"
        )

    if not (
        population["roster_record_present"]
        | population["statistics_record_present"]
    ).all():
        raise ValueError("Unclassified population records")

    return True


def build_population_validation_report(population):

    validate_population_structure(population)

    summary = summarize_historical_population(
        population
    )

    position_coverage = (
        population.assign(
            model_position=population[
                "model_position"
            ].fillna("UNKNOWN")
        )
        .groupby(
            [
                "model_position",
                "population_classification",
            ],
            dropna=False,
        )
        .size()
        .reset_index(name="records")
    )

    blockers = pd.DataFrame([
        {
            "blocker": "historical_roster_publication",
            "resolved": False,
        },
        {
            "blocker": "pregame_inactive_list_evidence",
            "resolved": False,
        },
        {
            "blocker": "game_day_active_status",
            "resolved": False,
        },
        {
            "blocker": "missing_statistics_interpretation",
            "resolved": False,
        },
        {
            "blocker": "historical_selection_bias",
            "resolved": False,
        },
    ])

    return {
        "summary": summary,
        "position_coverage": position_coverage,
        "blockers": blockers,
        "structural_validation_passed": True,
        "selection_bias_resolved": False,
        "pregame_population_verified": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "validation_version": VERSION,
    }


def require_verified_population(*args, **kwargs):

    raise PermissionError(
        "Historical pregame population is not verified."
    )
