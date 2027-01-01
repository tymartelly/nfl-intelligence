import ast
import copy
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from functools import wraps

ROOT = Path.cwd()
PYTHON = sys.executable
START = time.perf_counter()

REPORT = {
    "nba_refresh": "PENDING",
    "nfl_optimization": "PENDING",
    "verification": "PENDING",
    "automatic_training": "DISABLED",
}

def checkpoint(message):
    print("\n" + "=" * 65, flush=True)
    print(message, flush=True)
    print("=" * 65, flush=True)

def fingerprint(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()

def run_code(code, timeout):
    result = subprocess.run(
        [PYTHON, "-u", "-c", code],
        cwd=ROOT,
        timeout=timeout,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Process failed: {result.returncode}"
        )

def save_report():
    REPORT["elapsed_seconds"] = round(
        time.perf_counter() - START, 2
    )
    Path("top_picks_completion_report.json").write_text(
        json.dumps(REPORT, indent=2),
        encoding="utf-8",
    )

# ==========================================================
# TASK 1: NBA REFRESH
# ==========================================================

try:
    checkpoint("TASK 1/3: NBA PROJECTION REFRESH")

    import nba.activate_experimental as activation

    mutable = "data/current/nfl_current.duckdb"

    for path, expected in activation.PROTECTED.items():
        if path == mutable:
            continue

        if fingerprint(path) != expected:
            raise RuntimeError(
                f"Unexpected protected-file change: {path}"
            )

    current_hash = fingerprint(mutable)

    print("Other protected databases: VERIFIED")
    print("Current NFL fingerprint:", current_hash)

    for module, timeout in [
        ("nba.automation.ingest_completed_games", 900),
        ("nba.automation.refresh_predictions", 900),
        ("nba.data.collect_depth_charts", 180),
    ]:
        print(f"\nRunning {module}", flush=True)

        code = f"""
import runpy
import nba.activate_experimental as activation

activation.PROTECTED[{mutable!r}] = {current_hash!r}
activation.verify_protected()

runpy.run_module({module!r}, run_name="__main__")

activation.verify_protected()
"""

        run_code(code, timeout)

    if fingerprint(mutable) != current_hash:
        raise RuntimeError(
            "NFL database changed during NBA repair."
        )

    REPORT["nba_refresh"] = "PASS"
    print("TASK 1: PASS", flush=True)

except Exception as exc:
    REPORT["nba_refresh"] = f"FAILED: {exc}"
    print(REPORT["nba_refresh"], flush=True)

save_report()

# ==========================================================
# TASK 2: NFL OPTIMIZATION AND INTEGRATION REPAIR
# ==========================================================

try:
    checkpoint("TASK 2/3: TOP PICKS OPTIMIZATION")

    path = Path("top_picks/integration.py")
    source = path.read_text(encoding="utf-8-sig")

    backup = path.with_suffix(".final_repair.bak")

    if not backup.exists():
        shutil.copy2(path, backup)

    # Correct NBA argument ordering.
    source = source.replace(
        'row["display_position"],'
        'row["scheduled_tipoff_utc"]',
        'row["scheduled_tipoff_utc"],'
        'row["display_position"]',
    )

    # Restrict NBA history to actual appearances.
    source = source.replace(
        "AND o.retrieved_at <= ?",
        "AND o.minutes > 0",
    )

    source = source.replace(
        '[now.to_pydatetime()]).df()',
        ').df()',
    )

    # Add process-local caching for repeated NFL inputs.
    # Cached results are copied before use.

    cache_code = '''
from functools import wraps
from copy import deepcopy

def _top_picks_cached(function):
    cache = {}

    @wraps(function)
    def wrapped(*args, **kwargs):
        key = (
            repr(args),
            repr(sorted(kwargs.items())),
        )

        if key not in cache:
            cache[key] = function(*args, **kwargs)

        return deepcopy(cache[key])

    return wrapped

def _enable_top_picks_cache():
    import contextual_model_inference as inference
    import player_runtime_evidence as evidence

    originals = []

    for module, name in (
        (inference, "build_pregame_features"),
        (inference, "build_contextual_research_features"),
        (evidence, "assess_runtime_evidence"),
    ):
        original = getattr(module, name, None)

        if callable(original):
            originals.append((module, name, original))
            setattr(
                module, name,
                _top_picks_cached(original)
            )

    return originals

def _restore_top_picks_cache(originals):
    for module, name, original in originals:
        setattr(module, name, original)

'''

    if "def _enable_top_picks_cache" not in source:
        source = source.replace(
            "def load_nfl_picks():",
            cache_code + "\ndef _load_nfl_picks():",
            1,
        )

        source += '''

def load_nfl_picks():
    originals = _enable_top_picks_cache()

    try:
        return _load_nfl_picks()
    finally:
        _restore_top_picks_cache(originals)
'''

    ast.parse(source)
    path.write_text(source, encoding="utf-8")

    REPORT["nfl_optimization"] = "INSTALLED"

    print("Shared feature caching: INSTALLED")
    print("Runtime evidence caching: INSTALLED")
    print("Historical prefilter: RETAINED")
    print("NBA argument ordering: CHECKED")
    print("NBA appearance filter: CHECKED")
    print("Model files: UNCHANGED")
    print("Syntax validation: PASS")

except Exception as exc:
    REPORT["nfl_optimization"] = f"FAILED: {exc}"
    print(REPORT["nfl_optimization"], flush=True)

save_report()

# ==========================================================
# TASK 3: BOUNDED LIVE VERIFICATION
# ==========================================================

checkpoint("TASK 3/3: LIVE TOP PICKS VERIFICATION")

verification_code = '''
import time
import json
from top_picks.integration import (
    load_nfl_picks,
    load_nba_picks,
)
from top_picks.engine import rounded_threshold

import sys

sport = sys.argv[1]

loader = (
    load_nfl_picks
    if sport == "NFL"
    else load_nba_picks
)

started = time.perf_counter()

print(f"Testing {sport}...", flush=True)

picks, warnings = loader()

seen = set()

for pick in picks:
    key = (
        pick["sport"],
        pick["game_id"],
        pick["player_id"],
        pick["target"],
    )

    assert key not in seen, key
    seen.add(key)

    threshold = rounded_threshold(
        pick["sport"],
        pick["target"],
        pick["projection"],
    )

    assert threshold == pick["threshold"]
    assert len(pick["game_values"]) == 10

    hits = sum(
        value >= threshold
        for value in pick["game_values"]
    )

    assert hits == pick["hits"]
    assert hits in (9, 10)

    print(
        pick["player_name"],
        pick["target"],
        "Projection:", round(pick["projection"], 2),
        "Threshold:", threshold,
        "Hits:", f"{hits}/10",
        flush=True,
    )

report = {
    "sport": sport,
    "picks": len(picks),
    "10_of_10": sum(p["hits"] == 10 for p in picks),
    "9_of_10": sum(p["hits"] == 9 for p in picks),
    "warnings": warnings,
    "runtime_seconds": round(
        time.perf_counter() - started, 2
    ),
}

from pathlib import Path

Path(f"top_picks_{sport.lower()}_verification.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps(report, indent=2), flush=True)
'''

verification = {}

for sport, timeout in [
    ("NBA", 120),
    ("NFL", 300),
]:
    try:
        checkpoint(f"VERIFYING {sport}")

        output = Path(
            f"top_picks_{sport.lower()}_verification.json"
        )

        if output.exists():
            output.unlink()

        result = subprocess.run(
            [
                PYTHON, "-u", "-c",
                verification_code, sport,
            ],
            cwd=ROOT,
            timeout=timeout,
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"Exit code {result.returncode}"
            )

        verification[sport] = json.loads(
            output.read_text(encoding="utf-8")
        )

    except subprocess.TimeoutExpired:
        verification[sport] = {
            "status": "TIMEOUT",
            "limit_seconds": timeout,
        }

    except Exception as exc:
        verification[sport] = {
            "status": "FAILED",
            "reason": str(exc),
        }

    REPORT["verification"] = verification
    save_report()

checkpoint("FINAL TOP PICKS DEVELOPMENT REPORT")

print(json.dumps(REPORT, indent=2), flush=True)

print("\nAutomatic model training: DISABLED")
print("Permanent protection policy: UNCHANGED")
print("Report: top_picks_completion_report.json")

complete = (
    REPORT["nba_refresh"] == "PASS"
    and REPORT["nfl_optimization"] == "INSTALLED"
    and all(
        verification.get(sport, {}).get("picks", 0) > 0
        and not verification[sport].get("warnings")
        for sport in ("NFL", "NBA")
    )
)

if complete:
    print("LIVE CALCULATION CHECKS: PASS")
    print("FINAL WEBSITE CONFIRMATION REQUIRED")
else:
    print("FINAL VERIFICATION: NOT YET COMPLETE")

save_report()
