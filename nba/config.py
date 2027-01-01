from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

NBA_DATA_DIR = BASE_DIR / "data" / "nba"

NBA_DB_PATH = NBA_DATA_DIR / "nba_current.duckdb"

NBA_SEASON = "2026-27"

NBA_POSITIONS = (
    "PG",
    "SG",
    "SF",
    "PF",
    "C",
)

NBA_TARGETS = {
    "PTS": "Points",
    "AST": "Assists",
    "REB": "Rebounds",
    "PRA": "Points + Rebounds + Assists",
    "3PM": "Three-Pointers Made",
    "STL": "Steals",
    "BLK": "Blocks",
    "DD": "Double-Double",
    "TD": "Triple-Double",
}

NBA_PAGES = (
    "Dashboard",
    "Game Center",
    "Player Predictions",
    "Team Statistics",
    "Advanced Statistics",
    "Defensive Rankings",
    "Player Statistics",
    "Matchup Research",
    "Historical Games",
    "Data Center",
    "Data Quality Center",
    "Prediction Performance",
)
