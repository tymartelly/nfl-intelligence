from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import numpy as np
import pandas as pd

from nba.models.joint_probability import (
    COMPONENTS,
    THRESHOLDS,
    JointProbabilityEngine,
    SIMULATIONS,
)

ROOT = Path("data/nba/reports")
VERSION = "nba-2026-27-experimental-v1"

NUMERICAL = list(COMPONENTS) + ["pra"]
TARGETS = NUMERICAL + ["dd", "td"]

KEYS = ["game_id", "player_id"]

def fingerprint(path):
    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest().upper()

def read_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8-sig")
    )

def load_inputs():

    report = read_json(
        ROOT / "calibration_dataset_latest.json"
    )

    assert report["season"] == "2026-27"
    assert report["model_version"] == VERSION

    directory = Path(report["output_directory"])

    path = directory / "calibration_player_games.csv"

    assert fingerprint(path) == report[
        "file_sha256"
    ][path.name]

    data = pd.read_csv(
        path,
        dtype={"game_id": str},
        low_memory=False,
    )

    original = read_json(
        ROOT / "nba10_probability_latest.json"
    )

    residual_path = (
        Path(original["output_directory"])
        / "residual_library.csv"
    )

    assert fingerprint(residual_path) == original[
        "residual_library_sha256"
    ]

    residuals = pd.read_csv(
        residual_path,
        dtype={"game_id": str},
    )

    assert data["season"].eq("2026-27").all()
    assert data["model_version"].eq(VERSION).all()
    assert data["game_id"].str.startswith("00226").all()
    assert residuals["game_id"].str.startswith("00226").all()

    assert not data.duplicated(KEYS).any()
    assert not residuals.duplicated(KEYS).any()

    assert data[KEYS].merge(
        residuals[KEYS],
        on=KEYS,
    ).empty

    data["game_date"] = pd.to_datetime(
        data["game_date"]
    )

    return data, residuals, report

class ConditionalJointEngine:

    def __init__(self, training, mode="conditional"):

        self.mode = mode

        self.means = training[
            [f"{t}_projection" for t in COMPONENTS]
        ].to_numpy(float)

        self.residuals = training[
            [f"{t}_residual" for t in COMPONENTS]
        ].to_numpy(float)

        self.minutes = training[
            "projected_minutes_baseline"
        ].to_numpy(float)

        if len(self.residuals) < 500:
            raise ValueError("Insufficient fitting records")

        if not np.isfinite(self.means).all():
            raise ValueError("Invalid projections")

        if not np.isfinite(self.residuals).all():
            raise ValueError("Invalid residuals")

        self.scale = np.maximum(
            self.means.std(axis=0),
            0.5,
        )

        self.standardized = (
            self.residuals
            / np.sqrt(self.means + 1.0)
        )

    def simulate(self, projections, minutes, seed=42):

        means = np.array(
            [projections[t] for t in COMPONENTS],
            dtype=float,
        )

        if not np.isfinite(means).all():
            raise ValueError("Invalid means")

        if (means < 0).any():
            raise ValueError("Negative means")

        rng = np.random.default_rng(seed)

        if self.mode == "pooled":

            indexes = rng.integers(
                0,
                len(self.residuals),
                size=SIMULATIONS,
            )

            errors = self.residuals[indexes]

        else:

            distances = np.mean(
                ((self.means - means) / self.scale) ** 2,
                axis=1,
            )

            if np.isfinite(minutes):

                valid = np.isfinite(self.minutes)

                distances += np.where(
                    valid,
                    ((self.minutes - minutes) / 12.0) ** 2,
                    0.0,
                )

            k = min(300, len(distances))

            neighbors = np.argsort(
                distances,
                kind="stable",
            )[:k]

            indexes = rng.choice(
                neighbors,
                size=SIMULATIONS,
                replace=True,
            )

            errors = (
                self.standardized[indexes]
                * np.sqrt(means + 1.0)
            )

        draws = np.maximum(
            np.rint(means + errors),
            0,
        ).astype(np.int64)

        result = {
            t: draws[:, i]
            for i, t in enumerate(COMPONENTS)
        }

        result["fg3m"] = np.minimum(
            result["fg3m"],
            result["pts"] // 3,
        )

        result["pra"] = (
            result["pts"]
            + result["ast"]
            + result["reb"]
        )

        qualifying = sum(
            (result[t] >= 10).astype(int)
            for t in [
                "pts", "ast", "reb", "stl", "blk"
            ]
        )

        result["dd"] = (qualifying >= 2).astype(int)
        result["td"] = (qualifying >= 3).astype(int)

        return result

