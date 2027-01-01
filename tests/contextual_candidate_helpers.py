"""Helpers that build tiny, valid contextual candidates for tests only."""

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from contextual_model_contract import (
    build_contract, feature_entry, sha256_file, write_contract,
)

DEFAULT_FEATURES = (
    ("last_3_attempts_mean", None),
    ("opponent_epa_allowed_passing", "last_5"),
    ("team_rest_days", None),
)


def training_record():
    return {
        "authorization_decision_id": "test-decision",
        "policy_id": "contextual-retrospective-2026-only-v1",
        "training_dataset_sha256": "c" * 64,
        "training_seasons": [2026],
        "training_weeks": "1-14",
        "evaluation_periods": ["2026 weeks walk-forward"],
        "trained_at_utc": "2026-12-19T00:00:00+00:00",
    }


def make_candidate(
    directory, *, position="QB", target="passing_yards", features=DEFAULT_FEATURES,
    column_order=None, run="20261219_000000_000000", inference_eligible=True,
):
    names = [feature_entry(*item)["name"] for item in features]
    rng = np.random.RandomState(1)
    frame = pd.DataFrame(rng.normal(size=(80, len(names))), columns=names)
    outcome = frame.iloc[:, 0] * 30 + frame.iloc[:, 1] * 10 + 200
    fit_columns = column_order or names
    pipeline = Pipeline([("scale", StandardScaler()), ("model", Ridge(alpha=1.0))])
    pipeline.fit(frame[fit_columns], outcome)
    run_directory = directory / run
    run_directory.mkdir(parents=True, exist_ok=True)
    artifact = run_directory / f"ctx__{position.lower()}__{target}__ridge_regression.joblib"
    joblib.dump(pipeline, artifact)
    contract = build_contract(
        position=position, target=target,
        outcome_type="continuous" if target.endswith("yards") else "count",
        model_family="ridge_regression", artifact_file=artifact.name,
        artifact_sha256=sha256_file(artifact), features=list(features),
        training=training_record(),
        evaluation={"residual_quantiles": {"q10": -20.0, "q90": 25.0}, "inference_eligible": inference_eligible},
        frozen_reference={"dataset_id": f"chronological__{position.lower()}__{target}",
                          "artifact_sha256": "b" * 64},
    )
    path, file_hash = write_contract(contract, run_directory)
    return {"contract": contract, "path": path, "sha256": file_hash,
            "artifact": artifact, "pipeline": pipeline, "names": names}


def write_shadow_decision(directory, contract_hashes, **overrides):
    directory.mkdir(parents=True, exist_ok=True)
    scope = overrides.get("scope", "prospective_shadow_estimation")
    record = {
        "decision_id": "test-shadow", "scope": "prospective_shadow_estimation",
        "decision": "granted", "decided_by": "test_owner",
        "decided_at_utc": "2026-01-01T00:00:00+00:00",
        "rationale": "test", "evidence_references": ["test"],
        "approved_contextual_contract_sha256": list(contract_hashes),
        **overrides,
    }
    (directory / f"{scope}.json").write_text(
        json.dumps(record), encoding="utf-8")
    return directory
