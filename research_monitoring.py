"""Research model and source monitoring status."""

from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

import pandas as pd
from dual_validation_tiers import CHRONOLOGICAL_RESEARCH_FEATURE_IDS


ROOT = Path(__file__).resolve().parents[0]
DB = ROOT / "data/nfl_intelligence.duckdb"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def latest_directory(base, filename):
    directories = sorted(
        [
            path
            for path in base.glob("*")
            if path.is_dir()
            and (path / filename).exists()
        ],
        key=lambda path: path.name,
    )
    return directories[-1] if directories else None


def _artifact_integrity(audit):
    """Count audited artifacts whose file SHA-256 matches the audit record."""

    base = ROOT / "research_models" / "chronological_research"
    matched = 0
    missing = 0

    for row in audit.itertuples():
        found = None
        for directory in sorted(base.glob("*"), reverse=True):
            candidate = directory / f"{row.dataset_id}_{row.model_family}.joblib"
            if candidate.exists():
                found = candidate
                break
        if found is None:
            missing += 1
        elif sha256(found) == row.artifact_sha256:
            matched += 1

    return {
        "artifact_hash_matches": matched,
        "artifact_files_missing": missing,
        "artifact_hash_mismatches": len(audit) - matched - missing,
    }


def _source_freshness():
    import duckdb

    try:
        with duckdb.connect(str(DB), read_only=True) as connection:
            freshness = connection.execute(
                "select dataset_name, retrieved_at, classification "
                "from dataset_freshness"
            ).df()
    except duckdb.Error as error:
        return {"source_freshness_status": f"unavailable: {error}"}

    return {
        "source_freshness_status": "recorded",
        "source_datasets_recorded": len(freshness),
        "source_datasets_current": int(
            freshness["classification"].eq("current").sum()
        ),
        "source_datasets_unverified": int(
            freshness["classification"].eq("unverified").sum()
        ),
        "oldest_source_retrieval_utc": (
            str(freshness["retrieved_at"].min()) if len(freshness) else None
        ),
    }


def _calibration_evidence():
    directory = latest_directory(
        ROOT / "research_models" / "phase42_authoritative_calibration",
        "calibration_reproduction_by_evaluation.csv",
    )

    if directory is None:
        return {"historical_calibration_evaluations": 0}

    frame = pd.read_csv(
        directory / "calibration_reproduction_by_evaluation.csv"
    )

    return {
        "historical_calibration_evaluations": len(frame),
        "historical_calibration_within_band": int(
            frame["acceptance_classification_corrected"]
            .eq("within_acceptance_band").sum()
        ),
        "historical_calibration_original_within_band": int(
            frame["acceptance_classification_original"]
            .eq("within_acceptance_band").sum()
        ),
        "duplicate_observations": int(frame["duplicate_observations"].sum()),
        "missing_values": int(frame["missing_values"].sum()),
        "independent_calibration_established": False,
    }


def _prospective_evidence():
    from prospective_snapshot_storage import PermanentSnapshotStore
    from prospective_evidence_policy import assess_evidence_decision
    from operational_authorization_assessment import assess_authorization

    root = ROOT / "data" / "prospective_snapshots"
    authorization = {
        purpose: assess_authorization(purpose, {})
        for purpose in ("training", "prediction", "shadow_estimation")
    }
    outcome_root = ROOT / "data" / "prospective_outcomes"
    base = {
        "prospective_observed_outcomes_evaluated": 0,
        "prospective_outcome_games_recorded": (
            len([p for p in outcome_root.glob("*/*/*") if p.is_dir()])
            if outcome_root.exists() else 0
        ),
        "independent_calibration_established": False,
        "authorization_prerequisites_unknown": len([
            v for v in authorization["prediction"]["prerequisites"].values()
            if v == "unknown"
        ]),
        "authorization_denial_reasons": len(
            authorization["prediction"]["reasons"]
        ),
        "operational_prediction_authorized": authorization["prediction"][
            "authorized"
        ],
    }

    if not root.exists():
        return {
            "prospective_snapshots": 0,
            "prospective_snapshots_valid": 0,
            "prospective_snapshots_structurally_valid": 0,
            "prospective_snapshots_authenticated": 0,
            **base,
        }

    store = PermanentSnapshotStore(root)
    ids = store.list_snapshot_ids()
    valid = 0
    structural = 0
    authenticated = 0

    for snapshot_id in ids:
        try:
            snapshot = store.load(snapshot_id)
            valid += 1
            decision = assess_evidence_decision(
                snapshot["manifest"]["metadata"], snapshot["content"]
            )
            structural += int(decision["structural_checks_passed"])
            authenticated += int(decision["authenticated"])
        except (ValueError, OSError, KeyError):
            pass

    return {
        "prospective_snapshots": len(ids),
        "prospective_snapshots_valid": valid,
        "prospective_snapshots_structurally_valid": structural,
        "prospective_snapshots_authenticated": authenticated,
        **base,
    }


