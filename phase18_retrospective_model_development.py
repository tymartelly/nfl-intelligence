from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket
import warnings
import os

os.environ["OMP_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "2"

import numpy as np
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import (
    Ridge,
    ElasticNet,
    PoissonRegressor,
)
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
)
from sklearn.exceptions import ConvergenceWarning

import joblib

ROOT = Path.cwd()
DB = ROOT / "data/nfl_intelligence.duckdb"

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

def load(name):
    return json.loads(
        (ROOT / name).read_text(
            encoding="utf-8-sig"
        )
    )

def save_json(path, data):
    path = Path(path)
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    temp.replace(path)

print("=" * 75)
print("PHASE 18B - RETROSPECTIVE MODEL DEVELOPMENT")
print("=" * 75)

review = load(
    "phase18_feature_eligibility_review.json"
)

acceptance = load(
    "pre_phase18_final_structural_acceptance.json"
)

reconstruction = load(
    "pre_phase18_independent_reconstruction.json"
)

before = sha(DB)

assert before == review["database_sha256"]
assert before == acceptance["database_sha256"]

assert review["feature_eligibility_review_completed"]
assert review["total_reconstructed_features"] == 95
assert review["total_player_records"] == 4725

assert not Path(str(DB) + ".wal").exists()

assert sha(
    ROOT / "pre_phase18_independent_reconstruction.json"
) == review["reconstruction_report_sha256"]

for report in (review, acceptance):

    for flag in (
        "training_authorized",
        "prediction_authorized",
        "forecast_generation_authorized",
        "production_authorized",
    ):
        assert report[flag] is False

print("\n1. BASELINE PROTECTION: PASS")

# Prevent network access during this experiment.

def deny_network(*args, **kwargs):
    raise RuntimeError(
        "Network access prohibited in Phase 18B"
    )

socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

# This experiment uses verified CSV exports only.
# No database connection is required.

stamp = datetime.now(timezone.utc).strftime(
    "%Y%m%d_%H%M%S_%f"
)

OUT = (
    ROOT
    / "research_models"
    / "2026_retrospective"
    / stamp
)

OUT.mkdir(parents=True, exist_ok=False)

authorization = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "authorization_scope":
        "Limited retrospective research training",
    "user_authorization_statement":
        "I authorize limited retrospective research "
        "model training under the proposed 2026-only "
        "policy. Proceed with Phase 18B. Do not "
        "authorize upcoming predictions, production "
        "forecasting, external downloads or live "
        "database modifications.",
    "season": 2026,
    "research_training_authorized": True,
    "strict_pregame_training_authorized": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "external_downloads_authorized": False,
    "live_database_modifications_authorized": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "development_weeks": [5, 9],
    "validation_weeks": [10, 12],
    "reserved_weeks": [13, 14],
    "feature_review_sha256": sha(
        ROOT / "phase18_feature_eligibility_review.json"
    ),
}

save_json(
    OUT / "research_authorization.json",
    authorization,
)

print("Limited research authorization: RECORDED")

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

TARGETS = {
    "QB": [
        "passing_yards",
        "passing_tds",
        "rushing_yards",
    ],
    "RB": [
        "rushing_yards",
        "receiving_yards",
        "receptions",
        "rushing_tds",
    ],
    "WR": [
        "receiving_yards",
        "receptions",
        "receiving_tds",
    ],
    "TE": [
        "receiving_yards",
        "receptions",
        "receiving_tds",
    ],
}

COUNT_TARGETS = {
    "passing_tds",
    "rushing_tds",
    "receiving_tds",
    "receptions",
}

exports = {
    name.lower(): item
    for name, item in review[
        "verified_exports"
    ].items()
}

print("\n2. EXPORT INTEGRITY")

for name, item in exports.items():

    assert sha(
        item["path"]
    ) == item["sha256"]

    print(name, "| PASS")

def make_pipeline(model, scale=False):

    steps = [
        (
            "imputer",
            SimpleImputer(
                strategy="median",
                add_indicator=True,
            ),
        ),
    ]

    if scale:
        steps.append(
            ("scaler", StandardScaler())
        )

    steps.append(("model", model))

    return Pipeline(steps)

