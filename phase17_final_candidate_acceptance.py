from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import duckdb

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

def load(name):

    return json.loads(
        Path(name).read_text(
            encoding="utf-8-sig"
        )
    )

def sha(path):

    with Path(path).open("rb") as f:

        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

rebuild = load(
    "pre_phase18_consolidated_rebuild.json"
)

expanded = load(
    "pre_phase18_expanded_datasets.json"
)

audit = load(
    "pre_phase18_feature_temporal_audit.json"
)

baseline = load(
    "pre_phase18_independent_reconstruction.json"
)

CANDIDATE = Path(
    rebuild["candidate_path"]
).resolve()

BACKUP = Path(
    rebuild["backup_path"]
).resolve()

ORIGINAL_CANDIDATE = Path(
    rebuild["previous_candidate_path"]
).resolve()

before = sha(DB)
candidate_before = sha(CANDIDATE)

print("=" * 75)
print("FINAL PRE-PHASE 18 CANDIDATE ACCEPTANCE")
print("=" * 75)

print("\n1. DATABASE PROTECTION")

assert before == rebuild[
    "live_database_sha256"
]

assert before == expanded[
    "live_database_sha256"
]

assert candidate_before == rebuild[
    "candidate_sha256"
]

assert candidate_before == expanded[
    "candidate_sha256"
]

assert sha(BACKUP) == before

assert sha(ORIGINAL_CANDIDATE) == rebuild[
    "previous_candidate_sha256"
]

for path in (
    DB,
    CANDIDATE,
    BACKUP,
    ORIGINAL_CANDIDATE,
):

    assert not Path(
        str(path) + ".wal"
    ).exists()

print("Live database fingerprint: PASS")
print("Integrated candidate fingerprint: PASS")
print("Original backup fingerprint: PASS")
print("Previous candidate fingerprint: PASS")
print("Outstanding WAL files: 0")

print("\n2. RECOVERY REPORT ACCEPTANCE")

required = [
    (
        rebuild,
        "integrated_candidate_validated",
    ),
    (
        rebuild,
        "source_manifests_refreshed",
    ),
    (
        rebuild,
        "central_fingerprint_refreshed",
    ),
    (
        expanded,
        "expanded_research_datasets_built",
    ),
    (
        expanded,
        "structural_validation_passed",
    ),
    (
        audit,
        "feature_metadata_audit_completed",
    ),
    (
        baseline,
        "independent_lag_reconstruction_completed",
    ),
    (
        baseline,
        "reconstructed_subset_current_game_excluded",
    ),
    (
        baseline,
        "unmatched_features_quarantined",
    ),
]

for report, flag in required:

    assert report[flag] is True, flag

    print(flag, "| PASS")

assert rebuild["preservation_checks"] == 111
assert rebuild["manifest_records_appended"] == 8

assert expanded["player_records"] == 4725
assert expanded["completed_games"] == 208
assert expanded["prediction_targets"] == 13

assert audit[
    "position_feature_definitions_audited"
] == 31920

assert baseline[
    "position_specific_features"
] == 95

assert baseline[
    "independent_comparisons"
] == 112728

assert baseline[
    "comparison_mismatches"
] == 0

assert baseline[
    "unmatched_temporal_features"
] == 5952

print("Recovery report chain: PASS")

print("\n3. EXPORTED DATASET PROTECTION")

verified_exports = 0

for report in (
    expanded,
    baseline,
):

    for filename, metadata in report[
        "exports"
    ].items():

        path = Path(filename)

        assert path.exists(), filename

        assert sha(path) == metadata[
            "sha256"
        ], filename

        verified_exports += 1

assert verified_exports == 60

assert sha(audit["audit_file"]) == audit[
    "audit_file_sha256"
]

print("Expanded dataset exports: 52")
print("Independent baseline exports: 8")
print("Verified dataset exports:", verified_exports)
print("Consolidated temporal audit: PASS")

print("\n4. INTEGRATED CANDIDATE VALIDATION")

