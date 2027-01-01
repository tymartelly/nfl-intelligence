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

from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH,
)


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

POSITION_FEATURES = {
    "QB": [
        "last_3_attempts_mean",
        "last_3_completions_mean",
        "last_3_passing_yards_mean",
        "last_3_carries_mean",
        "last_3_rushing_yards_mean",
    ],
    "RB": [
        "last_3_carries_mean",
        "last_3_rushing_yards_mean",
        "last_3_targets_mean",
        "last_3_receptions_mean",
        "last_3_receiving_yards_mean",
    ],
    "WR": [
        "last_3_targets_mean",
        "last_3_receptions_mean",
        "last_3_receiving_yards_mean",
    ],
    "TE": [
        "last_3_targets_mean",
        "last_3_receptions_mean",
        "last_3_receiving_yards_mean",
    ],
}

POSITION_TARGETS = {
    "QB": [
        "passing_attempts",
        "passing_completions",
        "passing_yards",
        "passing_tds",
        "passing_interceptions",
        "rushing_attempts",
        "rushing_yards",
        "rushing_tds",
    ],
    "RB": [
        "rushing_attempts",
        "rushing_yards",
        "rushing_tds",
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
    ],
    "WR": [
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
    ],
    "TE": [
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
    ],
}

TARGET_SOURCE_COLUMNS = {
    "passing_attempts": "attempts",
    "passing_completions": "completions",
    "passing_yards": "passing_yards",
    "passing_tds": "passing_tds",
    "passing_interceptions": "passing_interceptions",
    "rushing_attempts": "carries",
    "rushing_yards": "rushing_yards",
    "rushing_tds": "rushing_tds",
    "targets": "targets",
    "receptions": "receptions",
    "receiving_yards": "receiving_yards",
    "receiving_tds": "receiving_tds",
}

COUNT_TARGETS = {
    "passing_attempts",
    "passing_completions",
    "passing_tds",
    "passing_interceptions",
    "rushing_attempts",
    "rushing_tds",
    "targets",
    "receptions",
    "receiving_tds",
}

BASELINE_FEATURE = {
    "passing_attempts": "last_3_attempts_mean",
    "passing_completions": "last_3_completions_mean",
    "passing_yards": "last_3_passing_yards_mean",
    "passing_tds": "last_3_passing_yards_mean",
    "passing_interceptions": "last_3_attempts_mean",
    "rushing_attempts": "last_3_carries_mean",
    "rushing_yards": "last_3_rushing_yards_mean",
    "rushing_tds": "last_3_rushing_yards_mean",
    "targets": "last_3_targets_mean",
    "receptions": "last_3_receptions_mean",
    "receiving_yards": "last_3_receiving_yards_mean",
    "receiving_tds": "last_3_receiving_yards_mean",
}


production_before = sha256(DB)

with duckdb.connect(str(DB), read_only=True) as con:
    context = con.execute(
        "SELECT season, game_id, player_id, "
        "team_normalized, model_position "
        "FROM central_feature_context"
    ).fetchdf()

    stats = con.execute(
        "SELECT player_id, game_id, season, "
        "attempts, completions, passing_yards, "
        "passing_tds, passing_interceptions, "
        "carries, rushing_yards, rushing_tds, "
        "targets, receptions, receiving_yards, "
        "receiving_tds "
        "FROM player_stats"
    ).fetchdf()

    rolling = con.execute(
        "SELECT * FROM player_features_rolling"
    ).fetchdf()

data = context.merge(
    stats,
    on=["season", "game_id", "player_id"],
    how="inner",
    validate="one_to_one",
)
data = data.merge(
    rolling,
    on=["season", "game_id", "player_id", "team_normalized"],
    how="inner",
    validate="one_to_one",
)

if data.duplicated([
    "season",
    "game_id",
    "player_id",
]).any():
    raise ValueError("Duplicate player-game records")

model_results = []
dataset_records = []