def build_models(target):

    models = {
        "ridge": make_pipeline(
            Ridge(alpha=10.0),
            scale=True,
        ),
        "elastic_net": make_pipeline(
            ElasticNet(
                alpha=0.1,
                l1_ratio=0.25,
                max_iter=20000,
                random_state=42,
            ),
            scale=True,
        ),
        "random_forest": make_pipeline(
            RandomForestRegressor(
                n_estimators=150,
                max_depth=5,
                min_samples_leaf=10,
                max_features=0.7,
                random_state=42,
                n_jobs=2,
            ),
        ),
        "gradient_boosting": make_pipeline(
            GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.03,
                max_depth=2,
                min_samples_leaf=10,
                loss="squared_error",
                random_state=42,
            ),
        ),
    }

    if target in COUNT_TARGETS:

        models["poisson"] = make_pipeline(
            PoissonRegressor(
                alpha=1.0,
                max_iter=2000,
            ),
            scale=True,
        )

    return models

def evaluate(actual, predicted):

    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    assert len(actual) == len(predicted)
    assert len(actual) > 0
    assert np.isfinite(actual).all()
    assert np.isfinite(predicted).all()

    errors = predicted - actual

    return {
        "records": len(actual),
        "mae": float(np.mean(np.abs(errors))),
        "rmse": float(
            np.sqrt(np.mean(errors ** 2))
        ),
        "bias": float(np.mean(errors)),
        "actual_mean": float(np.mean(actual)),
        "predicted_mean": float(
            np.mean(predicted)
        ),
    }

results = []
failures = []
selected = []
artifact_manifest = {}
position_summary = {}

print("\n3. MODEL DEVELOPMENT AND VALIDATION")

