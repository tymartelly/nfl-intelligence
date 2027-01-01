"""Numerical shadow inference from verified contextual candidate models.

Every stage fails closed, in order: an owner-pinned and verified contract and
artifact, a 2026 target game whose kickoff matches the schedule, the recorded
shadow authorization, strict runtime evidence, and complete same-season,
authenticated inputs supplied in the contract's order. A candidate never
replaces the 25 frozen reference models, and its estimates remain
experimental, non-operational and independently unvalidated.
"""

import math
from pathlib import Path

import joblib
import pandas as pd

import database
from authorization_decisions import DEFAULT_DIRECTORY, load_decision
from contextual_model_contract import ContractError, select_contract
from contextual_pregame_features import SERVING_SEASON, build_contextual_research_features
from dual_validation_tiers import STRICT_POINT_IN_TIME
from player_feature_data import build_pregame_features

VERSION = "1.0.0"
CLASSIFICATION = "prospective_shadow_contextual_experimental"


class ContextualInferenceError(PermissionError):
    pass


def approved_contract_hashes(decision_directory=None, scope="prospective_shadow_estimation"):
    directory = DEFAULT_DIRECTORY if decision_directory is None else decision_directory
    decision = load_decision(scope, directory)
    if not decision["granted"]:
        raise ContextualInferenceError(
            f'No active shadow decision: {decision["reason"]}'
        )
    pinned = decision["record"].get("approved_contextual_contract_sha256")
    if (
        not isinstance(pinned, list) or not pinned
        or any(not isinstance(item, str) for item in pinned)
    ):
        raise ContextualInferenceError(
            "The recorded shadow decision does not pin any contextual model contract"
        )
    return set(pinned)


def integration_status(contract_directory=None, decision_directory=None):
    """Counts only; never loads a model or grants anything."""
    from contextual_model_contract import discover_contracts

    records, problems = discover_contracts(contract_directory)
    pin_reason = None
    try:
        pinned = approved_contract_hashes(decision_directory)
    except ContextualInferenceError as exc:
        pinned, pin_reason = set(), str(exc)
    return {
        "contracts_verified": len(records),
        "contracts_invalid": len(problems),
        "contracts_owner_pinned": sum(r.file_sha256 in pinned for r in records),
        "targets_with_contracts": sorted(
            {f'{r.contract["position"]}:{r.contract["target"]}' for r in records}
        ),
        "pin_reason": pin_reason,
    }


def _timestamp(value, label):
    stamp = pd.Timestamp(value)
    if pd.isna(stamp) or stamp.tzinfo is None:
        raise ContextualInferenceError(f"Timezone-aware {label} required")
    return stamp.tz_convert("UTC")


def find_contract(
    position, outcome, contract_directory=None, decision_directory=None,
    decision_scope="prospective_shadow_estimation",
):
    approved = approved_contract_hashes(decision_directory, scope=decision_scope)
    try:
        return select_contract(position, outcome, approved, contract_directory)
    except ContractError as exc:
        raise ContextualInferenceError(str(exc)) from exc


def _same_season_game_ids(season):
    import duckdb

    with duckdb.connect(str(database.CURRENT_DB_PATH), read_only=True) as con:
        return {
            row[0] for row in con.execute(
                "SELECT game_id FROM schedules WHERE season = ?", [season]
            ).fetchall()
        }