def verify_draws(draws):

    assert set(draws) == set(TARGETS)

    for values in draws.values():
        assert len(values) == SIMULATIONS
        assert np.isfinite(values).all()
        assert (values >= 0).all()

    assert np.array_equal(
        draws["pra"],
        draws["pts"] + draws["ast"] + draws["reb"],
    )

    assert (draws["fg3m"] * 3 <= draws["pts"]).all()

    qualifying = sum(
        (draws[t] >= 10).astype(int)
        for t in ["pts", "ast", "reb", "stl", "blk"]
    )

    assert np.array_equal(
        draws["dd"],
        (qualifying >= 2).astype(int),
    )

    assert np.array_equal(
        draws["td"],
        (qualifying >= 3).astype(int),
    )

def evaluate(data, engine, method, fold):

    points = []
    probabilities = []

    for row in data.to_dict("records"):

        means = {
            t: row[f"{t}_projection"]
            for t in COMPONENTS
        }

        seed = int(
            hashlib.sha256(
                (
                    row["game_id"]
                    + ":"
                    + str(row["player_id"])
                ).encode()
            ).hexdigest()[:8],
            16,
        )

        if method == "original":

            draws = engine.simulate(
                means,
                seed=seed,
            )

        else:

            draws = engine.simulate(
                means,
                row["projected_minutes_baseline"],
                seed=seed,
            )

        verify_draws(draws)

        identity = {
            "season": "2026-27",
            "game_id": row["game_id"],
            "player_id": row["player_id"],
            "game_date": row["game_date"],
            "position": row["position"],
            "method": method,
            "fold": fold,
        }

        for target in TARGETS:

            values = draws[target]
            actual = float(row[target])

            record = {
                **identity,
                "target": target,
                "actual": actual,
                "simulation_mean": float(values.mean()),
            }

            if target in NUMERICAL:

                for level in [50, 80, 90, 95]:

                    tail = (1-level/100) / 2

                    lower = float(np.quantile(
                        values, tail,
                        method="inverted_cdf",
                    ))

                    upper = float(np.quantile(
                        values, 1-tail,
                        method="inverted_cdf",
                    ))

                    record[f"lower_{level}"] = lower
                    record[f"upper_{level}"] = upper

                    record[f"covered_{level}"] = (
                        lower <= actual <= upper
                    )

                    record[f"width_{level}"] = (
                        upper - lower
                    )

            points.append(record)

            previous = 1.0

            for threshold in THRESHOLDS[target]:

                probability = float(
                    (values >= threshold).mean()
                )

                assert probability <= previous + 1e-12
                previous = probability

                probabilities.append({
                    **identity,
                    "target": target,
                    "threshold": threshold,
                    "probability": probability,
                    "actual_event": int(
                        actual >= threshold
                    ),
                })

    return pd.DataFrame(points), pd.DataFrame(probabilities)

def summarize(points, probabilities):

    results = []

    for (method, target), rows in probabilities.groupby(
        ["method", "target"]
    ):

        p = rows["probability"].to_numpy(float)
        y = rows["actual_event"].to_numpy(float)

        clipped = np.clip(p, 1e-6, 1-1e-6)

        bins = np.minimum(
            (p * 10).astype(int), 9
        )

        ece = sum(
            (bins == b).mean()
            * abs(
                p[bins == b].mean()
                - y[bins == b].mean()
            )
            for b in range(10)
            if (bins == b).any()
        )

        subset = points[
            (points["method"] == method)
            & (points["target"] == target)
        ]

        record = {
            "method": method,
            "target": target,
            "player_games": len(subset),
            "positive_events": int(y.sum()),
            "brier": float(np.mean((p-y)**2)),
            "log_loss": float(-np.mean(
                y*np.log(clipped)
                + (1-y)*np.log(1-clipped)
            )),
            "ece": float(ece),
            "mae": float(
                (
                    subset["actual"]
                    - subset["simulation_mean"]
                ).abs().mean()
            ),
            "bias": float(
                (
                    subset["simulation_mean"]
                    - subset["actual"]
                ).mean()
            ),
        }

        if target in NUMERICAL:

            for level in [50, 80, 90, 95]:

                record[f"coverage_{level}"] = float(
                    subset[f"covered_{level}"].mean()
                )

                record[f"width_{level}"] = float(
                    subset[f"width_{level}"].mean()
                )

        results.append(record)

    return pd.DataFrame(results)

