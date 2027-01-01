import os
from pathlib import Path

root = Path(__file__).resolve().parent

if os.name == "nt":
    entry = root / "local_app.py"
else:
    entry = root / "cloud_app.py"

exec(compile(entry.read_bytes(), str(entry), "exec"))
