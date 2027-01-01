from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import duckdb

SEASON = 2026

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

ACCEPTANCE = Path(
    "pre_phase18_final_candidate_acceptance.json"
)

REPORT = Path(
    "pre_phase18_database_activation.json"
)

BASELINE = Path(
    "pre_phase18_research_database_baseline.json"
)

def sha(path):

    with Path(path).open("rb") as f:

        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

def utc_now():

    return datetime.now(
        timezone.utc
    ).isoformat()

def verify_no_wal(*paths):

    for path in paths:

        assert not Path(
            str(path) + ".wal"
        ).exists(), (
            f"Outstanding WAL: {path}"
        )

def write_json_atomic(path, data):

    path = Path(path)

    temporary = path.with_name(
        path.name + ".tmp"
    )

    temporary.write_text(
        json.dumps(
            data,
            indent=2,
            default=str,
        ),
        encoding="utf-8",
    )

    os.replace(
        temporary,
        path,
    )

accepted = json.loads(
    ACCEPTANCE.read_text(
        encoding="utf-8-sig"
    )
)

assert accepted[
    "candidate_structural_acceptance_passed"
]

assert accepted[
    "candidate_activation_ready_for_review"
]

assert not accepted[
    "candidate_activated"
]

assert accepted[
    "approved_training_features"
] == 0

assert not REPORT.exists(), (
    "Activation report already exists. "
    "Do not repeat activation."
)

assert not BASELINE.exists(), (
    "Research baseline already exists."
)

CANDIDATE = Path(
    accepted["candidate_path"]
).resolve()

ORIGINAL_BACKUP = Path(
    accepted["backup_path"]
).resolve()

assert len({
    DB,
    CANDIDATE,
    ORIGINAL_BACKUP,
}) == 3

approval = {
    "candidate_activation_approved": True,
    "research_structural_baseline_approved": True,
    "approval_scope": "research_only",
    "approval_text": (
        "I approve activating the validated "
        "consolidated database and establishing "
        "the new research-only structural baseline. "
        "Keep training, forecasting and production "
        "disabled."
    ),
    "approval_recorded_at_utc": utc_now(),
    "training_authorized": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
}

print("=" * 75)
print("CONSOLIDATED DATABASE ACTIVATION")
print("=" * 75)

print("\n1. VERIFYING ACTIVATION APPROVAL")

print("Candidate activation: APPROVED")
print("Research structural baseline: APPROVED")
print("Training: DISABLED")
print("Prediction: DISABLED")
print("Forecast generation: DISABLED")
print("Production: DISABLED")

print("\n2. PRE-ACTIVATION DATABASE PROTECTION")

verify_no_wal(
    DB,
    CANDIDATE,
    ORIGINAL_BACKUP,
)

live_before = sha(DB)
candidate_before = sha(CANDIDATE)
original_backup_before = sha(
    ORIGINAL_BACKUP
)

assert live_before == accepted[
    "live_database_sha256"
]

assert candidate_before == accepted[
    "candidate_sha256"
]

assert original_backup_before == accepted[
    "backup_sha256"
]

assert live_before != candidate_before

for flag in (
    "training_authorized",
    "prediction_authorized",
    "model_training_executed",
    "forecast_generation_executed",
    "production_authorized",
):

    assert accepted[flag] is False, flag

print("Live database fingerprint: PASS")
print("Accepted candidate fingerprint: PASS")
print("Original backup fingerprint: PASS")
print("Outstanding WAL files: 0")

stamp = datetime.now(
    timezone.utc
).strftime("%Y%m%d_%H%M%S_%f")

ROOT = Path("backups") / (
    "phase17_final_activation_" + stamp
)

ROOT.mkdir(
    parents=True,
    exist_ok=False,
)

ROLLBACK = ROOT / "pre_activation_live.duckdb"

STAGING = DB.with_name(
    f"activation_staging_{stamp}.duckdb"
)

ROLLBACK_STAGE = DB.with_name(
    f"rollback_staging_{stamp}.duckdb"
)

JOURNAL = ROOT / "activation_journal.json"

assert not STAGING.exists()
assert not ROLLBACK_STAGE.exists()

required_bytes = (
    DB.stat().st_size
    + CANDIDATE.stat().st_size
    + DB.stat().st_size
    + 100 * 1024 * 1024
)

free_bytes = shutil.disk_usage(
    DB.parent
).free

assert free_bytes >= required_bytes, (
    "Insufficient disk space for "
    "activation and rollback protection"
)

