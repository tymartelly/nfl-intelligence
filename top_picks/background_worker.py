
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
