from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path("data/nba/reports")
SEASON = "2026-27"
VERSION = "nba-2026-27-experimental-v1"

KEYS = [
    "game_id", "player_id", "game_date",
    "position", "fold", "target", "threshold"
]

TARGETS = [
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td"
]

def fingerprint(path):
    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest().upper()

def read_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8-sig")
    )

def metrics(p, y):

    p = np.asarray(p, dtype=float)
    y = np.asarray(y, dtype=float)

    assert np.isfinite(p).all()
    assert ((p >= 0) & (p <= 1)).all()
    assert np.isin(y, [0, 1]).all()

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

    return {
        "observations": len(y),
        "positive_events": int(y.sum()),
        "brier": float(np.mean((p-y)**2)),
        "log_loss": float(-np.mean(
            y*np.log(clipped)
            + (1-y)*np.log(1-clipped)
        )),
        "ece": float(ece),
        "predicted_rate": float(p.mean()),
        "observed_rate": float(y.mean()),
    }

def evaluate(frame, weight):

    rows = []

    for target, group in frame.groupby("target"):

        probability = (
            (1-weight)*group["original"]
            + weight*group["conditional"]
        )

        result = metrics(
            probability,
            group["actual_event"],
        )

        rows.append({
            "target": target,
            "conditional_weight": weight,
            "original_weight": 1-weight,
            **result,
        })

    return pd.DataFrame(rows)

def verify_probabilities(frame):

    assert frame["probability"].between(
        0, 1
    ).all()

    ordered = frame.sort_values(
        ["game_id", "player_id", "target", "threshold"]
    )

    differences = ordered.groupby(
        ["game_id", "player_id", "target"]
    )["probability"].diff()

    assert differences.dropna().le(
        1e-12
    ).all()

    binary = frame[
        frame["target"].isin(["dd", "td"])
    ].pivot(
        index=["game_id", "player_id"],
        columns="target",
        values="probability",
    )

    assert (
        binary["td"] <= binary["dd"] + 1e-12
    ).all()