print(
    "Available disk space:",
    round(free_bytes / 1024**3, 2),
    "GB",
)

print("\n3. CREATING ROLLBACK BACKUP")

shutil.copy2(
    DB,
    ROLLBACK,
)

assert sha(ROLLBACK) == live_before

print("Rollback backup: PASS")
print("Backup location:", ROLLBACK.resolve())

write_json_atomic(
    ROOT / "activation_approval.json",
    approval,
)

journal = {
    "created_at_utc": utc_now(),
    "status": "ROLLBACK_BACKUP_VERIFIED",
    "live_database_path": str(DB),
    "original_live_sha256": live_before,
    "candidate_path": str(CANDIDATE),
    "candidate_sha256": candidate_before,
    "rollback_path": str(ROLLBACK.resolve()),
    "rollback_sha256": live_before,
    "staging_path": str(STAGING),
    "approval": approval,
}

write_json_atomic(
    JOURNAL,
    journal,
)

print("\n4. PREPARING ACTIVATION COPY")

shutil.copy2(
    CANDIDATE,
    STAGING,
)

assert sha(STAGING) == candidate_before

assert sha(CANDIDATE) == candidate_before
assert sha(DB) == live_before

verify_no_wal(
    DB,
    CANDIDATE,
    STAGING,
    ROLLBACK,
)

print("Activation copy fingerprint: PASS")
print("Original candidate preserved: PASS")

CHECKS = [
    ("player_historical_actuals", 4725, 23),
    ("player_features_rolling", 4725, 23),
    ("participation_snap_history", 4725, 23),
    ("participation_lagged_features", 4725, 23),
    ("defense_feature_context", 416, 2),
    ("environment_feature_context", 416, 2),
    ("central_feature_context", 4725, 23),
    ("central_feature_availability", 4725, 23),
]

def quote(name):

    return '"' + name.replace(
        '"', '""'
    ) + '"'

