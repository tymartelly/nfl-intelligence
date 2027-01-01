from pathlib import Path

import pandas as pd
import pytest


def test_chronological_model_registry_has_only_research_status():
    base = (
        Path(__file__).resolve().parents[1]
        / "research_models"
        / "chronological_research"
    )
    directories = sorted(
        [
            path
            for path in base.glob("*")
            if path.is_dir()
            and (
                path
                / "chronological_model_results.csv"
            ).exists()
        ],
        key=lambda path: path.name,
    )
    assert directories

    results = pd.read_csv(
        directories[-1]
        / "chronological_model_results.csv"
    )
    assert len(results) >= 1
    assert results[
        "validation_tier"
    ].eq("chronological_research").all()
    assert not results[
        "prediction_authorized"
    ].fillna(False).any()
    assert not results[
        "strict_point_in_time_eligible"
    ].fillna(False).any()
