from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
import streamlit as st

from nba.calibration.interval_calibration import (
    MixtureJointEngine,
    raw_intervals,
    apply_corrections,
)
from nba.models.joint_probability import (
    JointProbabilityEngine,
    COMPONENTS,
)
from nba.config import resolve_portable_path, resolve_report_paths

REPORTS = Path("data/nba/reports")

EXPECTED_CONFIG = (
    "3AC04DEBCE02C19CAA8B491219F1E631B"
    "D97A3E274B31496E9C322CD06288AC9"
)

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

def load_calibration():

    historical = read_json(
        REPORTS / "historical_calibration_latest.json"
    )

    assert historical["status"] == (
        "HISTORICAL_WALK_FORWARD_CALIBRATION_COMPLETE"
    )

    assert historical["season"] == "2026-27"
    assert historical["chronological_checks"] == "PASS"
    assert historical["joint_consistency"] == "PASS"

    assert historical["evaluated_player_games"] >= 1000
    assert historical["evaluated_distinct_games"] >= 50

    metrics = historical["macro_probability_metrics"]

    for metric in ["brier", "log_loss", "ece"]:

        assert (
            metrics["calibration_candidate"][metric]
            < metrics["original_v1"][metric]
        )

    frozen = resolve_report_paths(read_json(
        REPORTS / "interval_calibration_latest.json"
    ))

    directory = resolve_portable_path(frozen["output_directory"])

    config_path = (
        directory / "calibration_configuration.json"
    )

    assert fingerprint(config_path) == EXPECTED_CONFIG

    assert historical["configuration_sha256"] == (
        EXPECTED_CONFIG
    )

    config = read_json(config_path)

    assert config["season"] == "2026-27"

    assert config["model_version"] == (
        "nba-2026-27-experimental-v1"
    )

    assert config["calibration_version"] == (
        "nba-v1-calibration-candidate-1"
    )

    assert config["conditional_weight"] == 0.9
    assert config["simulations"] == 10000
    assert config["levels"] == LEVELS

    conditional_path = (
        directory / config["conditional_library"]
    )

    original_path = (
        directory / config["original_library"]
    )

    assert fingerprint(conditional_path) == (
        config["conditional_library_sha256"]
    )

    assert fingerprint(original_path) == (
        config["original_library_sha256"]
    )

    return (
        config,
        conditional_path,
        original_path,
        historical,
    )

@st.cache_resource(show_spinner=False)
def build_engines(
    conditional_path,
    original_path,
    conditional_hash,
    original_hash,
    configuration_hash,
):

    config, _, _, _ = load_calibration()

    assert configuration_hash == EXPECTED_CONFIG

    assert fingerprint(conditional_path) == (
        conditional_hash
    )

    assert fingerprint(original_path) == (
        original_hash
    )

    conditional = pd.read_csv(
        conditional_path,
        dtype={"game_id": str},
    )

    residuals = pd.read_csv(
        original_path,
        dtype={"game_id": str},
    )

    return (
        JointProbabilityEngine(residuals),
        MixtureJointEngine(
            conditional,
            residuals,
            config["conditional_weight"],
        ),
    )

def calculate_projection(
    game,
    player,
    target,
    means,
    minutes,
    method,
    level,
):

    config, conditional, original, report = (
        load_calibration()
    )

    assert level in LEVELS

    original_engine, calibrated_engine = (
        build_engines(
            str(conditional),
            str(original),
            config["conditional_library_sha256"],
            config["original_library_sha256"],
            EXPECTED_CONFIG,
        )
    )

    assert set(means) == set(COMPONENTS)

    assert np.isfinite(
        list(means.values())
    ).all()

    assert all(
        value >= 0 for value in means.values()
    )

    seed = int.from_bytes(
        hashlib.sha256(
            f"{game}:{player}".encode()
        ).digest()[:4],
        "big",
    )

    if method == "Provisional calibrated":

        assert np.isfinite(float(minutes))

        draws = calibrated_engine.simulate(
            means,
            float(minutes),
            seed=seed,
        )

        intervals = apply_corrections(
            raw_intervals(draws),
            config["corrections"],
        )

    elif method == "Original V1":

        draws = original_engine.simulate(
            means,
            seed=seed,
        )

        intervals = raw_intervals(draws)

    else:
        raise ValueError("Unsupported engine.")

    assert np.array_equal(
        draws["pra"],
        draws["pts"]
        + draws["ast"]
        + draws["reb"],
    )

    assert (
        draws["td"] <= draws["dd"]
    ).all()

    if target in ("dd", "td"):

        lower = np.nan
        upper = np.nan

    else:

        lower, upper = intervals[target][level]

        assert 0 <= lower <= upper

    projection = float(draws[target].mean())

    if target in ("dd", "td"):

        hit_threshold = 1

    else:

        hit_threshold = max(
            1, int(np.floor(projection + 0.5))
        )

    hit_probability = float(
        np.mean(draws[target] >= hit_threshold)
    )

    assert 0.0 <= hit_probability <= 1.0

    return {
        "hit_probability": hit_probability,
        "hit_threshold": hit_threshold,
        "projection": projection,
        "lower": lower,
        "upper": upper,
        "level": level,
        "method": method,
        "simulations": 10000,
        "independently_validated": False,
    }

def render_validation_summary():

    _, _, _, report = load_calibration()

    metrics = report["macro_probability_metrics"]

    original = metrics["original_v1"]
    candidate = metrics["calibration_candidate"]

    with st.expander("Calibration performance"):

        st.caption(
            "Historical walk-forward evaluation: "
            "1,228 player-games across 57 NBA games. "
            "These results are retrospective diagnostics, "
            "not independent prospective validation."
        )

        a, b, c = st.columns(3)

        a.metric(
            "Brier improvement",
            f"{100*(1-candidate['brier']/original['brier']):.2f}%",
        )

        b.metric(
            "Log loss improvement",
            f"{100*(1-candidate['log_loss']/original['log_loss']):.2f}%",
        )

        c.metric(
            "Calibration error reduction",
            f"{100*(1-candidate['ece']/original['ece']):.2f}%",
        )

        st.caption(
            "Probability accuracy improved in 8 of 9 "
            "categories. Triple-double results remain "
            "less reliable due to limited positive events."
        )