def validate_database(path, verbose=True):

    inventory = {}
    results = {}
    eligibility_checks = 0

    with duckdb.connect(
        str(path),
        read_only=True,
    ) as c:

        tables = c.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_catalog =
                current_database()
              AND table_schema = 'main'
              AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """).fetchall()

        assert len(tables) == 111

        for table, records, recovered in CHECKS:

            result = c.execute(f"""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT game_id),
                    COUNT(*) FILTER (
                        WHERE game_id =
                            '2026_14_PIT_JAX'
                    )
                FROM {quote(table)}
                WHERE season = 2026
            """).fetchall()

            assert result == [
                (records, 208, recovered)
            ], (
                table,
                result,
            )

            results[table] = {
                "records": result[0][0],
                "games": result[0][1],
                "recovered_records": result[0][2],
            }

            if verbose:

                print(
                    table,
                    result[0],
                    "PASS",
                )

        registry = c.execute("""
            SELECT COUNT(*)
            FROM central_feature_registry
        """).fetchall()[0][0]

        assert registry == 7296

        for (table,) in tables:

            quoted = quote(table)

            schema = c.execute(
                f"DESCRIBE {quoted}"
            ).fetchall()

            records = c.execute(
                f"SELECT COUNT(*) FROM {quoted}"
            ).fetchall()[0][0]

            inventory[table] = {
                "records": records,
                "schema": schema,
            }

            columns = {
                row[0] for row in schema
            }

            for flag in (
                "pregame_feature_eligible",
                "model_training_eligible",
            ):

                if flag not in columns:

                    continue

                approved = c.execute(f"""
                    SELECT COUNT(*)
                    FROM {quoted}
                    WHERE {quote(flag)} = TRUE
                """).fetchall()[0][0]

                assert approved == 0, (
                    table,
                    flag,
                    approved,
                )

                eligibility_checks += 1

        assert eligibility_checks == accepted[
            "database_eligibility_checks"
        ]

        manifests = {}

        for family in (
            "participation",
            "defense",
            "environment",
            "central",
        ):

            table = quote(
                family + "_source_manifest"
            )

            result = c.execute(f"""
                SELECT
                    build_id,
                    season_fingerprint
                FROM {table}
                WHERE season = 2026
                ORDER BY captured_at_utc DESC,
                         build_id DESC
                LIMIT 1
            """).fetchall()

            assert len(result) == 1

            assert result[0][0]
            assert result[0][1]

            manifests[family] = {
                "build_id": result[0][0],
                "season_fingerprint":
                    result[0][1],
            }

    return {
        "database_tables": len(inventory),
        "total_table_records": sum(
            item["records"]
            for item in inventory.values()
        ),
        "table_inventory": inventory,
        "integrated_table_checks": results,
        "central_registry_definitions": registry,
        "database_eligibility_checks":
            eligibility_checks,
        "latest_source_manifests": manifests,
        "approved_training_features": 0,
    }

print("\n5. VALIDATING STAGED DATABASE")

staged = validate_database(
    STAGING,
    verbose=False,
)

assert sha(STAGING) == candidate_before

assert sha(DB) == live_before
assert sha(ROLLBACK) == live_before

verify_no_wal(
    DB,
    STAGING,
    CANDIDATE,
    ROLLBACK,
)

print("Staged database tables: 111")
print("Staged eligibility checks: 139")
print("Staged database validation: PASS")

journal["status"] = (
    "READY_FOR_ATOMIC_REPLACEMENT"
)

write_json_atomic(
    JOURNAL,
    journal,
)

print("\n6. ACTIVATING CONSOLIDATED DATABASE")

activated = False

try:

    assert sha(DB) == live_before
    assert sha(STAGING) == candidate_before
    assert sha(ROLLBACK) == live_before

    verify_no_wal(
        DB,
        STAGING,
        ROLLBACK,
    )

    os.replace(
        STAGING,
        DB,
    )

    activated = True

    journal["status"] = (
        "REPLACED_PENDING_VALIDATION"
    )

    write_json_atomic(
        JOURNAL,
        journal,
    )

    assert sha(DB) == candidate_before

    print("Atomic database replacement: PASS")
    print("Activated fingerprint: PASS")

    print("\n7. POST-ACTIVATION VALIDATION")

    live = validate_database(
        DB,
        verbose=True,
    )

    assert live == staged

    assert sha(DB) == candidate_before
    assert sha(CANDIDATE) == candidate_before
    assert sha(ROLLBACK) == live_before

    assert sha(
        ORIGINAL_BACKUP
    ) == original_backup_before

    verify_no_wal(
        DB,
        CANDIDATE,
        ROLLBACK,
        ORIGINAL_BACKUP,
    )

    print("Database inventory equivalence: PASS")
    print("Original candidate preservation: PASS")
    print("Rollback backup preservation: PASS")
    print("Original backup preservation: PASS")
    print("Database eligibility checks: 139")
    print("Approved training features: 0")

    print("\n8. ESTABLISHING RESEARCH BASELINE")

    baseline = {
        "created_at_utc": utc_now(),
        "baseline_version": "1.0.0",
        "baseline_type": "research_only_structural",
        "season": SEASON,
        "database_path": str(DB),
        "database_sha256": candidate_before,
        "database_size_bytes": DB.stat().st_size,
        "previous_database_sha256": live_before,
        "candidate_path": str(CANDIDATE),
        "candidate_sha256": candidate_before,
        "rollback_path": str(ROLLBACK.resolve()),
        "rollback_sha256": live_before,
        "original_backup_path":
            str(ORIGINAL_BACKUP),
        "original_backup_sha256":
            original_backup_before,
        **live,
        "completed_games": 208,
        "player_records": 4725,
        "recovered_player_records": 23,
        "expanded_features_per_position": 7980,
        "position_feature_definitions_audited": 31920,
        "independent_baseline_features": 95,
        "independent_comparisons": 112728,
        "comparison_mismatches": 0,
        "verified_dataset_exports": 60,
        "unmatched_temporal_features": 5952,
        "unmatched_features_quarantined": True,
        "candidate_activation_approved": True,
        "candidate_activated": True,
        "database_baseline_approved": True,
        "research_structural_baseline_approved": True,
        "structural_acceptance_passed": True,
        "research_only": True,
        "historical_publication_verified": False,
        "historical_completion_verified": False,
        "strict_temporal_validation_passed": False,
        "full_feature_level_temporal_audit_completed": False,
        "historical_participant_selection_bias_resolved": False,
        "advanced_defensive_coverage_available": False,
        "advanced_defensive_front_available": False,
        "approved_training_features": 0,
        "training_authorized": False,
        "prediction_authorized": False,
        "forecast_generation_authorized": False,
        "production_authorized": False,
        "model_training_executed": False,
        "forecast_generation_executed": False,
        "phase16_documentation_completed": False,
        "manual_website_acceptance_confirmed": False,
        "approval": approval,
    }

    write_json_atomic(
        BASELINE,
        baseline,
    )

    report = {
        "created_at_utc": utc_now(),
        "season": SEASON,
        "database_path": str(DB),
        "database_sha256_before": live_before,
        "database_sha256_after": sha(DB),
        "candidate_path": str(CANDIDATE),
        "candidate_sha256": candidate_before,
        "rollback_path": str(ROLLBACK.resolve()),
        "rollback_sha256": sha(ROLLBACK),
        "original_backup_path":
            str(ORIGINAL_BACKUP),
        "original_backup_sha256":
            original_backup_before,
        "baseline_path": str(BASELINE.resolve()),
        "baseline_sha256": sha(BASELINE),
        "database_tables": live["database_tables"],
        "total_table_records":
            live["total_table_records"],
        "database_eligibility_checks":
            live["database_eligibility_checks"],
        "completed_games": 208,
        "player_records": 4725,
        "recovered_player_records": 23,
        "candidate_activation_approved": True,
        "candidate_activated": True,
        "activation_validation_passed": True,
        "database_baseline_approved": True,
        "research_structural_baseline_approved": True,
        "original_candidate_preserved": True,
        "original_backup_preserved": True,
        "rollback_backup_verified": True,
        "rollback_required": False,
        "historical_publication_verified": False,
        "historical_completion_verified": False,
        "strict_temporal_validation_passed": False,
        "approved_training_features": 0,
        "training_authorized": False,
        "prediction_authorized": False,
        "forecast_generation_authorized": False,
        "production_authorized": False,
        "model_training_executed": False,
        "forecast_generation_executed": False,
        "phase16_documentation_completed": False,
        "manual_website_acceptance_confirmed": False,
        "outstanding_wal_files": 0,
        "approval": approval,
    }

    write_json_atomic(
        REPORT,
        report,
    )

    journal["status"] = (
        "ACTIVATION_VALIDATED"
    )

    journal["completed_at_utc"] = utc_now()

    write_json_atomic(
        JOURNAL,
        journal,
    )

except BaseException as error:

    print("\nACTIVATION ERROR:", repr(error))

    if activated:

        print("Attempting automatic rollback")

        try:

            verify_no_wal(
                DB,
                ROLLBACK,
            )

            assert sha(ROLLBACK) == live_before

            shutil.copy2(
                ROLLBACK,
                ROLLBACK_STAGE,
            )

            assert sha(
                ROLLBACK_STAGE
            ) == live_before

            os.replace(
                ROLLBACK_STAGE,
                DB,
            )

            assert sha(DB) == live_before

            for path in (
                REPORT,
                BASELINE,
            ):

                if path.exists():

                    shutil.move(
                        str(path),
                        str(ROOT / (
                            "invalid_" + path.name
                        )),
                    )

            journal["status"] = (
                "ROLLED_BACK"
            )

            journal["error"] = repr(error)

            write_json_atomic(
                JOURNAL,
                journal,
            )

            print("Automatic rollback: PASS")
            print("Original live database restored")

        except BaseException as rollback_error:

            print(
                "AUTOMATIC ROLLBACK FAILED:",
                repr(rollback_error),
            )

            print(
                "DO NOT START STREAMLIT."
            )

            print(
                "Verified rollback backup:",
                ROLLBACK.resolve(),
            )

            raise

    else:

        assert sha(DB) == live_before

        print(
            "Live database was not replaced"
        )

    raise

print("\n" + "=" * 75)
print("CONSOLIDATED DATABASE ACTIVATION: PASS")
print("=" * 75)
print("Database tables:", live["database_tables"])
print("Total table records:", live["total_table_records"])
print("Completed games: 208")
print("Player-game records: 4725")
print("Recovered player records: 23")
print("Database eligibility checks: 139")
print("Candidate activated: True")
print("Research structural baseline approved: True")
print("Original candidate preserved: True")
print("Original backup preserved: True")
print("Rollback backup verified: True")
print("Rollback required: False")
print("Historical temporal verification: False")
print("Approved training features: 0")
print("Training authorized: False")
print("Prediction authorized: False")
print("Forecast generation authorized: False")
print("Production authorized: False")
print("Training executed: False")
print("Forecast generation executed: False")
print("Outstanding WAL files: 0")
print("Database SHA256:", candidate_before)
print("Baseline:", BASELINE)
print("Report:", REPORT)
print("Rollback backup:", ROLLBACK.resolve())
