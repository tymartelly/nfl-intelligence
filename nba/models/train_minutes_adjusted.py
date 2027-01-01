import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import joblib

from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

ROOT = Path("data/nba/reports")
SOURCE = ROOT / "nba19_consolidated"

def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )

def fingerprint(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest().upper()

authorization = read_json(
    ROOT / "experimental_authorization.json"
)

assert authorization[
    "experimental_training_authorized_by_user"
] is True

assert authorization[
    "previous_season_data_allowed"
] is False

working = read_json(
    ROOT / "nba13_working_database.json"
)

protected = {
    str(p): fingerprint(p)
    for p in [
        Path("data/nfl_intelligence.duckdb"),
        Path("data/current/nfl_current.duckdb"),
        Path("data/nba/nba_current.duckdb"),
        Path(working["database"]),
        Path(working["protected_source"]),
    ]
}

assert protected[working["database"]] == (
    working["database_sha256"].upper()
)

assert protected[working["protected_source"]] == (
    working["protected_source_sha256"].upper()
)

data = pd.read_csv(
    SOURCE / "experimental_training_dataset.csv",
    dtype={"game_id": str},
)

data["game_date"] = pd.to_datetime(
    data["game_date"]
)

assert data["season"].eq("2026-27").all()
assert data["game_id"].str.startswith("00226").all()
assert data["actual_minutes"].gt(0).all()

assert not data.duplicated([
    "game_id", "player_id"
]).any()

train = data["partition"].eq("TRAIN")
selection = data["partition"].eq("SELECTION")
diagnostic = data["partition"].eq(
    "REUSED_HOLDOUT_DIAGNOSTIC"
)

assert (
    data.loc[train, "game_date"].max()
    < data.loc[selection, "game_date"].min()
)

assert (
    data.loc[selection, "game_date"].max()
    < data.loc[diagnostic, "game_date"].min()
)

previous = read_json(
    ROOT / "nba19_training_latest.json"
)

registry = read_json(
    Path(previous["output_directory"])
    / "model_registry.json"
)

features = registry["feature_columns"]

assert all(
    c.startswith("v2_")
    and not c.endswith("_id")
    for c in features
)

X = data[features].apply(
    pd.to_numeric, errors="raise"
)

assert not np.isinf(
    X.to_numpy(dtype=float)
).any()

stamp = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)

OUT = ROOT / "nba19_minutes_adjusted" / stamp
OUT.mkdir(parents=True, exist_ok=False)

# Pregame minutes estimate.
# Never use actual game minutes during inference.

minutes = data["v2_minutes_ewm"].clip(
    lower=0, upper=75
)

minutes_fallback = float(
    data.loc[train, "actual_minutes"].mean()
)

minutes = minutes.fillna(minutes_fallback)

X = X.copy()
X["pregame_projected_minutes"] = minutes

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
    "gradient_boosting":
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

stats = {
    "pts": "points",
    "ast": "assists",
    "reb": "rebounds",
    "fg3m": "three_pointers_made",
    "stl": "steals",
    "blk": "blocks",
}

# Grouped feature experiments.

rotation = [
    c for c in features
    if c.startswith("v2_rotation_")
    or c.startswith("v2_minutes_")
    or "starter_frequency" in c
]

environment = [
    c for c in features
    if c.startswith((
        "v2_team_",
        "v2_opp_",
        "v2_dvp_",
        "v2_competitive_",
        "v2_expected_",
    ))
    or "rating" in c
    or "margin" in c
]

player = [
    c for c in features
    if c not in environment
    and not c.startswith("v2_teammate_")
]

groups = {
    "player_rotation": sorted(set(
        player + rotation
    )),
    "player_matchup": sorted(set(
        player + rotation + environment
    )),
    "all_features": features,
}

groups = {
    name: list(dict.fromkeys(
        columns + ["pregame_projected_minutes"]
    ))
    for name, columns in groups.items()
}

