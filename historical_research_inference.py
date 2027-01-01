"""Controlled chronological historical research inference."""

from pathlib import Path

import joblib
import pandas as pd
import ast

from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH,
    STRICT_POINT_IN_TIME,
    normalize_validation_tier,
)


ROOT = Path(__file__).resolve().parents[0]


class HistoricalInferenceError(PermissionError):
    pass


def find_latest_directory(base, filename):
    directories = sorted(
        [
            path
            for path in base.glob("*")
            if path.is_dir()
            and (path / filename).exists()
        ],
        key=lambda path: path.name,
    )
    if not directories:
        raise HistoricalInferenceError(
            "No model audit artifacts"
        )
    return directories[-1]


def infer_historical_research(
    *,
    dataset_id,
    feature_values,
    validation_tier=CHRONOLOGICAL_RESEARCH,
):
    validation_tier = normalize_validation_tier(
        validation_tier
    )
    if validation_tier != CHRONOLOGICAL_RESEARCH:
        raise HistoricalInferenceError(
            "Strict point-in-time inference "
            "is not authorized"
        )

    if not isinstance(feature_values, dict):
        raise ValueError(
            "Feature values must be a mapping"
        )

    audit_dir = find_latest_directory(
        ROOT
        / "research_evaluations"
        / "phase25b_model_audit",
        "phase25b_model_audit.csv",
    )
    audit = pd.read_csv(
        audit_dir
        / "phase25b_model_audit.csv"
    )
    matches = audit[
        audit["dataset_id"].eq(dataset_id)
    ]
    if len(matches) != 1:
        raise HistoricalInferenceError(
            "Unknown or non-unique historical dataset"
        )

    model_dir = find_latest_directory(
        ROOT
        / "research_models"
        / "chronological_research",
        "chronological_model_results.csv",
    )

    model_row = matches.iloc[0]
    model_family = model_row[
        "model_family"
    ]
    artifact = None
    for directory in sorted(
        (
            ROOT
            / "research_models"
            / "chronological_research"
        ).glob("*"),
        key=lambda path: path.name,
        reverse=True,
    ):
        candidate = (
            directory
            / f"{dataset_id}_{model_family}.joblib"
        )
        if candidate.exists():
            artifact = candidate
            break
    if artifact is None:
        raise HistoricalInferenceError(
            "Historical model artifact missing"
        )

    dataset_path = artifact.parent / f"{dataset_id}_dataset.csv"

    if not dataset_path.exists():
        raise HistoricalInferenceError(
            "Historical dataset artifact missing"
        )

    dataset = pd.read_csv(dataset_path)

    model_registry = pd.read_csv(
        model_dir
        / "chronological_model_results.csv"
    )
    model_matches = model_registry[
        model_registry["dataset_id"].eq(
            dataset_id
        )
    ]
    if len(model_matches) != 1:
        raise HistoricalInferenceError(
            "Invalid historical model registry entry"
        )

    import ast
    feature_names = ast.literal_eval(
        model_matches.iloc[0][
            "feature_manifest"
        ]
    )

    missing = [
        name for name in feature_names
        if name not in feature_values
    ]
    if missing:
        raise HistoricalInferenceError(
            "Missing historical features: "
            + ",".join(missing)
        )

    pipeline = joblib.load(artifact)
    frame = pd.DataFrame([
        {
            name: feature_values[name]
            for name in feature_names
        }
    ])

    estimate = float(
        pipeline.predict(frame)[0]
    )

    return {
        "dataset_id": dataset_id,
        "validation_tier":
            CHRONOLOGICAL_RESEARCH,
        "historical_research_estimate":
            estimate,
        "prediction_authorized":
            False,
        "operational_forecast":
            False,
        "historical_authentication_status":
            "unresolved",
        "strict_point_in_time_eligible":
            False,
    }