for position, targets in POSITION_TARGETS.items():
    position_frame = data.loc[
        data["model_position"].eq(position)
    ].copy()

    if position_frame.empty:
        continue

    features = POSITION_FEATURES[position]

    for target in targets:
        source_column = TARGET_SOURCE_COLUMNS[target]

        frame = position_frame[
            [
                "season",
                "game_id",
                "player_id",
                "team_normalized",
                *features,
            ]
            + [source_column]
        ].copy()

        frame = frame.loc[
            frame["season"].between(2016, 2025)
        ].copy()
        frame = frame.dropna(
            subset=[source_column]
        ).copy()

        if frame.empty:
            continue

        frame = frame.rename(
            columns={source_column: "target"}
        )

        frame = frame.sort_values(
            [
                "player_id",
                "season",
                "game_id",
            ]
        ).reset_index(drop=True)

        grouped_targets = (
            frame.groupby(
                "player_id",
                sort=False,
            )["target"]
        )
        prior_targets = grouped_targets.shift(1)
        frame["baseline_target_mean"] = (
            prior_targets.groupby(
                frame["player_id"],
                sort=False,
            ).expanding(
                min_periods=1,
            ).mean()
            .reset_index(
                level=0,
                drop=True,
            )
            .reindex(frame.index)
        )

        development = frame[
            frame["season"].between(2016, 2022)
        ].copy()
        validation = frame[
            frame["season"].between(2023, 2024)
        ].copy()
        holdout = frame[
            frame["season"].eq(2025)
        ].copy()

        if (
            development.empty
            or validation.empty
            or holdout.empty
        ):
            continue

        X_development = development[
            features
        ].copy()
        y_development = development[
            "target"
        ].copy()
        X_validation = validation[
            features
        ].copy()
        y_validation = validation[
            "target"
        ].copy()
        X_holdout = holdout[
            features
        ].copy()
        y_holdout = holdout[
            "target"
        ].copy()

        baseline_validation = validation[
            "baseline_target_mean"
        ].fillna(
            y_validation.mean()
        ).to_numpy()
        baseline_holdout = holdout[
            "baseline_target_mean"
        ].fillna(
            y_validation.mean()
        ).to_numpy()

        baseline_validation_mae = mean_absolute_error(
            y_validation,
            baseline_validation,
        )

        if target in COUNT_TARGETS:
            candidate = Pipeline([
                ("imputer", SimpleImputer(
                    strategy="median"
                )),
                ("model", PoissonRegressor(
                    alpha=1.0,
                    max_iter=1000,
                )),
            ])
        else:
            candidate = Pipeline([
                ("imputer", SimpleImputer(
                    strategy="median"
                )),
                ("model", Ridge(alpha=1.0)),
            ])

        candidate.fit(
            X_development,
            y_development,
        )

        validation_predictions = candidate.predict(
            X_validation
        )
        validation_mae = mean_absolute_error(
            y_validation,
            validation_predictions,
        )
        holdout_predictions = candidate.predict(
            X_holdout
        )

        residuals = (
            y_validation.to_numpy()
            - validation_predictions
        )
        lower_quantile = float(
            np.quantile(residuals, 0.10)
        )
        upper_quantile = float(
            np.quantile(residuals, 0.90)
        )
        interval_lower = (
            holdout_predictions
            + lower_quantile
        )
        interval_upper = (
            holdout_predictions
            + upper_quantile
        )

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
        holdout_bias = float(
            np.mean(
                holdout_predictions
                - y_holdout.to_numpy()
            )
        )
        baseline_holdout_mae = mean_absolute_error(
            y_holdout,
            baseline_holdout,
        )

        coverage = float(
            np.mean(
                (
                    y_holdout.to_numpy()
                    >= interval_lower
                )
                & (
                    y_holdout.to_numpy()
                    <= interval_upper
                )
            )
        )
        interval_width = float(
            np.mean(
                interval_upper - interval_lower
            )
        )

        model_type = (
            "poisson_regression"
            if target in COUNT_TARGETS
            else "ridge_regression"
        )

        dataset_id = (
            f"chronological__{position.lower()}__{target}"
        )
        fingerprint_data = pd.util.hash_pandas_object(
            frame,
            index=False,
        )
        dataset_fingerprint = hashlib.sha256(
            fingerprint_data.to_numpy().tobytes()
        ).hexdigest()

        frame.to_csv(
            OUT / (
                dataset_id + "_dataset.csv"
            ),
            index=False,
        )
        joblib.dump(
            candidate,
            OUT / (
                dataset_id + "_" + model_type + ".joblib"
            ),
        )

        model_results.append({
            "dataset_id": dataset_id,
            "validation_tier":
                CHRONOLOGICAL_RESEARCH,
            "position": position,
            "target": target,
            "source_column": source_column,
            "model_family": model_type,
            "feature_manifest": features,
            "dataset_fingerprint": dataset_fingerprint,
            "development_period":
                "2016-2022",
            "validation_period":
                "2023-2024",
            "final_holdout_period":
                "2025",
            "development_records":
                len(development),
            "validation_records":
                len(validation),
            "holdout_records":
                len(holdout),
            "baseline_validation_mae":
                float(baseline_validation_mae),
            "candidate_validation_mae":
                float(validation_mae),
            "holdout_mae":
                float(holdout_mae),
            "holdout_rmse":
                holdout_rmse,
            "holdout_mean_bias":
                holdout_bias,
            "baseline_holdout_mae":
                float(baseline_holdout_mae),
            "interval_coverage_80pct_proxy":
                coverage,
            "mean_interval_width":
                interval_width,
            "historical_authentication_status":
                "unresolved",
            "strict_point_in_time_eligible":
                False,
            "training_authorized":
                True,
            "prediction_authorized":
                False,
            "model_artifact_present":
                True,
        })

        dataset_records.append({
            "dataset_id": dataset_id,
            "validation_tier":
                CHRONOLOGICAL_RESEARCH,
            "position": position,
            "target": target,
            "source_column": source_column,
            "dataset_fingerprint": dataset_fingerprint,
            "record_count": len(frame),
            "unique_players":
                frame["player_id"].nunique(),
            "unique_games":
                frame["game_id"].nunique(),
            "missing_value_rate":
                float(
                    frame[features].isna().sum().sum()
                    / (
                        len(frame)
                        * len(features)
                    )
                ),
            "development_records":
                len(development),
            "validation_records":
                len(validation),
            "holdout_records":
                len(holdout),
            "approved_feature_count":
                len(features),
        })

models = pd.DataFrame(model_results)
datasets = pd.DataFrame(dataset_records)

models.to_csv(
    OUT / "chronological_model_results.csv",
    index=False,
)
datasets.to_csv(
    OUT / "chronological_dataset_manifest.csv",
    index=False,
)

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "validation_tier":
        CHRONOLOGICAL_RESEARCH,
    "production_database_sha256_before":
        production_before,
    "production_database_sha256_after":
        sha256(DB),
    "production_database_unchanged":
        production_before == sha256(DB),
    "network_requests": 0,
    "training_authorized":
        True,
    "prediction_authorized":
        False,
    "strict_point_in_time_authorized":
        False,
    "model_count": len(models),
    "dataset_count": len(datasets),
    "development_period":
        "2016-2022",
    "validation_period":
        "2023-2024",
    "holdout_period":
        "2025",
    "excluded_period":
        "2026 incomplete coverage",
    "output_directory": str(OUT),
}

report_path = (
    OUT / "chronological_research_report.json"
)
report_path.write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory": str(OUT),
    "dataset_count": len(datasets),
    "model_count": len(models),
    "production_database_unchanged":
        report["production_database_unchanged"],
}, indent=2))
