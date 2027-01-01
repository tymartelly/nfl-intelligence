from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path("data/nba/reports")
SEASON = "2026-27"

TARGETS = [
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td"
]

COMPONENTS = [
    "pts", "ast", "reb",
    "fg3m", "stl", "blk"
]

KEYS = ["game_id", "player_id"]

POSITIONS = ["PG", "SG", "SF", "PF", "C"]

def fingerprint(path):
    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest().upper()

def read_report(name):
    return json.loads(
        (ROOT / name).read_text(
            encoding="utf-8-sig"
        )
    )

def read_verified(path, expected):
    path = Path(path)

    assert fingerprint(path) == expected.upper(), (
        f"Fingerprint mismatch: {path}"
    )

    df = pd.read_csv(
        path,
        dtype={"game_id": str},
        low_memory=False,
    )

    if "game_id" in df:
        assert df["game_id"].str.startswith(
            "00226"
        ).all()

    if "season" in df:
        assert df["season"].eq(SEASON).all()

    return df

def probability_metrics(frame):
    p = frame["probability_yes"].to_numpy(float)
    y = frame["actual_event"].to_numpy(float)

    assert np.isfinite(p).all()
    assert np.isin(y, [0, 1]).all()
    assert ((p >= 0) & (p <= 1)).all()

    clipped = np.clip(p, 1e-6, 1 - 1e-6)

    bins = np.minimum(
        (p * 10).astype(int), 9
    )

    ece = 0.0

    for b in range(10):
        mask = bins == b

        if mask.any():
            ece += (
                mask.mean()
                * abs(p[mask].mean() - y[mask].mean())
            )

    return {
        "player_games": len(
            frame[KEYS].drop_duplicates()
        ),
        "threshold_observations": len(frame),
        "positive_events": int(y.sum()),
        "brier_score": float(
            np.mean((p - y) ** 2)
        ),
        "log_loss": float(
            -np.mean(
                y * np.log(clipped)
                + (1-y) * np.log(1-clipped)
            )
        ),
        "ece": float(ece),
        "predicted_rate": float(p.mean()),
        "observed_rate": float(y.mean()),
    }

