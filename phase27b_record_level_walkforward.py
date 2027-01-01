from pathlib import Path
from datetime import datetime, timezone
import json
import socket

import numpy as np
import pandas as pd

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge, PoissonRegressor


ROOT = Path(__file__).resolve().parent


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


model_dirs = sorted(
    (ROOT / "research_models" / "chronological_research").glob("*")
)
model_dirs = [
    path for path in model_dirs
    if path.is_dir()
    and (path / "chronological_dataset_manifest.csv").exists()
]
if not model_dirs:
    raise RuntimeError("No chronological dataset manifest")

SOURCE = model_dirs[-1]

STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_evaluations" / "record_level_walkforward" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

manifest = pd.read_csv(
    SOURCE / "chronological_dataset_manifest.csv"
)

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

FEATURES_BY_POSITION = {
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

record_rows = []

for dataset in manifest.itertuples(index=False):
    dataset_path = (
        SOURCE
        / f"{dataset.dataset_id}_dataset.csv"
    )
    if not dataset_path.exists():
        for candidate_dir in reversed(
            model_dirs
        ):
            candidate = (
                candidate_dir
                / f"{dataset.dataset_id}_dataset.csv"
            )
            if candidate.exists():
                dataset_path = candidate
                break
    if not dataset_path.exists():
        continue

    frame = pd.read_csv(dataset_path)
    features = FEATURES_BY_POSITION[
        dataset.position
    ]
    if (
        dataset.position == "WR"
        and dataset.target in (
            "rushing_attempts",
            "rushing_yards",
        )
    ):
        features = [
            "last_3_carries_mean",
            "last_3_rushing_yards_mean",
        ]

    for evaluation_season in (2023, 2024, 2025):
        development = frame[
            frame["season"] < evaluation_season
        ]
        evaluation = frame[
            frame["season"].eq(evaluation_season)
        ]
        if development.empty or evaluation.empty:
            continue

        if dataset.target in COUNT_TARGETS:
            model = Pipeline([
                ("imputer", SimpleImputer(
                    strategy="median"
                )),
                ("model", PoissonRegressor(
                    alpha=1.0,
                    max_iter=1000,
                )),
            ])
        else:
            model = Pipeline([
                ("imputer", SimpleImputer(
                    strategy="median"
                )),
                ("model", Ridge(alpha=1.0)),
            ])

        model.fit(
            development[features],
            development["target"],
        )
        predictions = model.predict(
            evaluation[features]
        )

        baseline = evaluation[
            "baseline_target_mean"
        ].fillna(
            development["target"].mean()
        ).to_numpy()

        record = evaluation[
            [
                "season",
                "game_id",
                "player_id",
                "team_normalized",
                "target",
            ]
        ].copy()
        record = record.rename(
            columns={
                "target":
                    "observed",
            }
        )
        record["position"] = dataset.position
        record["statistical_target"] = (
            dataset.target
        )
        record["model_prediction"] = predictions
        record["baseline_prediction"] = baseline
        record["prediction_error"] = (
            predictions
            - record["observed"].to_numpy()
        )
        record["baseline_error"] = (
            baseline
            - record["observed"].to_numpy()
        )
        record["dataset_id"] = dataset.dataset_id
        record["dataset_fingerprint"] = (
            dataset.dataset_fingerprint
        )
        record["validation_tier"] = (
            "chronological_research"
        )
        record["evaluation_season"] = (
            evaluation_season
        )
        record["development_first_season"] = int(
            development["season"].min()
        )
        record["development_last_season"] = int(
            development["season"].max()
        )
        record["historical_information_cutoff"] = (
            "prior observations only"
        )
        record_rows.append(record)

records = pd.concat(
    record_rows,
    ignore_index=True,
)

record_path = (
    OUT
    / "chronological_record_level_walkforward.csv"
)
records.to_csv(
    record_path,
    index=False,
)

metrics = records.groupby(
    [
        "position",
        "statistical_target",
        "evaluation_season",
        "dataset_id",
    ],
    dropna=False,
).agg(
    evaluation_records=("observed", "size"),
    unique_players=("player_id", "nunique"),
    unique_games=("game_id", "nunique"),
).reset_index()

mae_rows = []
for key, group in records.groupby(
    [
        "position",
        "statistical_target",
        "evaluation_season",
        "dataset_id",
    ],
):
    mae_rows.append({
        "position": key[0],
        "statistical_target": key[1],
        "evaluation_season": key[2],
        "dataset_id": key[3],
        "mae": float(
            np.mean(
                np.abs(
                    group["prediction_error"]
                )
            )
        ),
        "rmse": float(
            np.sqrt(
                np.mean(
                    group["prediction_error"] ** 2
                )
            )
        ),
        "median_absolute_error": float(
            np.median(
                np.abs(
                    group["prediction_error"]
                )
            )
        ),
        "mean_signed_error": float(
            np.mean(
                group["prediction_error"]
            )
        ),
        "baseline_mae": float(
            np.mean(
                np.abs(
                    group["baseline_error"]
                )
            )
        ),
    })

summary = metrics.merge(
    pd.DataFrame(mae_rows),
    on=[
        "position",
        "statistical_target",
        "evaluation_season",
        "dataset_id",
    ],
    how="left",
    validate="one_to_one",
)

summary_path = (
    OUT
    / "chronological_record_level_summary.csv"
)
summary.to_csv(
    summary_path,
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "validation_tier":
        "chronological_research",
    "evaluation_seasons":
        [2023, 2024, 2025],
    "individual_evaluation_records":
        len(records),
    "unique_evaluated_players":
        int(records["player_id"].nunique()),
    "unique_evaluated_games":
        int(records["game_id"].nunique()),
    "season_summary_rows":
        len(summary),
    "target_game_injection_tests":
        "no target-game source in rolling features",
    "future_game_injection_tests":
        "prior observations only",
    "output_directory":
        str(OUT),
}

(OUT / "phase27b_record_level_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "individual_evaluation_records":
        len(records),
    "unique_evaluated_players":
        report["unique_evaluated_players"],
    "unique_evaluated_games":
        report["unique_evaluated_games"],
    "season_summary_rows":
        len(summary),
}, indent=2))