def main():

    source = read_json(
        ROOT / "joint_calibration_latest.json"
    )

    assert source["season"] == SEASON
    assert source["model_version"] == VERSION

    path = (
        Path(source["output_directory"])
        / "development_probabilities.csv"
    )

    assert fingerprint(path) == source[
        "file_sha256"
    ][path.name]

    raw = pd.read_csv(
        path,
        dtype={"game_id": str},
        low_memory=False,
    )

    assert raw["season"].eq(SEASON).all()
    assert raw["game_id"].str.startswith("00226").all()

    assert not raw.duplicated(
        KEYS + ["method"]
    ).any()

    raw = raw[
        raw["method"].isin(
            ["original", "conditional"]
        )
    ].copy()

    assert raw.groupby(KEYS)[
        "actual_event"
    ].nunique().eq(1).all()

    frame = raw.pivot(
        index=KEYS + ["actual_event"],
        columns="method",
        values="probability",
    ).reset_index()

    frame.columns.name = None

    assert frame[
        ["original", "conditional"]
    ].notna().all().all()

    assert set(frame["target"]) == set(TARGETS)

    assert frame.groupby(
        ["game_id", "player_id"]
    ).size().eq(80).all()

    fitting = frame[
        frame["fold"] == 1
    ].copy()

    evaluation = frame[
        frame["fold"].isin([2, 3])
    ].copy()

    assert len(fitting) > 0
    assert len(evaluation) > 0

    assert (
        pd.to_datetime(fitting["game_date"]).max()
        < pd.to_datetime(evaluation["game_date"]).min()
    )

    assert fitting[
        ["game_id", "player_id"]
    ].drop_duplicates().merge(
        evaluation[
            ["game_id", "player_id"]
        ].drop_duplicates(),
        on=["game_id", "player_id"],
    ).empty

    weights = np.linspace(0, 1, 21)

    comparisons = []

    for weight in weights:

        result = evaluate(
            fitting,
            float(weight),
        )

        comparisons.append({
            "conditional_weight": float(weight),
            "original_weight": float(1-weight),
            "macro_brier": float(
                result["brier"].mean()
            ),
            "macro_log_loss": float(
                result["log_loss"].mean()
            ),
            "macro_ece": float(
                result["ece"].mean()
            ),
        })

    comparisons = pd.DataFrame(comparisons)

    selected = comparisons.sort_values(
        ["macro_brier", "macro_log_loss"]
    ).iloc[0]

    weight = float(
        selected["conditional_weight"]
    )

    baseline = evaluate(
        evaluation, 0.0
    )

    conditional = evaluate(
        evaluation, 1.0
    )

    calibrated = evaluate(
        evaluation, weight
    )

    baseline["method"] = "original"
    conditional["method"] = "conditional"
    calibrated["method"] = "calibration_mixture"

    comparison = pd.concat(
        [baseline, conditional, calibrated],
        ignore_index=True,
    )

    evaluation["probability"] = (
        (1-weight)*evaluation["original"]
        + weight*evaluation["conditional"]
    )

    evaluation["probability_no"] = (
        1-evaluation["probability"]
    )

    verify_probabilities(evaluation)

    positional = []

    for position, group in evaluation.groupby(
        "position"
    ):

        result = evaluate(group, weight)
        result["position"] = position
        positional.append(result)

    positional = pd.concat(
        positional,
        ignore_index=True,
    )

    reliability = []

    for target, group in evaluation.groupby(
        "target"
    ):

        group = group.copy()

        group["probability_bin"] = np.minimum(
            (group["probability"]*10).astype(int),
            9,
        )

        for bin_id, subset in group.groupby(
            "probability_bin"
        ):

            reliability.append({
                "target": target,
                "probability_bin": int(bin_id),
                "observations": len(subset),
                "positive_events": int(
                    subset["actual_event"].sum()
                ),
                "predicted_probability": float(
                    subset["probability"].mean()
                ),
                "observed_frequency": float(
                    subset["actual_event"].mean()
                ),
                "adequate_bin_sample": (
                    len(subset) >= 100
                ),
            })

    reliability = pd.DataFrame(reliability)

    threshold_metrics = []

    for (target, threshold), group in evaluation.groupby(
        ["target", "threshold"]
    ):

        threshold_metrics.append({
            "target": target,
            "threshold": threshold,
            **metrics(
                group["probability"],
                group["actual_event"],
            ),
        })

    threshold_metrics = pd.DataFrame(
        threshold_metrics
    )

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    output = ROOT / "probability_calibration" / stamp
    output.mkdir(parents=True, exist_ok=False)

    files = {
        "weight_selection.csv": comparisons,
        "probability_comparison.csv": comparison,
        "calibration_probabilities.csv": evaluation,
        "positional_metrics.csv": positional,
        "probability_reliability.csv": reliability,
        "threshold_metrics.csv": threshold_metrics,
    }

    hashes = {}

    for name, data in files.items():

        destination = output / name
        data.to_csv(destination, index=False)
        hashes[name] = fingerprint(destination)

    report = {
        "status": "PROBABILITY_CALIBRATION_DEVELOPED",
        "season": SEASON,
        "model_version": VERSION,
        "method": "SHARED_JOINT_DISTRIBUTION_MIXTURE",
        "conditional_weight": weight,
        "original_weight": 1-weight,
        "candidate_weights": len(weights),
        "fitting_player_games": len(
            fitting[
                ["game_id", "player_id"]
            ].drop_duplicates()
        ),
        "evaluation_player_games": len(
            evaluation[
                ["game_id", "player_id"]
            ].drop_duplicates()
        ),
        "evaluation_probability_records": len(
            evaluation
        ),
        "original_macro_brier": float(
            baseline["brier"].mean()
        ),
        "conditional_macro_brier": float(
            conditional["brier"].mean()
        ),
        "mixture_macro_brier": float(
            calibrated["brier"].mean()
        ),
        "original_macro_log_loss": float(
            baseline["log_loss"].mean()
        ),
        "mixture_macro_log_loss": float(
            calibrated["log_loss"].mean()
        ),
        "original_macro_ece": float(
            baseline["ece"].mean()
        ),
        "mixture_macro_ece": float(
            calibrated["ece"].mean()
        ),
        "triple_double_positive_events": int(
            evaluation.loc[
                evaluation["target"] == "td",
                "actual_event"
            ].sum()
        ),
        "probability_bounds": "PASS",
        "threshold_monotonicity": "PASS",
        "dd_td_consistency": "PASS",
        "chronological_separation": "PASS",
        "evaluation_type": "REUSED_HOLDOUT_DEVELOPMENT",
        "independent_validation_complete": False,
        "probabilities_calibrated": False,
        "strict_training_approved": False,
        "website_model_changed": False,
        "source_sha256": fingerprint(path),
        "output_directory": str(output.resolve()),
        "file_sha256": hashes,
    }

    (output / "report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    (ROOT / "probability_calibration_latest.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n===== SELECTED CALIBRATION WEIGHT =====")
    print(selected.to_string())

    print("\n===== PROBABILITY COMPARISON =====")

    print(comparison[
        [
            "target", "method", "brier",
            "log_loss", "ece", "positive_events"
        ]
    ].round(5).to_string(index=False))

    print("\n===== CALIBRATION REPORT =====")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
