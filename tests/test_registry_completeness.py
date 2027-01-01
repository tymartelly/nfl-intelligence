import glob
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from player_dashboard_config import POSITION_TARGETS as DASHBOARD_TARGETS
from player_dashboard_config import TARGET_LABELS
from player_model_registry import POSITION_TARGETS as REGISTRY_TARGETS

ROOT = Path(__file__).resolve().parents[1]


def _latest(pattern):

    return sorted(glob.glob(str(ROOT / pattern)))[-1]


def _pairs(mapping):

    return {(p, t) for p, targets in mapping.items() for t in targets}


def test_dashboard_and_registry_expose_all_25_audited_targets():

    audit = pd.read_csv(
        _latest("research_evaluations/phase25b_model_audit/*/phase25b_model_audit.csv")
    )
    audited = {(r.position, r.target) for r in audit.itertuples()}

    assert len(audited) == 25
    assert _pairs(DASHBOARD_TARGETS) == audited
    assert _pairs(REGISTRY_TARGETS) == audited
    assert all(t in TARGET_LABELS for _, t in audited)


def test_walkforward_targets_match_dashboard_and_dataset_ids():

    audit = pd.read_csv(
        _latest("research_evaluations/phase25b_model_audit/*/phase25b_model_audit.csv")
    )
    records = pd.read_csv(
        _latest(
            "research_evaluations/record_level_walkforward/*/"
            "chronological_record_level_walkforward.csv"
        ),
        usecols=["position", "statistical_target", "dataset_id"],
    ).drop_duplicates()

    assert _pairs(DASHBOARD_TARGETS) == {
        (r.position, r.statistical_target) for r in records.itertuples()
    }

    merged = records.merge(
        audit[["position", "target", "dataset_id"]],
        left_on=["position", "statistical_target"],
        right_on=["position", "target"],
        suffixes=("", "_audit"),
    )

    assert len(merged) == 25
    assert (merged["dataset_id"] == merged["dataset_id_audit"]).all()


def test_2023_walkforward_estimates_equal_stored_artifact_predictions():
    # The artifact is trained on 2016-2022, the same window as the 2023
    # walk-forward fit; later seasons legitimately differ (expanding refit).
    records = pd.read_csv(
        _latest(
            "research_evaluations/record_level_walkforward/*/"
            "chronological_record_level_walkforward.csv"
        )
    )
    base = ROOT / "research_models" / "chronological_research"

    for dataset_id, family in (
        ("chronological__qb__passing_yards", "ridge_regression"),
        ("chronological__te__receptions", "poisson_regression"),
    ):
        artifact = sorted(base.glob(f"*/{dataset_id}_{family}.joblib"))[-1]
        frame = pd.read_csv(artifact.parent / f"{dataset_id}_dataset.csv")
        model = joblib.load(artifact)
        features = list(model.feature_names_in_)
        stored = records[
            (records["dataset_id"] == dataset_id)
            & (records["evaluation_season"] == 2023)
        ][["game_id", "player_id", "model_prediction"]]
        joined = frame[frame["season"] == 2023].merge(
            stored, on=["game_id", "player_id"]
        )

        assert len(joined) == len(stored) > 0
        assert np.allclose(
            model.predict(joined[features]), joined["model_prediction"]
        )
