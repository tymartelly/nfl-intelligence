import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import contextual_model_contract as contract_module
import contextual_model_training as trainer
import contextual_research_dataset as dataset
from contextual_model_contract import validate_contract
from contextual_training_policy import FEATURE_GROUPS, POLICY_ID, RetrospectiveTrainingDenied
from synthetic_season import loader_for, write_synthetic_database

WR_FEATURES = ["last_3_targets_mean", "last_3_receptions_mean", "last_3_receiving_yards_mean"]
QB_FEATURES = ["last_3_attempts_mean", "last_3_completions_mean", "last_3_passing_yards_mean",
               "last_3_carries_mean", "last_3_rushing_yards_mean"]
REFERENCE_FEATURES = {("WR", "receptions"): WR_FEATURES, ("QB", "passing_yards"): QB_FEATURES}


class StubReferences:
    def problems(self):
        return []

    def describe(self, position, target):
        return {"dataset_id": f"chronological__{position.lower()}__{target}",
                "artifact_sha256": "a" * 64, "features": REFERENCE_FEATURES[(position, target)]}

    def predict(self, position, target, frame):
        return frame[QB_FEATURES[0]].to_numpy()


def _decision(directory, targets, **overrides):
    directory.mkdir(parents=True, exist_ok=True)
    record = {
        "decision_id": "synthetic-training-decision", "scope": "model_training",
        "decision": "granted", "decided_by": "test_owner",
        "decided_at_utc": "2026-01-01T00:00:00+00:00", "rationale": "synthetic test",
        "evidence_references": ["synthetic"], "training_kind": "retrospective_research",
        "policy_id": POLICY_ID, "operational_use_authorized": False,
        "strict_point_in_time_claimed": False, "approved_feature_groups": list(FEATURE_GROUPS),
        "approved_targets": targets, "min_training_season": 2026, "max_training_season": 2026,
    }
    record.update(overrides)
    (directory / "model_training.json").write_text(json.dumps(record), encoding="utf-8")
    return directory


