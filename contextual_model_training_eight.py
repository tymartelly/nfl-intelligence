"""Gated 2026-only chronological training and walk-forward evaluation.

Training, validation and evaluation use 2026 observations only. For every
evaluation week the whole procedure (feature-block selection, estimator choice,
fitting, preprocessing) sees only earlier 2026 weeks; the week's outcomes never
enter fitting. Seasons before 2026 are never read for fitting, preprocessing,
selection, calibration or fallback. The frozen reference models are loaded only
to be compared. Nothing runs unless ``contextual_training_policy`` finds the
owner's recorded decision.
"""

import argparse
import ast
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import contextual_extra_sources as extra
import contextual_research_dataset as dataset
from contextual_model_contract import (
    CONTRACT_DIRECTORY, build_contract, feature_entry, sha256_file,
    validate_contract, write_contract,
)
from contextual_pregame_features import SERVING_SEASON, WINDOWS
from contextual_training_policy import (
    POLICY_ID, TRAINING_KIND, FEATURE_GROUPS, RetrospectiveTrainingDenied,
    assess_retrospective_training, owner_decision_template,
)
from dual_validation_tiers import classify_feature_approval
from player_estimator_factory import construct_unfitted_estimator
from player_model_registry import POSITION_TARGETS

TRAINER_VERSION = "2.0.0"
ROOT = Path(__file__).resolve().parent
SEARCH_WINDOWS = ("last_3", "last_5", "season_to_date")
INNER_VALIDATION_WEEKS = 3
MIN_TRAIN_ROWS = 120
MIN_TRAIN_WEEKS = INNER_VALIDATION_WEEKS + 2
MAX_SELECTED_BLOCKS = 6
MIN_RELATIVE_IMPROVEMENT = 0.0025
MIN_Z_SCORE = 3.0
MIN_COVERAGE = 0.85
MIN_UNIFIED_COLUMN_COVERAGE = 0.15
MIN_EVALUATION_ROWS = 100
ALPHAS = (0.1, 1.0, 10.0, 100.0)
BOOTSTRAPS = 1000
TARGET_SOURCE = {
    "passing_attempts": "attempts", "passing_completions": "completions",
    "passing_yards": "passing_yards", "passing_tds": "passing_tds",
    "passing_interceptions": "passing_interceptions", "rushing_attempts": "carries",
    "rushing_yards": "rushing_yards", "rushing_tds": "rushing_tds",
    "targets": "targets", "receptions": "receptions",
    "receiving_yards": "receiving_yards", "receiving_tds": "receiving_tds",
}
BASELINE_FEATURE = {
    "passing_attempts": "last_3_attempts_mean", "passing_completions": "last_3_completions_mean",
    "passing_yards": "last_3_passing_yards_mean", "passing_tds": None,
    "passing_interceptions": None, "rushing_attempts": "last_3_carries_mean",
    "rushing_yards": "last_3_rushing_yards_mean", "rushing_tds": None,
    "targets": "last_3_targets_mean", "receptions": "last_3_receptions_mean",
    "receiving_yards": "last_3_receiving_yards_mean", "receiving_tds": None,
}
FOUNDATIONAL_SEASON_AVERAGE_FEATURES = {
    "passing_attempts": ("season_avg_passing_attempts",),
    "passing_completions": ("season_avg_passing_attempts",),
    "passing_yards": ("season_avg_passing_yards",),
    "rushing_attempts": ("season_avg_rushing_attempts",),
    "rushing_yards": ("season_avg_rushing_yards",),
    "targets": ("season_avg_targets",),
    "receptions": ("season_avg_receptions",),
    "receiving_yards": ("season_avg_receiving_yards",),
}
FAMILY_OF_TARGET = {
    "passing_attempts": "passing", "passing_completions": "passing", "passing_yards": "passing",
    "passing_tds": "passing", "passing_interceptions": "passing",
    "rushing_attempts": "rushing", "rushing_yards": "rushing", "rushing_tds": "rushing",
    "targets": "receiving", "receptions": "receiving", "receiving_yards": "receiving",
    "receiving_tds": "receiving",
}
FAMILY_FEATURES = {
    "passing": {
        "opponent_position_passing_yards_allowed", "opponent_epa_allowed_passing",
        "team_epa_passing", "team_pass_rate",
        "player_red_zone_pass_share", "player_matchup_attempts_per_game",
        "player_matchup_completions_per_game", "player_matchup_passing_yards_per_game",
        "season_avg_passing_attempts", "season_avg_passing_yards",
    },
    "rushing": {
        "opponent_position_rushing_yards_allowed", "opponent_epa_allowed_rushing",
        "team_epa_rushing", "team_run_rate", "player_red_zone_rush_share",
        "player_matchup_carries_per_game", "player_matchup_rushing_yards_per_game",
        "season_avg_rushing_attempts", "season_avg_rushing_yards",
    },
    "receiving": {
        "opponent_position_receiving_yards_allowed", "opponent_position_targets_allowed",
        "opponent_epa_allowed_passing", "team_epa_passing", "team_pass_rate",
        "player_target_share",
        "player_red_zone_target_share", "player_matchup_targets_per_game",
        "player_matchup_receptions_per_game", "player_matchup_receiving_yards_per_game",
        "season_avg_targets", "season_avg_receptions", "season_avg_receiving_yards",
    },
}
ALWAYS_APPLICABLE_GROUPS = {
    "opponent_defense", "defensive_epa", "offensive_epa", "target_share",
    "red_zone_usage", "historical_matchup", "offensive_tendencies",
    "defense_against_positions", "weather", "wind", "stadium_and_roof",
}


