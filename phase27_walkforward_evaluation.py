from pathlib import Path
from datetime import datetime, timezone
import json
import socket

import duckdb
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


latest = sorted(
    (ROOT / "research_models" / "chronological_research").glob("*")
)
latest = [
    path for path in latest
    if path.is_dir()
    and (path / "chronological_dataset_manifest.csv").exists()
]
if not latest:
    raise RuntimeError("No chronological dataset manifest")

source = latest[-1]
datasets = pd.read_csv(
    source / "chronological_dataset_manifest.csv"
)

STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_evaluations" / "chronological_walkforward" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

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

SOURCE_COLUMN = {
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

results = []

for dataset in datasets.itertuples(index=False):
    position = dataset.position
    target = dataset.target
    source_column = dataset.source_column
    features = FEATURES_BY_POSITION[position]

    frame = data.loc[
        data["model_position"].eq(position)
        & data["season"].between(2016, 2025)
    ][
        [
            "season",
            "game_id",
            "player_id",
            "team_normalized",
            *features,
            source_column,
        ]
    ].rename(
        columns={source_column: "target"}
    ).dropna(
        subset=["target"]
    )

    frame = frame.sort_values(
        ["player_id", "season", "game_id"]
    ).reset_index(drop=True)

    frame["target_baseline"] = (
        frame.groupby(
            "player_id",
            sort=False,
        )["target"]
        .shift(1)
        .groupby(
            frame["player_id"],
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
        .reindex(frame.index)
    )

    for evaluation_season in (2023, 2024, 2025):
        development = frame[
            frame["season"] < evaluation_season
        ]
        evaluation = frame[
            frame["season"].eq(evaluation_season)
        ]

        if development.empty or evaluation.empty:
            continue

        X_development = development[
            features
        ]
        y_development = development[
            "target"
        ]
        X_evaluation = evaluation[
            features
        ]
        y_evaluation = evaluation[
            "target"
        ]

        if target in COUNT_TARGETS:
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
            X_development,
            y_development,
        )
        predictions = model.predict(
            X_evaluation
        )
        baseline = evaluation[
            "target_baseline"
        ].fillna(
            y_development.mean()
        ).to_numpy()

        mae = mean_absolute_error(
            y_evaluation,
            predictions,
        )
        baseline_mae = mean_absolute_error(
            y_evaluation,
            baseline,
        )
        rmse = float(
            mean_squared_error(
                y_evaluation,
                predictions,
            ) ** 0.5
        )
        bias = float(
            np.mean(
                predictions
                - y_evaluation.to_numpy()
            )
        )

        results.append({
            "dataset_id":
                dataset.dataset_id,
            "validation_tier":
                "chronological_research",
            "position":
                position,
            "target":
                target,
            "evaluation_season":
                evaluation_season,
            "development_first_season":
                int(development["season"].min()),
            "development_last_season":
                int(development["season"].max()),
            "development_records":
                len(development),
            "evaluation_records":
                len(evaluation),
            "mae":
                float(mae),
            "rmse":
                rmse,
            "mean_signed_error":
                bias,
            "baseline_mae":
                float(baseline_mae),
            "candidate_improved_mae":
                bool(
                    mae < baseline_mae
                ),
        })

frame = pd.DataFrame(results)
frame.to_csv(
    OUT / "chronological_walkforward_results.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "validation_tier":
        "chronological_research",
    "walkforward_evaluation_seasons":
        [2023, 2024, 2025],
    "walkforward_result_rows":
        len(frame),
    "models_improving_baseline_count":
        int(
            frame[
                "candidate_improved_mae"
            ].fillna(False).sum()
        ),
    "prediction_authorized":
        False,
    "strict_point_in_time_authorized":
        False,
    "output_directory":
        str(OUT),
}

(OUT / "chronological_walkforward_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "result_rows":
        len(frame),
    "models_improving_baseline":
        report[
            "models_improving_baseline_count"
        ],
}, indent=2))