def build_input_vector(
    record, *, game_id, player_id, team, cutoff, position, database_path,
    require_authenticated_publication=True,
):
    """Ordered contract inputs, each verified as same-season, complete and authenticated."""
    manifest = record.contract["feature_manifest"]
    rolling = {}
    if any(entry["source"] == "rolling" for entry in manifest):
        try:
            rolling = build_pregame_features(
                game_id, player_id, cutoff, season=SERVING_SEASON, database_path=database_path,
            )["features"]
        except ValueError as exc:
            raise ContextualInferenceError(f"Same-season rolling inputs unavailable: {exc}") from exc
    windows = sorted({entry["window"] for entry in manifest if entry["window"]})
    contextual_rows = {}
    try:
        for window in windows or ["season_to_date"]:
            result = build_contextual_research_features(
                game_id, player_id, team, cutoff, position=position, window=window,
                season=SERVING_SEASON,
            )
            for row in result["features"]:
                contextual_rows[(row["feature_id"], row["window"])] = row
    except (ValueError, LookupError, OSError) as exc:
        raise ContextualInferenceError(f"Contextual inputs unavailable: {exc}") from exc

    season_games = _same_season_game_ids(SERVING_SEASON)
    values, consumed, problems = [], [], []
    for entry in manifest:
        if entry["source"] == "rolling":
            value = rolling.get(entry["feature_id"])
            detail = {"source_dataset": "player_stats", "source_timestamp_utc": None,
                      "authenticated_pregame": None}
        else:
            row = contextual_rows.get((entry["feature_id"], entry["window"]))
            if row is None:
                problems.append(f'{entry["name"]}: not produced')
                continue
            value = row["value"]
            if row["season"] != SERVING_SEASON:
                problems.append(f'{entry["name"]}: not a {SERVING_SEASON} observation')
                continue
            sources = set(row["source_game_ids"])
            allows_current = entry["group"] in {
                "home_field", "starting_role_changes", "stadium_and_roof",
            }
            if not sources <= season_games or (not allows_current and game_id in sources):
                problems.append(f'{entry["name"]}: lineage outside prior same-season games')
                continue
            if _timestamp(row["observation_cutoff_utc"], "observation cutoff") > cutoff:
                problems.append(f'{entry["name"]}: observation cutoff after the pregame cutoff')
                continue
            if require_authenticated_publication and row["pregame_feature_eligible"] is not True:
                problems.append(f'{entry["name"]}: source publication and completion unauthenticated')
                continue
            detail = {
                "source_dataset": row["source_dataset"],
                "source_timestamp_utc": row["source_timestamp_utc"],
                "authenticated_pregame": row["pregame_feature_eligible"] is True,
            }
        if value is None or not math.isfinite(float(value)):
            problems.append(f'{entry["name"]}: missing')
            continue
        values.append(float(value))
        consumed.append({**entry, "value": float(value), **detail})
    if problems:
        raise ContextualInferenceError(
            "Required contextual inputs are unavailable: " + "; ".join(problems)
        )
    return values, consumed


def _infer_contextual(
    *, position, outcome, game_id, player_id, team, cutoff_utc, kickoff_utc,
    contract_directory=None, decision_directory=None,
    decision_scope, authorization_purpose,
    require_statistical_eligibility, require_authenticated_publication,
    require_strict_temporal_validity,
):
    position = position.upper()
    cutoff = _timestamp(cutoff_utc, "cutoff")
    kickoff = _timestamp(kickoff_utc, "kickoff")
    if cutoff >= kickoff:
        raise ContextualInferenceError("Pregame cutoff is not before kickoff")

    record = find_contract(
        position, outcome, contract_directory, decision_directory,
        decision_scope=decision_scope,
    )
    if (
        require_statistical_eligibility
        and record.contract["evaluation"].get("inference_eligible") is not True
    ):
        raise ContextualInferenceError(
            "The pinned contextual model did not meet its recorded eligibility rule"
        )

    import duckdb
    from prediction_pipeline import parse_kickoff_utc

    with duckdb.connect(str(database.CURRENT_DB_PATH), read_only=True) as con:
        games = con.execute(
            "SELECT season, gameday, gametime FROM schedules WHERE game_id = ?", [game_id],
        ).fetchall()
    if len(games) != 1:
        raise ContextualInferenceError("Unknown or non-unique target game")
    season, gameday, gametime = games[0]
    if int(season) != SERVING_SEASON:
        raise ContextualInferenceError(
            f"Contextual inference requires {SERVING_SEASON}-season inputs"
        )
    if kickoff != pd.Timestamp(parse_kickoff_utc({"gameday": gameday, "gametime": gametime})):
        raise ContextualInferenceError("Target kickoff does not match schedule")

    from operational_authorization_assessment import assess_authorization
    from player_runtime_evidence import (
        DEFAULT_SOURCE_ROOT, DEFAULT_TIMESTAMP_ROOT, assess_runtime_evidence,
    )

    runtime = assess_runtime_evidence(
        source_root=DEFAULT_SOURCE_ROOT, timestamp_root=DEFAULT_TIMESTAMP_ROOT,
        cutoff_utc=cutoff, game_id=game_id, player_id=player_id, season=int(season),
        position=position, database_path=database.CURRENT_DB_PATH,
    )
    authorization = assess_authorization(
        authorization_purpose, runtime["facts"], validation_tier=STRICT_POINT_IN_TIME,
        decision_directory=decision_directory,
    )
    if not authorization["authorized"]:
        raise ContextualInferenceError(
            "Prospective shadow inference denied: " + "; ".join(authorization["reasons"])
        )
    if (
        require_strict_temporal_validity
        and (
            not runtime["facts"]["temporal_validity"]
            or not runtime["shadow_readiness"]["scope_authorized"]
        )
    ):
        raise ContextualInferenceError(
            "Prospective shadow inference denied: observation-level temporal evidence unverified"
        )

    values, consumed = build_input_vector(
        record, game_id=game_id, player_id=player_id, team=team, cutoff=cutoff,
        position=position, database_path=database.CURRENT_DB_PATH,
        require_authenticated_publication=require_authenticated_publication,
    )
    names = [entry["name"] for entry in consumed]
    pipeline = joblib.load(record.artifact_path)
    estimate = float(pipeline.predict(pd.DataFrame([values], columns=names))[0])
    if not math.isfinite(estimate):
        raise ContextualInferenceError("The model produced a non-finite estimate")

    contract = record.contract
    pooled = contract.get("evaluation", {}).get("pooled_metrics", {})
    contextual_metrics = pooled.get("contextual", {})
    baseline_metrics = pooled.get("baseline_2026_model", {})
    quantiles = contract["evaluation"].get("residual_quantiles") or {}
    temporal = runtime.get("temporal_evidence", {})
    interval = (
        [estimate + quantiles["q10"], estimate + quantiles["q90"]]
        if "q10" in quantiles and "q90" in quantiles else None
    )
    return {
        "model_kind": contract["model_kind"],
        "contract_id": contract["contract_id"],
        "contract_file_sha256": record.file_sha256,
        "artifact_sha256": contract["artifact_sha256"],
        "model_family": contract["model_family"],
        "position": position, "target": outcome,
        "game_id": game_id, "player_id": player_id,
        "cutoff_utc": cutoff.isoformat(),
        "generation_timestamp_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "estimate": estimate,
        "interval_80": interval,
        "features_consumed": consumed,
        "groups_consumed": sorted({entry["group"] for entry in consumed}),
        "input_season": SERVING_SEASON,
        "training": contract["training"],
        "evaluation": contract["evaluation"],
        "statistical_eligibility": contract["evaluation"].get("inference_eligible") is True,
        "evaluation_mae": contextual_metrics.get("mae"),
        "baseline_mae": baseline_metrics.get("mae"),
        "authorization_purpose": authorization_purpose,
        "runtime_evidence": {
            "source_freshness": runtime["facts"].get("source_freshness"),
            "temporal_validity": runtime["facts"].get("temporal_validity"),
            "staged_source_status": temporal.get("staged_source_status"),
            "publication_verified": temporal.get("publication_verified"),
            "completion_verified": temporal.get("completion_verified"),
        },
        "frozen_reference": contract["frozen_reference"],
        "research_classification": CLASSIFICATION,
        "independent_validation_established": False,
        "operational_prediction_authorized": False,
        "prediction_authorized": False,
    }


