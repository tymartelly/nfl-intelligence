import json
import shutil
import os
import ast
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone

from nfl_automation import statistical_checkpoint as cp
from nfl_automation import verify_refresh as vr
from nfl_automation import finalize_statistical_refresh as worker

ROOT = Path.cwd()
STATE = cp.STATE
LIVE = cp.LIVE
ARCHIVE = cp.ARCHIVE

stamp = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)

backup_dir = STATE / "completion_repair" / stamp
backup_dir.mkdir(parents=True, exist_ok=False)

checkpoint_path = STATE / "published_statistics_state.json"
checkpoint_module = ROOT / "nfl_automation/statistical_checkpoint.py"
worker_module = ROOT / "nfl_automation/finalize_statistical_refresh.py"

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def route_map(records):
    return {
        (r["position"], r["target"]): (
            r["contract_sha256"],
            r["artifact_sha256"],
            tuple(sorted(r["components"]))
        )
        for r in records
    }

print("\n=== STEP 7 CONSOLIDATED REPAIR ===", flush=True)

print("\n[1] Verifying successful publication", flush=True)

report = load(STATE / "latest_finalization.json")

require(
    report["status"] == "SERVING_INPUT_PUBLICATION_PASS",
    "Successful publication report required"
)

require(report["database_published"], "Database not published")
require(report["season"] == 2026, "Invalid season")
require(report["component_count"] == 8, "Invalid component count")

for flag in (
    "weather_enabled",
    "historical_matchups_enabled",
    "automatic_model_training",
    "previous_season_fallback"
):
    require(report[flag] is False, f"Invalid scope: {flag}")

require(
    report["protected_archive_unchanged"],
    "Archive preservation not established"
)

require(
    report["models_preserved"],
    "Model preservation not established"
)

require(
    report["historical_records_preserved"],
    "Historical preservation not established"
)

live_hash = cp.digest(LIVE)
archive_hash = vr.verify_protected_archive()

require(
    live_hash == report["publication"]["published_sha256"],
    "Live database differs from verified publication"
)

require(
    live_hash == report["candidate_sha256"],
    "Candidate fingerprint mismatch"
)

require(
    not Path(str(LIVE) + ".wal").exists(),
    "Live database has an active WAL"
)

print("Publication fingerprint: PASS")

print("\n[2] Rechecking models and sources", flush=True)

models = vr.verify_models()

require(
    route_map(models) == route_map(report["models_after"]),
    "Model fingerprints changed"
)

sources = vr.verify_sources()

require(
    not sources["missing"],
    "Required sources missing"
)

require(
    sources["verified"]["play_by_play"]["sha256"]
    == report["build"]["pbp"]["source_csv_sha256"],
    "Published play-by-play source differs from verified source"
)

print("Models: 10/10 PASS")
print("Required sources: PASS")

print("\n[3] Rechecking published serving data", flush=True)

validation = worker.runtime_gate(LIVE)
current = cp.statistical_state()

require(
    validation["research_features_current"],
    "Research features are stale"
)

require(
    validation["completed_games"]
    == report["validation"]["completed_games"],
    "Completed game count changed"
)

require(
    validation["serving_counts"]
    == report["validation"]["serving_counts"],
    "Serving counts differ from publication"
)

for table, details in current["feature_coverage"].items():
    require(details["rows"] > 0, f"Empty table: {table}")
    require(
        details["latest_week"] == current["latest_completed_week"],
        f"Stale coverage: {table}"
    )

require(cp.digest(LIVE) == live_hash, "Live database changed")
require(cp.digest(ARCHIVE) == archive_hash, "Archive changed")

print("Serving data: PASS")

print("\n[4] Creating repair backups", flush=True)

for path in (
    checkpoint_path,
    checkpoint_module,
    worker_module
):
    shutil.copy2(path, backup_dir / path.name)

print("Backups:", backup_dir)

print("\n[5] Installing guarded checkpoint advancement", flush=True)

