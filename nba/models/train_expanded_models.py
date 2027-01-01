import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, ElasticNet
from sklearn.ensemble import (
    RandomForestRegressor,
    HistGradientBoostingRegressor,
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    brier_score_loss,
)

ROOT = Path("data/nba/reports")
SOURCE = ROOT / "nba19_consolidated"
SEASON = "2026-27"

STAMP = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)

OUT = ROOT / "nba19_experimental_training" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

COMPONENTS = [
    "pts", "ast", "reb", "fg3m", "stl", "blk"
]

TARGETS = ["minutes"] + COMPONENTS

STAT_NAMES = {
    "pts": "points",
    "ast": "assists",
    "reb": "rebounds",
    "fg3m": "three_pointers_made",
    "stl": "steals",
    "blk": "blocks",
}

def fingerprint(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest().upper()

def read_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8-sig")
    )

def save_json(path, value):
    Path(path).write_text(
        json.dumps(value, indent=2),
        encoding="utf-8",
    )

authorization = read_json(
    ROOT / "experimental_authorization.json"
)

assert authorization[
    "experimental_training_authorized_by_user"
] is True

assert authorization[
    "previous_season_data_allowed"
] is False

assert authorization[
    "strict_training_approved"
] is False

report = read_json(SOURCE / "report.json")

assert report["season"] == SEASON
assert report["chronological_date_violations"] == 0
assert report["injury_features_in_training"] is False

protected = {}

for path in [
    Path("data/nfl_intelligence.duckdb"),
    Path("data/current/nfl_current.duckdb"),
    Path("data/nba/nba_current.duckdb"),
]:

    assert path.exists()
    protected[str(path)] = fingerprint(path)

working = read_json(
    ROOT / "nba13_working_database.json"
)

database = Path(working["database"])

assert fingerprint(database) == (
    working["database_sha256"].upper()
)

protected[str(database)] = fingerprint(database)

foundation = Path(working["protected_source"])

assert fingerprint(foundation) == (
    working["protected_source_sha256"].upper()
)

protected[str(foundation)] = fingerprint(foundation)

dataset_path = (
    SOURCE / "experimental_training_dataset.csv"
)

data = pd.read_csv(
    dataset_path,
    dtype={"game_id": str},
)

data["game_date"] = pd.to_datetime(
    data["game_date"]
).dt.normalize()

assert data["season"].eq(SEASON).all()
assert data["game_id"].str.startswith("00226").all()

assert not data.duplicated([
    "game_id", "player_id"
]).any()

assert data["v2_prior_games"].ge(5).all()

registered = read_json(
    SOURCE / "feature_columns.json"
)

assert len(registered) == len(set(registered))

# Quarantine features whose paired-denominator
# calculations have not yet been verified.
excluded = {
    "v2_true_shooting",
    "v2_effective_fg",
    "v2_starter_frequency",
    "v2_rebound_chance_conversion",
    "v2_assists_per_pass",
}

# Exclude earlier rolling rate calculations until
# missing numerator/denominator pairing is audited.
excluded.update(
    c for c in registered
    if "_ewm_per_" in c
    and not c.startswith("v2_rotation_")
)

features = [
    c for c in registered
    if c not in excluded
]

assert all(c.startswith("v2_") for c in features)
assert not any(c.endswith("_id") for c in features)
assert not any("actual_" in c for c in features)

X = data[features].apply(
    pd.to_numeric, errors="raise"
)

assert not np.isinf(
    X.to_numpy(dtype=float)
).any()

train = data["partition"].eq("TRAIN")
selection = data["partition"].eq("SELECTION")
diagnostic = data["partition"].eq(
    "REUSED_HOLDOUT_DIAGNOSTIC"
)

assert train.sum() > 0
assert selection.sum() > 0
assert diagnostic.sum() > 0

assert (
    data.loc[train, "game_date"].max()
    < data.loc[selection, "game_date"].min()
)

assert (
    data.loc[selection, "game_date"].max()
    < data.loc[diagnostic, "game_date"].min()
)

# Feature screening uses the training partition only.
features = [
    c for c in features
    if X.loc[train, c].notna().any()
    and X.loc[train, c].nunique(dropna=True) > 1
]

X = X[features]

