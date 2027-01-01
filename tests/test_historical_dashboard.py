from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import player_dashboard_historical as historical

ROOT = Path(__file__).resolve().parent.parent


def _records():
    return pd.DataFrame(
        {
            "game_id": ["G1", "G1"],
            "player_id": ["P1", "P1"],
            "statistical_target": ["passing_yards", "passing_tds"],
            "observed": [250.0, 2.0],
            "model_prediction": [230.0, 1.5],
            "baseline_prediction": [240.0, 1.0],
            "dataset_id": ["d1", "d2"],
            "dataset_fingerprint": ["f", "f"],
            "validation_tier": ["t", "t"],
            "evaluation_season": [2024, 2024],
            "historical_information_cutoff": ["c", "c"],
        }
    )


def test_exact_record_matched_and_never_substituted():
    records = _records()

    row = historical.find_historical_record(
        records, "G1", "P1", "passing_yards"
    )
    assert float(row["model_prediction"]) == 230.0
    assert historical.find_historical_record(
        records, "G1", "P2", "passing_yards"
    ) is None
    assert historical.find_historical_record(
        records, "G2", "P1", "passing_yards"
    ) is None
    assert historical.find_historical_record(
        records, "G1", "P1", "receiving_yards"
    ) is None
    assert historical.find_historical_record(
        None, "G1", "P1", "passing_yards"
    ) is None


def test_duplicate_records_are_rejected():
    records = pd.concat([_records(), _records()], ignore_index=True)

    with pytest.raises(ValueError):
        historical.find_historical_record(
            records, "G1", "P1", "passing_yards"
        )


def test_estimate_errors_and_interval_use_stored_values():
    row = historical.find_historical_record(
        _records(), "G1", "P1", "passing_yards"
    )
    calibration = pd.Series(
        {
            "half_width": 50.0,
            "nominal_coverage": 0.8,
            "empirical_coverage_corrected": 0.81,
            "acceptance_classification_corrected": "within_acceptance_band",
        }
    )

    result = historical.build_historical_estimate(
        row, calibration_row=calibration
    )

    assert result["signed_error"] == 20.0
    assert result["absolute_error"] == 20.0
    assert result["baseline_absolute_error"] == 10.0
    assert (result["interval_lower"], result["interval_upper"]) == (180.0, 280.0)


def test_baseline_only_description_makes_no_superiority_claim():
    summary = pd.Series(
        {
            "classification": "retained_baseline_only",
            "reproduced_holdout_mae": 9.0,
            "reproduced_baseline_mae": 8.5,
        }
    )

    assert historical.describe_retention(summary).startswith("Baseline-only")


def test_missing_record_is_reported_unavailable():
    script = """
import player_dashboard_historical as h
h.render_historical_estimate(
    2019, {"game_id": "x"}, {"player_id": "none"}, "passing_yards"
)
"""
    at = AppTest.from_string(script).run(timeout=120)

    assert not at.exception
    assert not at.metric


def test_stored_record_rendered_with_disclaimer():
    records = historical.load_historical_records()
    row = records.iloc[0]
    script = f"""
import player_dashboard_historical as h
h.render_historical_estimate(
    {int(row['evaluation_season'])},
    {{"game_id": {row['game_id']!r}}},
    {{"player_id": {row['player_id']!r}}},
    {row['statistical_target']!r},
)
"""
    at = AppTest.from_string(script).run(timeout=120)

    assert not at.exception
    assert at.metric
    assert any("not authorized" in w.value for w in at.warning)


def test_calibration_reproduction_report_is_complete():
    directories = sorted(
        (ROOT / "research_models" / "phase42_authoritative_calibration")
        .glob("*/calibration_reproduction_by_evaluation.csv")
    )
    frame = pd.read_csv(directories[-1])

    assert len(frame) == 50
    assert frame["reproduces_corrected_artifact"].all()
    assert frame["reproduces_original_artifact"].all()
    assert frame["duplicate_observations"].sum() == 0
    assert frame["missing_values"].sum() == 0
    assert frame["acceptance_classification_original"].value_counts().to_dict() == {
        "above_acceptance_band": 31,
        "within_acceptance_band": 19,
    }
    assert (
        frame["acceptance_classification_corrected"] == "within_acceptance_band"
    ).all()