for position, targets in TARGETS.items():

    print("\n" + "=" * 65)
    print("POSITION:", position)
    print("=" * 65)

    feature_names = [
        item["feature_name"]
        for item in review["positions"][
            position
        ]["feature_review"]
        if item["review_status"]
        == "retrospective_review_candidate"
    ]

    assert len(feature_names) == (
        29 if position == "RB" else 22
    )

    feature_export = exports[
        position.lower()
        + "_independent_features.csv"
    ]

    label_export = exports[
        position.lower()
        + "_independent_labels.csv"
    ]

    features = pd.read_csv(
        feature_export["path"],
        dtype={
            "player_id": str,
            "game_id": str,
        },
        low_memory=False,
    )

    labels = pd.read_csv(
        label_export["path"],
        dtype={
            "player_id": str,
            "game_id": str,
        },
        low_memory=False,
    )

    assert features["season"].eq(2026).all()
    assert labels["season"].eq(2026).all()

    assert not features.duplicated(KEYS).any()
    assert not labels.duplicated(KEYS).any()

    label_names = [
        "label_" + target
        for target in targets
    ]

    # Exclude reserved outcomes before merging
    # model-development data.

    research_labels = labels.loc[
        labels["week"].between(5, 12),
        KEYS + ["week"] + label_names,
    ].copy()

    del labels

    combined = features[
        KEYS + feature_names
    ].merge(
        research_labels,
        on=KEYS,
        validate="one_to_one",
    )

    assert len(combined) == len(research_labels)

    development = combined.loc[
        combined["week"].between(5, 9)
    ].copy()

    validation = combined.loc[
        combined["week"].between(10, 12)
    ].copy()

    assert len(development) > 0
    assert len(validation) > 0

    assert not set(
        development["game_id"]
    ).intersection(
        validation["game_id"]
    )

    X_train = development[
        feature_names
    ].astype(float)

    X_val = validation[
        feature_names
    ].astype(float)

    assert not np.isinf(
        X_train.to_numpy()
    ).any()

    assert not np.isinf(
        X_val.to_numpy()
    ).any()

    position_summary[position] = {
        "features": len(feature_names),
        "development_records": len(development),
        "validation_records": len(validation),
        "targets": len(targets),
    }

    position_dir = OUT / position.lower()
    position_dir.mkdir()

    print("Features:", len(feature_names))
    print("Development records:", len(development))
    print("Validation records:", len(validation))

    for target in targets:

        print("\nTARGET:", target)

        label = "label_" + target

        y_train = pd.to_numeric(
            development[label],
            errors="raise",
        )

        y_val = pd.to_numeric(
            validation[label],
            errors="raise",
        )

        assert y_train.notna().all()
        assert y_val.notna().all()

        assert np.isfinite(
            y_train.to_numpy(dtype=float)
        ).all()

        assert np.isfinite(
            y_val.to_numpy(dtype=float)
        ).all()

        is_count = target in COUNT_TARGETS

        if is_count:

            assert (y_train >= 0).all()
            assert (y_val >= 0).all()

            assert np.equal(
                y_train,
                np.floor(y_train),
            ).all()

            assert np.equal(
                y_val,
                np.floor(y_val),
            ).all()

        target_dir = position_dir / target
        target_dir.mkdir()

        predictions = validation[
            KEYS + ["week"]
        ].copy()

        predictions["actual"] = y_val.to_numpy()

        target_results = []

        fallback = float(y_train.mean())

        baseline_features = {
            "position_average": None,
            "player_season_average":
                target + "_prior_season_mean",
            "last_3_average":
                target + "_prior_3_mean",
            "last_5_average":
                target + "_prior_5_mean",
            "last_8_average":
                target + "_prior_8_mean",
        }

        for name, column in baseline_features.items():

            if column is None:

                pred = np.full(
                    len(validation),
                    fallback,
                    dtype=float,
                )

                fallback_records = len(validation)

            else:

                assert column in feature_names

                values = X_val[column]

                fallback_records = int(
                    values.isna().sum()
                )

                pred = values.fillna(
                    fallback
                ).to_numpy(dtype=float)

            if is_count:
                pred = np.maximum(pred, 0)

            metrics = evaluate(y_val, pred)

            record = {
                "position": position,
                "target": target,
                "model": name,
                "category": "baseline",
                "fallback_records": fallback_records,
                **metrics,
            }

            target_results.append(record)
            predictions[name] = pred

            print(
                f"{name:24s} "
                f"MAE={metrics['mae']:.4f} "
                f"RMSE={metrics['rmse']:.4f}"
            )

        for name, model in build_models(
            target
        ).items():

            try:

                with warnings.catch_warnings():

                    warnings.simplefilter(
                        "error",
                        ConvergenceWarning,
                    )

                    model.fit(X_train, y_train)

                pred = model.predict(X_val)

                if is_count:
                    pred = np.maximum(pred, 0)

                metrics = evaluate(y_val, pred)

                artifact = (
                    target_dir / (name + ".joblib")
                )

                joblib.dump(
                    {
                        "model": model,
                        "feature_names": feature_names,
                        "position": position,
                        "target": target,
                        "nonnegative_output": is_count,
                        "research_only": True,
                        "production_authorized": False,
                        "pregame_eligible": False,
                    },
                    artifact,
                    compress=3,
                )

                artifact_manifest[
                    str(artifact.relative_to(OUT))
                ] = {
                    "sha256": sha(artifact),
                    "size_bytes":
                        artifact.stat().st_size,
                }

                record = {
                    "position": position,
                    "target": target,
                    "model": name,
                    "category": "fitted_model",
                    "artifact": str(
                        artifact.relative_to(OUT)
                    ),
                    **metrics,
                }

                target_results.append(record)
                predictions[name] = pred

                print(
                    f"{name:24s} "
                    f"MAE={metrics['mae']:.4f} "
                    f"RMSE={metrics['rmse']:.4f}"
                )

            except Exception as exc:

                failures.append({
                    "position": position,
                    "target": target,
                    "model": name,
                    "error": repr(exc),
                })

                print(name, "| FAILED:", repr(exc))

        best_baseline = min(
            [
                r for r in target_results
                if r["category"] == "baseline"
            ],
            key=lambda r: (
                r["mae"],
                r["rmse"],
                r["model"],
            ),
        )

        best_overall = min(
            target_results,
            key=lambda r: (
                r["mae"],
                r["rmse"],
                r["category"] != "baseline",
                r["model"],
            ),
        )

        baseline_mae = best_baseline["mae"]

        improvement = (
            100 * (
                baseline_mae - best_overall["mae"]
            ) / baseline_mae
            if baseline_mae > 0
            else None
        )

        selection = {
            "position": position,
            "target": target,
            "selected_model": best_overall["model"],
            "selected_category":
                best_overall["category"],
            "validation_mae": best_overall["mae"],
            "validation_rmse": best_overall["rmse"],
            "validation_bias": best_overall["bias"],
            "best_baseline": best_baseline["model"],
            "best_baseline_mae": baseline_mae,
            "improvement_over_baseline_pct":
                improvement,
            "development_position_average": fallback,
            "feature_names": feature_names,
            "selection_is_provisional": True,
            "reserved_evaluation_completed": False,
            "production_authorized": False,
        }

        if "artifact" in best_overall:

            selection["artifact"] = (
                best_overall["artifact"]
            )

        selected.append(selection)
        results.extend(target_results)

        pred_path = (
            target_dir
            / "retrospective_validation_results.csv"
        )

        predictions.to_csv(
            pred_path,
            index=False,
        )

        artifact_manifest[
            str(pred_path.relative_to(OUT))
        ] = {
            "sha256": sha(pred_path),
            "size_bytes": pred_path.stat().st_size,
            "records": len(predictions),
        }

        print("BEST BASELINE:", best_baseline["model"])
        print("SELECTED:", best_overall["model"])

        if improvement is not None:

            print(
                "Improvement over best baseline:",
                f"{improvement:.2f}%",
            )

