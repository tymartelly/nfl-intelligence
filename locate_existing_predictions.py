from pathlib import Path
import pandas as pd

for path in Path("data").rglob("*.csv"):
    name = path.name.lower()

    if not any(x in name for x in (
        "projection", "prediction", "probabilities"
    )):
        continue

    try:
        columns = pd.read_csv(path, nrows=0).columns.tolist()

        if "player_id" not in columns:
            continue

        print("\nFILE:", path)
        print("MODIFIED:", pd.Timestamp(
            path.stat().st_mtime, unit="s"
        ))
        print("COLUMNS:", columns)

    except Exception as exc:
        print("ERROR:", path, exc)
