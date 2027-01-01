from pathlib import Path
import shutil
import ast

path = Path("top_picks/integration.py")
source = path.read_text(encoding="utf-8-sig")

marker = "                    try:\n                        result, reason = ("

replacement = """                    from top_picks.engine import INCREMENTS

                    minimum = INCREMENTS["NFL"].get(target)

                    if minimum is None:
                        continue

                    if int(actual["actual"].ge(minimum).sum()) < 9:
                        continue

                    try:
                        result, reason = ("""

if source.count(marker) != 1:
    raise SystemExit("Patch stopped: expected source not found.")

updated = source.replace(marker, replacement, 1)

ast.parse(updated)

shutil.copy2(
    path,
    path.with_suffix(".performance_backup.py")
)

path.write_text(updated, encoding="utf-8")

print("=== PERFORMANCE PATCH INSTALLED ===")
print("Historical prefilter: ACTIVE")
print("Unnecessary inference calls: REDUCED")
print("Prediction models: UNCHANGED")
print("Qualification rules: UNCHANGED")
print("Syntax validation: PASS")
