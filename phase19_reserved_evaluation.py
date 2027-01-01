from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import numpy as np
import pandas as pd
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
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    temp.replace(path)

def deny_network(*args, **kwargs):
    raise RuntimeError("Network access prohibited")

socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

print("=" * 75)
print("PHASE 18C / 19 - RESERVED HISTORICAL EVALUATION")
print("=" * 75)

review = load(
    "phase18_feature_eligibility_review.json"
)

development = load(
    "phase18_retrospective_model_development.json"
)

acceptance = load(
    "pre_phase18_final_structural_acceptance.json"
)

before = sha(DB)

assert before == development["database_sha256"]
assert before == review["database_sha256"]
assert before == acceptance["database_sha256"]

assert development["successful_experiments"] == 124
assert development["failed_experiments"] == 0
assert development["provisional_models_selected"] == 13
assert development["research_training_authorized"]

assert not development["reserved_evaluation_completed"]
assert not development[
    "reserved_outcomes_used_for_model_selection"
]

assert not Path(str(DB) + ".wal").exists()

for flag in (
    "prediction_authorized",
    "forecast_generation_authorized",
    "production_authorized",
):
    assert development[flag] is False

print("\n1. DATABASE AND AUTHORIZATION: PASS")

MODEL_DIR = Path(
    development["output_directory"]
)

assert MODEL_DIR.exists()

manifest = development["artifact_manifest"]

for name, item in manifest.items():
    assert sha(
        MODEL_DIR / name
    ) == item["sha256"], name

exports = {
    name.lower(): item
    for name, item in review[
        "verified_exports"
    ].items()
}

for name, item in exports.items():
    assert sha(item["path"]) == item["sha256"], name

print("Model artifacts verified:", len(manifest))
print("Source exports verified:", len(exports))

report_path = (
    ROOT / "phase19_reserved_evaluation.json"
)

assert not report_path.exists(), (
    "Reserved evaluation report already exists. "
    "Do not repeat evaluation for model tuning."
)

stamp = datetime.now(timezone.utc).strftime(
    "%Y%m%d_%H%M%S_%f"
)

OUT = (
    ROOT
    / "research_evaluations"
    / "2026_reserved"
    / stamp
)

OUT.mkdir(parents=True, exist_ok=False)

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

EXPECTED = {
    "QB": 69,
    "RB": 183,
    "WR": 261,
    "TE": 160,
}

COUNT_TARGETS = {
    "passing_tds",
    "rushing_tds",
    "receiving_tds",
    "receptions",
}

def evaluate(actual, predicted):

    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    assert len(actual) == len(predicted)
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
        "median_absolute_error": float(
            np.median(np.abs(errors))
        ),
        "actual_mean": float(np.mean(actual)),
        "predicted_mean": float(
            np.mean(predicted)
        ),
    }

def baseline_predict(
    name, target, frame, fallback
):

    columns = {
        "player_season_average":
            target + "_prior_season_mean",
        "last_3_average":
            target + "_prior_3_mean",
        "last_5_average":
            target + "_prior_5_mean",
        "last_8_average":
            target + "_prior_8_mean",
    }

    if name == "position_average":

        return np.full(
            len(frame), fallback, dtype=float
        )

    assert name in columns

    return frame[
        columns[name]
    ].fillna(fallback).to_numpy(dtype=float)

datasets = {}
games = set()

print("\n2. RESERVED DATASET VERIFICATION")

for position, expected in EXPECTED.items():

    features = pd.read_csv(
        exports[
            position.lower()
            + "_independent_features.csv"
        ]["path"],
        dtype={
            "player_id": str,
            "game_id": str,
        },
        low_memory=False,
    )

    labels = pd.read_csv(
        exports[
            position.lower()
            + "_independent_labels.csv"
        ]["path"],
        dtype={
            "player_id": str,
            "game_id": str,
        },
        low_memory=False,
    )

    assert not features.duplicated(KEYS).any()
    assert not labels.duplicated(KEYS).any()

    reserved = labels.loc[
        labels["week"].between(13, 14)
    ].copy()

    feature_names = review[
        "positions"
    ][position]["feature_names"]

    combined = features[
        KEYS + feature_names
    ].merge(
        reserved,
        on=KEYS,
        validate="one_to_one",
    )

    assert len(combined) == expected
    assert combined["season"].eq(2026).all()
    assert combined["week"].between(13, 14).all()

    earlier_games = set(
        labels.loc[
            labels["week"].between(1, 12),
            "game_id",
        ]
    )

    assert not earlier_games.intersection(
        combined["game_id"]
    )

    datasets[position] = combined

    games.update(
        combined["game_id"].unique()
    )

    print(
        position,
        "| reserved records:", len(combined),
        "| games:", combined["game_id"].nunique(),
    )

