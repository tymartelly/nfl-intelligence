from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

import numpy as np
import pandas as pd

from nba.calibration.joint_calibration import (
    load_inputs,
    verify_draws,
)
from nba.calibration.interval_calibration import (
    MixtureJointEngine,
    generate_records,
    fit_corrections,
    raw_intervals,
    apply_corrections,
)
from nba.models.joint_probability import (
    JointProbabilityEngine,
    COMPONENTS,
    THRESHOLDS,
)

ROOT = Path("data/nba")
REPORTS = ROOT / "reports"

KEYS = ["game_id", "player_id"]
LEVELS = [50, 80, 90, 95]

def fingerprint(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()

def read_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8-sig")
    )

def seed_for(row):
    return int(
        hashlib.sha256(
            (
                str(row["game_id"])
                + ":"
                + str(row["player_id"])
            ).encode()
        ).hexdigest()[:8],
        16,
    )

def ece(group):

    p = group["probability"].to_numpy()
    y = group["actual_event"].to_numpy()

    bins = np.minimum(
        (p * 10).astype(int), 9
    )

    error = 0.0

    for b in range(10):

        mask = bins == b

        if mask.any():

            error += mask.mean() * abs(
                p[mask].mean()
                - y[mask].mean()
            )

    return float(error)

def main():

    working = read_json(
        REPORTS / "nba13_working_database.json"
    )

    protected = [
        Path("data/nfl_intelligence.duckdb"),
        Path("data/current/nfl_current.duckdb"),
        ROOT / "nba_current.duckdb",
        ROOT / "tracking/nba_predictions.duckdb",
        Path(working["protected_source"]),
        Path(working["database"]),
    ]

    before = {
        str(p): fingerprint(p)
        for p in protected
    }

    data, residuals, source = load_inputs()

    data["game_date"] = pd.to_datetime(
        data["game_date"]
    ).dt.normalize()

    data = data.sort_values(
        ["game_date", "game_id", "player_id"]
    ).reset_index(drop=True)

    assert len(data) == 2148
    assert not data.duplicated(KEYS).any()
    assert data["season"].eq("2026-27").all()

    frozen = read_json(
        REPORTS / "interval_calibration_latest.json"
    )

    config_path = (
        Path(frozen["output_directory"])
        / "calibration_configuration.json"
    )

    config_hash = fingerprint(config_path)

    assert config_hash == frozen[
        "file_sha256"
    ]["calibration_configuration.json"]

    config = read_json(config_path)

    assert config["conditional_weight"] == 0.9

    original = JointProbabilityEngine(residuals)

    point_records = []
    interval_records = []
    probability_records = []
    folds = []

    dates = sorted(
        data["game_date"].unique()
    )

    for evaluation_date in dates:

        earlier = data[
            data["game_date"] < evaluation_date
        ].copy()

        evaluation = data[
            data["game_date"] == evaluation_date
        ].copy()

        if len(earlier) < 700:
            continue

        earlier_dates = sorted(
            earlier["game_date"].unique()
        )

        fitting = None
        training = None

        # Reserve the most recent complete dates
        # for interval fitting.
        for split in reversed(earlier_dates):

            candidate_fit = earlier[
                earlier["game_date"] >= split
            ].copy()

            candidate_train = earlier[
                earlier["game_date"] < split
            ].copy()

            if (
                len(candidate_fit) >= 200
                and len(candidate_train) >= 500
            ):

                fitting = candidate_fit
                training = candidate_train
                break

        if fitting is None:
            continue

        assert (
            training["game_date"].max()
            < fitting["game_date"].min()
        )

        assert (
            fitting["game_date"].max()
            < evaluation["game_date"].min()
        )

        for a, b in [
            (training, fitting),
            (training, evaluation),
            (fitting, evaluation),
        ]:

            assert a[KEYS].merge(
                b[KEYS], on=KEYS
            ).empty

        engine = MixtureJointEngine(
            training,
            residuals,
            config["conditional_weight"],
        )

        fitting_records = generate_records(
            fitting,
            engine,
        )

        corrections = fit_corrections(
            fitting_records
        )

        fold = {
            "evaluation_date":
                str(pd.Timestamp(evaluation_date).date()),
            "conditional_training_records":
                len(training),
            "interval_fitting_records":
                len(fitting),
            "evaluation_records":
                len(evaluation),
            "training_end":
                str(training["game_date"].max().date()),
            "fitting_end":
                str(fitting["game_date"].max().date()),
        }

        folds.append(fold)

        print(
            "WALK-FORWARD:",
            json.dumps(fold),
            flush=True,
        )

        for row in evaluation.to_dict("records"):

            means = {
                t: float(row[f"{t}_projection"])
                for t in COMPONENTS
            }

            seed = seed_for(row)

            draws_original = original.simulate(
                means,
                seed=seed,
            )

            draws_calibrated = engine.simulate(
                means,
                float(
                    row["projected_minutes_baseline"]
                ),
                seed=seed,
            )

            for method, draws in [
                ("original_v1", draws_original),
                ("calibration_candidate", draws_calibrated),
            ]:

                verify_draws(draws)

                intervals = raw_intervals(draws)

                if method == "calibration_candidate":

                    intervals = apply_corrections(
                        intervals,
                        corrections,
                    )

                for target, thresholds in (
                    THRESHOLDS.items()
                ):

                    identity = {
                        "season": "2026-27",
                        "game_id": row["game_id"],
                        "player_id": row["player_id"],
                        "game_date": row["game_date"],
                        "position": row["position"],
                        "method": method,
                        "target": target,
                    }

                    actual = float(row[target])
                    values = draws[target]
                    predicted = float(values.mean())

                    point_records.append({
                        **identity,
                        "actual": actual,
                        "predicted": predicted,
                        "absolute_error":
                            abs(predicted-actual),
                        "error": predicted-actual,
                    })

                    previous = 1.0

                    for threshold in thresholds:

                        p = float(
                            (values >= threshold).mean()
                        )

                        assert 0 <= p <= previous
                        previous = p

                        y = int(actual >= threshold)

                        clipped = np.clip(
                            p, 1e-6, 1-1e-6
                        )

                        probability_records.append({
                            **identity,
                            "threshold": threshold,
                            "probability": p,
                            "actual_event": y,
                            "brier": (p-y)**2,
                            "log_loss": float(
                                -y*np.log(clipped)
                                -(1-y)*np.log(1-clipped)
                            ),
                        })

                    if target not in intervals:
                        continue

                    previous_lower = float("inf")
                    previous_upper = -float("inf")

                    for level in LEVELS:

                        lower, upper = (
                            intervals[target][level]
                        )

                        assert 0 <= lower <= upper

                        assert lower <= previous_lower
                        assert upper >= previous_upper

                        previous_lower = lower
                        previous_upper = upper

                        alpha = 1-level/100

                        interval_records.append({
                            **identity,
                            "level": level,
                            "actual": actual,
                            "lower": lower,
                            "upper": upper,
                            "covered": int(
                                lower <= actual <= upper
                            ),
                            "width": upper-lower,
                            "interval_score": (
                                upper-lower
                                + (2/alpha)
                                * max(lower-actual, 0)
                                + (2/alpha)
                                * max(actual-upper, 0)
                            ),
                        })

    points = pd.DataFrame(point_records)
    probabilities = pd.DataFrame(probability_records)
    intervals = pd.DataFrame(interval_records)

    assert not points.empty

    evaluated = points[KEYS].drop_duplicates()

    n = len(evaluated)

    assert len(points) == n * 2 * 9
    assert len(probabilities) == n * 2 * 80
    assert len(intervals) == n * 2 * 7 * 4

    assert not points.duplicated(
        KEYS + ["method", "target"]
    ).any()

    assert not probabilities.duplicated(
        KEYS + [
            "method", "target", "threshold"
        ]
    ).any()

    point_metrics = points.groupby(
        ["method", "target"]
    ).agg(
        player_games=("actual", "size"),
        mae=("absolute_error", "mean"),
        bias=("error", "mean"),
    ).reset_index()

    probability_metrics = []

    for keys, group in probabilities.groupby(
        ["method", "target"]
    ):

        probability_metrics.append({
            "method": keys[0],
            "target": keys[1],
            "probability_records": len(group),
            "positive_events":
                int(group["actual_event"].sum()),
            "brier": group["brier"].mean(),
            "log_loss": group["log_loss"].mean(),
            "ece": ece(group),
        })

    probability_metrics = pd.DataFrame(
        probability_metrics
    )

    interval_metrics = intervals.groupby(
        ["method", "target", "level"]
    ).agg(
        player_games=("covered", "size"),
        coverage=("covered", "mean"),
        mean_width=("width", "mean"),
        interval_score=("interval_score", "mean"),
    ).reset_index()

    positional_metrics = intervals.groupby(
        ["method", "position", "target", "level"]
    ).agg(
        player_games=("covered", "size"),
        coverage=("covered", "mean"),
        mean_width=("width", "mean"),
        interval_score=("interval_score", "mean"),
    ).reset_index()

    positional_probabilities = []

    for keys, group in probabilities.groupby(
        ["method", "position", "target"]
    ):

        positional_probabilities.append({
            "method": keys[0],
            "position": keys[1],
            "target": keys[2],
            "records": len(group),
            "brier": group["brier"].mean(),
            "log_loss": group["log_loss"].mean(),
            "ece": ece(group),
        })

    macro = probability_metrics.groupby(
        "method"
    )[["brier", "log_loss", "ece"]].mean()

    comparison = probability_metrics.pivot(
        index="target",
        columns="method",
        values=["brier", "log_loss", "ece"],
    )

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%fZ"
    )

    output = (
        REPORTS / "historical_calibration" / stamp
    )

    output.mkdir(
        parents=True, exist_ok=False
    )

    files = {
        "point_predictions.csv": points,
        "probability_predictions.csv": probabilities,
        "interval_predictions.csv": intervals,
        "point_metrics.csv": point_metrics,
        "probability_metrics.csv": probability_metrics,
        "interval_metrics.csv": interval_metrics,
        "positional_interval_metrics.csv":
            positional_metrics,
        "positional_probability_metrics.csv":
            pd.DataFrame(positional_probabilities),
    }

    hashes = {}

    for name, frame in files.items():

        path = output / name

        frame.to_csv(path, index=False)

        hashes[name] = fingerprint(path)

    assert before == {
        str(p): fingerprint(p)
        for p in protected
    }

    assert fingerprint(config_path) == config_hash

    report = {
        "status":
            "HISTORICAL_WALK_FORWARD_CALIBRATION_COMPLETE",
        "season": "2026-27",
        "historical_database_games":
            working["completed_games"],
        "historical_database_outcomes":
            working["historical_outcomes"],
        "available_out_of_sample_records":
            len(data),
        "evaluated_player_games": n,
        "evaluated_distinct_games":
            evaluated["game_id"].nunique(),
        "evaluation_folds": folds,
        "point_records": len(points),
        "probability_records": len(probabilities),
        "interval_records": len(intervals),
        "macro_probability_metrics":
            macro.to_dict(orient="index"),
        "conditional_weight": 0.9,
        "configuration_sha256": config_hash,
        "chronological_checks": "PASS",
        "joint_consistency": "PASS",
        "protected_databases": "PASS",
        "mandatory_waiting_period_days": 0,
        "evaluation_type":
            "RETROSPECTIVE_REUSED_HOLDOUT_DIAGNOSTIC",
        "independent_validation_complete": False,
        "exact_frozen_candidate_validated": False,
        "strict_training_approved": False,
        "production_approved": False,
        "website_model_changed": False,
        "output_directory": str(output.resolve()),
        "file_sha256": hashes,
    }

    (output / "report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    (
        REPORTS / "historical_calibration_latest.json"
    ).write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n===== PROBABILITY COMPARISON =====")
    print(comparison.round(6).to_string())

    print("\n===== OVERALL PROBABILITY METRICS =====")
    print(macro.round(6).to_string())

    print("\n===== 80% INTERVAL COMPARISON =====")
    print(
        interval_metrics[
            interval_metrics["level"] == 80
        ].round(4).to_string(index=False)
    )

    print("\n===== POINT ACCURACY =====")
    print(
        point_metrics.round(4)
        .to_string(index=False)
    )

    print("\n===== HISTORICAL CALIBRATION REPORT =====")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
