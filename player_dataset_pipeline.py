"""Integrated historical player research dataset pipeline."""

from player_dataset_config import (
    LEGACY_TARGET_SCHEMA_VERSION,
    get_season_partition,
)

from player_historical_dataset import (
    build_historical_dataset,
    summarize_historical_dataset,
)

from player_dataset_preprocessing import (
    build_preprocessing_plan,
)

from player_feature_selection import (
    build_feature_selection,
)

from player_dataset_fingerprint import (
    build_dataset_fingerprint,
)

from player_population_bias import (
    build_population_assessment,
    build_selection_bias_report,
)

VERSION = "1.0.0"


def build_research_pipeline(
    season,
    position,
    *,
    max_features=150,
    minimum_coverage=0.70,
    include_quarantined=False,
    include_defensive_categories=False,
):

    if get_season_partition(
        season
    ) != "development":

        raise PermissionError(
            "Research feature development requires "
            "a development season."
        )

    dataset = build_historical_dataset(
        season,
        position,
        target_schema_version=LEGACY_TARGET_SCHEMA_VERSION,
        include_quarantined=(
            include_quarantined
        ),
        include_defensive_categories=(
            include_defensive_categories
        ),
    )

    preprocessing = build_preprocessing_plan(
        dataset,
        minimum_coverage=minimum_coverage,
    )

    selection = build_feature_selection(
        dataset,
        preprocessing,
        max_features=max_features,
    )

    population = build_population_assessment(
        season
    )

    population_report = (
        build_selection_bias_report(
            population
        )
    )

    fingerprint = build_dataset_fingerprint(
        dataset,
        selection,
    )

    summary = summarize_historical_dataset(
        dataset
    )

    summary["shortlisted_features"] = len(
        selection["selected_feature_ids"]
    )

    summary["dataset_sha256"] = (
        fingerprint["dataset_sha256"]
    )

    summary["selection_bias_resolved"] = False
    summary["preprocessing_fitted"] = False
    summary["training_authorized"] = False
    summary["prediction_authorized"] = False

    return {
        "dataset": dataset,
        "preprocessing": preprocessing,
        "feature_selection": selection,
        "population_report": population_report,
        "fingerprint": fingerprint,
        "summary": summary,
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "pipeline_version": VERSION,
    }


def request_training_pipeline(*args, **kwargs):

    raise PermissionError(
        "Historical research pipeline is not "
        "authorized for model training."
    )
