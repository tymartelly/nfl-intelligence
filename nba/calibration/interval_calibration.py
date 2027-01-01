from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import numpy as np
import pandas as pd

from nba.calibration.joint_calibration import (
    load_inputs,
    ConditionalJointEngine,
    verify_draws,
    COMPONENTS,
    NUMERICAL,
    TARGETS,
    SIMULATIONS,
    JointProbabilityEngine,
)

ROOT = Path("data/nba/reports")
SEASON = "2026-27"
VERSION = "nba-2026-27-experimental-v1"

LEVELS = [50, 80, 90, 95]
KEYS = ["game_id", "player_id"]

def fingerprint(path):
    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest().upper()

def read_json(path):
    return json.loads(
        Path(path).read_text(
            encoding="utf-8-sig"
        )
    )

class MixtureJointEngine:

    def __init__(
        self,
        training,
        original_residuals,
        conditional_weight,
    ):

        self.original = JointProbabilityEngine(
            original_residuals
        )

        self.conditional = ConditionalJointEngine(
            training,
            mode="conditional",
        )

        self.weight = float(conditional_weight)

        if not 0 <= self.weight <= 1:
            raise ValueError("Invalid mixture weight")

    def simulate(
        self,
        projections,
        minutes,
        seed=42,
    ):

        original = self.original.simulate(
            projections,
            seed=seed,
        )

        conditional = self.conditional.simulate(
            projections,
            minutes,
            seed=seed,
        )

        rng = np.random.default_rng(
            seed + 1
        )

        # Use the same mixture assignment for
        # every statistical component.

        n_conditional = int(round(
            SIMULATIONS * self.weight
        ))

        mask = np.zeros(
            SIMULATIONS,
            dtype=bool,
        )

        mask[:n_conditional] = True
        rng.shuffle(mask)

        draws = {
            target: np.where(
                mask,
                conditional[target],
                original[target],
            )
            for target in TARGETS
        }

        verify_draws(draws)

        return draws

def raw_intervals(draws):

    results = {}

    for target in NUMERICAL:

        values = draws[target]

        results[target] = {}

        for level in LEVELS:

            tail = (1-level/100) / 2

            lower = float(np.quantile(
                values,
                tail,
                method="inverted_cdf",
            ))

            upper = float(np.quantile(
                values,
                1-tail,
                method="inverted_cdf",
            ))

            results[target][level] = (
                lower, upper
            )

    return results

