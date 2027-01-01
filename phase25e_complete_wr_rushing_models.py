from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import duckdb
import joblib
import numpy as np
import pandas as pd

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge, PoissonRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data/nfl_intelligence.duckdb"


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "chronological_research" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

with duckdb.connect(str(DB), read_only=True) as con:
    context = con.execute(
        "SELECT season, game_id, player_id, "
        "team_normalized, model_position "
        "FROM central_feature_context "
        "WHERE model_position = 'WR'"
    ).fetchdf()
    stats = con.execute(
        "SELECT player_id, game_id, season, "
        "carries, rushing_yards "
        "FROM player_stats"
    ).fetchdf()
    rolling = con.execute(
        "SELECT season, game_id, player_id, team_normalized, "
        "last_3_carries_mean, last_3_rushing_yards_mean "
        "FROM player_features_rolling"
    ).fetchdf()

frame = context.merge(
    stats,
    on=["season", "game_id", "player_id"],
    how="inner",
    validate="one_to_one",
)
frame = frame.merge(
    rolling,
    on=["season", "game_id", "player_id", "team_normalized"],
    how="inner",
    validate="one_to_one",
)

if frame.duplicated([
    "season",
    "game_id",
    "player_id",
]).any():
    raise ValueError("Duplicate WR player-game records")

features = [
    "last_3_carries_mean",
    "last_3_rushing_yards_mean",
]

results = []
datasets = []

for target, source_column, count_target in (
    ("rushing_attempts", "carries", True),
    ("rushing_yards", "rushing_yards", False),
):
    target_frame = frame[
        [
            "season",
            "game_id",
            "player_id",
            "team_normalized",
            *features,
            source_column,
        ]
    ].copy()
    target_frame = target_frame.loc[
        target_frame["season"].between(2016, 2025)
    ].dropna(
        subset=[source_column]
    ).rename(
        columns={source_column: "target"}
    )

    target_frame = target_frame.sort_values(
        ["player_id", "season", "game_id"]
    ).reset_index(drop=True)
    target_frame["baseline_target_mean"] = (
        target_frame.groupby(
            "player_id",
            sort=False,
        )["target"]
        .shift(1)
        .groupby(
            target_frame["player_id"],
            sort=False,
        )
        .expanding(
            min_periods=1,
        )
        .mean()
        .reset_index(
            level=0,
            drop=True,
        )
        .reindex(target_frame.index)
    )

    development = target_frame[
        target_frame["season"].between(2016, 2022)
    ]
    validation = target_frame[
        target_frame["season"].between(2023, 2024)
    ]
    holdout = target_frame[
        target_frame["season"].eq(2025)
    ]
    if development.empty or holdout.empty:
        continue

    if count_target:
        model = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", PoissonRegressor(alpha=1.0, max_iter=1000)),
        ])
        model_family = "poisson_regression"
    else:
        model = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", Ridge(alpha=1.0)),
        ])
        model_family = "ridge_regression"

    model.fit(
        development[features],
        development["target"],
    )
    holdout_predictions = model.predict(
        holdout[features]
    )

    y_holdout = holdout["target"]
    baseline = holdout[
        "baseline_target_mean"
    ].fillna(
        y_holdout.mean()
    ).to_numpy()
    holdout_mae = mean_absolute_error(
        y_holdout,
        holdout_predictions,
    )
    holdout_rmse = float(
        mean_squared_error(
            y_holdout,
            holdout_predictions,
        ) ** 0.5
    )
    baseline_mae = mean_absolute_error(
        y_holdout,
        baseline,
    )

    dataset_id = (
        f"chronological__wr__{target}"
    )
    target_frame.to_csv(
        OUT / f"{dataset_id}_dataset.csv",
        index=False,
    )
    joblib.dump(
        model,
        OUT / f"{dataset_id}_{model_family}.joblib",
    )

    fingerprint = hashlib.sha256(
        pd.util.hash_pandas_object(
            target_frame,
            index=False,
        ).to_numpy().tobytes()
    ).hexdigest()

    results.append({
        "dataset_id": dataset_id,
        "validation_tier": "chronological_research",
        "position": "WR",
        "target": target,
        "source_column": source_column,
        "model_family": model_family,
        "feature_manifest": features,
        "dataset_fingerprint": fingerprint,
        "development_period": "2016-2022",
        "validation_period": "2023-2024",
        "final_holdout_period": "2025",
        "development_records": len(development),
        "validation_records": len(validation),
        "holdout_records": len(holdout),
        "baseline_validation_mae": None,
        "candidate_validation_mae": None,
        "holdout_mae": float(holdout_mae),
        "holdout_rmse": holdout_rmse,
        "holdout_mean_bias": float(
            np.mean(
                holdout_predictions
                - y_holdout.to_numpy()
            )
        ),
        "baseline_holdout_mae": float(baseline_mae),
        "interval_coverage_80pct_proxy": None,
        "mean_interval_width": None,
        "historical_authentication_status": "unresolved",
        "strict_point_in_time_eligible": False,
        "training_authorized": True,
        "prediction_authorized": False,
        "model_artifact_present": True,
    })
    datasets.append({
        "dataset_id": dataset_id,
        "validation_tier": "chronological_research",
        "position": "WR",
        "target": target,
        "source_column": source_column,
        "dataset_fingerprint": fingerprint,
        "record_count": len(target_frame),
        "unique_players":
            target_frame["player_id"].nunique(),
        "unique_games":
            target_frame["game_id"].nunique(),
        "missing_value_rate":
            float(
                target_frame[features].isna().sum().sum()
                / (
                    len(target_frame)
                    * len(features)
                )
            ),
        "development_records": len(development),
        "validation_records": len(validation),
        "holdout_records": len(holdout),
        "approved_feature_count": len(features),
    })

models = pd.DataFrame(results)
dataset_manifest = pd.DataFrame(datasets)

latest_model_dirs = sorted(
    (
        ROOT
        / "research_models"
        / "chronological_research"
    ).glob("*")
)
latest_model_dirs = [
    path for path in latest_model_dirs
    if path.is_dir()
    and (
        path
        / "chronological_model_results.csv"
    ).exists()
]
if not latest_model_dirs:
    raise RuntimeError("No prior chronological model registry")

previous_dir = latest_model_dirs[-1]
previous_models = pd.read_csv(
    previous_dir
    / "chronological_model_results.csv"
)
previous_datasets = pd.read_csv(
    previous_dir
    / "chronological_dataset_manifest.csv"
)

combined_models = pd.concat(
    [previous_models, models],
    ignore_index=True,
)
combined_datasets = pd.concat(
    [previous_datasets, dataset_manifest],
    ignore_index=True,
)
combined_models.to_csv(
    OUT / "chronological_model_results.csv",
    index=False,
)
combined_datasets.to_csv(
    OUT / "chronological_dataset_manifest.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "validation_tier":
        "chronological_research",
    "new_datasets":
        len(dataset_manifest),
    "new_models":
        len(models),
    "position_target_combinations":
        len(combined_datasets),
    "missing_position_targets":
        [],
    "production_database_modified":
        False,
    "output_directory":
        str(OUT),
}
(OUT / "phase25e_wr_rushing_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "new_models":
        len(models),
    "position_target_combinations":
        len(combined_datasets),
}, indent=2))
