"""Integrated synthetic simulation research engine."""

import hashlib
import json

import numpy as np

from player_simulation_config import (
    SimulationConfig,
    export_simulation_config,
)

from player_simulation_distributions import (
    sample_synthetic_distribution,
)

from player_simulation_uncertainty import (
    summarize_simulation,
    build_convergence_report,
)

VERSION = "1.0.0"


def fingerprint_samples(samples):

    values = np.asarray(samples)

    digest = hashlib.sha256()

    digest.update(
        str(values.dtype).encode("utf-8")
    )

    digest.update(
        str(values.shape).encode("utf-8")
    )

    digest.update(
        values.tobytes(order="C")
    )

    return digest.hexdigest()


def run_synthetic_simulation(
    distribution,
    parameters,
    config=None,
):

    if config is None:

        config = SimulationConfig()

    samples = sample_synthetic_distribution(
        distribution,
        parameters,
        config,
    )

    summary = summarize_simulation(
        samples
    )

    convergence = build_convergence_report(
        samples
    )

    manifest = {
        "distribution": distribution,
        "parameters": parameters,
        "configuration": (
            export_simulation_config(config)
        ),
        "sample_sha256": (
            fingerprint_samples(samples)
        ),
        "numpy_version": np.__version__,
        "engine_version": VERSION,
        "synthetic_research_only": True,
        "nfl_execution_authorized": False,
        "prediction_authorized": False,
    }

    manifest["simulation_sha256"] = (
        hashlib.sha256(
            json.dumps(
                manifest,
                sort_keys=True,
                default=str,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
    )

    return {
        "samples": samples,
        "summary": summary,
        "convergence": convergence,
        "manifest": manifest,
        "research_only": True,
        "prediction_authorized": False,
    }


def request_nfl_simulation(*args, **kwargs):

    raise PermissionError(
        "NFL simulation requires authorized "
        "models and verified input data."
    )


def request_simulation_prediction(
    *args, **kwargs
):

    raise PermissionError(
        "NFL prediction generation is unauthorized."
    )