models = {
    "ridge": make_pipeline(
        SimpleImputer(
            strategy="median",
            add_indicator=True,
            keep_empty_features=True,
        ),
        StandardScaler(),
        Ridge(alpha=20),
    ),
    "elastic_net": make_pipeline(
        SimpleImputer(
            strategy="median",
            add_indicator=True,
            keep_empty_features=True,
        ),
        StandardScaler(),
        ElasticNet(
            alpha=0.05,
            l1_ratio=0.3,
            max_iter=10000,
        ),
    ),
    "random_forest": make_pipeline(
        SimpleImputer(
            strategy="median",
            add_indicator=True,
            keep_empty_features=True,
        ),
        RandomForestRegressor(
            n_estimators=100,
            max_depth=9,
            min_samples_leaf=20,
            n_jobs=-1,
            random_state=42,
        ),
    ),
    "hist_gradient_boosting":
        HistGradientBoostingRegressor(
            max_iter=100,
            learning_rate=0.05,
            max_leaf_nodes=15,
            min_samples_leaf=30,
            l2_regularization=5,
            early_stopping=False,
            random_state=42,
        ),
}

def clip_prediction(values, target):

    values = np.maximum(
        np.asarray(values, dtype=float), 0
    )

    if target == "minutes":
        values = np.minimum(values, 75)

    assert np.isfinite(values).all()

    return values

def baseline_columns(target):

    if target == "minutes":
        return [
            "v2_minutes_mean",
            "v2_minutes_last5",
            "v2_minutes_ewm",
        ]

    stat = STAT_NAMES[target]

    return [f"v2_{stat}_mean"]

def baseline_predict(column, mask, fallback):

    values = pd.to_numeric(
        data.loc[mask, column],
        errors="coerce",
    ).fillna(fallback)

    return values.to_numpy(dtype=float)

def metrics(actual, prediction):

    actual = np.asarray(actual, dtype=float)
    prediction = np.asarray(prediction, dtype=float)

    return {
        "mae": float(
            mean_absolute_error(actual, prediction)
        ),
        "rmse": float(
            np.sqrt(mean_squared_error(
                actual, prediction
            ))
        ),
        "bias": float(
            np.mean(prediction - actual)
        ),
        "observations": len(actual),
    }

selection_rows = []
diagnostic_rows = []
winners = {}
artifacts = {}
selection_predictions = {}
diagnostic_predictions = {}
diagnostic_baselines = {}

print("Training records:", int(train.sum()))
print("Selection records:", int(selection.sum()))
print("Diagnostic records:", int(diagnostic.sum()))
print("Experimental features:", len(features))

for target in TARGETS:

    print(
        "\nTRAINING:", target.upper(),
        flush=True,
    )

    y = pd.to_numeric(
        data[f"actual_{target}"],
        errors="raise",
    )

    assert y.notna().all()
    assert y.ge(0).all()

    fallback = float(y[train].mean())

    scores = {}
    predictions = {}

    for column in baseline_columns(target):

        if column not in features:
            continue

        name = f"baseline:{column}"

        pred = clip_prediction(
            baseline_predict(
                column, selection, fallback
            ),
            target,
        )

        result = metrics(y[selection], pred)

        scores[name] = result["mae"]
        predictions[name] = pred

        selection_rows.append({
            "target": target,
            "method": name,
            **result,
        })

    baseline_methods = [
        name for name in scores
        if name.startswith("baseline:")
    ]

    assert baseline_methods, (
        f"No valid baseline for {target}"
    )

    best_baseline = min(
        baseline_methods,
        key=scores.get,
    )

    for name, template in models.items():

        estimator = clone(template)

        estimator.fit(
            X.loc[train],
            y[train],
        )

        pred = clip_prediction(
            estimator.predict(
                X.loc[selection]
            ),
            target,
        )

        result = metrics(y[selection], pred)

        scores[name] = result["mae"]
        predictions[name] = pred

        selection_rows.append({
            "target": target,
            "method": name,
            **result,
        })

        print(
            name,
            "MAE:",
            round(result["mae"], 5),
            flush=True,
        )

    winner = min(scores, key=scores.get)

    selection_predictions[target] = (
        predictions[winner]
    )

    winners[target] = {
        "method": winner,
        "selection_mae": scores[winner],
        "baseline": best_baseline,
        "baseline_selection_mae":
            scores[best_baseline],
    }

    # Preserve the selected estimator configuration.
    # Refit on training + selection only.
    fit_mask = train | selection

    fallback = float(y[fit_mask].mean())

    if winner.startswith("baseline:"):

        column = winner.split(":", 1)[1]

        pred = baseline_predict(
            column, diagnostic, fallback
        )

        artifacts[target] = {
            "type": "baseline",
            "column": column,
            "fallback": fallback,
        }

    else:

        estimator = clone(models[winner])

        estimator.fit(
            X.loc[fit_mask],
            y[fit_mask],
        )

        pred = estimator.predict(
            X.loc[diagnostic]
        )

        path = OUT / f"{target}.joblib"

        joblib.dump(
            estimator, path, compress=3
        )

        artifacts[target] = {
            "type": "model",
            "method": winner,
            "path": str(path.resolve()),
            "sha256": fingerprint(path),
        }

    pred = clip_prediction(pred, target)

    diagnostic_predictions[target] = pred

    baseline = clip_prediction(
        baseline_predict(
            best_baseline.split(":", 1)[1],
            diagnostic,
            fallback,
        ),
        target,
    )

    diagnostic_baselines[target] = baseline

    result = metrics(y[diagnostic], pred)
    base_result = metrics(y[diagnostic], baseline)

    diagnostic_rows.append({
        "target": target,
        "method": winner,
        **result,
        "baseline_mae": base_result["mae"],
        "improvement_pct": 100 * (
            base_result["mae"] - result["mae"]
        ) / max(base_result["mae"], 1e-12),
    })

    print(
        "WINNER:", winner,
        "| Selection MAE:",
        round(scores[winner], 5),
        flush=True,
    )

