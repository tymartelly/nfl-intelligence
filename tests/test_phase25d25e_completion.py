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


def test_all_25_position_targets_are_reconciled():
    base = (
        ROOT
        / "research_evaluations"
        / "phase25b_model_audit"
    )
    directory = latest_directory(
        base,
        "phase25b_25_target_coverage.csv",
    )
    coverage = pd.read_csv(
        directory
        / "phase25b_25_target_coverage.csv"
    )
    assert len(coverage) == 25
    assert coverage[
        "status"
    ].eq("implemented").all()


def test_feature_usage_reconciles_20_features():
    base = (
        ROOT
        / "research_models"
        / "phase25d_feature_usage"
    )
    directory = latest_directory(
        base,
        "phase25d_20_feature_usage.csv",
    )
    features = pd.read_csv(
        directory
        / "phase25d_20_feature_usage.csv"
    )
    assert len(features) == 20
    assert features[
        "chronological_approved"
    ].eq(True).all()
    assert not features[
        "strict_point_in_time_approved"
    ].fillna(False).any()
