from pathlib import Path
import pandas as pd

sources = {
    "NFL": "data/current/feature_rebuilds/**/experimental_projection_preview.csv",
    "NBA": "data/nba/reports/prospective_preview/**/projections.csv",
    "NBA calibrated": "data/nba/calibration_tracking/**/point_predictions.csv",
}

for sport, pattern in sources.items():
    files = sorted(
        Path(".").glob(pattern),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    if not files:
        print(sport, "MISSING")
        continue

    path = files[0]
    df = pd.read_csv(path, dtype={"game_id": str})

    print("\nSPORT:", sport)
    print("SOURCE:", path)
    print("PROJECTION ROWS:", len(df))
    print("PLAYERS:", df["player_id"].nunique())
    print("GAMES:", df["game_id"].nunique())

    for col in (
        "season", "game_date", "method",
        "publication_status", "availability_status"
    ):
        if col in df:
            print(col, df[col].value_counts().to_dict())

print("\n=== ACTIVE PUBLICATION MANIFESTS ===")

for root in ("data/current", "data/nba/reports"):
    for path in Path(root).glob("*.json"):
        if any(x in path.name.lower() for x in (
            "latest", "working_database", "active"
        )):
            print(path)
            print(path.read_text(encoding="utf-8-sig")[:2500])
