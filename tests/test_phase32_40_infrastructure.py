import pandas as pd
import pytest

from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH,
    STRICT_POINT_IN_TIME,
)
from historical_research_inference import (
    infer_historical_research,
    HistoricalInferenceError,
)
from prospective_source_registry import (
    build_prospective_source_registry,
)
from research_monitoring import (
    build_research_monitoring_status,
)


def test_source_registry_is_complete_and_not_authorized():
    registry = build_prospective_source_registry()
    assert len(registry) >= 10
    assert not registry[
        "availability_verified"
    ].any()
    assert not registry[
        "acquisition_authorized"
    ].any()
    assert not registry[
        "training_authorized"
    ].any()


def test_monitoring_reports_current_production_database():
    status = build_research_monitoring_status()
    assert len(status["database_sha256"]) == 64
    assert status[
        "operational_prediction_status"
    ] == "disabled"
    assert status[
        "strict_point_in_time_status"
    ] == "blocked"


def test_historical_inference_requires_feature_values_and_chronological_tier():
    with pytest.raises(
        HistoricalInferenceError
    ):
        infer_historical_research(
            dataset_id="unknown",
            feature_values={},
            validation_tier=STRICT_POINT_IN_TIME,
        )

    with pytest.raises(
        (HistoricalInferenceError, KeyError)
    ):
        infer_historical_research(
            dataset_id="unknown",
            feature_values={},
            validation_tier=CHRONOLOGICAL_RESEARCH,
        )
