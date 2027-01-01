import hashlib
import json
from pathlib import Path, PureWindowsPath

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


def resolve_portable_path(value, *, base_dir=None):
    root = Path(base_dir) if base_dir is not None else BASE_DIR
    raw_path = str(value)
    path = Path(raw_path)
    windows_path = PureWindowsPath(raw_path)

    if windows_path.is_absolute():
        if path.exists():
            return path
        parts = windows_path.parts
        data_index = next(
            (
                index
                for index, part in enumerate(parts)
                if part.lower() == "data"
            ),
            None,
        )
        if data_index is None:
            raise ValueError(
                f"Cannot rebase Windows path outside the data directory: "
                f"{raw_path}"
            )
        return root.joinpath(*parts[data_index:])

    if path.is_absolute():
        return path

    return root / path


def _read_verified_database_pointer(pointer_path, *, base_dir):
    pointer = json.loads(
        pointer_path.read_text(encoding="utf-8-sig")
    )
    database = resolve_portable_path(
        pointer["database"],
        base_dir=base_dir,
    )
    expected = str(pointer["database_sha256"]).upper()

    if not database.is_file():
        raise FileNotFoundError(
            f"NBA pointer database does not exist: {database}"
        )

    with database.open("rb") as handle:
        actual = hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()

    if actual != expected:
        raise ValueError(
            f"NBA pointer database checksum mismatch: {database}"
        )

    return database, expected


def resolve_active_database(*, base_dir=None):
    root = Path(base_dir) if base_dir is not None else BASE_DIR
    active_pointer = (
        root / "data" / "nba" / "reports"
        / "nba13_working_database.json"
    )

    try:
        return _read_verified_database_pointer(
            active_pointer,
            base_dir=root,
        )
    except FileNotFoundError:
        published_pointer = (
            root / "data" / "public_export"
            / "nba13_working_database.json"
        )
        return _read_verified_database_pointer(
            published_pointer,
            base_dir=root,
        )


def resolve_report_database(report, *, base_dir=None):
    root = Path(base_dir) if base_dir is not None else BASE_DIR
    raw_database = str(report["database"])
    database = resolve_portable_path(
        raw_database,
        base_dir=root,
    )

    if database.is_file():
        return database, str(report["database_sha256"]).upper()

    windows_database = PureWindowsPath(raw_database)
    if (
        windows_database.is_absolute()
        and windows_database.name.startswith("nba_foundation_")
    ):
        return resolve_active_database(base_dir=root)

    raise FileNotFoundError(
        f"NBA report database does not exist: {database}"
    )


def resolve_report_paths(report, *, base_dir=None):
    resolved = dict(report)

    if "database" in resolved:
        database, checksum = resolve_report_database(
            resolved,
            base_dir=base_dir,
        )
        resolved["database"] = str(database)
        resolved["database_sha256"] = checksum

    for key in (
        "directory",
        "output_directory",
        "core_manifest",
        "data_file",
        "availability_file",
        "pdf",
    ):
        value = resolved.get(key)
        if isinstance(value, str) and value:
            resolved[key] = str(
                resolve_portable_path(
                    value,
                    base_dir=base_dir,
                )
            )

    return resolved