def mae(actual, predicted):
    return float(np.mean(
        np.abs(
            np.asarray(actual)
            - np.asarray(predicted)
        )
    ))

results = []
winners = {}
artifacts = {}
selection_residuals = {}

output = data.loc[diagnostic, [
    "season", "game_id", "player_id",
    "team_id", "game_date",
]].copy()

output["projected_minutes"] = (
    minutes[diagnostic].to_numpy()
)

for target, stat in stats.items():

    print(
        "\nEVALUATING:", target.upper(),
        flush=True,
    )

    y = data[f"actual_{target}"]

    # Actual minutes are used only to construct
    # the historical training label.
    rate = y / data["actual_minutes"]

    baseline_column = f"v2_{stat}_mean"

    fallback = float(y[train].mean())

    baseline = data[
        baseline_column
    ].fillna(fallback).clip(lower=0)

    candidates = [{
        "method": "season_average",
        "group": "baseline",
        "mode": "direct",
        "selection_mae": mae(
            y[selection], baseline[selection]
        ),
        "columns": [],
        "selection_prediction":
            baseline[selection].to_numpy(),
    }]

    for group, columns in groups.items():

        columns = [
            c for c in columns
            if X.loc[train, c].notna().any()
            and X.loc[train, c].nunique(
                dropna=True
            ) > 1
        ]

        for method, template in models.items():

            for mode in ["direct", "per_minute"]:

                estimator = clone(template)

                label = (
                    rate if mode == "per_minute"
                    else y
                )

                estimator.fit(
                    X.loc[train, columns],
                    label[train],
                )

                pred = estimator.predict(
                    X.loc[selection, columns]
                )

                if mode == "per_minute":
                    pred *= minutes[
                        selection
                    ].to_numpy()

                pred = np.maximum(pred, 0)

                assert np.isfinite(pred).all()

                candidates.append({
                    "method": method,
                    "group": group,
                    "mode": mode,
                    "selection_mae": mae(
                        y[selection], pred
                    ),
                    "columns": columns,
                    "selection_prediction": pred,
                })

    for candidate in candidates:

        results.append({
            "target": target,
            "method": candidate["method"],
            "feature_group": candidate["group"],
            "prediction_mode": candidate["mode"],
            "feature_count": len(
                candidate["columns"]
            ),
            "selection_mae":
                candidate["selection_mae"],
        })

    # Select using the selection window only.
    winner = min(
        candidates,
        key=lambda c: c["selection_mae"],
    )

    selection_residuals[target] = (
        y[selection].to_numpy()
        - winner["selection_prediction"]
    )

    fit = train | selection

    if winner["method"] == "season_average":

        fallback = float(y[fit].mean())

        prediction = data.loc[
            diagnostic, baseline_column
        ].fillna(fallback).to_numpy()

        artifacts[target] = {
            "type": "baseline",
            "column": baseline_column,
            "fallback": fallback,
        }

    else:

        estimator = clone(
            models[winner["method"]]
        )

        columns = winner["columns"]

        label = (
            rate
            if winner["mode"] == "per_minute"
            else y
        )

        estimator.fit(
            X.loc[fit, columns],
            label[fit],
        )

        prediction = estimator.predict(
            X.loc[diagnostic, columns]
        )

        if winner["mode"] == "per_minute":

            prediction *= minutes[
                diagnostic
            ].to_numpy()

        path = OUT / f"{target}.joblib"

        joblib.dump(
            estimator, path, compress=3
        )

        artifacts[target] = {
            "type": "model",
            "path": str(path.resolve()),
            "sha256": fingerprint(path),
            "mode": winner["mode"],
            "feature_columns": columns,
        }

    prediction = np.maximum(prediction, 0)

    assert np.isfinite(prediction).all()

    output[f"projected_{target}"] = prediction
    output[f"actual_{target}"] = (
        y[diagnostic].to_numpy()
    )

    winners[target] = {
        "method": winner["method"],
        "feature_group": winner["group"],
        "prediction_mode": winner["mode"],
        "selection_mae": winner["selection_mae"],
        "diagnostic_mae": mae(
            y[diagnostic], prediction
        ),
    }

    print(
        json.dumps(winners[target], indent=2),
        flush=True,
    )