# Joint residual library.
# Selection residuals are research calibration data,
# not independent probability validation.
residuals = np.column_stack([
    data.loc[
        selection, f"actual_{target}"
    ].to_numpy(dtype=float)
    - selection_predictions[target]
    for target in COMPONENTS
])

assert np.isfinite(residuals).all()
assert len(residuals) >= 500

residual_path = OUT / "joint_residuals.csv"

pd.DataFrame(
    residuals,
    columns=COMPONENTS,
).to_csv(residual_path, index=False)

diagnostic_data = data.loc[
    diagnostic
].reset_index(drop=True)

output = diagnostic_data[[
    "season",
    "game_id",
    "player_id",
    "team_id",
    "game_date",
]].copy()

output["projected_minutes"] = (
    diagnostic_predictions["minutes"]
)

for target in COMPONENTS:

    output[f"projected_{target}"] = (
        diagnostic_predictions[target]
    )

    output[f"actual_{target}"] = (
        diagnostic_data[f"actual_{target}"]
    )

output["projected_pra"] = sum(
    output[f"projected_{target}"]
    for target in ["pts", "ast", "reb"]
)

output["actual_pra"] = (
    diagnostic_data["actual_pra"]
)

rng = np.random.default_rng(42)
simulations = 10000

print("\nRunning joint simulations...", flush=True)

simulation_rows = []

for i in range(len(output)):

    means = np.array([
        diagnostic_predictions[target][i]
        for target in COMPONENTS
    ])

    indices = rng.integers(
        0, len(residuals), size=simulations
    )

    draws = np.maximum(
        np.rint(means + residuals[indices]),
        0,
    ).astype(int)

    # Three-point makes cannot imply more
    # points than total simulated points.
    draws[:, 3] = np.minimum(
        draws[:, 3], draws[:, 0] // 3
    )

    categories = {
        target: draws[:, j]
        for j, target in enumerate(COMPONENTS)
    }

    categories["pra"] = (
        draws[:, 0]
        + draws[:, 1]
        + draws[:, 2]
    )

    qualifying = (
        draws[:, [0, 1, 2, 4, 5]] >= 10
    ).sum(axis=1)

    categories["dd"] = (
        qualifying >= 2
    ).astype(int)

    categories["td"] = (
        qualifying >= 3
    ).astype(int)

    assert np.all(
        categories["td"] <= categories["dd"]
    )

    for target, values in categories.items():

        q10, q25, q50, q75, q90 = (
            np.quantile(
                values,
                [0.10, 0.25, 0.50, 0.75, 0.90],
            )
        )

        simulation_rows.append({
            "game_id": output.at[i, "game_id"],
            "player_id": int(
                output.at[i, "player_id"]
            ),
            "target": target,
            "simulation_mean": float(
                values.mean()
            ),
            "p10": float(q10),
            "p25": float(q25),
            "p50": float(q50),
            "p75": float(q75),
            "p90": float(q90),
            "actual": float(
                diagnostic_data.at[
                    i, f"actual_{target}"
                ]
            ),
            "simulations": simulations,
        })

simulation_frame = pd.DataFrame(
    simulation_rows
)

assert len(simulation_frame) == len(output) * 9

