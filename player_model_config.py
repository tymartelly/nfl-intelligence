"""Shared configuration for player statistical research."""

VERSION = "1.0.0"

HISTORICAL_START_SEASON = 2016
HISTORICAL_END_SEASON = 2026

PREGAME_CUTOFF_MINUTES = 60

RANDOM_SEED = 42

ROLLING_WINDOWS = (3, 5, 8)

SUPPORTED_POSITIONS = (
    "QB",
    "RB",
    "WR",
    "TE",
)

BASELINE_METHODS = (
    "historical_mean",
    "rolling_mean",
    "weighted_rolling_mean",
)

RESEARCH_REQUIREMENTS = {
    "chronological_validation": True,
    "random_train_test_split_allowed": False,
    "current_game_features_allowed": False,
    "future_observations_allowed": False,
    "verified_feature_lineage_required": True,
    "verified_publication_time_required": True,
    "separate_outcome_storage_required": True,
    "training_only_preprocessing_required": True,
    "missing_values_preserved": True,
    "missing_values_equal_zero": False,
    "market_data_allowed": False,
    "model_versioning_required": True,
    "source_fingerprints_required": True,
    "research_only": True,
    "training_authorized": False,
    "prediction_authorized": False,
}

REQUIRED_POINT_METRICS = (
    "mae",
    "rmse",
    "mean_error",
)

DISTRIBUTION_RESEARCH_METRICS = (
    "pinball_loss",
    "interval_coverage",
    "interval_width",
)

FEATURE_SOURCE_ENGINES = (
    "player",
    "participation",
    "defense",
    "environment",
)

EXCLUDED_SOURCE_TABLES = (
    "player_historical_actuals",
    "game_weather_history",
    "game_weather_hourly",
    "prediction_market_snapshots",
)