def main():

    probability_report = read_report(
        "nba10_probability_latest.json"
    )

    unified_report = read_report(
        "nba09_unified_latest.json"
    )

    research_report = read_report(
        "full_season_research_latest.json"
    )

    probability_dir = Path(
        probability_report["output_directory"]
    )

    unified_dir = Path(
        unified_report["output_directory"]
    )

    research_dir = Path(
        research_report["output_directory"]
    )

    probabilities = read_verified(
        probability_dir / "holdout_probabilities.csv",
        "19A321BE4E21CB6414050D317D6F79B23BD767872C24EFE965A690C6A9666409",
    )

    projections = read_verified(
        unified_dir / "unified_holdout_projections.csv",
        "0C65D4CC622AE7FA73C35CE19F715AB6AFDBCCF13B7F452BD5F249252CBD5FB5"
    )

    history = read_verified(
        research_dir / "authoritative_baseline_history.csv",
        "11BB205E6011F020C802BE28DA50B8F482F892AAD00A8E87ABE9D99B9FE4B97F",
    )

    roles = read_verified(
        research_dir / "historical_role_classifications.csv",
        "56EE6BBEAD79746B93798D413BDA3CB3A754CD57BB169B076580D63CEEDF0DA5",
    )

    residuals = read_verified(
        probability_dir / "residual_library.csv",
        probability_report["residual_library_sha256"],
    )

    features = read_verified(
        research_dir / "historical_model_candidates.csv",
        "73A417ECCFDE6F3E23EE26A257C622029F8D3AB51572E1807BBC454EF39D56F0",
    )

    assert not probabilities.duplicated(
        KEYS + ["target", "threshold"]
    ).any()

    assert not projections.duplicated(KEYS).any()
    assert not history.duplicated(KEYS).any()
    assert not roles.duplicated(KEYS).any()
    assert not residuals.duplicated(KEYS).any()
    assert not features.duplicated(KEYS).any()

    assert set(probabilities["target"]) == set(TARGETS)

    assert projections["model_version"].eq(
        "nba-2026-27-experimental-v1"
    ).all()

    dates = pd.to_datetime(
        probabilities["game_date"]
    )

    assert dates.min() >= pd.Timestamp("2026-12-15")
    assert dates.max() <= pd.Timestamp("2026-12-28")

    overlap = probabilities[KEYS].drop_duplicates().merge(
        residuals[KEYS],
        on=KEYS,
        how="inner",
    )

    assert overlap.empty

    residual_dates = residuals[KEYS].merge(
        history[KEYS + ["game_date"]],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    assert residual_dates["game_date"].notna().all()

    assert pd.to_datetime(
        residual_dates["game_date"]
    ).max() < dates.min()

    assert probabilities.groupby(KEYS).size().eq(
        80
    ).all()

    assert np.allclose(
        probabilities["probability_yes"]
        + probabilities["probability_no"],
        1.0,
    )

    actual_long = history[
        KEYS + TARGETS
    ].melt(
        id_vars=KEYS,
        var_name="target",
        value_name="verified_actual",
    )

    probabilities = probabilities.merge(
        actual_long,
        on=KEYS + ["target"],
        how="left",
        validate="many_to_one",
    )

    assert probabilities["verified_actual"].notna().all()

    assert np.allclose(
        probabilities["actual_value"],
        probabilities["verified_actual"],
    )

    assert np.array_equal(
        probabilities["actual_event"].to_numpy(),
        (
            probabilities["actual_value"]
            >= probabilities["threshold"]
        ).astype(int).to_numpy(),
    )

    role_columns = KEYS + ["estimated_position"]

    probabilities = probabilities.merge(
        roles[role_columns],
        on=KEYS,
        how="left",
        validate="many_to_one",
    )

    probabilities["position"] = (
        probabilities["estimated_position"]
        .fillna("UNRESOLVED")
    )

    assert probabilities["position"].isin(
        POSITIONS + ["UNRESOLVED"]
    ).all()

    context_columns = KEYS + [
        "projected_minutes_baseline",
        "prior_player_games",
    ] + [
        f"season_{t}_std"
        for t in COMPONENTS
    ]

    eligible = projections[
        projections["prediction_status"]
        == "EXPERIMENTAL_RESEARCH_ONLY"
    ].copy()

    assert len(eligible) == 2148

    calibration = eligible.merge(
        history[KEYS + TARGETS],
        on=KEYS,
        how="inner",
        validate="one_to_one",
    )

    assert len(calibration) == len(eligible)

    calibration = calibration.merge(
        features[context_columns].drop(
            columns=["prior_player_games"]
        ),
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    calibration = calibration.merge(
        roles[role_columns],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    calibration["position"] = (
        calibration["estimated_position"]
        .fillna("UNRESOLVED")
    )

    for target in COMPONENTS:

        calibration[f"{target}_residual"] = (
            calibration[target]
            - calibration[f"{target}_projection"]
        )

    residual_columns = [
        f"{t}_residual" for t in COMPONENTS
    ]

    assert np.isfinite(
        calibration[residual_columns]
        .to_numpy(float)
    ).all()

    metrics = []

    for target in TARGETS:

        rows = probabilities[
            probabilities["target"] == target
        ]

        groups = [("ALL", rows)]

        groups += list(
            rows.groupby("position")
        )

        for position, frame in groups:

            result = probability_metrics(frame)

            result["target"] = target
            result["position"] = position

            unique = frame.drop_duplicates(KEYS)

            if target not in ["dd", "td"]:

                result["interval_80_coverage"] = float(
                    (
                        (
                            unique["actual_value"]
                            >= unique["interval_80_lower"]
                        )
                        & (
                            unique["actual_value"]
                            <= unique["interval_80_upper"]
                        )
                    ).mean()
                )

                result["interval_80_width"] = float(
                    (
                        unique["interval_80_upper"]
                        - unique["interval_80_lower"]
                    ).mean()
                )

            metrics.append(result)

    metrics = pd.DataFrame(metrics)

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    output = ROOT / "calibration" / stamp
    output.mkdir(parents=True, exist_ok=False)

    files = {
        "calibration_player_games.csv": calibration,
        "calibration_probabilities.csv": probabilities,
        "uncalibrated_baseline_metrics.csv": metrics,
    }

    hashes = {}

    for name, frame in files.items():

        path = output / name

        frame.to_csv(path, index=False)

        hashes[name] = fingerprint(path)

    report = {
        "status": "CALIBRATION_DATASET_READY",
        "season": SEASON,
        "model_version": "nba-2026-27-experimental-v1",
        "calibration_player_games": len(calibration),
        "probability_records": len(probabilities),
        "residual_library_records": len(residuals),
        "residual_calibration_overlap": len(overlap),
        "calibration_start": str(dates.min().date()),
        "calibration_end": str(dates.max().date()),
        "targets": TARGETS,
        "positions": POSITIONS,
        "position_counts": {
            str(k): int(v)
            for k, v in calibration[
                "position"
            ].value_counts().items()
        },
        "evaluation_type": "REUSED_HOLDOUT_CALIBRATION_DEVELOPMENT",
        "independent_validation_complete": False,
        "probabilities_calibrated": False,
        "strict_training_approved": False,
        "output_directory": str(output.resolve()),
        "file_sha256": hashes,
    }

    (output / "report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    (ROOT / "calibration_dataset_latest.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n===== BASELINE CALIBRATION METRICS =====")

    print(
        metrics[
            metrics["position"] == "ALL"
        ].round(4).to_string(index=False)
    )

    print("\n===== CALIBRATION DATASET =====")
    print(json.dumps(report, indent=2))

    print("\nPASS: Season isolation")
    print("PASS: Original residual separation")
    print("PASS: Actual outcome reconciliation")
    print("PASS: Unique prediction records")
    print("PASS: V1 model isolation")
    print("PASS: Positional evaluation dataset")
    print("PASS: Original models unchanged")

if __name__ == "__main__":
    main()