for target in ["dd", "td"]:

    rows = simulation_frame[
        simulation_frame["target"].eq(target)
    ]

    diagnostic_rows.append({
        "target": target,
        "method": "joint_residual_simulation",
        "brier_score": float(
            brier_score_loss(
                rows["actual"],
                rows["simulation_mean"],
            )
        ),
        "positive_events": int(
            rows["actual"].sum()
        ),
        "observations": len(rows),
    })

pra_baseline = sum(
    diagnostic_baselines[t]
    for t in ["pts", "ast", "reb"]
)

pra_result = metrics(
    output["actual_pra"],
    output["projected_pra"],
)

pra_base_result = metrics(
    output["actual_pra"],
    pra_baseline,
)

diagnostic_rows.append({
    "target": "pra",
    "method": "sum_of_selected_components",
    **pra_result,
    "baseline_mae": pra_base_result["mae"],
    "improvement_pct": 100 * (
        pra_base_result["mae"]
        - pra_result["mae"]
    ) / max(pra_base_result["mae"], 1e-12),
})

interval_rows = []

for target, rows in simulation_frame.groupby(
    "target"
):

    interval_rows.append({
        "target": target,
        "observations": len(rows),
        "interval_80_coverage": float(
            rows["actual"].between(
                rows["p10"], rows["p90"]
            ).mean()
        ),
        "interval_50_coverage": float(
            rows["actual"].between(
                rows["p25"], rows["p75"]
            ).mean()
        ),
        "mean_interval_80_width": float(
            (rows["p90"] - rows["p10"]).mean()
        ),
    })

selection_frame = pd.DataFrame(selection_rows)
diagnostic_frame = pd.DataFrame(diagnostic_rows)

selection_frame.to_csv(
    OUT / "model_selection.csv", index=False
)

diagnostic_frame.to_csv(
    OUT / "diagnostic_evaluation.csv", index=False
)

output.to_csv(
    OUT / "diagnostic_predictions.csv", index=False
)

simulation_frame.to_csv(
    OUT / "joint_quantile_predictions.csv",
    index=False,
)

pd.DataFrame(interval_rows).to_csv(
    OUT / "interval_evaluation.csv",
    index=False,
)

save_json(
    OUT / "feature_columns.json",
    features,
)

save_json(
    OUT / "model_registry.json",
    {
        "season": SEASON,
        "model_version":
            "nba-2026-27-experimental-v2",
        "feature_columns": features,
        "winners": winners,
        "artifacts": artifacts,
        "residual_library": {
            "path": str(residual_path.resolve()),
            "sha256": fingerprint(residual_path),
            "records": len(residuals),
        },
        "dataset_sha256":
            fingerprint(dataset_path),
        "strict_training_approved": False,
        "production_approved": False,
        "live_inference_enabled": False,
        "probabilities_calibrated": False,
    },
)

for path, expected in protected.items():

    assert fingerprint(path) == expected, (
        f"Protected database changed: {path}"
    )

summary = {
    "status": "NBA19_EXPERIMENTAL_MODELS_TRAINED",
    "season": SEASON,
    "model_version":
        "nba-2026-27-experimental-v2",
    "output_directory": str(OUT.resolve()),
    "registered_feature_candidates":
        len(registered),
    "features_used": len(features),
    "excluded_features":
        sorted(set(registered) - set(features)),
    "training_records": int(train.sum()),
    "selection_records": int(selection.sum()),
    "diagnostic_records": int(diagnostic.sum()),
    "model_comparisons": len(selection_frame),
    "selected_methods": winners,
    "saved_ml_models": sum(
        a["type"] == "model"
        for a in artifacts.values()
    ),
    "prediction_categories": 9,
    "minutes_model_completed": True,
    "joint_residual_records": len(residuals),
    "simulations_per_player": simulations,
    "quantile_prediction_records":
        len(simulation_frame),
    "independent_holdout_available": False,
    "historical_publication_verified": False,
    "historical_injury_training": False,
    "strict_training_approved": False,
    "probabilities_calibrated": False,
    "production_approved": False,
    "live_inference_enabled": False,
    "protected_databases_unchanged": True,
}

save_json(OUT / "report.json", summary)

save_json(
    ROOT / "nba19_training_latest.json",
    summary,
)

print("\n===== MODEL PERFORMANCE =====")

print(
    diagnostic_frame.round(5)
    .to_string(index=False)
)

print("\n===== INTERVAL PERFORMANCE =====")

print(
    pd.DataFrame(interval_rows)
    .round(5)
    .to_string(index=False)
)

print("\n===== NBA19 TRAINING RESULTS =====")

print(json.dumps(summary, indent=2))