assert sum(
    len(x) for x in datasets.values()
) == 673

assert len(games) == 29

print("\n3. FROZEN MODEL EVALUATION")

results = []
prediction_frames = []

for selection in development["selected_models"]:

    position = selection["position"]
    target = selection["target"]
    name = selection["selected_model"]

    frame = datasets[position]

    feature_names = selection["feature_names"]

    X = frame[
        feature_names
    ].astype(float)

    actual = frame[
        "label_" + target
    ].to_numpy(dtype=float)

    fallback = selection[
        "development_position_average"
    ]

    if selection[
        "selected_category"
    ] == "fitted_model":

        artifact_name = selection["artifact"]

        assert artifact_name in manifest

        artifact_path = MODEL_DIR / artifact_name

        assert sha(artifact_path) == manifest[
            artifact_name
        ]["sha256"]

        # Load only our own verified local artifacts.

        artifact = joblib.load(artifact_path)

        assert artifact["research_only"]
        assert not artifact["production_authorized"]
        assert not artifact["pregame_eligible"]
        assert artifact["position"] == position
        assert artifact["target"] == target

        assert artifact[
            "feature_names"
        ] == feature_names

        predicted = artifact[
            "model"
        ].predict(X)

    else:

        predicted = baseline_predict(
            name,
            target,
            frame,
            fallback,
        )

    benchmark = baseline_predict(
        selection["best_baseline"],
        target,
        frame,
        fallback,
    )

    position_average = np.full(
        len(frame),
        fallback,
        dtype=float,
    )

    if target in COUNT_TARGETS:

        predicted = np.maximum(predicted, 0)
        benchmark = np.maximum(benchmark, 0)

    metrics = evaluate(actual, predicted)

    benchmark_metrics = evaluate(
        actual, benchmark
    )

    position_metrics = evaluate(
        actual, position_average
    )

    baseline_mae = benchmark_metrics["mae"]

    improvement = (
        100 * (
            baseline_mae - metrics["mae"]
        ) / baseline_mae
        if baseline_mae > 0
        else None
    )

    validation_mae = selection["validation_mae"]

    change = (
        100 * (
            metrics["mae"] - validation_mae
        ) / validation_mae
        if validation_mae > 0
        else None
    )

    weekly = {}

    for week in (13, 14):

        mask = frame["week"].eq(
            week
        ).to_numpy()

        if mask.any():

            weekly[str(week)] = evaluate(
                actual[mask],
                predicted[mask],
            )

    record = {
        "position": position,
        "target": target,
        "selected_model": name,
        "selected_category":
            selection["selected_category"],
        "validation_mae": validation_mae,
        "reserved_mae": metrics["mae"],
        "reserved_rmse": metrics["rmse"],
        "reserved_bias": metrics["bias"],
        "reserved_records": metrics["records"],
        "reserved_games": int(
            frame["game_id"].nunique()
        ),
        "reserved_players": int(
            frame["player_id"].nunique()
        ),
        "reserved_metrics": metrics,
        "validation_to_reserved_mae_change_pct":
            change,
        "frozen_best_baseline":
            selection["best_baseline"],
        "frozen_best_baseline_metrics":
            benchmark_metrics,
        "position_average_metrics":
            position_metrics,
        "improvement_over_frozen_baseline_pct":
            improvement,
        "weekly_metrics": weekly,
        "research_only": True,
        "pregame_eligible": False,
        "production_authorized": False,
    }

    results.append(record)

    rows = frame[
        KEYS + ["week"]
    ].copy()

    rows["position"] = position
    rows["target"] = target
    rows["selected_model"] = name
    rows["actual"] = actual
    rows["retrospective_estimate"] = predicted
    rows["frozen_baseline_estimate"] = benchmark
    rows["residual"] = actual - predicted
    rows["research_only"] = True
    rows["pregame_eligible"] = False

    prediction_frames.append(rows)

    print(
        position,
        "|", target,
        "|", name,
        "| validation MAE:",
        round(validation_mae, 4),
        "| reserved MAE:",
        round(metrics["mae"], 4),
        "| baseline MAE:",
        round(baseline_mae, 4),
        "| improvement:",
        None if improvement is None
        else round(improvement, 2),
    )

