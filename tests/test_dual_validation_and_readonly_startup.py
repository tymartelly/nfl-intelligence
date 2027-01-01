import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from database import (
    DB_PATH,
)
from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH,
    STRICT_POINT_IN_TIME,
    normalize_validation_tier,
    classify_feature_approval,
)
from player_model_guard import (
    assess_feature_request,
)


EIGHT_FEATURE_IDS = [
    "player__rolling_performance__last_3_attempts_mean",
    "player__rolling_performance__last_3_completions_mean",
    "player__rolling_performance__last_3_passing_yards_mean",
    "player__rolling_performance__last_3_carries_mean",
    "player__rolling_performance__last_3_rushing_yards_mean",
    "player__rolling_performance__last_3_targets_mean",
    "player__rolling_performance__last_3_receptions_mean",
    "player__rolling_performance__last_3_receiving_yards_mean",
]


def test_tier_names_are_explicit(monkeypatch):
    assert normalize_validation_tier(
        "chronological_research"
    ) == CHRONOLOGICAL_RESEARCH
    assert normalize_validation_tier(
        "strict_point_in_time"
    ) == STRICT_POINT_IN_TIME

    with pytest.raises(ValueError):
        normalize_validation_tier("unknown")


def test_chronological_approval_does_not_imply_strict():
    result = classify_feature_approval(
        feature_id=EIGHT_FEATURE_IDS[0],
        current_game_excluded=True,
        future_game_excluded=True,
        transformation_lineage_verified=True,
        historical_source_version_verified=False,
        source_publication_verified=False,
        source_completion_verified=False,
        schedule_publication_verified=False,
    )

    assert result[
        "chronological_research_eligible"
    ] is True
    assert result[
        "chronological_research_training_approved"
    ] is True
    assert result[
        "strict_point_in_time_eligible"
    ] is False
    assert result[
        "strict_point_in_time_training_approved"
    ] is False


def test_missing_validation_tier_is_rejected(monkeypatch):
    with pytest.raises(ValueError):
        assess_feature_request(
            EIGHT_FEATURE_IDS,
            validation_tier=None,
        )


def test_chronological_allowlist_is_separate_from_strict_allowlist():
    chronological = assess_feature_request(
        EIGHT_FEATURE_IDS,
        validation_tier=CHRONOLOGICAL_RESEARCH,
    )
    strict = assess_feature_request(
        EIGHT_FEATURE_IDS,
        validation_tier=STRICT_POINT_IN_TIME,
    )

    assert chronological[
        "feature_selection_valid"
    ] is True
    assert chronological[
        "restricted_features"
    ] == []
    assert strict[
        "feature_selection_valid"
    ] is False
    assert set(
        strict["restricted_features"]
    ) == set(EIGHT_FEATURE_IDS)


def test_readonly_app_smoke_does_not_modify_temp_database(monkeypatch, tmp_path):
    import database

    temp_db = tmp_path / "startup.duckdb"
    original_db = database.DB_PATH
    try:
        monkeypatch.setattr(database, "DB_PATH", temp_db)
        temp_db.unlink(missing_ok=True)
        database.initialize_database()
        before = temp_db.read_bytes()
        at = AppTest.from_file(
            str(
                Path(__file__).resolve().parents[1]
                / "app.py"
            ),
            default_timeout=60,
        ).run()
        after = temp_db.read_bytes()
        assert not at.exception
        assert before == after
    finally:
        monkeypatch.setattr(database, "DB_PATH", original_db)