def infer_contextual_shadow(
    *, position, outcome, game_id, player_id, team, cutoff_utc, kickoff_utc,
    contract_directory=None, decision_directory=None,
):
    """Strict owner-pinned shadow estimate requiring full publication authentication."""
    return _infer_contextual(
        position=position, outcome=outcome, game_id=game_id, player_id=player_id, team=team,
        cutoff_utc=cutoff_utc, kickoff_utc=kickoff_utc,
        contract_directory=contract_directory, decision_directory=decision_directory,
        decision_scope="prospective_shadow_estimation",
        authorization_purpose="shadow_estimation",
        require_statistical_eligibility=True,
        require_authenticated_publication=True,
        require_strict_temporal_validity=True,
    )


def infer_contextual_experimental_projection(
    *, position, outcome, game_id, player_id, team, cutoff_utc, kickoff_utc,
    contract_directory=None, decision_directory=None,
):
    """Experimental research projection from owner-pinned 2026 contracts."""
    if contract_directory is None:
        selected_directories = {
            ('QB', 'passing_attempts'): 'contextual_eight_optimized',
            ('QB', 'passing_yards'): 'contextual_eight_final_candidates',
            ('QB', 'rushing_yards'): 'contextual_eight_final_candidates',
            ('RB', 'receiving_yards'): 'contextual_eight_candidates',
            ('RB', 'receptions'): 'contextual_eight_final_candidates',
            ('RB', 'rushing_attempts'): 'contextual_eight_candidates',
            ('RB', 'rushing_yards'): 'contextual_eight_optimized',
            ('TE', 'receiving_yards'): 'contextual_eight_final_candidates',
            ('TE', 'receptions'): 'contextual_eight_final_candidates',
            ('WR', 'receiving_yards'): 'contextual_eight_optimized',
            ('WR', 'receptions'): 'contextual_eight_optimized',
        }
        key = (position, outcome)
        if key not in selected_directories:
            raise ContextualInferenceError(
                f'No authorized experimental model route for {key}'
            )
        contract_directory = (
            Path(__file__).resolve().parent
            / 'research_models'
            / selected_directories[key]
        )
    return _infer_contextual(
        position=position, outcome=outcome, game_id=game_id, player_id=player_id, team=team,
        cutoff_utc=cutoff_utc, kickoff_utc=kickoff_utc,
        contract_directory=contract_directory, decision_directory=decision_directory,
        decision_scope="experimental_statistical_projection",
        authorization_purpose="experimental_projection",
        require_statistical_eligibility=False,
        require_authenticated_publication=False,
        require_strict_temporal_validity=False,
    )