def _external_source_verification():
    directory = latest_directory(
        ROOT / "data" / "source_verification",
        "source_verification.json",
    )

    if directory is None:
        return {"external_source_verification": "not_run"}

    report = json.loads(
        (directory / "source_verification.json").read_text(encoding="utf-8")
    )
    results = report["results"]

    return {
        "external_source_verification": "recorded",
        "external_sources_checked": len(results),
        "external_sources_schema_compatible": sum(
            1
            for item in results
            if item.get("http_status") == 200
            and not item.get("missing_required_columns")
        ),
        "external_sources_matching_remote": sum(
            1 for item in results if item.get("status") == "verified_current"
        ),
        "external_verification_at_utc": report["verified_at_utc"],
    }


def _staged_source_freshness():
    directory = latest_directory(
        ROOT / "data" / "source_verification",
        "staged_source_verification.json",
    )

    if directory is None:
        return {"staged_source_verification": "not_run"}

    report = json.loads(
        (directory / "staged_source_verification.json").read_text(
            encoding="utf-8"
        )
    )
    results = report["results"]

    return {
        "staged_source_verification": "recorded",
        "staged_sources_checked": len(results),
        "staged_sources_available": sum(
            1 for r in results if r.get("availability") == "available"
        ),
        "staged_sources_verified": sum(
            1 for r in results if r.get("staged_status") == "staged_verified"
        ),
        "staged_sources_archive_identical": sum(
            1 for r in results
            if r.get("archive_vs_staged") == "identical_content"
        ),
        "staged_sources_archive_content_differs": sum(
            1 for r in results
            if r.get("archive_vs_staged") == "content_differs"
        ),
        "staged_sources_not_comparable": sum(
            1 for r in results
            if r.get("archive_vs_staged") == "not_comparable_no_archive_copy"
        ),
        "staged_at_utc": report["staged_at_utc"],
    }


def _roster_consistency():
    directory = latest_directory(
        ROOT / "data" / "source_verification",
        "prospective_snapshot_verification.json",
    )

    if directory is None:
        return {"roster_consistency_verification": "not_run"}

    report = json.loads(
        (directory / "prospective_snapshot_verification.json").read_text(
            encoding="utf-8"
        )
    )
    checks = report.get("checks", {})
    records = report.get("null_identifier_investigation", {}).get("records", [])

    return {
        "roster_consistency_verification": "recorded",
        "roster_games_checked": checks.get("games_checked", 0),
        "roster_games_consistent_strict": checks.get(
            "games_with_complete_roster_coverage", 0
        ),
        "roster_games_consistent_active": checks.get(
            "games_with_complete_active_roster_coverage", 0
        ),
        "roster_null_id_records": len(records),
        "roster_null_id_resolved_from_players_master": sum(
            1 for r in records if r.get("resolution") == "resolved_from_players_master"
        ),
        "roster_null_id_unresolved": sum(
            1 for r in records if str(r.get("resolution", "")).startswith("unresolved")
        ),
        "roster_latest_week": checks.get("roster_latest_week"),
        "roster_verified_at_utc": report.get("verified_at_utc"),
    }