def main():

    data, residuals, source = load_inputs()

    original = JointProbabilityEngine(residuals)

    folds = [
        ("2026-12-21", "2026-12-23"),
        ("2026-12-24", "2026-12-26"),
        ("2026-12-27", "2026-12-28"),
    ]

    all_points = []
    all_probabilities = []
    fold_report = []

    for i, (start, end) in enumerate(folds, 1):

        training = data[
            data["game_date"] < pd.Timestamp(start)
        ].copy()

        evaluation = data[
            data["game_date"].between(start, end)
        ].copy()

        assert len(training) >= 500
        assert len(evaluation) > 0

        assert (
            training["game_date"].max()
            < evaluation["game_date"].min()
        )

        assert training[KEYS].merge(
            evaluation[KEYS],
            on=KEYS,
        ).empty

        print(
            f"\nFold {i}: "
            f"{len(training)} fitting records, "
            f"{len(evaluation)} evaluation records",
            flush=True,
        )

        fold_report.append({
            "fold": i,
            "training_records": len(training),
            "evaluation_records": len(evaluation),
            "evaluation_start": start,
            "evaluation_end": end,
        })

        engines = {
            "original": original,
            "pooled": ConditionalJointEngine(
                training, mode="pooled"
            ),
            "conditional": ConditionalJointEngine(
                training, mode="conditional"
            ),
        }

        for method, engine in engines.items():

            print(
                f"Evaluating {method}...",
                flush=True,
            )

            points, probabilities = evaluate(
                evaluation,
                engine,
                method,
                i,
            )

            all_points.append(points)
            all_probabilities.append(probabilities)

    points = pd.concat(
        all_points,
        ignore_index=True,
    )

    probabilities = pd.concat(
        all_probabilities,
        ignore_index=True,
    )

    metrics = summarize(points, probabilities)

    positional = []

    for position, group in points.groupby("position"):

        result = summarize(
            group,
            probabilities[
                probabilities["position"] == position
            ],
        )

        result["position"] = position
        positional.append(result)

    positional = pd.concat(
        positional,
        ignore_index=True,
    )

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    output = ROOT / "joint_calibration" / stamp
    output.mkdir(parents=True, exist_ok=False)

    files = {
        "development_intervals.csv": points,
        "development_probabilities.csv": probabilities,
        "method_comparison.csv": metrics,
        "positional_comparison.csv": positional,
    }

    hashes = {}

    for name, frame in files.items():

        path = output / name
        frame.to_csv(path, index=False)
        hashes[name] = fingerprint(path)

    report = {
        "status": "JOINT_CALIBRATION_DEVELOPMENT_COMPLETE",
        "season": "2026-27",
        "model_version": VERSION,
        "methods": [
            "original", "pooled", "conditional"
        ],
        "folds": fold_report,
        "simulations_per_player": SIMULATIONS,
        "point_records": len(points),
        "probability_records": len(probabilities),
        "pra_consistency": "PASS",
        "dd_td_consistency": "PASS",
        "three_point_consistency": "PASS",
        "threshold_monotonicity": "PASS",
        "chronological_separation": "PASS",
        "evaluation_type": "REUSED_HOLDOUT_DEVELOPMENT",
        "independent_validation_complete": False,
        "probabilities_calibrated": False,
        "strict_training_approved": False,
        "website_model_changed": False,
        "output_directory": str(output.resolve()),
        "file_sha256": hashes,
    }

    (output / "report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    (ROOT / "joint_calibration_latest.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n===== JOINT CALIBRATION COMPARISON =====")

    print(metrics[
        [
            "target", "method", "player_games",
            "brier", "log_loss", "ece",
            "mae", "coverage_80", "width_80"
        ]
    ].round(4).to_string(index=False))

    print("\n===== JOINT CALIBRATION REPORT =====")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