print("\n4. CONSOLIDATED MODEL REVIEW")

assert len(selected) == 13

assert len(results) + len(failures) == 124

metrics_df = pd.DataFrame(results)

metrics_path = OUT / "validation_metrics.csv"

metrics_df.to_csv(
    metrics_path,
    index=False,
)

save_json(
    OUT / "provisional_model_selection.json",
    selected,
)

save_json(
    OUT / "failed_experiments.json",
    failures,
)

for path in (
    metrics_path,
    OUT / "provisional_model_selection.json",
    OUT / "failed_experiments.json",
    OUT / "research_authorization.json",
):

    artifact_manifest[
        str(path.relative_to(OUT))
    ] = {
        "sha256": sha(path),
        "size_bytes": path.stat().st_size,
    }

print("\nSELECTED MODELS")

for item in selected:

    print(
        item["position"],
        "|",
        item["target"],
        "|",
        item["selected_model"],
        "| MAE:",
        round(item["validation_mae"], 4),
        "| improvement:",
        item["improvement_over_baseline_pct"],
    )

print("\n5. FINAL INTEGRITY VERIFICATION")

assert sha(DB) == before

assert not Path(str(DB) + ".wal").exists()

for item in exports.values():

    assert sha(
        item["path"]
    ) == item["sha256"]

for name, item in artifact_manifest.items():

    assert sha(
        OUT / name
    ) == item["sha256"]

fitted = sum(
    item["category"] == "fitted_model"
    for item in results
)

baseline_count = sum(
    item["category"] == "baseline"
    for item in results
)

ml_selected = sum(
    item["selected_category"] == "fitted_model"
    for item in selected
)

result = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "database_sha256": before,
    "database_unchanged": True,
    "source_exports_unchanged": True,
    "output_directory": str(OUT.resolve()),
    "positions": position_summary,
    "targets": 13,
    "features_reviewed": 95,
    "planned_experiments": 124,
    "successful_experiments": len(results),
    "failed_experiments": len(failures),
    "baseline_experiments": baseline_count,
    "fitted_model_experiments": fitted,
    "provisional_models_selected": len(selected),
    "fitted_models_selected": ml_selected,
    "baseline_models_selected":
        len(selected) - ml_selected,
    "selected_models": selected,
    "failures": failures,
    "artifact_manifest": artifact_manifest,
    "research_training_authorized": True,
    "research_model_training_executed": fitted > 0,
    "retrospective_validation_completed": True,
    "all_planned_experiments_passed":
        len(failures) == 0,
    "reserved_evaluation_completed": False,
    "reserved_outcomes_used_for_model_selection": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "strict_temporal_validation_passed": False,
    "approved_pregame_features": 0,
    "strict_pregame_training_authorized": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "upcoming_forecasts_generated": False,
}

report = (
    ROOT / "phase18_retrospective_model_development.json"
)

save_json(report, result)

print("\n" + "=" * 75)

if failures:

    print("PHASE 18B: COMPLETED WITH EXPERIMENT FAILURES")

else:

    print("PHASE 18B: EXPERIMENT EXECUTION PASS")

print("=" * 75)

print("Positions:", len(position_summary))
print("Targets:", len(selected))
print("Planned experiments:", 124)
print("Successful experiments:", len(results))
print("Failed experiments:", len(failures))
print("Baseline experiments:", baseline_count)
print("Fitted model experiments:", fitted)
print("Fitted models selected:", ml_selected)
print("Baseline models selected:", 13 - ml_selected)
print("Database unchanged: True")
print("Source exports unchanged: True")
print("Reserved evaluation completed: False")
print("Strict pregame eligibility: False")
print("Upcoming forecasts generated: False")
print("Production authorized: False")
print("Research artifacts:", OUT)
print("Report:", report)