def _parity(path, seasons=("2026",)):
    path.write_text(json.dumps({"parity": True, "comparisons": 10,
                                "seasons": {s: {} for s in seasons}}), encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    root = tmp_path_factory.mktemp("trainer")
    path = root / "season.duckdb"
    archives = write_synthetic_database(path, [2026], seed=5, weeks=12)
    directory, report = dataset.write_research_dataset(
        root / "datasets", path, [2026], loader_for(archives),
        extra_sources_for=lambda season: archives[season].extra_sources)
    return SimpleNamespace(root=root, directory=directory, report=report,
                           parity=_parity(root / "parity.json"), path=path, archives=archives)


def _frames(seed=0, per_week=70, weeks=range(1, 15), unstable=False, sparse=False):
    rng = np.random.RandomState(seed)
    columns = dataset.feature_columns()
    frames = []
    for week in weeks:
        frame = pd.DataFrame(rng.normal(size=(per_week, len(columns))), columns=columns)
        signal = frame["opponent_epa_allowed_passing__last_5"]
        if unstable and week % 2:
            signal = signal * 0
        frame["target"] = 100 + 8 * frame["last_3_passing_yards_mean"] + 12 * signal + rng.normal(scale=3, size=per_week)
        frame["season"], frame["week"] = 2026, week
        if sparse:
            for column in [c for c in columns if "matchup" in c]:
                frame.loc[rng.rand(per_week) < .97, column] = np.nan
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def _split(frame, last_training_week=10):
    return frame[frame["week"] <= last_training_week], frame[frame["week"] > last_training_week]


def test_selection_keeps_the_informative_block_and_rejects_noise():
    train, validation = _split(_frames())
    selected, columns, trace = trainer.select_feature_blocks(
        train, validation, QB_FEATURES, "passing_yards", "continuous")
    assert selected and all(group == "defensive_epa" for group, _ in selected)
    assert len(columns) > len(QB_FEATURES)
    assert any(row["decision"] == "rejected" for row in trace)


def test_selection_rejects_sparse_and_unstable_blocks():
    train, validation = _split(_frames(sparse=True))
    _, columns, trace = trainer.select_feature_blocks(
        train, validation, QB_FEATURES, "passing_yards", "continuous")
    assert not any("matchup" in column for column in columns)
    assert any(row["decision"] == "rejected_coverage" for row in trace)
    train, validation = _split(_frames(unstable=True))
    selected, _, trace = trainer.select_feature_blocks(
        train, validation, QB_FEATURES, "passing_yards", "continuous")
    assert selected == [] and any(row.get("stable_across_weeks") is False for row in trace)


def test_selection_rejects_other_seasons_and_future_validation_overlap():
    frame = _frames()
    train, validation = _split(frame)
    with pytest.raises(trainer.TrainingIntegrityError, match="other than 2026"):
        trainer.select_feature_blocks(
            train.assign(season=2025), validation, QB_FEATURES, "passing_yards", "continuous")
    with pytest.raises(trainer.TrainingIntegrityError, match="follow training"):
        trainer.select_feature_blocks(
            frame[frame["week"] <= 11], frame[frame["week"] >= 11], QB_FEATURES,
            "passing_yards", "continuous")
    with pytest.raises(trainer.TrainingIntegrityError, match="other than 2026"):
        trainer.fit_procedure(frame.assign(season=2025), "passing_yards", "continuous", QB_FEATURES)


def test_fit_procedure_reports_insufficient_data_instead_of_borrowing_history():
    small = _frames(per_week=10, weeks=range(1, 5))
    assert trainer.fit_procedure(small, "passing_yards", "continuous", QB_FEATURES) is None
    assert trainer.fit_procedure(
        _frames(per_week=70, weeks=range(1, 4)), "passing_yards", "continuous", QB_FEATURES) is None


def test_week_outcomes_never_influence_that_weeks_estimates():
    frame = _frames(per_week=60, weeks=range(1, 11))
    frame["game_id"] = frame["week"].astype(str)
    frame["player_id"] = np.arange(len(frame)).astype(str)
    altered = frame.copy()
    altered.loc[altered["week"] == 8, "target"] += 500
    run = lambda data: trainer.walk_forward(
        data, "QB", "passing_yards", "continuous", QB_FEATURES, StubReferences())[0]
    base, changed = run(frame), run(altered)
    for week in (6, 7, 8):
        same = base[base["week"] == week]["contextual"].to_numpy()
        again = changed[changed["week"] == week]["contextual"].to_numpy()
        assert np.allclose(same, again), week
    assert not np.allclose(
        base[base["week"] == 9]["contextual"].to_numpy(),
        changed[changed["week"] == 9]["contextual"].to_numpy())
    assert base["week"].min() >= trainer.MIN_TRAIN_WEEKS + 1


def test_touchdown_and_interception_baselines_are_2026_training_means_not_yardage_proxies():
    assert all(trainer.BASELINE_FEATURE[t] is None for t in (
        "passing_tds", "passing_interceptions", "rushing_tds", "receiving_tds"))
    frame = _frames(per_week=60, weeks=range(1, 11))
    frame["game_id"] = frame["week"].astype(str)
    frame["player_id"] = np.arange(len(frame)).astype(str)
    frame["target"] = np.random.RandomState(2).poisson(0.3, len(frame))
    pooled, _ = trainer.walk_forward(
        frame, "QB", "passing_tds", "count", QB_FEATURES, StubReferences())
    week = int(pooled["week"].max())
    expected = frame[frame["week"] < week]["target"].mean()
    assert np.allclose(pooled[pooled["week"] == week]["simple_baseline"], expected)


def test_relevance_blocks_cover_the_unified_ten_component_catalog():
    passing = {c for cols in trainer.relevant_blocks("passing_yards").values() for c in cols}
    rushing = {c for cols in trainer.relevant_blocks("rushing_yards").values() for c in cols}
    receiving = {c for cols in trainer.relevant_blocks("receptions").values() for c in cols}
    unified = passing | rushing | receiving
    for column in (
        "opponent_position_passing_yards_allowed__last_5",
        "team_epa_passing__last_5",
        "opponent_epa_allowed_passing__last_5",
        "opponent_yards_allowed_per_play__last_5",
        "player_target_share__last_5",
        "player_red_zone_target_share__last_5",
        "team_run_rate__last_5",
        "player_matchup_targets_per_game__last_5",
        "venue_roof_class",
    ):
        assert column in unified
    assert "ngs_passing_avg_time_to_throw__last_5" not in unified
    assert "current_projected_depth_rank" not in unified
    assert "prior_offensive_snap_share_mean__last_5" not in unified


def test_training_is_denied_before_any_estimator_is_fit(built, tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("an estimator was fit before authorization")

    monkeypatch.setattr(trainer, "_fit", forbidden)
    monkeypatch.setattr(trainer, "fit_procedure", forbidden)
    common = dict(references=StubReferences(), integrity_check=lambda: True,
                  model_root=tmp_path / "models", report_root=tmp_path / "reports")
    with pytest.raises(RetrospectiveTrainingDenied, match="no_decision_recorded"):
        trainer.run_training(built.directory, built.parity, targets=["WR:receptions"],
                             decision_directory=tmp_path / "none", **common)
    for override in ({"min_training_season": 2025}, {"max_training_season": 2027}):
        with pytest.raises(RetrospectiveTrainingDenied, match="restrict_training_to_2026"):
            trainer.run_training(
                built.directory, built.parity, targets=["WR:receptions"],
                decision_directory=_decision(tmp_path / next(iter(override)), ["WR:receptions"], **override),
                **common)
    assert not (tmp_path / "models").exists() and not (tmp_path / "reports").exists()


def test_training_is_denied_for_multi_season_data_failed_integrity_or_parity(built, tmp_path):
    decisions = _decision(tmp_path / "d", ["WR:receptions"])
    arguments = dict(targets=["WR:receptions"], references=StubReferences(),
                     decision_directory=decisions, model_root=tmp_path / "m", report_root=tmp_path / "r")
    with pytest.raises(RetrospectiveTrainingDenied, match="artifact_integrity"):
        trainer.run_training(built.directory, built.parity, integrity_check=lambda: False, **arguments)
    failing = tmp_path / "parity.json"
    failing.write_text(json.dumps({"parity": False, "comparisons": 3, "seasons": {"2026": {}}}))
    with pytest.raises(RetrospectiveTrainingDenied, match="feature_eligibility"):
        trainer.run_training(built.directory, failing, integrity_check=lambda: True, **arguments)
    multi = _parity(tmp_path / "multi.json", seasons=("2025", "2026"))
    with pytest.raises(RetrospectiveTrainingDenied, match="feature_eligibility"):
        trainer.run_training(built.directory, multi, integrity_check=lambda: True, **arguments)
    copy = tmp_path / "copy"
    copy.mkdir()
    for item in built.directory.iterdir():
        (copy / item.name).write_bytes(item.read_bytes())
    report = json.loads((copy / "dataset_report.json").read_text())
    report["seasons"] = [2025, 2026]
    (copy / "dataset_report.json").write_text(json.dumps(report))
    with pytest.raises(RetrospectiveTrainingDenied, match="2026"):
        trainer.run_training(copy, built.parity, integrity_check=lambda: True, **arguments)
    (copy / "targets_wr.parquet").write_bytes((copy / "targets_wr.parquet").read_bytes() + b"0")
    with pytest.raises(RetrospectiveTrainingDenied, match="dataset_eligibility"):
        trainer.run_training(copy, built.parity, integrity_check=lambda: True, **arguments)
    assert not (tmp_path / "m").exists()


def test_authorized_training_is_2026_only_and_writes_verified_contracts(built, tmp_path):
    targets = ["WR:receptions", "QB:passing_yards"]
    before = contract_module.CONTRACT_DIRECTORY.exists()
    summary = trainer.run_training(
        built.directory, built.parity, targets=targets, references=StubReferences(),
        integrity_check=lambda: True, decision_directory=_decision(tmp_path / "d", targets),
        model_root=tmp_path / "models", report_root=tmp_path / "reports")
    assert contract_module.CONTRACT_DIRECTORY.exists() == before
    assert summary["training_seasons"] == [2026] and summary["operational_prediction_authorized"] is False
    records, problems = contract_module.discover_contracts(tmp_path / "models")
    assert not problems and len(records) == summary["models_trained"] >= 1
    reports = next((tmp_path / "reports").iterdir())
    folds = pd.read_csv(reports / "walk_forward_folds.csv")
    scored = folds[folds["status"] == "scored"]
    assert len(scored) and (scored["training_rows"] > 0).all()
    assert (folds[folds["status"] != "scored"]["status"] == "insufficient_2026_training_data").all()
    assert (reports / "evaluation_summary.csv").exists()
    for record in records:
        validate_contract(record.contract, record.artifact_path)
        contract = record.contract
        names = [e["name"] for e in contract["feature_manifest"]]
        baseline = REFERENCE_FEATURES[(contract["position"], contract["target"])]
        assert names[:len(baseline)] == baseline
        training = contract["training"]
        assert training["training_seasons"] == [2026]
        assert training["authorization_decision_id"] == "synthetic-training-decision"
        assert contract["strict_point_in_time_eligible"] is False
        assert contract["operational_prediction_authorized"] is False
        evaluation = contract["evaluation"]
        assert isinstance(evaluation["inference_eligible"], bool)
        assert {"baseline_2026_model", "simple_baseline", "frozen_reference", "contextual"} <= set(
            evaluation["pooled_metrics"])
        assert any("single partial 2026 season" in item for item in evaluation["limitations"])
    summary_table = pd.read_csv(reports / "evaluation_summary.csv")
    assert set(summary_table["status"]) <= {"trained", "insufficient_2026_training_data"}