helper = '''

def advance_published_checkpoint(publication, validation, archive_hash):
    """Advance statistical state only after verified publication."""

    if publication.get("published") is not True:
        raise RuntimeError("Verified publication required")

    live_hash = digest(LIVE)

    if live_hash != publication["published_sha256"]:
        raise RuntimeError("Published database fingerprint mismatch")

    if digest(ARCHIVE) != archive_hash:
        raise RuntimeError("Protected archive fingerprint mismatch")

    if validation.get("research_features_current") is not True:
        raise RuntimeError("Research feature coverage not current")

    current = statistical_state()

    if current["season"] != SEASON:
        raise RuntimeError("Invalid statistical season")

    if current["completed_games"] != validation["completed_games"]:
        raise RuntimeError("Completed game count mismatch")

    if current["latest_completed_week"] != validation["latest_completed_week"]:
        raise RuntimeError("Completed week mismatch")

    for table, details in current["feature_coverage"].items():
        if details["rows"] <= 0:
            raise RuntimeError(f"Empty feature table: {table}")

        if details["latest_week"] != current["latest_completed_week"]:
            raise RuntimeError(f"Stale feature table: {table}")

    if digest(LIVE) != live_hash:
        raise RuntimeError("Live database changed during checkpoint capture")

    if digest(ARCHIVE) != archive_hash:
        raise RuntimeError("Protected archive changed")

    path = STATE / "published_statistics_state.json"

    if path.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        shutil.copy2(
            path,
            STATE / f"published_statistics_state.{stamp}.bak.json"
        )

    result = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "database_sha256": live_hash,
        "archive_sha256": archive_hash,
        "components": list(COMPONENTS),
        "statistics": current,
        "weather_enabled": False,
        "historical_matchups_enabled": False,
        "automatic_model_training": False,
        "publication_verified": True
    }

    save_json(path, result)

    return result

'''

cp_text = checkpoint_module.read_text(encoding="utf-8")
worker_text = worker_module.read_text(encoding="utf-8")

if "def advance_published_checkpoint(" not in cp_text:
    marker = 'if __name__ == "__main__":'

    require(
        cp_text.count(marker) == 1,
        "Checkpoint insertion point ambiguous"
    )

    cp_text = cp_text.replace(marker, helper + "\n" + marker, 1)

hook = (
    '            report["database_published"] = True\n'
)

replacement = hook + '''
            checkpoint.advance_published_checkpoint(
                report["publication"],
                report["validation"],
                archive_hash
            )

            report["statistical_checkpoint_advanced"] = True
'''

if "checkpoint.advance_published_checkpoint(" not in worker_text:

    require(
        worker_text.count(hook) == 1,
        "Publication insertion point ambiguous"
    )

    worker_text = worker_text.replace(hook, replacement, 1)

ast.parse(cp_text)
ast.parse(worker_text)

def atomic_text(path, content):
    temp = path.with_suffix(".repair.tmp")
    temp.write_text(content, encoding="utf-8")
    os.replace(temp, path)

try:
    atomic_text(checkpoint_module, cp_text)
    atomic_text(worker_module, worker_text)

    subprocess.run(
        [
            sys.executable, "-m", "py_compile",
            str(checkpoint_module),
            str(worker_module)
        ],
        check=True
    )

    import importlib
    importlib.reload(cp)

    print("Checkpoint repair: INSTALLED")
    print("Future publication hook: INSTALLED")

    print("\n[6] Reconciling current checkpoint", flush=True)

    cp.advance_published_checkpoint(
        report["publication"],
        validation,
        archive_hash
    )

    changes = cp.detect_changes()

    require(
        not changes["rebuild_required"],
        "Checkpoint reconciliation failed"
    )

    require(
        not changes["changed_sources"],
        "Unreconciled statistical sources remain"
    )

    require(
        not changes["stale_feature_tables"],
        "Stale feature tables remain"
    )

    print("Changed sources: []")
    print("Stale feature tables: []")
    print("Rebuild required: False")

    print("\n[7] Running official refresh verification", flush=True)

    subprocess.run(
        [sys.executable, "-m", "nfl_automation.verify_refresh"],
        check=True
    )

    verified = load(STATE / "latest_refresh_verification.json")

    require(
        verified["status"] == "CURRENT_STATISTICS_VERIFIED",
        "Official refresh verification failed"
    )

    require(cp.digest(LIVE) == live_hash, "Live database changed")
    require(cp.digest(ARCHIVE) == archive_hash, "Archive changed")

except Exception:
    for path in (
        checkpoint_path,
        checkpoint_module,
        worker_module
    ):
        shutil.copy2(backup_dir / path.name, path)

    print("Repair rolled back to original files")
    raise

print("\n=== CHECKPOINT REPAIR SUMMARY ===")
print("Season: 2026 ONLY")
print("Statistical components: 8")
print("Verified model routes: 10/10")
print("Checkpoint reconciliation: PASS")
print("Future publication hook: INSTALLED")
print("Official refresh verification: PASS")
print("Database rebuild: NOT RUN")
print("Database modification: NONE")
print("Protected archive: UNCHANGED")
print("Model training: DISABLED")
print("Independent model validation: NOT ESTABLISHED")
print("Website runtime verification: PENDING")
print("Scheduled task reactivation: PENDING")
print("Backup directory:", backup_dir)

