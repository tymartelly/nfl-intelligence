from collections import Counter
from top_picks.projection_store import load_existing_projections
from top_picks.snapshot_reader import load_saved_picks
from pathlib import Path

records = load_existing_projections()

print("=== PROJECTION CONNECTION ===")
print("Total captured projections:", len(records))
print("By sport:", dict(Counter(r["sport"] for r in records)))

for sport in ("NFL", "NBA"):
    rows = [r for r in records if r["sport"] == sport]
    print(f"\n{sport} sample:")
    print(rows[:2])

print("\n=== QUALIFICATION RESULTS ===")

picks, warnings = load_saved_picks()

print("Total qualifying:", len(picks))
print("By sport:", dict(Counter(p["sport"] for p in picks)))

print("\n=== WARNINGS ===")
for warning in warnings[:20]:
    print(warning)

print("\n=== DASHBOARD CONNECTION ===")
for line in Path("top_picks/dashboard.py").read_text(
    encoding="utf-8-sig"
).splitlines():
    if "load_" in line or "import" in line:
        print(line)

print("\n=== DIAGNOSTIC COMPLETE ===")
