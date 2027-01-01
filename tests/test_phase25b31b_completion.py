from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def latest_directory(base, filename):
    directories = sorted(
        [
            path
            for path in base.glob("*")
            if path.is_dir()
            and (path / filename).exists()
        ],
        key=lambda path: path.name,
    )
    assert directories
    return directories[-1]


def test_model_audit_loadability_and_target_coverage():
    base = (
        ROOT
        / "research_evaluations"
        / "phase25b_model_audit"
    )
    directory = latest_directory(
        base,
        "phase25b_model_audit.csv",
    )

    audit = pd.read_csv(
        directory
        / "phase25b_model_audit.csv"
    )
    assert len(audit) == 25
    assert audit[
        "artifact_status"
    ].eq("loadable").all()
    assert audit[
        "stored_mae_delta"
    ].abs().le(1e-9).all()

    coverage = pd.read_csv(
        directory
        / "phase25b_25_target_coverage.csv"
    )
    assert len(coverage) == 25
    missing = coverage[
        coverage["status"].ne("implemented")
    ]
    assert missing.empty


def test_record_level_walkforward_has_individual_rows():
    base = (
        ROOT
        / "research_evaluations"
        / "record_level_walkforward"
    )
    directory = latest_directory(
        base,
        "chronological_record_level_walkforward.csv",
    )
    records = pd.read_csv(
        directory
        / "chronological_record_level_walkforward.csv"
    )

    assert len(records) > 0
    assert set(
        records["evaluation_season"]
    ) == {2023, 2024, 2025}
    assert records[
        "validation_tier"
    ].eq("chronological_research").all()
    assert records[
        "historical_information_cutoff"
    ].eq("prior observations only").all()
    assert not records[
        "prediction_error"
    ].isna().any()


def test_formal_calibration_is_separated_from_holdout():
    base = (
        ROOT
        / "research_models"
        / "formal_calibration"
    )
    directory = latest_directory(
        base,
        "formal_calibration_results.csv",
    )
    calibration = pd.read_csv(
        directory
        / "formal_calibration_results.csv"
    )

    assert not calibration.empty
    assert calibration[
        "calibration_season"
    ].eq(2023).all()
    assert calibration[
        "prediction_authorized"
    ].eq(False).all()
    assert set(
        calibration["evaluation_season"]
    ) == {2024, 2025}


def test_feature_expansion_registry_has_dual_tier_status():
    base = (
        ROOT
        / "research_models"
        / "phase25c_feature_expansion"
    )
    directory = latest_directory(
        base,
        "chronological_feature_approval_registry.csv",
    )
    registry = pd.read_csv(
        directory
        / "chronological_feature_approval_registry.csv"
    )

    assert len(registry) >= 20
    assert registry[
        "disposition"
    ].eq("chronological_approved").sum() >= 20
    assert not registry[
        "strict_point_in_time_eligible"
    ].fillna(False).any()
