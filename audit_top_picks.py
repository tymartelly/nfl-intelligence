from pathlib import Path
import duckdb

root = Path.cwd()
excluded = {
    ".venv", "venv", ".git", "__pycache__",
    "node_modules", "backups", "backup"
}

def excluded_path(path):
    return any(p.lower() in excluded for p in path.parts)

print("\n=== TOP PICKS STEP 1: INFRASTRUCTURE AUDIT ===")

print("\n=== WEBSITE ENTRY POINTS AND PAGES ===")
for path in sorted(root.rglob("*.py")):
    if excluded_path(path.relative_to(root)):
        continue
    name = path.stem.lower()
    if (
        "pages" in path.parts
        or name in {"app", "main", "streamlit_app"}
        or "prediction" in name
        or "predictor" in name
        or "projection" in name
        or "navigation" in name
        or "game_log" in name
    ):
        print(path.relative_to(root))

print("\n=== DATABASE INVENTORY ===")

databases = [
    p for p in root.rglob("*.duckdb")
    if not excluded_path(p.relative_to(root))
    and not any(
        x in str(p.relative_to(root)).lower()
        for x in [
            "feature_rebuilds", "snapshot",
            "candidate", "archive_backup"
        ]
    )
]

keywords = (
    "predict", "projection", "player",
    "game", "schedule", "injur",
    "roster", "boxscore", "box_score"
)

for db in sorted(databases):
    print(f"\nDATABASE: {db.relative_to(root)}")

    try:
        con = duckdb.connect(str(db), read_only=True)
        tables = con.execute("""
            SELECT table_schema, table_name
            FROM information_schema.tables
            WHERE table_schema NOT IN (
                'information_schema', 'pg_catalog'
            )
            ORDER BY table_schema, table_name
        """).fetchall()

        for schema, table in tables:
            if not any(k in table.lower() for k in keywords):
                continue

            print(f"\nTABLE: {schema}.{table}")

            columns = con.execute("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = ?
                  AND table_name = ?
                ORDER BY ordinal_position
            """, [schema, table]).fetchall()

            print("COLUMNS:")
            print(", ".join(
                f"{name} ({dtype})"
                for name, dtype in columns
            ))

        con.close()

    except Exception as exc:
        print(f"READ-ONLY AUDIT WARNING: {exc}")

print("\n=== PREDICTION DATA FILES ===")

for path in sorted(root.rglob("*")):
    if not path.is_file():
        continue

    relative = path.relative_to(root)

    if excluded_path(relative):
        continue

    if any(
        x in str(relative).lower()
        for x in [
            "feature_rebuilds", "snapshot",
            "backup", "raw", "manifest"
        ]
    ):
        continue

    if path.suffix.lower() not in {
        ".csv", ".parquet", ".json", ".sqlite", ".db"
    }:
        continue

    if any(
        k in path.stem.lower()
        for k in [
            "prediction", "projection",
            "game_log", "player_stats"
        ]
    ):
        print(relative)

print("\n=== STEP 1 AUDIT EXECUTION COMPLETE ===")
print("Database modifications: NONE")
print("Model modifications: NONE")
print("Automatic training: DISABLED")
print("Existing automation modifications: NONE")