with duckdb.connect(
    str(CANDIDATE),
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

    checks = [
        (
            "player_historical_actuals",
            4725,
            23,
        ),
        (
            "player_features_rolling",
            4725,
            23,
        ),
        (
            "participation_snap_history",
            4725,
            23,
        ),
        (
            "participation_lagged_features",
            4725,
            23,
        ),
        (
            "defense_feature_context",
            416,
            2,
        ),
        (
            "environment_feature_context",
            416,
            2,
        ),
        (
            "central_feature_context",
            4725,
            23,
        ),
        (
            "central_feature_availability",
            4725,
            23,
        ),
    ]

    for table, records, recovered in checks:

        result = c.execute(f"""
            SELECT
                COUNT(*),
                COUNT(DISTINCT game_id),
                COUNT(*) FILTER (
                    WHERE game_id =
                        '2026_14_PIT_JAX'
                )
            FROM "{table}"
            WHERE season = 2026
        """).fetchall()

        assert result == [
            (records, 208, recovered)
        ], (table, result)

        print(
            table,
            result[0],
            "PASS",
        )

    for family in (
        "participation",
        "defense",
        "environment",
        "central",
    ):

        result = c.execute(f"""
            SELECT
                build_id,
                season_fingerprint
            FROM "{family}_source_manifest"
            WHERE season = 2026
            ORDER BY captured_at_utc DESC,
                     build_id DESC
            LIMIT 1
        """).fetchall()

        expected = (
            rebuild["manifest_build_ids"][family],
            rebuild["source_fingerprints"][
                family
            ]["season_fingerprint"],
        )

        assert result == [expected], family

        print(
            family,
            "| latest source manifest: PASS",
        )

    registry = c.execute("""
        SELECT COUNT(*)
        FROM central_feature_registry
    """).fetchall()[0][0]

    assert registry == 7296

    print("Central feature registry:", registry)

    eligibility_checks = 0

    for (table,) in tables:

        quoted = (
            '"' + table.replace('"', '""') + '"'
        )

        schema = c.execute(
            f"DESCRIBE {quoted}"
        ).fetchall()

        columns = {
            row[0] for row in schema
        }

        for flag in (
            "pregame_feature_eligible",
            "model_training_eligible",
        ):

            if flag not in columns:
                continue

            result = c.execute(f"""
                SELECT COUNT(*)
                FROM {quoted}
                WHERE "{flag}" = TRUE
            """).fetchall()[0][0]

            assert result == 0, (
                table,
                flag,
                result,
            )

            eligibility_checks += 1

    print(
        "Database eligibility checks:",
        eligibility_checks,
    )

    print("Approved database feature flags: 0")

print("\n5. AUTHORIZATION RESTRICTIONS")

for report in (
    rebuild,
    expanded,
    audit,
    baseline,
):

    for flag in (
        "training_authorized",
        "prediction_authorized",
        "model_training_executed",
        "forecast_generation_executed",
        "candidate_activated",
    ):

        assert report[flag] is False, flag

assert baseline[
    "historical_completion_verified"
] is False

assert baseline[
    "historical_publication_verified"
] is False

assert baseline[
    "strict_temporal_validation_passed"
] is False

assert baseline[
    "approved_training_features"
] == 0

print("Training authorization: DISABLED")
print("Prediction authorization: DISABLED")
print("Historical temporal evidence: UNVERIFIED")
print("Quarantined features preserved: PASS")

print("\n6. FINAL DATABASE INTEGRITY")

assert sha(DB) == before
assert sha(CANDIDATE) == candidate_before
assert sha(BACKUP) == before

assert sha(ORIGINAL_CANDIDATE) == rebuild[
    "previous_candidate_sha256"
]

for path in (
    DB,
    CANDIDATE,
    BACKUP,
    ORIGINAL_CANDIDATE,
):

    assert not Path(
        str(path) + ".wal"
    ).exists()

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "live_database_path": str(DB),
    "live_database_sha256": before,
    "candidate_path": str(CANDIDATE),
    "candidate_sha256": candidate_before,
    "backup_path": str(BACKUP),
    "backup_sha256": sha(BACKUP),
    "database_tables": len(tables),
    "database_preservation_checks": 111,
    "manifest_records_appended": 8,
    "completed_games": 208,
    "player_records": 4725,
    "recovered_player_records": 23,
    "central_registry_definitions": 7296,
    "expanded_features_per_position": 7980,
    "position_feature_definitions_audited": 31920,
    "independent_baseline_features": 95,
    "independent_comparisons": 112728,
    "comparison_mismatches": 0,
    "verified_dataset_exports": verified_exports,
    "database_eligibility_checks": eligibility_checks,
    "unmatched_temporal_features": 5952,
    "unmatched_features_quarantined": True,
    "candidate_structural_acceptance_passed": True,
    "candidate_activation_ready_for_review": True,
    "candidate_activation_approved": False,
    "candidate_activated": False,
    "database_baseline_approved": False,
    "phase16_documentation_completed": False,
    "manual_website_acceptance_confirmed": False,
    "strict_temporal_validation_passed": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "approved_training_features": 0,
    "training_authorized": False,
    "prediction_authorized": False,
    "model_training_executed": False,
    "forecast_generation_executed": False,
    "production_authorized": False,
    "live_database_unchanged": True,
    "candidate_unchanged": True,
    "backup_unchanged": True,
}

Path(
    "pre_phase18_final_candidate_acceptance.json"
).write_text(
    json.dumps(
        report,
        indent=2,
        default=str,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("FINAL CANDIDATE STRUCTURAL ACCEPTANCE: PASS")
print("=" * 75)
print("Database tables: 111")
print("Completed games: 208")
print("Player-game records: 4725")
print("Recovered player records: 23")
print("Verified dataset exports: 60")
print("Independent comparisons: 112728")
print("Comparison mismatches: 0")
print("Candidate ready for activation review: True")
print("Candidate activation approved: False")
print("Candidate activated: False")
print("Live database unchanged: True")
print("Historical temporal verification: False")
print("Approved training features: 0")
print("Training executed: False")
print("Report: pre_phase18_final_candidate_acceptance.json")