def infer_prospective_shadow(
    *,
    position,
    outcome,
    feature_values,
    game_id,
    player_id,
    cutoff_utc,
    kickoff_utc,
    authorization_facts=None,
):
    """Run an authorized, non-operational prospective shadow estimate."""
    from operational_authorization_assessment import assess_authorization

    position = position.upper()
    dataset_id = f"chronological__{position.lower()}__{outcome}"

    cutoff = pd.Timestamp(cutoff_utc)
    kickoff = pd.Timestamp(kickoff_utc)
    if (
        pd.isna(cutoff)
        or pd.isna(kickoff)
        or cutoff.tzinfo is None
        or kickoff.tzinfo is None
    ):
        raise HistoricalInferenceError(
            "Invalid pregame timestamps"
        )
    cutoff = cutoff.tz_convert("UTC")
    kickoff = kickoff.tz_convert("UTC")
    if cutoff >= kickoff:
        raise HistoricalInferenceError(
            "Pregame cutoff is not before kickoff"
        )

    main_dir = (
        ROOT
        / "research_models"
        / "chronological_research"
        / "20261217_225206_786066"
    )
    supplement_dir = (
        ROOT
        / "research_models"
        / "chronological_research"
        / "20261217_233537_009619"
    )

    registry = None
    registry_dir = None
    for directory in (main_dir, supplement_dir):
        path = directory / "chronological_model_results.csv"
        if not path.exists():
            continue
        candidate = pd.read_csv(path)
        matches = candidate[
            candidate["dataset_id"].eq(dataset_id)
            & candidate["position"].str.upper().eq(position)
            & candidate["target"].eq(outcome)
        ]
        if len(matches) == 1:
            registry = candidate
            registry_dir = directory
            row = matches.iloc[0]
            break
    if registry is None:
        raise HistoricalInferenceError(
            "Chronological model registry missing"
        )
    model_family = row["model_family"]
    feature_names = ast.literal_eval(row["feature_manifest"])

    missing = [
        name for name in feature_names
        if name not in feature_values
    ]
    if missing:
        raise HistoricalInferenceError(
            "Missing prospective features: "
            + ",".join(missing)
        )

    unavailable = [
        name for name in feature_names
        if feature_values[name] is None
        or pd.isna(feature_values[name])
    ]
    if unavailable:
        raise HistoricalInferenceError(
            "Missing required prior observations: "
            + ",".join(unavailable)
        )

    artifact = None
    for directory in (main_dir, supplement_dir):
        candidate = (
            directory
            / f"{dataset_id}_{model_family}.joblib"
        )
        if candidate.exists():
            artifact = candidate
            break
    if artifact is None:
        raise HistoricalInferenceError(
            "Prospective shadow artifact missing"
        )

    facts = dict(authorization_facts or {})

    authorization = assess_authorization(
        "shadow_estimation",
        facts,
        validation_tier=STRICT_POINT_IN_TIME,
    )
    if not authorization["authorized"]:
        raise HistoricalInferenceError(
            "Prospective shadow inference denied: "
            + "; ".join(authorization["reasons"])
        )

    import math
    import duckdb
    import database
    from player_feature_data import build_pregame_features
    from prediction_pipeline import parse_kickoff_utc

    with duckdb.connect(str(database.CURRENT_DB_PATH), read_only=True) as con:
        games = con.execute(
            "SELECT season, gameday, gametime FROM schedules WHERE game_id = ?",
            [game_id],
        ).fetchall()
    if len(games) != 1:
        raise HistoricalInferenceError("Unknown or non-unique target game")

    season, gameday, gametime = games[0]
    if int(season) != 2026:
        raise HistoricalInferenceError("Shadow inference requires 2026-season inputs")
    from player_runtime_evidence import (
        assess_runtime_evidence, DEFAULT_SOURCE_ROOT, DEFAULT_TIMESTAMP_ROOT,
    )

    runtime = assess_runtime_evidence(
        source_root=DEFAULT_SOURCE_ROOT,
        timestamp_root=DEFAULT_TIMESTAMP_ROOT,
        cutoff_utc=cutoff,
        game_id=game_id,
        player_id=player_id,
        season=int(season),
        position=position,
        database_path=database.CURRENT_DB_PATH,
    )
    if not runtime["facts"]["temporal_validity"]:
        raise HistoricalInferenceError(
            "Prospective shadow inference denied: observation-level temporal evidence unverified"
        )
    if not runtime["shadow_readiness"]["scope_authorized"]:
        raise HistoricalInferenceError(
            "Prospective shadow inference denied: runtime evidence requirements unsatisfied"
        )
    actual_kickoff = pd.Timestamp(parse_kickoff_utc({
        "gameday": gameday,
        "gametime": gametime,
    }))
    if kickoff != actual_kickoff:
        raise HistoricalInferenceError("Target kickoff does not match schedule")
    try:
        expected = build_pregame_features(
            game_id, player_id, cutoff,
            season=2026, database_path=database.CURRENT_DB_PATH,
        )["features"]
    except ValueError as exc:
        raise HistoricalInferenceError(
            f"Cannot verify 2026 features: {exc}"
        ) from exc
    for name in feature_names:
        try:
            actual = float(feature_values[name])
            reference = float(expected[name])
        except (TypeError, ValueError) as exc:
            raise HistoricalInferenceError(
                f"Cannot verify 2026 features: {name}"
            ) from exc
        if not math.isfinite(actual) or not math.isclose(
            actual, reference, rel_tol=1e-12, abs_tol=1e-12
        ):
            raise HistoricalInferenceError(
                f"2026 features do not match the same-season builder: {name}"
            )

    pipeline = joblib.load(artifact)
    frame = pd.DataFrame([
        {
            name: float(feature_values[name])
            for name in feature_names
        }
    ])
    estimate = float(pipeline.predict(frame)[0])

    return {
        "dataset_id": dataset_id,
        "model_id": f"{position.lower()}__{outcome}",
        "model_family": model_family,
        "artifact_path": str(artifact),
        "artifact_sha256": __import__("hashlib").sha256(
            artifact.read_bytes()
        ).hexdigest(),
        "feature_names": feature_names,
        "game_id": game_id,
        "player_id": player_id,
        "cutoff_utc": cutoff.isoformat(),
        "generation_timestamp_utc":
            pd.Timestamp.now(tz="UTC").isoformat(),
        "estimate": estimate,
        "validation_tier": STRICT_POINT_IN_TIME,
        "research_classification":
            "prospective_shadow_experimental",
        "independent_validation_established": False,
        "operational_prediction_authorized": False,
        "prediction_authorized": False,
    }
