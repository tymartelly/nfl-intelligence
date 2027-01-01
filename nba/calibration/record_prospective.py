from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import uuid
import shutil

import numpy as np
import pandas as pd
import duckdb

from nba.calibration.interval_calibration import (
    MixtureJointEngine,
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
ARCHIVE = ROOT / "calibration_tracking"

KEYS = ["game_id", "player_id"]

def fingerprint(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()

def read_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8-sig")
    )

def fresh(value):
    age = (
        pd.Timestamp.now(tz="UTC")
        - pd.Timestamp(value)
    ).total_seconds() / 60

    assert 0 <= age <= 15, (
        f"Source snapshot stale: {age:.2f} minutes."
    )

def main():

    ARCHIVE.mkdir(parents=True, exist_ok=True)

    working = read_json(
        REPORTS / "nba13_working_database.json"
    )

    preview = read_json(
        REPORTS / "nba13_preview_latest.json"
    )

    frozen = read_json(
        REPORTS / "interval_calibration_latest.json"
    )

    assert preview["status"] == (
        "PROSPECTIVE_RESEARCH_PREVIEW_READY"
    )

    assert frozen["status"] == (
        "INTERVAL_CALIBRATION_DEVELOPED"
    )

    assert working["season"] == "2026-27"
    assert preview["season"] == "2026-27"

    database = Path(working["database"])

    protected = [
        Path("data/nfl_intelligence.duckdb"),
        Path("data/current/nfl_current.duckdb"),
        ROOT / "nba_current.duckdb",
        ROOT / "tracking/nba_predictions.duckdb",
        Path(working["protected_source"]),
        database,
    ]

    before = {
        str(p): fingerprint(p)
        for p in protected
    }

    assert fingerprint(database) == (
        working["database_sha256"]
    )

    assert preview["database_sha256"] == (
        working["database_sha256"]
    )

    fresh(preview["as_of"])

    manifest = Path(working["core_manifest"])

    assert fingerprint(manifest) == (
        working["core_manifest_sha256"]
    )

    # Reuse the activation module's verified
    # source freshness checks.
    from nba.activate_experimental import (
        verify_protected,
    )

    verify_protected()

    directory = Path(preview["directory"])

    frames = {}

    for name, expected in (
        preview["file_sha256"].items()
    ):

        path = directory / f"{name}.csv"

        assert fingerprint(path) == expected

        frames[name] = pd.read_csv(
            path,
            dtype={"game_id": str},
        )

    config_dir = Path(
        frozen["output_directory"]
    )

    config_path = (
        config_dir / "calibration_configuration.json"
    )

    config_hash = fingerprint(config_path)

    assert config_hash == (
        frozen["file_sha256"][
            "calibration_configuration.json"
        ]
    )

    config = read_json(config_path)

    assert config["season"] == "2026-27"

    assert config["calibration_version"] == (
        "nba-v1-calibration-candidate-1"
    )

    assert config["conditional_weight"] == 0.9
    assert config["simulations"] == 10000

    conditional_path = (
        config_dir / config["conditional_library"]
    )

    original_path = (
        config_dir / config["original_library"]
    )

    assert fingerprint(conditional_path) == (
        config["conditional_library_sha256"]
    )

    assert fingerprint(original_path) == (
        config["original_library_sha256"]
    )

    conditional = pd.read_csv(
        conditional_path,
        dtype={"game_id": str},
    )

    residuals = pd.read_csv(
        original_path,
        dtype={"game_id": str},
    )

    original = JointProbabilityEngine(residuals)

    calibrated = MixtureJointEngine(
        conditional,
        residuals,
        config["conditional_weight"],
    )

    projections = frames["projections"].copy()

    projections = projections[
        projections["prior_player_games"] >= 5
    ].copy()

    component_columns = [
        f"{t}_projection" for t in COMPONENTS
    ]

    assert np.isfinite(
        projections[component_columns]
        .to_numpy(dtype=float)
    ).all()

    players = projections[
        KEYS + [
            "prior_player_games",
        ] + component_columns
    ].merge(
        frames["candidates"][
            KEYS + [
                "team_id",
                "opponent_id",
                "scheduled_tipoff_utc",
            ]
        ],
        on=KEYS,
        validate="one_to_one",
    )

    players = players.merge(
        frames["features"][
            KEYS + ["projected_minutes_baseline"]
        ],
        on=KEYS,
        validate="one_to_one",
    )

    players = players.merge(
        frames["roles"][
            KEYS + ["estimated_position"]
        ],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    players["estimated_position"] = (
        players["estimated_position"]
        .fillna("UNRESOLVED")
    )

    players["scheduled_tipoff_utc"] = (
        pd.to_datetime(
            players["scheduled_tipoff_utc"],
            utc=True,
        )
    )

    players = players[
        players["scheduled_tipoff_utc"]
        > pd.Timestamp.now(tz="UTC")
    ].copy()

    assert np.isfinite(
        players["projected_minutes_baseline"]
    ).all()

    # Never replace previously recorded player-games.
    existing = set()

    for path in ARCHIVE.glob(
        "*/player_games.csv"
    ):

        old = pd.read_csv(
            path,
            dtype={"game_id": str},
        )

        existing.update(
            zip(old["game_id"], old["player_id"])
        )

    players = players[
        [
            (g, p) not in existing
            for g, p in zip(
                players["game_id"],
                players["player_id"],
            )
        ]
    ].copy()

    assert len(players) > 0, (
        "No new eligible player-games."
    )

    assert not players.duplicated(KEYS).any()

    run_id = str(uuid.uuid4())

    point_records = []
    interval_records = []
    probability_records = []

    print(
        "Generating paired predictions:",
        len(players),
        flush=True,
    )

    for row in players.to_dict("records"):

        means = {
            t: float(row[f"{t}_projection"])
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

        original_draws = original.simulate(
            means,
            seed=seed,
        )

        calibrated_draws = calibrated.simulate(
            means,
            float(row["projected_minutes_baseline"]),
            seed=seed,
        )

        for method, draws in [
            ("original_v1", original_draws),
            ("calibration_candidate", calibrated_draws),
        ]:

            identity = {
                "run_id": run_id,
                "season": "2026-27",
                "game_id": row["game_id"],
                "player_id": int(row["player_id"]),
                "team_id": int(row["team_id"]),
                "position": row["estimated_position"],
                "method": method,
                "conditional_on_playing": True,
                "availability_status": "UNVERIFIED",
            }

            intervals = raw_intervals(draws)

            if method == "calibration_candidate":

                intervals = apply_corrections(
                    intervals,
                    config["corrections"],
                )

            for target, thresholds in (
                THRESHOLDS.items()
            ):

                values = draws[target]

                point_records.append({
                    **identity,
                    "target": target,
                    "projected_value": float(
                        values.mean()
                    ),
                })

                previous = 1.0

                for threshold in thresholds:

                    probability = float(
                        (values >= threshold).mean()
                    )

                    assert 0 <= probability <= previous
                    previous = probability

                    probability_records.append({
                        **identity,
                        "target": target,
                        "threshold": threshold,
                        "probability_yes": probability,
                        "probability_no": 1-probability,
                        "simulations": 10000,
                    })

                if target in intervals:

                    for level, bounds in (
                        intervals[target].items()
                    ):

                        lower, upper = bounds

                        assert 0 <= lower <= upper

                        interval_records.append({
                            **identity,
                            "target": target,
                            "level": int(level),
                            "lower": float(lower),
                            "upper": float(upper),
                        })

    n = len(players)

    assert len(point_records) == n * 2 * 9
    assert len(interval_records) == n * 2 * 7 * 4
    assert len(probability_records) == n * 2 * 80

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    temporary = ARCHIVE / f".pending_{stamp}"
    output = ARCHIVE / stamp

    temporary.mkdir(exist_ok=False)

    try:

        files = {
            "player_games.csv": players,
            "point_predictions.csv":
                pd.DataFrame(point_records),
            "interval_predictions.csv":
                pd.DataFrame(interval_records),
            "probability_predictions.csv":
                pd.DataFrame(probability_records),
        }

        hashes = {}

        for name, frame in files.items():

            path = temporary / name

            frame.to_csv(path, index=False)

            hashes[name] = fingerprint(path)

        assert before == {
            str(p): fingerprint(p)
            for p in protected
        }

        assert fingerprint(config_path) == config_hash

        fresh(preview["as_of"])

        now = pd.Timestamp.now(tz="UTC")

        assert (
            players["scheduled_tipoff_utc"] > now
        ).all(), "A game has already started."

        report = {
            "status":
                "PAIRED_PROSPECTIVE_PREDICTIONS_RECORDED",
            "run_id": run_id,
            "season": "2026-27",
            "recorded_at": now.isoformat(),
            "feature_cutoff": preview["as_of"],
            "directory": str(output.resolve()),
            "database_sha256":
                working["database_sha256"],
            "core_manifest_sha256":
                working["core_manifest_sha256"],
            "preview_file_sha256":
                preview["file_sha256"],
            "configuration_sha256": config_hash,
            "conditional_library_sha256":
                config["conditional_library_sha256"],
            "original_library_sha256":
                config["original_library_sha256"],
            "model_version": config["model_version"],
            "calibration_version":
                config["calibration_version"],
            "paired_player_games": n,
            "distinct_games":
                players["game_id"].nunique(),
            "point_records": len(point_records),
            "interval_records": len(interval_records),
            "probability_records":
                len(probability_records),
            "file_sha256": hashes,
            "protected_databases": "PASS",
            "independent_validation_complete": False,
            "production_approved": False,
            "strict_training_approved": False,
            "website_model_changed": False,
        }

        (temporary / "report.json").write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )

        assert (
            players["scheduled_tipoff_utc"]
            > pd.Timestamp.now(tz="UTC")
        ).all()

        temporary.rename(output)

    except Exception:

        if temporary.exists():
            shutil.rmtree(temporary)

        raise

    (
        REPORTS / "calibration_tracking_latest.json"
    ).write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n===== PAIRED CALIBRATION TRACKING =====")
    print(json.dumps(report, indent=2))

    print("\nPASS: Paired predictions recorded.")
    print("PASS: Predictions recorded before tipoff.")
    print("PASS: Protected databases unchanged.")
    print("PASS: Original website model preserved.")

if __name__ == "__main__":
    main()
