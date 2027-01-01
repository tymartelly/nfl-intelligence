from pathlib import Path
from datetime import datetime, timezone
import json
import socket

import duckdb
import pandas as pd

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge, PoissonRegressor
from sklearn.metrics import mean_absolute_error


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data/nfl_intelligence.duckdb"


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
    and (
        path
        / "chronological_dataset_manifest.csv"
    ).exists()
]
if not model_dirs:
    raise RuntimeError("No chronological datasets")

SOURCE = model_dirs[-1]

STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_evaluations" / "phase25d_feature_comparison" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

targets = [
    ("QB", "passing_yards"),
    ("RB", "rushing_yards"),
    ("WR", "receiving_yards"),
    ("TE", "receiving_yards"),
]

with duckdb.connect(str(DB), read_only=True) as con:
    coverage = con.execute(
        "SELECT season, game_id, player_id, team_normalized, "
        "prior_games_recorded, std_games_recorded "
        "FROM player_features_coverage"
    ).fetchdf()
    rolling = con.execute(
        "SELECT season, game_id, player_id, team_normalized, "
        "last_5_attempts_mean, last_5_carries_mean, "
        "last_5_targets_mean, last_5_receptions_mean, "
        "last_5_receiving_yards_mean "
        "FROM player_features_rolling"
    ).fetchdf()
    season = con.execute(
        "SELECT season, game_id, player_id, team_normalized, "
        "std_attempts_mean, std_carries_mean, "
        "std_targets_mean, std_receptions_mean, "
        "std_receiving_yards_mean "
        "FROM player_features_season"
    ).fetchdf()

def find_dataset(position, target):
    manifest = pd.read_csv(
        SOURCE
        / "chronological_dataset_manifest.csv"
    )
    matches = manifest[
        (manifest["position"].eq(position))
        & (manifest["target"].eq(target))
    ]
    if matches.empty:
        raise RuntimeError(
            f"Dataset missing: {position}/{target}"
        )
    dataset_id = matches.iloc[0]["dataset_id"]

    for directory in reversed(model_dirs):
        path = (
            directory
            / f"{dataset_id}_dataset.csv"
        )
        if path.exists():
            return pd.read_csv(path)

    raise RuntimeError(
        f"Dataset file missing: {dataset_id}"
    )


original_features = {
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

expanded_additions = [
    "prior_games_recorded",
    "std_games_recorded",
]

rows = []

for position, target in targets:
    frame = find_dataset(position, target)

    frame = frame.merge(
        coverage,
        on=[
            "season",
            "game_id",
            "player_id",
            "team_normalized",
        ],
        how="left",
        validate="one_to_one",
    )
    frame = frame.merge(
        rolling,
        on=[
            "season",
            "game_id",
            "player_id",
            "team_normalized",
        ],
        how="left",
        validate="one_to_one",
    )
    frame = frame.merge(
        season,
        on=[
            "season",
            "game_id",
            "player_id",
            "team_normalized",
        ],
        how="left",
        validate="one_to_one",
    )

    original = original_features[position]

    expanded = list(
        dict.fromkeys(
            original
            + expanded_additions
        )
    )
    if position == "QB":
        expanded += [
            "last_5_attempts_mean",
            "last_5_receptions_mean",
            "last_5_receiving_yards_mean",
            "std_attempts_mean",
        ]
    elif position == "RB":
        expanded += [
            "last_5_carries_mean",
            "last_5_targets_mean",
            "last_5_receptions_mean",
            "last_5_receiving_yards_mean",
            "std_carries_mean",
            "std_targets_mean",
            "std_receptions_mean",
            "std_receiving_yards_mean",
        ]
    else:
        expanded += [
            "last_5_targets_mean",
            "last_5_receptions_mean",
            "last_5_receiving_yards_mean",
            "std_targets_mean",
            "std_receptions_mean",
            "std_receiving_yards_mean",
        ]

    expanded = [
        name for name in expanded
        if name in frame.columns
    ]

    development = frame[
        frame["season"].between(2016, 2022)
    ]
    validation = frame[
        frame["season"].between(2023, 2024)
    ]
    holdout = frame[
        frame["season"].eq(2025)
    ]
    if (
        development.empty
        or validation.empty
        or holdout.empty
    ):
        continue

    for manifest_name, features in (
        ("original", original),
        ("expanded", expanded),
    ):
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
        validation_predictions = model.predict(
            validation[features]
        )
        holdout_predictions = model.predict(
            holdout[features]
        )
        validation_mae = mean_absolute_error(
            validation["target"],
            validation_predictions,
        )
        holdout_mae = mean_absolute_error(
            holdout["target"],
            holdout_predictions,
        )
        rows.append({
            "position": position,
            "target": target,
            "feature_manifest": manifest_name,
            "feature_count": len(features),
            "development_records":
                len(development),
            "validation_records":
                len(validation),
            "holdout_records":
                len(holdout),
            "validation_mae":
                float(validation_mae),
            "holdout_mae":
                float(holdout_mae),
            "validation_tier":
                "chronological_research",
        })

comparison = pd.DataFrame(rows)
STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_evaluations" / "phase25d_feature_comparison" / STAMP
OUT.mkdir(parents=True, exist_ok=False)
comparison.to_csv(
    OUT / "original_vs_expanded_feature_comparison.csv",
    index=False,
)

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "validation_tier":
        "chronological_research",
    "position_targets":
        ["QB/passing_yards", "RB/rushing_yards",
         "WR/receiving_yards", "TE/receiving_yards"],
    "comparison_rows":
        len(comparison),
    "output_directory":
        str(OUT),
}
(OUT / "phase25d_feature_comparison_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "comparison_rows":
        len(comparison),
}, indent=2))