output["projected_pra"] = sum(
    output[f"projected_{t}"]
    for t in ["pts", "ast", "reb"]
)

output["actual_pra"] = sum(
    output[f"actual_{t}"]
    for t in ["pts", "ast", "reb"]
)

pd.DataFrame(results).to_csv(
    OUT / "model_comparisons.csv",
    index=False,
)

output.to_csv(
    OUT / "diagnostic_predictions.csv",
    index=False,
)

residual_path = OUT / "joint_residuals.csv"

pd.DataFrame(selection_residuals).to_csv(
    residual_path,
    index=False,
)

# Compare against identical V1 and V2 records.

v1_paths = list(
    (ROOT / "unified_projection").rglob(
        "unified_holdout_projections.csv"
    )
)

assert len(v1_paths) == 1

v1 = pd.read_csv(
    v1_paths[0],
    dtype={"game_id": str},
)

v2 = pd.read_csv(
    Path(previous["output_directory"])
    / "diagnostic_predictions.csv",
    dtype={"game_id": str},
)

keys = ["game_id", "player_id"]
comparison = []

for target in list(stats) + ["pra"]:

    possible = [
        f"projected_{target}",
        f"projection_{target}",
        f"predicted_{target}",
        f"{target}_projection",
        f"{target}_projected",
        f"{target}_prediction",
        f"prediction_{target}",
    ]

    c1 = next(
        c for c in possible if c in v1
    )

    column = f"projected_{target}"

    joined = output[
        keys + [column, f"actual_{target}"]
    ].rename(
        columns={column: "challenger"}
    ).merge(
        v1[keys + [c1]].rename(
            columns={c1: "v1"}
        ),
        on=keys,
        validate="one_to_one",
    ).merge(
        v2[keys + [column]].rename(
            columns={column: "v2"}
        ),
        on=keys,
        validate="one_to_one",
    ).dropna()

    assert len(joined) == int(diagnostic.sum())

    actual = joined[f"actual_{target}"]

    scores = {
        version: mae(actual, joined[version])
        for version in [
            "v1", "v2", "challenger"
        ]
    }

    comparison.append({
        "target": target,
        "records": len(joined),
        **scores,
        "diagnostic_winner": min(
            scores, key=scores.get
        ),
    })

comparison = pd.DataFrame(comparison)

comparison.to_csv(
    OUT / "three_version_comparison.csv",
    index=False,
)

for path, expected in protected.items():
    assert fingerprint(path) == expected

summary = {
    "status": "MINUTES_ADJUSTED_EXPERIMENT_COMPLETE",
    "season": "2026-27",
    "output_directory": str(OUT.resolve()),
    "model_comparisons": len(results),
    "feature_groups_tested": len(groups),
    "selected_methods": winners,
    "minutes_adjusted_targets": [
        target for target, winner in winners.items()
        if winner["prediction_mode"] == "per_minute"
    ],
    "artifacts": artifacts,
    "residual_library_sha256":
        fingerprint(residual_path),
    "diagnostic_wins": comparison[
        "diagnostic_winner"
    ].value_counts().to_dict(),
    "independent_evaluation": False,
    "strict_training_approved": False,
    "live_engine_changed": False,
    "protected_databases_unchanged": True,
}

(OUT / "report.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8",
)

(ROOT / "nba19_minutes_adjusted_latest.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8",
)

print("\n===== THREE VERSION COMPARISON =====")
print(comparison.round(5).to_string(index=False))

print("\n===== EXPERIMENT RESULTS =====")
print(json.dumps(summary, indent=2))