def _model_evidence(audit):
    if audit is None or not len(audit):
        return {"model_classification_evidence": "unavailable"}

    return {
        "model_classification_evidence": "recorded",
        "models_beating_historical_baseline": int(
            (audit["reproduced_holdout_mae"] < audit["reproduced_baseline_mae"]).sum()
        ),
        "models_baseline_only": int(
            audit["classification"].eq("retained_baseline_only").sum()
        ),
        "models_independently_validated_historically": int(
            audit["classification"].eq("retained_independently_validated").sum()
        ),
        "models_missing_predictions": int(audit["missing_prediction_count"].sum()),
        "models_operationally_authorized": 0,
    }


def _staged_field_quality():
    directory = latest_directory(
        ROOT / "data" / "source_verification",
        "staged_source_verification.json",
    )

    if directory is None:
        return {}

    report = json.loads(
        (directory / "staged_source_verification.json").read_text(encoding="utf-8")
    )
    results = report.get("results", [])

    return {
        "staged_sources_missing_required_columns": sum(
            1 for r in results if r.get("missing_required_columns")
        ),
        "staged_sources_with_duplicate_keys": sum(
            1 for r in results if r.get("duplicate_key_rows", 0) > 0
        ),
        "staged_sources_with_null_identifier_rows": sum(
            1 for r in results if r.get("null_identifier_rows")
        ),
    }


def build_research_monitoring_status():
    audit_dir = latest_directory(
        ROOT
        / "research_evaluations"
        / "phase25b_model_audit",
        "phase25b_model_audit.csv",
    )
    calibration_dir = latest_directory(
        ROOT
        / "research_models"
        / "formal_calibration",
        "formal_calibration_results.csv",
    )
    source_dir = latest_directory(
        ROOT
        / "research_models"
        / "source_infrastructure",
        "source_registry.csv",
    )

    model_count = 0
    loadable_count = 0
    integrity = {}
    audit = None
    if audit_dir:
        audit = pd.read_csv(
            audit_dir
            / "phase25b_model_audit.csv"
        )
        model_count = len(audit)
        loadable_count = int(
            audit[
                "artifact_status"
            ].eq("loadable").sum()
        )
        integrity = _artifact_integrity(audit)

    calibration_status = "unavailable"
    calibration_rows = 0
    if calibration_dir:
        calibration = pd.read_csv(
            calibration_dir
            / "formal_calibration_results.csv"
        )
        calibration_rows = len(calibration)
        if calibration_rows:
            calibration_status = "evaluated_not_fully_calibrated"

    source_count = 0
    if source_dir:
        sources = pd.read_csv(
            source_dir
            / "source_registry.csv"
        )
        source_count = len(sources)

    db_hash = sha256(DB)

    return {
        "checked_at_utc":
            datetime.now(timezone.utc).isoformat(),
        "database_sha256":
            db_hash,
        "database_wal_exists":
            Path(str(DB) + ".wal").exists(),
        "source_registry_records":
            source_count,
        "source_publication_verified":
            False,
        "model_artifacts_total":
            model_count,
        "model_artifacts_loadable":
            loadable_count,
        "model_artifact_status":
            "available"
            if loadable_count == model_count and model_count
            else "unavailable",
        "calibration_status":
            calibration_status,
        "calibration_evaluation_rows":
            calibration_rows,
        "operational_prediction_status":
            "disabled",
        "strict_point_in_time_status":
            "blocked",
        "monitoring_version":
            "1.0.0",
        **integrity,
        **_source_freshness(),
        **_calibration_evidence(),
        **_prospective_evidence(),
        **_external_source_verification(),
        **_staged_source_freshness(),
        **_roster_consistency(),
        **_model_evidence(audit),
        **_staged_field_quality(),
        "approved_chronological_features": len(
            CHRONOLOGICAL_RESEARCH_FEATURE_IDS
        ),
    }
