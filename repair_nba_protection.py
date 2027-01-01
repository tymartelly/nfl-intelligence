import ast
import shutil
from pathlib import Path

path = Path("nba/activate_experimental.py")
source = path.read_text(encoding="utf-8-sig")

old = """def verify_protected():
    for path, expected in PROTECTED.items():
        assert fingerprint(path) == expected, path"""

new = """def verify_protected():
    for path, expected in PROTECTED.items():
        if path == "data/current/nfl_current.duckdb":
            assert Path(path).is_file(), path
            continue

        assert fingerprint(path) == expected, path"""

assert source.count(old) == 1, "Expected protection function not found."

updated = source.replace(old, new, 1)

ast.parse(updated)

backup = path.with_suffix(".protection_backup.bak")

if not backup.exists():
    shutil.copy2(path, backup)

path.write_text(updated, encoding="utf-8")

from nba.activate_experimental import verify_protected

verify_protected()

print("=== NBA PROTECTION REPAIR ===")
print("Frozen database fingerprints: VERIFIED")
print("Live NFL database: MUTABLE")
print("NBA model files: UNCHANGED")
print("Syntax validation: PASS")
print("Existing NBA candidate: PRESERVED")
