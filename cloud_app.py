"""Public PropTheory entry point: installs the published data, then runs local_app.py unchanged."""

import runpy
from pathlib import Path

from public_data.bootstrap import ensure_public_data

ensure_public_data()

runpy.run_path(str(Path(__file__).with_name("local_app.py")), run_name="__main__")