assert len(results) == 13

predictions = pd.concat(
    prediction_frames,
    ignore_index=True,
)

assert len(predictions) == 2202

assert not predictions.duplicated(
    KEYS + ["position", "target"]
).any()

print("\n4. CONSOLIDATED RESULTS")

fitted = [
    r for r in results
    if r["selected_category"] == "fitted_model"
]

assert len(fitted) == 2

fitted_improved = sum(
    r["improvement_over_frozen_baseline_pct"]
    is not None
    and r["improvement_over_frozen_baseline_pct"] > 0
    for r in fitted
)

print(
    "Fitted models beating frozen baseline:",
    fitted_improved,
    "/",
    len(fitted),
)

for item in fitted:

    print(
        item["position"],
        item["target"],
        "| improvement:",
        item[
            "improvement_over_frozen_baseline_pct"
        ],
    )

metrics_path = OUT / "reserved_metrics.csv"

pd.DataFrame([
    {
        key: value
        for key, value in row.items()
        if not isinstance(value, dict)
    }
    for row in results
]).to_csv(metrics_path, index=False)

predictions_path = (
    OUT / "reserved_retrospective_estimates.csv"
)

predictions.to_csv(
    predictions_path,
    index=False,
)

details_path = OUT / "reserved_evaluation_details.json"

save_json(details_path, results)

print("\n5. FINAL INTEGRITY VERIFICATION")

assert sha(DB) == before
assert not Path(str(DB) + ".wal").exists()

for name, item in manifest.items():

    assert sha(
        MODEL_DIR / name
    ) == item["sha256"]

for item in exports.values():

    assert sha(
        item["path"]
    ) == item["sha256"]

result = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "database_sha256": before,
    "database_unchanged": True,
    "source_exports_unchanged": True,
    "model_artifacts_unchanged": True,
    "model_development_report_sha256": sha(
        ROOT /
        "phase18_retrospective_model_development.json"
    ),
    "output_directory": str(OUT.resolve()),
    "reserved_weeks": [13, 14],
    "reserved_player_records": 673,
    "reserved_games": len(games),
    "target_level_estimates": len(predictions),
    "targets_evaluated": len(results),
    "fitted_models_evaluated": len(fitted),
    "fitted_models_beating_frozen_baseline":
        fitted_improved,
    "results": results,
    "exports": {
        path.name: {
            "sha256": sha(path),
            "size_bytes": path.stat().st_size,
        }
        for path in (
            metrics_path,
            predictions_path,
            details_path,
        )
    },
    "reserved_evaluation_completed": True,
    "models_retrained": False,
    "model_selection_changed": False,
    "retrospective_research_only": True,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "strict_temporal_validation_passed": False,
    "approved_pregame_features": 0,
    "probability_calibration_completed": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "upcoming_forecasts_generated": False,
}

save_json(report_path, result)

print("\n" + "=" * 75)
print("PHASE 18C / 19 - RESERVED EVALUATION: PASS")
print("=" * 75)
print("Targets evaluated:", len(results))
print("Reserved player records: 673")
print("Reserved games:", len(games))
print("Target-level estimates:", len(predictions))
print("Models retrained: False")
print("Model selection changed: False")
print("Database unchanged: True")
print("Model artifacts unchanged: True")
print("Source exports unchanged: True")
print("Strict pregame eligibility: False")
print("Upcoming forecasts generated: False")
print("Production authorized: False")
print("Evaluation artifacts:", OUT)
print("Report:", report_path)
