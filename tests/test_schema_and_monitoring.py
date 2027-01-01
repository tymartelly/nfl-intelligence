import ast
from pathlib import Path

import research_monitoring
from player_dataset_config import (
    LEGACY_TARGET_SCHEMA_VERSION,
    TARGET_SCHEMA_VERSION,
    get_position_targets,
)

ROOT = Path(__file__).resolve().parents[1]
MODULES = [
    "player_dataset_pipeline.py",
    "player_feature_selection.py",
    "player_historical_dataset.py",
]


def test_schema_selection_is_explicit_in_callers():
    for name in MODULES:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = getattr(node.func, "id", None)
            if func == "get_position_targets":
                assert len(node.args) + len(node.keywords) >= 2, name
            if func == "build_historical_dataset":
                assert any(
                    k.arg == "target_schema_version" for k in node.keywords
                ), name


def test_schema_versions_are_distinct():
    assert len(get_position_targets("QB", LEGACY_TARGET_SCHEMA_VERSION)) < len(
        get_position_targets("QB", TARGET_SCHEMA_VERSION)
    )


def test_monitoring_reports_model_and_roster_evidence():
    status = research_monitoring.build_research_monitoring_status()

    assert status["models_operationally_authorized"] == 0
    assert status["models_beating_historical_baseline"] == 11
    assert status["models_baseline_only"] == 14
    assert status["approved_chronological_features"] == 20
    assert status["roster_null_id_unresolved"] >= 0
    assert status["operational_prediction_status"] == "disabled"
