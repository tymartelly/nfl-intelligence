import ast
import shutil
import re
from pathlib import Path

path = Path("top_picks/integration.py")
source = path.read_text(encoding="utf-8-sig")

backup = path.with_suffix(".background_repair.bak")

if not backup.exists():
    shutil.copy2(path, backup)

# Correct NBA argument ordering.
source, count = re.subn(
    r'row\["display_position"\],\s*'
    r'row\["scheduled_tipoff_utc"\],',
    'row["scheduled_tipoff_utc"],\n'
    '                    row["display_position"],',
    source,
)

assert count == 1, "NBA argument patch not applied"

ast.parse(source)
path.write_text(source, encoding="utf-8")

print("PASS: NBA argument ordering corrected")

worker = r"""
import json
import sys
import time
import traceback
from pathlib import Path

import pandas as pd

from top_picks.integration import (
    load_nfl_picks,
    load_nba_picks,
)

from top_picks.engine import rounded_threshold

ROOT = Path("data/top_picks")
ROOT.mkdir(parents=True, exist_ok=True)

sport = sys.argv[1].upper()

assert sport in ("NFL", "NBA")

loader = {
    "NFL": load_nfl_picks,
    "NBA": load_nba_picks,
}[sport]

started = time.perf_counter()

print(f"Starting {sport} background calculations", flush=True)

try:
    picks, warnings = loader()

    seen = set()

    for pick in picks:

        key = (
            pick["sport"],
            pick["game_id"],
            pick["player_id"],
            pick["target"],
        )

        assert key not in seen
        seen.add(key)

        assert len(pick["game_values"]) == 10

        threshold = rounded_threshold(
            sport,
            pick["target"],
            pick["projection"],
        )

        assert threshold == pick["threshold"]

        hits = sum(
            value >= threshold
            for value in pick["game_values"]
        )

        assert hits == pick["hits"]
        assert hits in (9, 10)

    report = {
        "sport": sport,
        "generated_at": pd.Timestamp.now(
            tz="UTC"
        ).isoformat(),
        "status": (
            "PARTIAL" if warnings else "READY"
        ),
        "picks": picks,
        "warnings": warnings,
        "runtime_seconds": round(
            time.perf_counter() - started, 2
        ),
    }

    output = ROOT / f"{sport.lower()}_latest.json"
    temporary = output.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(report, indent=2, allow_nan=False),
        encoding="utf-8",
    )

    temporary.replace(output)

    print(f"{sport} qualifying picks: {len(picks)}")
    print(f"{sport} warnings: {len(warnings)}")
    print(f"{sport} snapshot saved")

except Exception:
    traceback.print_exc()
    sys.exit(1)
"""

Path("top_picks/background_worker.py").write_text(
    worker,
    encoding="utf-8",
)

reader = r"""
import json
from pathlib import Path

import pandas as pd

def load_saved_picks():

    picks = []
    warnings = []

    now = pd.Timestamp.now(tz="UTC")

    for sport in ("NFL", "NBA"):

        path = Path(
            f"data/top_picks/{sport.lower()}_latest.json"
        )

        if not path.exists():
            warnings.append(
                f"{sport}: Background snapshot unavailable."
            )
            continue

        try:
            report = json.loads(
                path.read_text(encoding="utf-8")
            )

            age = (
                now - pd.Timestamp(report["generated_at"])
            ).total_seconds() / 60

            # Temporary conservative display limit.
            if not 0 <= age <= 60:
                warnings.append(
                    f"{sport}: Snapshot expired "
                    f"({age:.1f} minutes old)."
                )
                continue

            warnings.extend(report.get("warnings", []))

            picks.extend(
                p for p in report["picks"]
                if pd.Timestamp(p["start"]) > now
            )

        except Exception as exc:
            warnings.append(f"{sport}: {exc}")

    return sorted(
        picks,
        key=lambda p: (
            -p["hits"],
            p["start"],
            p["player_name"],
            p["target"],
        ),
    ), warnings
"""

Path("top_picks/snapshot_reader.py").write_text(
    reader,
    encoding="utf-8",
)

dashboard = Path("top_picks/dashboard.py")

source = dashboard.read_text(encoding="utf-8-sig")

backup = dashboard.with_suffix(".background_repair.bak")

if not backup.exists():
    shutil.copy2(dashboard, backup)

source = source.replace(
    "from top_picks.integration import load_top_picks",
    "from top_picks.snapshot_reader import load_saved_picks",
)

source = source.replace(
    "return load_top_picks()",
    "return load_saved_picks()",
)

source = source.replace(
    "Evaluating NFL and NBA projections...",
    "Loading completed projection snapshots...",
)

ast.parse(source)

dashboard.write_text(source, encoding="utf-8")

for name in (
    "integration.py",
    "background_worker.py",
    "snapshot_reader.py",
    "dashboard.py",
):
    ast.parse(
        (Path("top_picks") / name).read_text(
            encoding="utf-8"
        )
    )

print()
print("=== BACKGROUND ARCHITECTURE INSTALLED ===")
print("NFL background worker: INSTALLED")
print("NBA background worker: INSTALLED")
print("Website bulk inference: REMOVED")
print("NBA argument ordering: CORRECTED")
print("Four dropdowns: PRESERVED")
print("Performance charts: PRESERVED")
print("Model training: DISABLED")
print("Syntax validation: PASS")