class TrainingIntegrityError(RuntimeError):
    pass


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


EIGHT_COMPONENT_GROUPS = {'red_zone_usage', 'defensive_epa', 'offensive_tendencies', 'season_average', 'offensive_epa', 'target_share', 'defense_against_positions', 'opponent_defense'}


def relevant_blocks(target):
    allowed = FAMILY_FEATURES[FAMILY_OF_TARGET[target]]
    members = {}
    for feature_id, group, windowed in dataset.FEATURE_SPECS:
        if group not in EIGHT_COMPONENT_GROUPS:
            continue
        for window in (SEARCH_WINDOWS if windowed else (None,)):
            members.setdefault((group, window), []).append(
                dataset.column_name(feature_id, windowed, window)
            )
    return members


def _make_estimator(family, outcome_type, alpha=None):
    estimator = construct_unfitted_estimator(family, outcome_type)
    if alpha is not None:
        estimator.set_params(alpha=alpha)
    if family == "gradient_boosting":
        return estimator
    return Pipeline([("scale", StandardScaler()), ("model", estimator)])


def _metrics(observed, predicted):
    observed = np.asarray(observed, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    if not len(observed):
        return {"n": 0, "mae": None, "rmse": None, "mean_bias": None}
    return {
        "n": int(len(observed)),
        "mae": float(mean_absolute_error(observed, predicted)),
        "rmse": float(mean_squared_error(observed, predicted) ** 0.5),
        "mean_bias": float(np.mean(predicted - observed)),
    }


def _complete(frame, columns, target_column="target"):
    return frame.dropna(subset=list(columns) + [target_column])


def _fit(family, outcome_type, frame, columns, alpha=None):
    estimator = _make_estimator(family, outcome_type, alpha)
    estimator.fit(frame[list(columns)], frame["target"])
    return estimator


def _require_2026(*frames):
    for frame in frames:
        if len(frame) and not frame["season"].eq(SERVING_SEASON).all():
            raise TrainingIntegrityError("Training data includes a season other than 2026")


def select_feature_blocks(inner_train, inner_validation, baseline_columns, target, outcome_type):
    """Forward block selection; sees only the supplied earlier-2026 partitions."""
    _require_2026(inner_train, inner_validation)
    if inner_train["week"].max() >= inner_validation["week"].min():
        raise TrainingIntegrityError("Validation weeks must follow training weeks")
    family = "poisson_regression" if outcome_type == "count" else "ridge_regression"
    blocks = relevant_blocks(target)
    selected, trace = [], []
    columns = list(baseline_columns)
    current = _complete(inner_train, columns)
    current_validation = _complete(inner_validation, columns)
    if current.empty or current_validation.empty:
        return selected, columns, trace
    model = _fit(family, outcome_type, current, columns)
    for _ in range(MAX_SELECTED_BLOCKS):
        best = None
        for key, block_columns in blocks.items():
            if key in selected or any(key[0] == chosen[0] for chosen in selected):
                continue
            trial_columns = columns + [c for c in block_columns if c not in columns]
            train = _complete(inner_train, trial_columns)
            check = _complete(inner_validation, trial_columns)
            if (
                len(train) < MIN_COVERAGE * len(current)
                or len(check) < MIN_COVERAGE * len(current_validation)
                or check["week"].nunique() < 2
            ):
                trace.append({"block": f"{key[0]}:{key[1]}", "decision": "rejected_coverage",
                              "coverage": len(check) / max(1, len(current_validation))})
                continue
            trial = _fit(family, outcome_type, train, trial_columns)
            base_error = (check["target"] - model.predict(check[columns])).abs()
            trial_error = (check["target"] - trial.predict(check[trial_columns])).abs()
            difference = base_error - trial_error
            gain = float(difference.mean())
            spread = float(difference.std(ddof=1)) if len(difference) > 1 else 0.0
            z_score = (
                gain / (spread / np.sqrt(len(difference))) if spread > 0
                else (np.inf if gain > 0 else 0.0)
            )
            by_week = difference.groupby(check["week"]).mean()
            stable = bool((by_week > 0).mean() >= 2 / 3)
            threshold = MIN_RELATIVE_IMPROVEMENT * float(base_error.mean())
            qualifies = stable and gain > threshold and z_score >= MIN_Z_SCORE
            trace.append({
                "block": f"{key[0]}:{key[1]}", "gain": gain, "z_score": float(z_score),
                "stable_across_weeks": stable, "threshold": threshold,
                "decision": "candidate" if qualifies else "rejected",
            })
            if qualifies and (best is None or gain > best[0]):
                best = (gain, key, trial_columns, train, check, trial)
        if best is None:
            break
        _, key, columns, current, current_validation, model = best
        selected.append(key)
        trace.append({"block": f"{key[0]}:{key[1]}", "decision": "selected", "gain": best[0]})
    return selected, columns, trace


def select_unified_component_columns(train, baseline_columns, target):
    """Use one unified fit with all applicable component columns that are usable."""
    _require_2026(train)
    if "target" not in train.columns:
        raise TrainingIntegrityError("Missing target column")
    frame = train.dropna(subset=["target"]).copy()
    if frame.empty:
        return [], [], []
    blocks = relevant_blocks(target)
    columns = [
        column for column in baseline_columns
        if column.startswith('season_avg_')
    ]
    baseline_complete = len(_complete(frame, columns))
    minimum_complete = max(1, int(np.ceil(MIN_COVERAGE * baseline_complete)))
    selected, trace = [], []
    for (group, window), block_columns in sorted(blocks.items()):
        retained = []
        for column in block_columns:
            if column in columns:
                retained.append(column)
                continue
            observed = pd.to_numeric(frame[column], errors="coerce")
            coverage = float(observed.notna().mean())
            valid = observed.dropna()
            if coverage < MIN_UNIFIED_COLUMN_COVERAGE:
                trace.append({
                    "block": f"{group}:{window}", "column": column,
                    "coverage": coverage, "decision": "rejected_coverage",
                })
                continue
            if valid.empty or np.isclose(float(valid.std(ddof=0)), 0.0):
                trace.append({
                    "block": f"{group}:{window}", "column": column,
                    "coverage": coverage, "decision": "rejected_constant_or_empty",
                })
                continue
            trial_complete = len(_complete(frame, columns + [column]))
            if trial_complete < minimum_complete:
                trace.append({
                    "block": f"{group}:{window}", "column": column,
                    "coverage": coverage, "decision": "rejected_row_loss",
                })
                continue
            columns.append(column)
            retained.append(column)
            trace.append({
                "block": f"{group}:{window}", "column": column,
                "coverage": coverage, "decision": "included",
            })
        if retained:
            selected.append((group, window))
    return selected, columns, trace


def choose_estimator(inner_train, inner_validation, columns, outcome_type, families=None):
    train = _complete(inner_train, columns)
    check = _complete(inner_validation, columns)
    primary = "poisson_regression" if outcome_type == "count" else "ridge_regression"
    candidates = [(primary, ALPHAS)]
    if families is None:
        if outcome_type == "continuous":
            candidates.append(("elastic_net", ALPHAS))
        candidates.append(("gradient_boosting", (None,)))
    best = None
    for family, alphas in candidates:
        for alpha in alphas:
            model = _fit(family, outcome_type, train, columns, alpha)
            mae = _metrics(check["target"], model.predict(check[columns]))["mae"]
            if best is None or mae < best["validation_mae"]:
                best = {"family": family, "alpha": alpha, "validation_mae": mae, "model": model}
    residuals = check["target"].to_numpy() - best["model"].predict(check[columns])
    best["residual_q10"] = float(np.quantile(residuals, 0.10))
    best["residual_q90"] = float(np.quantile(residuals, 0.90))
    return best


def fit_procedure(train, target, outcome_type, baseline_columns, *, contextual=True):
    """The complete 2026-only procedure on one training partition, or None."""
    _require_2026(train)
    weeks = sorted(train["week"].unique())
    if len(weeks) < MIN_TRAIN_WEEKS or len(_complete(train, baseline_columns)) < MIN_TRAIN_ROWS:
        return None
    inner_validation = train[train["week"].isin(weeks[-INNER_VALIDATION_WEEKS:])]
    inner_train = train[train["week"].isin(weeks[:-INNER_VALIDATION_WEEKS])]
    if len(_complete(inner_train, baseline_columns)) < MIN_TRAIN_ROWS // 2:
        return None
    selected, columns, trace = (
        select_unified_component_columns(inner_train, baseline_columns, target)
        if contextual else ([], list(baseline_columns), [])
    )
    if contextual:
        column_groups = {}
        for feature_id, group, windowed in dataset.FEATURE_SPECS:
            for window in (SEARCH_WINDOWS if windowed else (None,)):
                name = dataset.column_name(feature_id, windowed, window)
                column_groups[name] = group
        groups = {column_groups.get(column) for column in columns}
        if groups != EIGHT_COMPONENT_GROUPS:
            return None
    chosen = choose_estimator(
        inner_train, inner_validation, columns, outcome_type, None if contextual else ("primary",),
    )
    refit = _complete(train, columns)
    if len(refit) < MIN_TRAIN_ROWS:
        return None
    final = _fit(chosen["family"], outcome_type, refit, columns, chosen["alpha"])
    return {
        "model": final, "columns": columns, "selected": selected, "trace": trace,
        "family": chosen["family"], "alpha": chosen["alpha"],
        "q10": chosen["residual_q10"], "q90": chosen["residual_q90"],
        "rows": int(len(refit)), "weeks": [int(w) for w in weeks],
    }


class FrozenReferences:
    """The 25 original artifacts, verified by hash and used only for comparison."""

    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.models = {}
        audit = self._latest("research_evaluations/phase25b_model_audit", "phase25b_model_audit.csv")
        integrity = self._latest("research_evaluations/phase32_model_accuracy", "phase32_artifact_integrity.csv")
        families = dict(pd.read_csv(audit)[["dataset_id", "model_family"]].itertuples(index=False))
        hashes = dict(pd.read_csv(integrity)[["dataset_id", "artifact_sha256"]].itertuples(index=False))
        manifests = {}
        base = self.root / "research_models" / "chronological_research"
        for directory in sorted(base.glob("*"), key=lambda p: p.name):
            path = directory / "chronological_model_results.csv"
            if path.exists():
                for row in pd.read_csv(path).itertuples(index=False):
                    manifests[row.dataset_id] = ast.literal_eval(row.feature_manifest)
        for dataset_id, family in families.items():
            found = None
            for directory in sorted(base.glob("*"), key=lambda p: p.name, reverse=True):
                candidate = directory / f"{dataset_id}_{family}.joblib"
                if candidate.exists():
                    found = candidate
                    break
            self.models[dataset_id] = {
                "path": found, "expected_sha256": hashes.get(dataset_id),
                "features": manifests.get(dataset_id),
            }

    def _latest(self, relative, filename):
        directories = [
            d for d in sorted((self.root / relative).glob("*"), key=lambda p: p.name)
            if (d / filename).exists()
        ]
        if not directories:
            raise TrainingIntegrityError(f"Missing reference record: {filename}")
        return directories[-1] / filename

    def problems(self):
        issues = []
        if len(self.models) != 25:
            issues.append(f"expected 25 reference models, found {len(self.models)}")
        for dataset_id, info in self.models.items():
            if info["path"] is None or info["expected_sha256"] is None:
                issues.append(f"{dataset_id}: artifact or hash missing")
            elif sha256_file(info["path"]) != info["expected_sha256"]:
                issues.append(f"{dataset_id}: artifact hash mismatch")
        return issues

    def describe(self, position, target):
        dataset_id = f"chronological__{position.lower()}__{target}"
        info = self.models[dataset_id]
        return {"dataset_id": dataset_id, "artifact_sha256": info["expected_sha256"],
                "features": info["features"]}

    def predict(self, position, target, frame):
        info = self.models[f"chronological__{position.lower()}__{target}"]
        if sha256_file(info["path"]) != info["expected_sha256"]:
            raise TrainingIntegrityError("Reference artifact changed")
        return joblib.load(info["path"]).predict(frame[info["features"]])


def verify_dataset(directory, parity_path):
    """Return (facts, details); only a 2026-only dataset can pass."""
    directory = Path(directory)
    problems = []
    report = json.loads((directory / "dataset_report.json").read_text(encoding="utf-8"))
    if report.get("dataset_version") != dataset.VERSION:
        problems.append("dataset_version")
    if report.get("seasons") != [SERVING_SEASON]:
        problems.append("dataset_must_contain_only_2026")
    for flag, expected in (
        ("research_only", True), ("model_training_performed", False),
        ("chronological_training_approved", False), ("authenticated_pregame_evidence", False),
    ):
        if report.get(flag) is not expected:
            problems.append(f"flag:{flag}")
    if report.get("source_database_sha256_before") != report.get("source_database_sha256_after"):
        problems.append("source_database_changed")
    expected_columns = list(dataset.IDENTITY_COLUMNS) + dataset.feature_columns()
    cutoffs_valid = seasons_valid = True
    for name, meta in report["files"].items():
        path = directory / name
        if not path.is_file() or sha256_file(path) != meta["sha256"]:
            problems.append(f"file_hash:{name}")
    frames = {}
    for position in dataset.POSITIONS if not problems else ():
        try:
            features = pd.read_parquet(directory / f"features_{position.lower()}.parquet")
            targets = pd.read_parquet(directory / f"targets_{position.lower()}.parquet")
        except (OSError, ValueError) as exc:
            problems.append(f"unreadable:{position}:{exc}")
            break
        if list(features.columns) != expected_columns:
            problems.append(f"columns:{position}")
        if set(dataset.TARGET_COLUMNS) & set(features.columns):
            problems.append(f"outcome_leakage:{position}")
        if features.duplicated(["game_id", "player_id"]).any():
            problems.append(f"duplicate_keys:{position}")
        if not features[["game_id", "player_id"]].equals(targets[["game_id", "player_id"]]):
            problems.append(f"misaligned_targets:{position}")
        if not (features["cutoff_utc"] < features["kickoff_utc"]).all():
            cutoffs_valid = False
        if not features["season"].eq(SERVING_SEASON).all():
            seasons_valid = False
        frames[position] = (features, targets)
    parity = json.loads(Path(parity_path).read_text(encoding="utf-8"))
    parity_ok = (
        parity.get("parity") is True and parity.get("comparisons", 0) > 0
        and sorted(int(s) for s in parity.get("seasons", {})) == [SERVING_SEASON]
    )
    provenance = bool(report.get("season_diagnostics")) and all(
        item.get("provenance", {}).get("play_by_play_sha256")
        for item in report["season_diagnostics"]
    )
    facts = {
        "dataset_eligibility": not problems,
        "chronological_validity": cutoffs_valid and not problems,
        "source_version_recorded": provenance,
        "season_restriction_enforced": seasons_valid and report.get("seasons") == [SERVING_SEASON],
        "parity_verified": parity_ok,
    }
    return facts, {"problems": problems, "report": report, "frames": frames}


def dataset_fingerprint(report):
    parts = sorted(f"{name}:{meta['sha256']}" for name, meta in report["files"].items())
    return _sha256_bytes("|".join(parts).encode())


def _source_database_unchanged(report):
    path = Path(report["source_database"])
    path = path if path.is_absolute() else ROOT / path
    return path.is_file() and sha256_file(path) == report["source_database_sha256_after"]


def _entry_for(column):
    for feature_id, _, windowed in dataset.FEATURE_SPECS:
        if windowed:
            for window in WINDOWS:
                if column == dataset.column_name(feature_id, True, window):
                    return (feature_id, window)
        elif column == feature_id:
            return (feature_id, None)
    feature_entry(column)
    return (column, None)


def _bootstrap_interval(differences, seed=0):
    differences = np.asarray(differences, dtype=float)
    if len(differences) < 2:
        return [None, None]
    rng = np.random.RandomState(seed)
    draws = [float(rng.choice(differences, len(differences)).mean()) for _ in range(BOOTSTRAPS)]
    return [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]


def walk_forward(frame, position, target, outcome_type, baseline_columns, references):
    """Expanding-window evaluation; each week is predicted by a model that never saw it."""
    records, folds = [], []
    for week in sorted(frame["week"].unique()):
        train = frame[frame["week"] < week]
        test = frame[frame["week"] == week]
        candidate = fit_procedure(train, target, outcome_type, baseline_columns)
        reference_model = fit_procedure(train, target, outcome_type, baseline_columns, contextual=False)
        if candidate is None or reference_model is None:
            folds.append({"week": int(week), "status": "insufficient_2026_training_data",
                          "training_rows": int(len(_complete(train, baseline_columns)))})
            continue
        scored = _complete(test, list(dict.fromkeys(
            candidate["columns"] + reference_model["columns"]
        )))
        if scored.empty:
            folds.append({"week": int(week), "status": "no_scorable_rows"})
            continue
        estimate = candidate["model"].predict(scored[candidate["columns"]])
        records.append(pd.DataFrame({
            "week": int(week), "game_id": scored["game_id"].to_numpy(),
            "player_id": scored["player_id"].to_numpy(), "observed": scored["target"].to_numpy(),
            "contextual": estimate,
            "baseline_2026_model": reference_model["model"].predict(scored[reference_model["columns"]]),
            "simple_baseline": (
                scored[BASELINE_FEATURE[target]].to_numpy() if BASELINE_FEATURE[target]
                else np.full(len(scored), float(train["target"].mean()))
            ),
            "frozen_reference": references.predict(position, target, scored),
            "lower": estimate + candidate["q10"], "upper": estimate + candidate["q90"],
        }))
        folds.append({
            "week": int(week), "status": "scored", "training_rows": candidate["rows"],
            "scored_rows": int(len(scored)),
            "selected_blocks": [f"{g}:{w}" for g, w in candidate["selected"]],
        })
    pooled = pd.concat(records, ignore_index=True) if records else pd.DataFrame()
    return pooled, folds


def run_training(
    dataset_directory, parity_path, *, targets=None, references=None,
    integrity_check=None, decision_directory=None, now=None,
    model_root=None, report_root=None,
):
    """Train and evaluate candidates; denied before any fit when not authorized."""
    requested = sorted(
        targets or (f"{p}:{t}" for p, items in POSITION_TARGETS.items() for t in items)
    )
    facts, details = verify_dataset(dataset_directory, parity_path)
    report = details["report"]
    references = references if references is not None else FrozenReferences()
    reference_problems = references.problems()
    facts["artifact_integrity"] = bool(
        not reference_problems and (
            integrity_check() if integrity_check is not None else _source_database_unchanged(report)
        )
    )
    try:
        for item in requested:
            position, target = item.split(":")
            outcome = POSITION_TARGETS[position][target]
            for family in (
                "poisson_regression" if outcome == "count" else "ridge_regression",
                *(() if outcome == "count" else ("elastic_net",)),
                "gradient_boosting",
            ):
                construct_unfitted_estimator(family, outcome)
        facts["model_compatibility"] = True
    except (KeyError, ValueError, NotImplementedError, ModuleNotFoundError):
        facts["model_compatibility"] = False
    facts["feature_eligibility"] = bool(facts["parity_verified"]) and all(
        classify_feature_approval(
            feature_id=name, current_game_excluded=True, future_game_excluded=True,
            transformation_lineage_verified=True,
        )["chronological_research_eligible"] for name, _, _ in dataset.FEATURE_SPECS
    )
    assessment = assess_retrospective_training(
        facts, targets=requested, feature_groups=sorted(EIGHT_COMPONENT_GROUPS),
        training_seasons=report.get("seasons") or [],
        decision_directory=decision_directory, now=now,
    )
    if not assessment["authorized"]:
        raise RetrospectiveTrainingDenied(
            "Retrospective research training denied: " + "; ".join(assessment["reasons"])
            + ("; " + "; ".join(reference_problems) if reference_problems else "")
        )

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    model_dir = Path(model_root or CONTRACT_DIRECTORY) / stamp
    out_dir = Path(report_root or ROOT / "research_evaluations" / "contextual_training") / stamp
    model_dir.mkdir(parents=True, exist_ok=False)
    out_dir.mkdir(parents=True, exist_ok=False)
    fingerprint = dataset_fingerprint(report)
    summary_rows, week_rows, trace_rows, contracts = [], [], [], []
    for item in requested:
        position, target = item.split(":")
        outcome_type = POSITION_TARGETS[position][target]
        features, outcomes = details["frames"][position]
        frame = features.copy()
        frame["target"] = outcomes[TARGET_SOURCE[target]].to_numpy()
        frame = frame.dropna(subset=["target"])
        _require_2026(frame)
        reference = references.describe(position, target)
        baseline_columns = list(reference["features"])
        for column in FOUNDATIONAL_SEASON_AVERAGE_FEATURES.get(target, ()):
            if column in frame.columns and column not in baseline_columns:
                baseline_columns.append(column)
        pooled, folds = walk_forward(frame, position, target, outcome_type, baseline_columns, references)
        week_rows.extend({"position": position, "target": target, **fold} for fold in folds)
        final = fit_procedure(frame, target, outcome_type, baseline_columns)
        if final is None:
            summary_rows.append({"position": position, "target": target,
                                 "status": "insufficient_2026_training_data"})
            continue
        trace_rows.extend({"position": position, "target": target, **row} for row in final["trace"])
        metrics = {
            name: _metrics(pooled[["observed"]].to_numpy().ravel() if len(pooled) else [],
                           pooled[name].to_numpy() if len(pooled) else [])
            for name in ("contextual", "baseline_2026_model", "simple_baseline", "frozen_reference")
        }
        observed = pooled["observed"].to_numpy() if len(pooled) else np.array([])
        absolute = {
            name: np.abs(observed - pooled[name].to_numpy()) if len(pooled) else np.array([])
            for name in metrics
        }
        intervals = {
            name: _bootstrap_interval(absolute[name] - absolute["contextual"], seed=1)
            for name in ("baseline_2026_model", "simple_baseline", "frozen_reference")
        }
        coverage = (
            float(np.mean((observed >= pooled["lower"]) & (observed <= pooled["upper"])))
            if len(pooled) else None
        )
        eligible = bool(
            final["selected"] and metrics["contextual"]["n"] >= MIN_EVALUATION_ROWS
            and intervals["baseline_2026_model"][0] is not None
            and intervals["baseline_2026_model"][0] > 0
            and metrics["contextual"]["mae"] < metrics["simple_baseline"]["mae"]
        )
        evaluation = {
            "scheme": "expanding-window weekly walk-forward within 2026",
            "pooled_metrics": metrics, "mae_difference_ci95_vs_contextual": intervals,
            "interval_80_coverage": coverage, "folds": folds,
            "inference_eligible": eligible,
            "eligibility_rule": (
                "contextual blocks selected, at least 100 scored rows, MAE better than the "
                "2026-only baseline-feature model with a 95% interval above zero, and "
                "better than the simple 2026-only baseline (last-3 rolling mean, or the training-partition mean for touchdown and interception targets)"
            ),
            "residual_quantiles": {"q10": final["q10"], "q90": final["q90"],
                                   "basis": "inner chronological validation weeks of the final fit"},
            "limitations": [
                "Trained on a single partial 2026 season; samples are small and estimates are noisy.",
                "The procedure was designed after 2026 data had been viewed; walk-forward results are not an independent holdout.",
                "Features are retrospective reconstructions, not authenticated pregame inputs.",
                "Rows with any missing required input are rejected, never imputed or filled from earlier seasons.",
            ],
        }
        artifact_name = f"ctx__{position.lower()}__{target}__{final['family']}.joblib"
        artifact_path = model_dir / artifact_name
        joblib.dump(final["model"], artifact_path)
        contract = build_contract(
            position=position, target=target, outcome_type=outcome_type,
            model_family=final["family"], artifact_file=artifact_name,
            artifact_sha256=sha256_file(artifact_path),
            features=[_entry_for(name) for name in final["columns"]],
            training={
                "authorization_decision_id": assessment["decision_id"],
                "policy_id": POLICY_ID, "training_kind": TRAINING_KIND,
                "training_dataset_sha256": fingerprint,
                "training_seasons": [SERVING_SEASON],
                "training_weeks": f"{final['weeks'][0]}-{final['weeks'][-1]}",
                "evaluation_scheme": evaluation["scheme"],
                "evaluation_periods": [f"{SERVING_SEASON} weeks walk-forward"],
                "trained_at_utc": datetime.now(timezone.utc).isoformat(),
                "trainer_version": TRAINER_VERSION,
                "selected_blocks": [f"{g}:{w}" for g, w in final["selected"]],
                "hyperparameters": {"alpha": final["alpha"]},
                "rows": {"fit": final["rows"]},
                "season_restriction": "Coefficients, preprocessing, selection and inputs use 2026 only.",
            },
            evaluation=evaluation, frozen_reference=reference,
        )
        path, file_hash = write_contract(contract, model_dir)
        validate_contract(contract, artifact_path)
        contracts.append({
            "contract_id": contract["contract_id"], "path": str(path),
            "contract_file_sha256": file_hash, "position": position, "target": target,
            "features_consumed": len(final["columns"]),
            "contextual_features": [c for c in final["columns"] if c not in baseline_columns],
            "inference_eligible": eligible,
        })
        summary_rows.append({
            "position": position, "target": target, "status": "trained",
            "scored_rows": metrics["contextual"]["n"],
            "contextual_mae": metrics["contextual"]["mae"],
            "baseline_2026_model_mae": metrics["baseline_2026_model"]["mae"],
            "simple_baseline_mae": metrics["simple_baseline"]["mae"],
            "simple_baseline_kind": (
                "2026_rolling_mean_last_3" if BASELINE_FEATURE[target] else "2026_training_partition_mean"),
            "frozen_reference_mae": metrics["frozen_reference"]["mae"],
            "contextual_rmse": metrics["contextual"]["rmse"],
            "contextual_bias": metrics["contextual"]["mean_bias"],
            "mae_gain_vs_baseline_ci_low": intervals["baseline_2026_model"][0],
            "mae_gain_vs_baseline_ci_high": intervals["baseline_2026_model"][1],
            "interval_80_coverage": coverage,
            "selected_blocks": ";".join(f"{g}:{w}" for g, w in final["selected"]),
            "inference_eligible": eligible,
        })
        pooled.assign(position=position, target=target).to_csv(
            out_dir / f"predictions_{position.lower()}_{target}.csv", index=False)
    pd.DataFrame(summary_rows).to_csv(out_dir / "evaluation_summary.csv", index=False)
    pd.DataFrame(week_rows).to_csv(out_dir / "walk_forward_folds.csv", index=False)
    pd.DataFrame(trace_rows).to_csv(out_dir / "final_selection_trace.csv", index=False)
    summary = {
        "trainer_version": TRAINER_VERSION, "policy_id": POLICY_ID,
        "authorization_decision_id": assessment["decision_id"],
        "dataset_directory": str(dataset_directory), "dataset_fingerprint": fingerprint,
        "training_seasons": [SERVING_SEASON], "contracts": contracts,
        "models_trained": len(contracts),
        "models_inference_eligible": sum(c["inference_eligible"] for c in contracts),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "operational_prediction_authorized": False,
    }
    (out_dir / "run_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset")
    parser.add_argument("--parity")
    parser.add_argument("--targets", nargs="*")
    parser.add_argument("--print-owner-decision", action="store_true")
    arguments = parser.parse_args(argv)
    all_targets = [f"{p}:{t}" for p, items in POSITION_TARGETS.items() for t in items]
    if arguments.print_owner_decision:
        print(json.dumps(owner_decision_template(all_targets), indent=2))
        return 0
    if not arguments.dataset or not arguments.parity:
        parser.error("--dataset and --parity are required")
    try:
        summary = run_training(arguments.dataset, arguments.parity, targets=arguments.targets)
    except RetrospectiveTrainingDenied as exc:
        print(str(exc))
        return 2
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
