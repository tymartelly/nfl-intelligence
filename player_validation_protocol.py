"""Chronological statistical model validation protocol."""

from player_dataset_partitions import (
    build_expanding_window_folds,
    validate_fold,
)

VERSION = "1.0.0"

HOLDOUT_SEASONS = (2025, 2026)

POINT_METRICS = (
    "mae",
    "rmse",
    "mean_error",
    "median_absolute_error",
    "r_squared",
)

DISTRIBUTION_METRICS = (
    "pinball_loss",
    "interval_coverage",
    "mean_interval_width",
)

VALIDATION_RULES = {
    "chronological_validation_required": True,
    "random_splits_allowed": False,
    "game_group_isolation_required": True,
    "fold_specific_preprocessing_required": True,
    "fold_specific_feature_selection_required": True,
    "future_observations_allowed": False,
    "current_game_outcomes_as_features": False,
    "holdout_parameter_selection_allowed": False,
    "common_evaluation_population_required": True,
    "missing_outcomes_imputed": False,
    "market_features_allowed": False,
    "temporal_evidence_required": True,
    "research_only": True,
    "execution_authorized": False,
}


def build_validation_protocol():

    folds = build_expanding_window_folds()

    for fold in folds:

        validate_fold(fold)

        seasons = (
            set(fold.development_seasons)
            | set(fold.evaluation_seasons)
        )

        if seasons.intersection(
            HOLDOUT_SEASONS
        ):

            raise ValueError(
                "Protected holdout season detected"
            )

    return {
        "folds": tuple(folds),
        "holdout_seasons": HOLDOUT_SEASONS,
        "point_metrics": POINT_METRICS,
        "distribution_metrics": (
            DISTRIBUTION_METRICS
        ),
        "rules": dict(VALIDATION_RULES),
        "protocol_version": VERSION,
        "execution_authorized": False,
    }


def require_validation_execution(*args, **kwargs):

    raise PermissionError(
        "Historical model validation execution "
        "requires temporal evidence and authorization."
    )