def generate_records(data, engine):

    records = []

    for row in data.to_dict("records"):

        projections = {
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

        draws = engine.simulate(
            projections,
            row["projected_minutes_baseline"],
            seed=seed,
        )

        intervals = raw_intervals(draws)

        for target in NUMERICAL:

            for level in LEVELS:

                lower, upper = intervals[
                    target
                ][level]

                records.append({
                    "season": SEASON,
                    "game_id": row["game_id"],
                    "player_id": row["player_id"],
                    "game_date": row["game_date"],
                    "position": row["position"],
                    "target": target,
                    "level": level,
                    "actual": float(row[target]),
                    "simulation_mean": float(
                        draws[target].mean()
                    ),
                    "raw_lower": lower,
                    "raw_upper": upper,
                })

    return pd.DataFrame(records)

def fit_corrections(records):

    corrections = {}

    for target in NUMERICAL:

        corrections[target] = {}

        for level in LEVELS:

            rows = records[
                (records["target"] == target)
                & (records["level"] == level)
            ]

            assert len(rows) >= 200

            # Negative scores allow interval
            # contraction when justified.

            scores = np.maximum(
                rows["raw_lower"].to_numpy()
                - rows["actual"].to_numpy(),
                rows["actual"].to_numpy()
                - rows["raw_upper"].to_numpy(),
            )

            assert np.isfinite(scores).all()

            n = len(scores)

            rank = int(np.ceil(
                (n+1) * level/100
            ))

            rank = min(max(rank, 1), n)

            correction = float(
                np.sort(scores)[rank-1]
            )

            corrections[target][str(level)] = (
                correction
            )

    return corrections

def apply_corrections(
    intervals,
    corrections,
):

    output = {}

    for target in NUMERICAL:

        output[target] = {}

        previous_lower = None
        previous_upper = None

        for level in LEVELS:

            lower, upper = intervals[
                target
            ][level]

            adjustment = corrections[
                target
            ][str(level)]

            # Prevent inverted intervals.
            adjustment = max(
                adjustment,
                -(upper-lower)/2,
            )

            lower = max(
                0.0,
                float(np.floor(
                    lower-adjustment
                )),
            )

            upper = float(np.ceil(
                upper+adjustment
            ))

            # Higher confidence levels must
            # contain lower confidence levels.

            if previous_lower is not None:

                lower = min(
                    lower, previous_lower
                )

                upper = max(
                    upper, previous_upper
                )

            assert lower <= upper

            output[target][level] = (
                lower, upper
            )

            previous_lower = lower
            previous_upper = upper

    return output

def correct_records(records, corrections):

    output = []

    for (_, _), group in records.groupby(KEYS):

        intervals = {}

        for row in group.to_dict("records"):

            intervals.setdefault(
                row["target"], {}
            )[row["level"]] = (
                row["raw_lower"],
                row["raw_upper"],
            )

        corrected = apply_corrections(
            intervals,
            corrections,
        )

        for row in group.to_dict("records"):

            lower, upper = corrected[
                row["target"]
            ][row["level"]]

            row["corrected_lower"] = lower
            row["corrected_upper"] = upper

            row["raw_covered"] = (
                row["raw_lower"]
                <= row["actual"]
                <= row["raw_upper"]
            )

            row["corrected_covered"] = (
                lower <= row["actual"] <= upper
            )

            row["raw_width"] = (
                row["raw_upper"]
                - row["raw_lower"]
            )

            row["corrected_width"] = (
                upper-lower
            )

            alpha = 1-row["level"]/100

            for method in ["raw", "corrected"]:

                lo = row[f"{method}_lower"]
                hi = row[f"{method}_upper"]
                actual = row["actual"]

                row[f"{method}_interval_score"] = (
                    hi-lo
                    + (2/alpha)*max(lo-actual, 0)
                    + (2/alpha)*max(actual-hi, 0)
                )

            output.append(row)

    return pd.DataFrame(output)

def summarize(records, positional=False):

    grouping = ["target", "level"]

    if positional:
        grouping.append("position")

    return records.groupby(
        grouping,
        dropna=False,
    ).agg(
        player_games=("player_id", "size"),
        raw_coverage=("raw_covered", "mean"),
        corrected_coverage=(
            "corrected_covered", "mean"
        ),
        raw_width=("raw_width", "mean"),
        corrected_width=(
            "corrected_width", "mean"
        ),
        raw_interval_score=(
            "raw_interval_score", "mean"
        ),
        corrected_interval_score=(
            "corrected_interval_score", "mean"
        ),
    ).reset_index()

def main():

    data, residuals, dataset_report = (
        load_inputs()
    )

    probability_report = read_json(
        ROOT / "probability_calibration_latest.json"
    )

    assert probability_report["season"] == SEASON

    assert probability_report[
        "model_version"
    ] == VERSION

    weight = float(
        probability_report[
            "conditional_weight"
        ]
    )

    # Freeze the conditional residual library
    # before the interval-fitting period.

    training = data[
        data["game_date"]
        < pd.Timestamp("2026-12-24")
    ].copy()

    fitting = data[
        data["game_date"].between(
            "2026-12-24",
            "2026-12-26",
        )
    ].copy()

    evaluation = data[
        data["game_date"].between(
            "2026-12-27",
            "2026-12-28",
        )
    ].copy()

    assert len(training) == 1521
    assert len(fitting) == 279
    assert len(evaluation) == 348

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
            b[KEYS],
            on=KEYS,
        ).empty

    engine = MixtureJointEngine(
        training,
        residuals,
        weight,
    )

    print(
        "Generating interval fitting records...",
        flush=True,
    )

    fitting_records = generate_records(
        fitting,
        engine,
    )

    corrections = fit_corrections(
        fitting_records
    )

    print(
        "Generating interval evaluation records...",
        flush=True,
    )

    evaluation_records = generate_records(
        evaluation,
        engine,
    )

    corrected = correct_records(
        evaluation_records,
        corrections,
    )

    metrics = summarize(corrected)

    positional = summarize(
        corrected,
        positional=True,
    )

    assert corrected[
        "corrected_lower"
    ].ge(0).all()

    assert (
        corrected["corrected_lower"]
        <= corrected["corrected_upper"]
    ).all()

    # Verify nested intervals.

    for _, group in corrected.groupby(
        KEYS + ["target"]
    ):

        group = group.sort_values("level")

        assert group[
            "corrected_lower"
        ].diff().dropna().le(0).all()

        assert group[
            "corrected_upper"
        ].diff().dropna().ge(0).all()

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    output = ROOT / "interval_calibration" / stamp
    output.mkdir(parents=True, exist_ok=False)

    files = {
        "interval_fitting_records.csv":
            fitting_records,
        "interval_evaluation_records.csv":
            corrected,
        "interval_comparison.csv":
            metrics,
        "positional_interval_comparison.csv":
            positional,
        "frozen_conditional_library.csv":
            training,
        "frozen_original_library.csv":
            residuals,
    }

    hashes = {}

    for name, frame in files.items():

        path = output / name
        frame.to_csv(path, index=False)
        hashes[name] = fingerprint(path)

    configuration = {
        "season": SEASON,
        "model_version": VERSION,
        "calibration_version":
            "nba-v1-calibration-candidate-1",
        "conditional_weight": weight,
        "original_weight": 1-weight,
        "levels": LEVELS,
        "corrections": corrections,
        "simulations": SIMULATIONS,
        "conditional_library":
            "frozen_conditional_library.csv",
        "original_library":
            "frozen_original_library.csv",
        "conditional_library_sha256":
            hashes["frozen_conditional_library.csv"],
        "original_library_sha256":
            hashes["frozen_original_library.csv"],
        "independently_validated": False,
        "production_approved": False,
    }

    config_path = (
        output / "calibration_configuration.json"
    )

    config_path.write_text(
        json.dumps(configuration, indent=2),
        encoding="utf-8",
    )

    hashes[config_path.name] = fingerprint(
        config_path
    )

    report = {
        "status":
            "INTERVAL_CALIBRATION_DEVELOPED",
        "season": SEASON,
        "model_version": VERSION,
        "calibration_version":
            configuration["calibration_version"],
        "conditional_weight": weight,
        "original_weight": 1-weight,
        "conditional_training_records":
            len(training),
        "interval_fitting_player_games":
            len(fitting),
        "interval_evaluation_player_games":
            len(evaluation),
        "interval_evaluation_records":
            len(corrected),
        "numerical_targets": NUMERICAL,
        "interval_levels": LEVELS,
        "nested_intervals": "PASS",
        "nonnegative_intervals": "PASS",
        "joint_simulation_consistency": "PASS",
        "chronological_separation": "PASS",
        "evaluation_type":
            "REUSED_HOLDOUT_DEVELOPMENT",
        "independent_validation_complete": False,
        "probabilities_calibrated": False,
        "intervals_independently_calibrated": False,
        "strict_training_approved": False,
        "website_model_changed": False,
        "output_directory":
            str(output.resolve()),
        "file_sha256": hashes,
    }

    (output / "report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    (
        ROOT / "interval_calibration_latest.json"
    ).write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n===== 80% INTERVAL COMPARISON =====")

    print(
        metrics[
            metrics["level"] == 80
        ].round(4).to_string(index=False)
    )

    print("\n===== ALL INTERVAL LEVELS =====")
    print(metrics.round(4).to_string(index=False))

    print("\n===== INTERVAL CORRECTIONS =====")
    print(json.dumps(corrections, indent=2))

    print("\n===== INTERVAL CALIBRATION REPORT =====")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
