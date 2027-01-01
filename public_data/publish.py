"""Manually export 2026 NFL and 2026-27 NBA data and upload it to GitHub.

Run locally after refreshing data:

    .venv\\Scripts\\python.exe -m public_data.publish

Protected sources are read-only. Existing predictions are exported only when
their snapshots are complete and current; this command never generates them.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import duckdb

from nba.config import resolve_portable_path
from public_data.common import (
    ASSET_TARGETS,
    MANIFEST_NAME,
    NBA_POINTER,
    REPO,
    RELEASE_TAG,
    ROOT,
    SEASONS,
)

EXPORT_DIR = ROOT / "data" / "public_export"
MAX_RELEASE_ASSET_BYTES = 2 * 1024**3
MAX_CLOUD_STORAGE_BYTES = 50 * 1024**3
FROZEN_NFL_EXPORT = "20dbb1d:cloud_serving/nfl.json"
FROZEN_NFL_EXPORT_SHA256 = (
    "a38e850e0bb315dc38a621c9d097fbc8f2264222224a22da58cef8244dafcefb"
)
FROZEN_NFL_REVISION = (
    "bd3e8b6bba3c95ba26d8ff440bd6f02117a04aa722e9b9ed467d35f6ad693df2"
)
FROZEN_NFL_REPORT_PATH = (
    ROOT
    / "data"
    / "current"
    / "feature_rebuilds"
    / "step7"
    / "runs"
    / "20270101T031513299492Z"
    / "report.json"
)
LATEST_NFL_REPORT_PATH = (
    ROOT
    / "data"
    / "current"
    / "feature_rebuilds"
    / "step7"
    / "latest_refresh_verification.json"
)
FROZEN_NFL_SOURCE_RUNS = {
    "20270101_030100_135014": {
        "report": ROOT
        / "data"
        / "source_verification"
        / "20270101_030100_135014"
        / "staged_source_verification.json",
        "files": {
            "rosters.csv": ROOT
            / "data"
            / "source_verification"
            / "20270101_030100_135014"
            / "staged"
            / "rosters.csv",
            "depth_charts.csv": ROOT
            / "data"
            / "source_verification"
            / "20270101_030100_135014"
            / "staged"
            / "depth_charts.csv",
        },
    },
    "20261231_163023_333428": {
        "report": ROOT
        / "data"
        / "source_verification"
        / "20261231_163023_333428"
        / "staged_source_verification.json",
        "files": {
            "injuries.csv": ROOT
            / "data"
            / "source_verification"
            / "20261231_163023_333428"
            / "staged"
            / "injuries.csv",
        },
    },
}
FROZEN_NFL_RUNTIME_FILES = {
    "nfl_rosters_source_report.json": FROZEN_NFL_SOURCE_RUNS[
        "20270101_030100_135014"
    ]["report"],
    "nfl_rosters.csv": FROZEN_NFL_SOURCE_RUNS[
        "20270101_030100_135014"
    ]["files"]["rosters.csv"],
    "nfl_depth_charts.csv": FROZEN_NFL_SOURCE_RUNS[
        "20270101_030100_135014"
    ]["files"]["depth_charts.csv"],
    "nfl_injuries_source_report.json": FROZEN_NFL_SOURCE_RUNS[
        "20261231_163023_333428"
    ]["report"],
    "nfl_injuries.csv": FROZEN_NFL_SOURCE_RUNS[
        "20261231_163023_333428"
    ]["files"]["injuries.csv"],
}
NBA_PREVIEW_PATH = ROOT / "data" / "nba" / "reports" / "nba13_preview_latest.json"
NBA_DEPTH_CHART_REPORT_PATH = (
    ROOT / "data" / "nba" / "depth_charts" / "latest_candidate.json"
)
NBA_INJURY_REPORT_PATH = (
    ROOT / "data" / "nba" / "automation" / "latest_normalized_injuries.json"
)
NBA_INJURY_DOWNLOAD_PATH = (
    ROOT / "data" / "nba" / "automation" / "latest_injury_download.json"
)
NBA_FULL_GAME_DVP_REPORT_PATH = (
    ROOT / "data" / "nba" / "defensive_matchups" / "latest_candidate.json"
)
NBA_DEPTH_CHART_PUBLIC_DIR = "data/nba/depth_charts/public_assets/current"
NBA_INJURY_PUBLIC_DIR = (
    "data/nba/automation/normalized_injuries/public_assets/current"
)
NBA_PREVIEW_ASSETS = {
    "candidates": ("nba_preview_candidates.csv", "candidates.csv"),
    "features": ("nba_preview_features.csv", "features.csv"),
    "probabilities": ("nba_preview_probabilities.csv", "probabilities.csv"),
    "projections": ("nba_preview_projections.csv", "projections.csv"),
    "roles": ("nba_preview_roles.csv", "roles.csv"),
}
NBA_REPORT_FILES = {
    "nba08_holdout_latest.json": (
        "experimental_holdout",
        (("nba_holdout_comparison.csv", "holdout_comparison.csv"),),
    ),
    "nba09_unified_latest.json": (
        "unified_projection",
        (
            ("nba_unified_holdout_metrics.csv", "unified_holdout_metrics.csv"),
            ("nba_unified_holdout_projections.csv", "unified_holdout_projections.csv"),
        ),
    ),
    "nba10_probability_latest.json": (
        "joint_probability",
        (
            ("nba_probability_category_metrics.csv", "category_metrics.csv"),
            ("nba_probability_reliability.csv", "probability_reliability.csv"),
            ("nba_probability_residual_library.csv", "residual_library.csv"),
            ("nba_probability_threshold_metrics.csv", "threshold_metrics.csv"),
        ),
    ),
    "full_season_research_latest.json": (
        "full_season_research",
        (
            ("nba_research_feature_coverage.csv", "feature_coverage.csv"),
            ("nba_research_historical_features.csv", "historical_features.csv"),
            ("nba_research_historical_roles.csv", "historical_role_classifications.csv"),
        ),
    ),
    "historical_calibration_latest.json": ("historical_calibration", ()),
    "interval_calibration_latest.json": (
        "interval_calibration",
        (
            ("nba_calibration_configuration.json", "calibration_configuration.json"),
            ("nba_calibration_conditional_library.csv", "frozen_conditional_library.csv"),
            ("nba_calibration_original_library.csv", "frozen_original_library.csv"),
        ),
    ),
}
NBA_STATIC_REPORTS = {
    "data_quality_restrictions.json": "nba_data_quality_restrictions.json",
    "participation_exception.json": "nba_participation_exception.json",
    "full_season_temporal_validation.json": "nba_temporal_validation.json",
    "nba07_source_availability.json": "nba07_source_availability.json",
    "nba07_permanent_validation.json": "nba07_permanent_validation.json",
}
SOURCES = {
    "nfl_intelligence.duckdb": ROOT / "data" / "nfl_intelligence.duckdb",
    "nfl_current.duckdb": ROOT / "data" / "current" / "nfl_current.duckdb",
    "nba13_working_database.json": NBA_POINTER,
    "nba13_preview_latest.json": NBA_PREVIEW_PATH,
    "nfl.json": ROOT / "data" / "top_picks" / "shared" / "nfl.json",
    "nba.json": ROOT / "data" / "top_picks" / "shared" / "nba.json",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _sql_string(value: str) -> str:
    return value.replace("'", "''")


def _catalog_signature(con, catalog: str) -> dict:
    signature = {}
    catalogs = (
        ("tables", "duckdb_tables", "table_name"),
        ("views", "duckdb_views", "view_name"),
        ("indexes", "duckdb_indexes", "index_name"),
    )
    for kind, function, name_column in catalogs:
        internal_filter = (
            "" if function == "duckdb_indexes" else "AND NOT internal "
        )
        rows = con.execute(
            f"SELECT schema_name, {name_column}, sql FROM {function}() "
            f"WHERE database_name = ? AND schema_name = 'main' {internal_filter}"
            "ORDER BY 1, 2",
            [catalog],
        ).fetchall()
        signature[kind] = rows
    return signature


def _table_ddl(sql: str, table: str) -> str:
    match = re.match(r"(?is)^\s*CREATE\s+TABLE\s+.+?\(", sql)
    if not match:
        raise RuntimeError(f"Could not read CREATE TABLE definition for {table}.")
    quoted_table = table.replace('"', '""')
    return f'CREATE TABLE "{quoted_table}" ({sql[match.end():]}'


def filtered_copy(
    source: Path,
    target: Path,
    allowed_seasons: tuple[str, ...],
) -> dict:
    """Export the full main schema, retaining only the requested season rows."""

    if source.resolve() == target.resolve():
        raise ValueError("Filtered export cannot overwrite its source database.")
    if target.exists():
        target.unlink()
    target.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(target))
    try:
        con.execute(f"ATTACH '{_sql_string(str(source))}' AS src (READ_ONLY)")
        catalog = con.execute("SELECT current_database()").fetchone()[0]
        source_signature = _catalog_signature(con, "src")
        tables = source_signature["tables"]
        season_columns = {
            row[0]
            for row in con.execute(
                "SELECT DISTINCT table_name FROM information_schema.columns "
                "WHERE table_catalog = 'src' AND table_schema = 'main' "
                "AND lower(column_name) = 'season' AND table_name IN ("
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_catalog = 'src' AND table_schema = 'main' "
                "AND table_type = 'BASE TABLE')"
            ).fetchall()
        }
        season_values = ", ".join(
            f"'{_sql_string(value)}'" for value in allowed_seasons
        )
        for _, table, ddl in tables:
            con.execute(_table_ddl(ddl, table))
            where = (
                f' WHERE CAST("season" AS VARCHAR) IN ({season_values})'
                if table in season_columns
                else ""
            )
            con.execute(
                f'INSERT INTO "{table}" SELECT * FROM src."{table}"{where}'
            )
        for _, view, ddl in source_signature["views"]:
            con.execute(ddl)
        for _, _, ddl in source_signature["indexes"]:
            con.execute(ddl)
        if _catalog_signature(con, catalog) != source_signature:
            raise RuntimeError(
                f"Filtered database schema does not match source schema: {source}"
            )
        con.execute("DETACH src")
    finally:
        con.close()
    return {
        "tables": len(tables),
        "views": len(source_signature["views"]),
        "indexes": len(source_signature["indexes"]),
        "season_filtered_tables": len(season_columns),
        "seasons": list(allowed_seasons),
    }


def content_digest(path: Path) -> str:
    """Stable digest of schema and table contents, independent of file layout."""

    con = duckdb.connect(str(path), read_only=True)
    try:
        catalog = con.execute("SELECT current_database()").fetchone()[0]
        schema = _catalog_signature(con, catalog)
        tables = [
            row[0]
            for row in con.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'main' AND table_type = 'BASE TABLE' ORDER BY 1"
            ).fetchall()
        ]
        digest = hashlib.sha256()
        digest.update(json.dumps(schema, sort_keys=True, default=str).encode())
        for table in tables:
            count, checksum = con.execute(
                f'SELECT count(*), coalesce(bit_xor(hash(t)), 0) '
                f'FROM "{table}" t'
            ).fetchone()
            digest.update(f"{table}|{count}|{checksum}\n".encode())
    finally:
        con.close()
    return digest.hexdigest()


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _validate_nba_runtime_sources(pointer: dict) -> dict:
    depth_report = _read_json(NBA_DEPTH_CHART_REPORT_PATH)
    if (
        depth_report.get("season") != "2026-27"
        or depth_report.get("status") != "DEPTH_CHART_COLLECTION_COMPLETE"
        or depth_report.get("teams_collected") != 30
    ):
        raise RuntimeError("NBA depth-chart snapshot is not a complete 2026-27 report.")
    if depth_report.get("database_sha256", "").lower() != pointer[
        "database_sha256"
    ].lower():
        raise RuntimeError(
            "NBA depth-chart report does not match the active database pointer."
        )
    depth_directory = resolve_portable_path(
        depth_report["output_directory"],
        base_dir=ROOT,
    )
    depth_files = {
        "player_positions.csv": depth_directory / "player_positions.csv",
        "espn_rosters.csv": depth_directory / "espn_rosters.csv",
        "espn_depth_charts.csv": depth_directory / "espn_depth_charts.csv",
    }
    for path in depth_files.values():
        if not path.is_file():
            raise FileNotFoundError(f"NBA depth-chart asset is missing: {path}")
    if sha256(depth_files["player_positions.csv"]).lower() != depth_report.get(
        "position_file_sha256", ""
    ).lower():
        raise RuntimeError("NBA player-position checksum does not match its report.")

    injury_report = _read_json(NBA_INJURY_REPORT_PATH)
    if (
        injury_report.get("season") != "2026-27"
        or injury_report.get("status") != "OFFICIAL_INJURY_NORMALIZATION_PASS"
    ):
        raise RuntimeError("NBA injury snapshot is not a complete 2026-27 report.")
    if injury_report.get("database_sha256", "").lower() != pointer[
        "database_sha256"
    ].lower():
        raise RuntimeError(
            "NBA injury report does not match the active database pointer."
        )
    injury_download = _read_json(NBA_INJURY_DOWNLOAD_PATH)
    if (
        injury_download.get("season") != "2026-27"
        or injury_download.get("sha256", "").lower()
        != injury_report.get("source_sha256", "").lower()
    ):
        raise RuntimeError("NBA injury report and source download do not match.")

    availability_path = resolve_portable_path(
        injury_report["availability_file"],
        base_dir=ROOT,
    )
    injury_pdf_path = resolve_portable_path(
        injury_download["pdf"],
        base_dir=ROOT,
    )
    for path in (availability_path, injury_pdf_path):
        if not path.is_file():
            raise FileNotFoundError(f"NBA injury runtime asset is missing: {path}")
    if sha256(availability_path).lower() != injury_report.get(
        "availability_sha256", ""
    ).lower():
        raise RuntimeError("NBA availability checksum does not match its report.")
    if sha256(injury_pdf_path).lower() != injury_download["sha256"].lower():
        raise RuntimeError("NBA injury PDF checksum does not match its download report.")

    dvp_report = _read_json(NBA_FULL_GAME_DVP_REPORT_PATH)
    if (
        dvp_report.get("season") != "2026-27"
        or dvp_report.get("status") != "FULL_GAME_DVP_COLLECTED"
        or dvp_report.get("rows") != 1050
    ):
        raise RuntimeError("NBA defensive-matchup snapshot is not a complete report.")
    dvp_path = resolve_portable_path(
        dvp_report["data_file"],
        base_dir=ROOT,
    )
    if not dvp_path.is_file():
        raise FileNotFoundError(f"NBA defensive-matchup data is missing: {dvp_path}")
    if sha256(dvp_path).lower() != dvp_report.get(
        "data_sha256", ""
    ).lower():
        raise RuntimeError("NBA defensive-matchup checksum does not match its report.")

    return {
        "depth_chart_report": depth_report,
        "depth_chart_files": depth_files,
        "injury_report": injury_report,
        "injury_download": injury_download,
        "availability_path": availability_path,
        "injury_pdf_path": injury_pdf_path,
        "dvp_report": dvp_report,
        "dvp_path": dvp_path,
    }


def _add_nba_runtime_assets(
    sources: dict,
    entries: dict,
    public_database_sha256: str,
) -> None:
    runtime = sources["nba_runtime"]
    source_database_sha256 = sources["pointer"]["database_sha256"]

    depth_report = dict(runtime["depth_chart_report"])
    if depth_report["database_sha256"].lower() != source_database_sha256.lower():
        raise RuntimeError("NBA depth-chart source database changed before export.")
    depth_report["source_database_sha256"] = source_database_sha256
    depth_report["database_sha256"] = public_database_sha256
    depth_report["output_directory"] = NBA_DEPTH_CHART_PUBLIC_DIR
    depth_report["runtime_asset_sha256"] = {}
    for asset_name, filename in (
        ("nba_depth_chart_positions.csv", "player_positions.csv"),
        ("nba_depth_chart_rosters.csv", "espn_rosters.csv"),
        ("nba_depth_chart_charts.csv", "espn_depth_charts.csv"),
    ):
        source = runtime["depth_chart_files"][filename]
        shutil.copyfile(source, EXPORT_DIR / asset_name)
        depth_report["runtime_asset_sha256"][filename] = sha256(source)
        entries[asset_name] = {"kind": "runtime-data"}
    (EXPORT_DIR / "nba_depth_chart_latest.json").write_text(
        json.dumps(depth_report, indent=2) + "\n",
        encoding="utf-8",
    )
    entries["nba_depth_chart_latest.json"] = {"kind": "runtime-report"}

    injury_report = dict(runtime["injury_report"])
    if injury_report["database_sha256"].lower() != source_database_sha256.lower():
        raise RuntimeError("NBA injury source database changed before export.")
    injury_report["source_database_sha256"] = source_database_sha256
    injury_report["database_sha256"] = public_database_sha256
    injury_report["directory"] = NBA_INJURY_PUBLIC_DIR
    injury_report["availability_file"] = ASSET_TARGETS[
        "nba_injury_availability.csv"
    ]
    shutil.copyfile(
        runtime["availability_path"],
        EXPORT_DIR / "nba_injury_availability.csv",
    )
    entries["nba_injury_availability.csv"] = {"kind": "runtime-data"}
    (EXPORT_DIR / "nba_latest_normalized_injuries.json").write_text(
        json.dumps(injury_report, indent=2) + "\n",
        encoding="utf-8",
    )
    entries["nba_latest_normalized_injuries.json"] = {"kind": "runtime-report"}

    injury_download = dict(runtime["injury_download"])
    injury_download["pdf"] = ASSET_TARGETS["nba_injury_report_pdf.pdf"]
    shutil.copyfile(
        runtime["injury_pdf_path"],
        EXPORT_DIR / "nba_injury_report_pdf.pdf",
    )
    entries["nba_injury_report_pdf.pdf"] = {"kind": "runtime-source"}
    (EXPORT_DIR / "nba_latest_injury_download.json").write_text(
        json.dumps(injury_download, indent=2) + "\n",
        encoding="utf-8",
    )
    entries["nba_latest_injury_download.json"] = {"kind": "runtime-report"}

    dvp_report = dict(runtime["dvp_report"])
    dvp_report["data_file"] = ASSET_TARGETS["nba_full_game_dvp.csv"]
    shutil.copyfile(
        runtime["dvp_path"],
        EXPORT_DIR / "nba_full_game_dvp.csv",
    )
    entries["nba_full_game_dvp.csv"] = {"kind": "runtime-data"}
    (EXPORT_DIR / "nba_full_game_dvp_latest.json").write_text(
        json.dumps(dvp_report, indent=2) + "\n",
        encoding="utf-8",
    )
    entries["nba_full_game_dvp_latest.json"] = {"kind": "runtime-report"}


def _prediction_snapshot(
    path: Path,
    sport: str,
    expected_revision: str,
) -> dict:
    snapshot = _read_json(path)
    if snapshot.get("sport") != sport:
        raise RuntimeError(f"{sport} snapshot has an unexpected sport value.")
    if snapshot.get("complete") is not True:
        raise RuntimeError(
            f"{sport} prediction snapshot is incomplete; refusing to publish it."
        )
    if snapshot.get("revision") != expected_revision:
        raise RuntimeError(
            f"{sport} prediction snapshot does not match current source data; "
            "refusing to regenerate or publish stale predictions."
        )
    if not isinstance(snapshot.get("values"), dict) or not isinstance(
        snapshot.get("records"), list
    ):
        raise RuntimeError(f"{sport} prediction snapshot has an invalid shape.")
    return snapshot


def _validate_local_sources(validate_nfl_revision: bool = True) -> dict:
    for name, source in SOURCES.items():
        if not source.exists():
            raise FileNotFoundError(f"Missing source for {name}: {source}")

    pointer = _read_json(NBA_POINTER)
    nba_db = Path(pointer["database"])
    if not nba_db.is_absolute():
        nba_db = ROOT / nba_db
    if not nba_db.exists():
        raise FileNotFoundError(f"NBA working database missing: {nba_db}")
    if sha256(nba_db).lower() != pointer["database_sha256"].lower():
        raise RuntimeError(
            "NBA working database hash does not match the pointer; refusing to publish."
        )

    core_manifest_path = Path(pointer["core_manifest"])
    if not core_manifest_path.is_absolute():
        core_manifest_path = ROOT / core_manifest_path
    if not core_manifest_path.exists():
        raise FileNotFoundError(f"NBA core manifest missing: {core_manifest_path}")
    if sha256(core_manifest_path).lower() != pointer[
        "core_manifest_sha256"
    ].lower():
        raise RuntimeError("NBA core manifest hash does not match the pointer.")
    core_manifest = _read_json(core_manifest_path)
    if core_manifest.get("season") != "2026-27":
        raise RuntimeError("NBA core manifest is not for the 2026-27 season.")
    schedule_entries = [
        item
        for item in core_manifest.get("datasets", [])
        if item.get("dataset") == "league_schedule"
        and item.get("status") == "PASS"
        and item.get("season") == "2026-27"
    ]
    if len(schedule_entries) != 1:
        raise RuntimeError("NBA core manifest has no unique 2026-27 schedule.")
    schedule_entry = dict(schedule_entries[0])
    schedule_path = Path(schedule_entry["path"])
    if not schedule_path.is_absolute():
        schedule_path = ROOT / schedule_path
    if not schedule_path.exists():
        raise FileNotFoundError(f"NBA schedule response missing: {schedule_path}")
    if sha256(schedule_path).lower() != schedule_entry["sha256"].lower():
        raise RuntimeError("NBA schedule response hash does not match its manifest.")
    nba_runtime = _validate_nba_runtime_sources(pointer)

    preview = _read_json(NBA_PREVIEW_PATH)
    if preview.get("season") != "2026-27" or preview.get("status") != (
        "PROSPECTIVE_RESEARCH_PREVIEW_READY"
    ):
        raise RuntimeError("The active NBA preview is not a ready 2026-27 snapshot.")
    if preview.get("database_sha256", "").lower() != pointer[
        "database_sha256"
    ].lower():
        raise RuntimeError("NBA preview and working database do not match.")

    preview_dir = Path(preview["directory"])
    if not preview_dir.is_absolute():
        preview_dir = ROOT / preview_dir
    for key, (_, filename) in NBA_PREVIEW_ASSETS.items():
        path = preview_dir / filename
        expected = preview.get("file_sha256", {}).get(key)
        if not path.exists():
            raise FileNotFoundError(f"Missing NBA preview asset: {path}")
        if not expected or sha256(path).lower() != expected.lower():
            raise RuntimeError(f"NBA preview asset hash mismatch: {path}")

    reports = {}
    for name, (_, files) in NBA_REPORT_FILES.items():
        report_path = ROOT / "data" / "nba" / "reports" / name
        report = _read_json(report_path)
        if report.get("season") != "2026-27":
            raise RuntimeError(f"NBA report is not for 2026-27: {report_path}")
        report_dir = Path(report["output_directory"])
        if not report_dir.is_absolute():
            report_dir = ROOT / report_dir
        if not report_dir.exists():
            raise FileNotFoundError(f"NBA report output missing: {report_dir}")
        for _, filename in files:
            path = report_dir / filename
            if not path.exists():
                raise FileNotFoundError(f"NBA report asset missing: {path}")
            expected = report.get("file_sha256", {}).get(filename)
            if (
                name == "nba10_probability_latest.json"
                and filename == "residual_library.csv"
            ):
                expected = report.get("residual_library_sha256", expected)
            if expected and sha256(path).lower() != expected.lower():
                raise RuntimeError(f"NBA report asset hash mismatch: {path}")
        reports[name] = (report, report_dir)

    static_reports = {}
    for source_name in NBA_STATIC_REPORTS:
        report_path = ROOT / "data" / "nba" / "reports" / source_name
        if not report_path.exists():
            raise FileNotFoundError(f"Missing NBA quality report: {report_path}")
        static_reports[source_name] = report_path

    from top_picks.projection_store import revision

    nfl_snapshot = _read_json(SOURCES["nfl.json"])
    expected_nfl_revision = (
        revision("NFL")
        if validate_nfl_revision
        else nfl_snapshot.get("revision")
    )
    _prediction_snapshot(
        SOURCES["nfl.json"],
        "NFL",
        expected_nfl_revision,
    )
    nba_revision = hashlib.sha256(
        NBA_POINTER.read_bytes() + NBA_PREVIEW_PATH.read_bytes()
    ).hexdigest()
    _prediction_snapshot(SOURCES["nba.json"], "NBA", nba_revision)
    return {
        "pointer": pointer,
        "nba_db": nba_db,
        "preview": preview,
        "preview_dir": preview_dir,
        "core_manifest": core_manifest,
        "schedule_entry": schedule_entry,
        "schedule_path": schedule_path,
        "nba_runtime": nba_runtime,
        "reports": reports,
        "static_reports": static_reports,
    }


def _frozen_nfl_snapshot_payload(
    original_snapshot: dict,
    local_snapshot: dict,
) -> dict:
    if original_snapshot.get("sport") != "NFL":
        raise RuntimeError("Recovered NFL export has an unexpected sport value.")
    if original_snapshot.get("complete") is not True:
        raise RuntimeError("Recovered NFL export is incomplete.")
    if (
        original_snapshot.get("published_at") != local_snapshot.get("published_at")
        or original_snapshot.get("records") != local_snapshot.get("records")
    ):
        raise RuntimeError(
            "Recovered NFL predictions differ from the saved local snapshot."
        )
    if not isinstance(local_snapshot.get("values"), dict):
        raise RuntimeError("Saved NFL prediction values are invalid.")

    frozen_snapshot = dict(original_snapshot)
    frozen_snapshot["revision"] = FROZEN_NFL_REVISION
    frozen_snapshot["values"] = local_snapshot["values"]
    return frozen_snapshot


def _copy_frozen_source_runs(staging_root: Path) -> None:
    for run_id, run in FROZEN_NFL_SOURCE_RUNS.items():
        target = staging_root / run_id
        staged = target / "staged"
        staged.mkdir(parents=True)
        shutil.copyfile(run["report"], target / "staged_source_verification.json")
        for filename, source in run["files"].items():
            try:
                os.link(source, staged / filename)
            except OSError:
                shutil.copyfile(source, staged / filename)


def _frozen_nfl_original() -> tuple[dict, dict]:
    raw_snapshot = subprocess.check_output(
        ["git", "show", FROZEN_NFL_EXPORT],
        cwd=ROOT,
    )
    if hashlib.sha256(raw_snapshot).hexdigest() != FROZEN_NFL_EXPORT_SHA256:
        raise RuntimeError("Committed NFL prediction export checksum mismatch.")
    original_snapshot = json.loads(raw_snapshot)
    local_snapshot = _read_json(SOURCES["nfl.json"])

    if not original_snapshot.get("records"):
        raise RuntimeError("Recovered NFL prediction export has no records.")
    captured_at = [
        datetime.fromisoformat(record["captured_at"].replace("Z", "+00:00"))
        for record in original_snapshot["records"]
    ]
    exported_at = datetime.fromisoformat(
        original_snapshot["exported_at"].replace("Z", "+00:00")
    )
    if max(captured_at) > exported_at:
        raise RuntimeError("NFL predictions were captured after their export time.")

    return original_snapshot, local_snapshot


def _verify_frozen_nfl_sources(original_snapshot: dict) -> dict:
    report = _read_json(FROZEN_NFL_REPORT_PATH)
    verified = report["source_verification"]["verified"]
    earliest_capture = min(
        datetime.fromisoformat(record["captured_at"].replace("Z", "+00:00"))
        for record in original_snapshot["records"]
    )
    expected_hashes = {}
    for name in ("rosters", "depth_charts", "injuries"):
        item = verified[name]
        source = FROZEN_NFL_SOURCE_RUNS[
            "20270101_030100_135014"
            if name in ("rosters", "depth_charts")
            else "20261231_163023_333428"
        ]["files"][f"{name}.csv"]
        if sha256(source).lower() != item["sha256"].lower():
            raise RuntimeError(f"Frozen NFL {name} source hash mismatch.")
        retrieved = datetime.fromisoformat(
            item["retrieved_at_utc"].replace("Z", "+00:00")
        )
        if retrieved > earliest_capture:
            raise RuntimeError(
                f"Frozen NFL {name} source postdates the saved predictions."
            )
        expected_hashes[name] = item["sha256"]
    return expected_hashes


def _compute_frozen_nfl_revision(original_snapshot: dict) -> str:
    from player_dashboard_games import load_dashboard_games
    from player_dashboard_players import load_upcoming_sources
    from top_picks import nfl_fingerprints

    games = load_dashboard_games(
        2026,
        "Upcoming Matchups",
        database_path=EXPORT_DIR / "nfl_current.duckdb",
    )
    saved_games = {
        str(record["game_id"]) for record in original_snapshot["records"]
    }
    available_games = {str(game_id) for game_id in games["game_id"]}
    if not saved_games.issubset(available_games):
        raise RuntimeError(
            "The frozen NFL prediction games are missing from the exported schedule."
        )
    if games.empty:
        raise RuntimeError("The exported NFL schedule has no upcoming games.")

    with tempfile.TemporaryDirectory(prefix="nfl-frozen-inputs-") as temp_name:
        staging_root = Path(temp_name)
        _copy_frozen_source_runs(staging_root)
        frames, provenance, as_of = load_upcoming_sources(
            2026,
            games.iloc[0]["cutoff_utc"],
            staging_root=staging_root,
        )
        expected = _read_json(FROZEN_NFL_REPORT_PATH)[
            "source_verification"
        ]["verified"]
        for name in ("rosters", "depth_charts", "injuries"):
            if provenance[name]["content_sha256"] != expected[name]["sha256"]:
                raise RuntimeError(
                    f"Frozen NFL {name} input does not match the verified report."
                )

        with (
            patch.object(
                nfl_fingerprints,
                "REFRESH_REPORT",
                FROZEN_NFL_REPORT_PATH,
            ),
            patch.object(
                nfl_fingerprints,
                "load_upcoming_sources",
                lambda season, cutoff: (frames, provenance, as_of),
            ),
        ):
            fingerprints = nfl_fingerprints.game_fingerprints(games)
            revision = nfl_fingerprints.revision_from_fingerprints(fingerprints)

    if revision != FROZEN_NFL_REVISION:
        raise RuntimeError(
            "The recovered Week-16 NFL inputs no longer produce the verified "
            "frozen prediction revision."
        )
    return revision


def _verify_frozen_nfl_database() -> None:
    from nfl_automation.statistical_checkpoint import statistical_state

    frozen_report = _read_json(FROZEN_NFL_REPORT_PATH)
    current_report = _read_json(LATEST_NFL_REPORT_PATH)
    frozen = frozen_report["statistical_changes"]["statistics"]
    current = current_report["statistical_changes"]["statistics"]
    package = statistical_state(EXPORT_DIR / "nfl_current.duckdb")

    if (
        frozen_report.get("status") != "CURRENT_STATISTICS_VERIFIED"
        or frozen["latest_completed_week"] != 16
        or frozen["completed_games"] != 240
    ):
        raise RuntimeError("The recovered Week-16 report is not the expected snapshot.")
    if (
        current_report.get("status") != "REBUILD_REQUIRED"
        or current["latest_completed_week"] != 17
        or current["completed_games"] != 241
    ):
        raise RuntimeError(
            "Current NFL freshness changed; refusing to publish a mislabeled snapshot."
        )
    if package != current:
        raise RuntimeError(
            "The existing filtered NFL database does not match the latest "
            "read-only statistical verification."
        )
    for table in (
        "player_stats",
        "team_stats",
        "prediction_pbp_archive",
        "prediction_pbp_supplement",
    ):
        if frozen["fingerprints"][table] != package["fingerprints"][table]:
            raise RuntimeError(
                f"Filtered NFL {table} differs from the frozen verified inputs."
            )
    if frozen["feature_coverage"] != package["feature_coverage"]:
        raise RuntimeError(
            "Filtered NFL feature coverage differs from the frozen report."
        )


def _verified_existing_assets() -> tuple[dict, dict]:
    previous = previous_manifest()
    if previous is None:
        raise RuntimeError("No existing verified public data package to reuse.")
    expected_seasons = {
        sport: list(seasons) for sport, seasons in SEASONS.items()
    }
    if previous.get("seasons") != expected_seasons:
        raise RuntimeError("Existing public package has unexpected seasons.")

    entries = {
        name: dict(entry)
        for name, entry in previous.get("assets", {}).items()
    }
    for name, entry in entries.items():
        path = EXPORT_DIR / name
        if not path.is_file():
            raise FileNotFoundError(f"Existing public asset is missing: {path}")
        if path.stat().st_size != entry.get("size"):
            raise RuntimeError(f"Existing public asset size mismatch: {name}")
        if sha256(path).lower() != entry.get("sha256", "").lower():
            raise RuntimeError(f"Existing public asset checksum mismatch: {name}")

    for name, season in (
        ("nfl_intelligence.duckdb", "2026"),
        ("nfl_current.duckdb", "2026"),
        ("nba_working.duckdb", "2026-27"),
    ):
        if entries[name].get("stats", {}).get("seasons") != [season]:
            raise RuntimeError(
                f"Existing {name} is not filtered to the authorized season."
            )
    return entries, previous


def _update_existing_nba_assets(sources: dict, entries: dict) -> None:
    nba_database = EXPORT_DIR / "nba_working.duckdb"
    expected_digest = entries["nba_working.duckdb"].get("content_digest")
    with tempfile.TemporaryDirectory(
        prefix="nba-filter-check-",
        dir=EXPORT_DIR,
    ) as temp_name:
        filtered = Path(temp_name) / "nba_working.duckdb"
        filtered_copy(sources["nba_db"], filtered, SEASONS["NBA"])
        if content_digest(filtered) != expected_digest:
            raise RuntimeError(
                "Existing filtered NBA database does not match the active "
                "working-database pointer."
            )

    public_core_manifest = dict(sources["core_manifest"])
    public_core_manifest["datasets"] = [
        {
            **sources["schedule_entry"],
            "path": ASSET_TARGETS["nba_core_schedule.json"],
        }
    ]
    core_manifest_path = EXPORT_DIR / "nba_core_manifest.json"
    core_manifest_path.write_text(
        json.dumps(public_core_manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    shutil.copyfile(
        sources["schedule_path"],
        EXPORT_DIR / "nba_core_schedule.json",
    )

    public_pointer = dict(sources["pointer"])
    public_pointer["database"] = ASSET_TARGETS["nba_working.duckdb"]
    public_pointer["database_sha256"] = sha256(nba_database)
    public_pointer["core_manifest"] = ASSET_TARGETS["nba_core_manifest.json"]
    public_pointer["core_manifest_sha256"] = sha256(core_manifest_path)
    for field in ("protected_source", "protected_source_sha256"):
        public_pointer.pop(field, None)
    (EXPORT_DIR / "nba13_working_database.json").write_text(
        json.dumps(public_pointer, indent=2) + "\n",
        encoding="utf-8",
    )

    public_preview = dict(sources["preview"])
    public_preview["directory"] = (
        "data/nba/reports/prospective_preview/current"
    )
    public_preview["database_sha256"] = public_pointer["database_sha256"]
    (EXPORT_DIR / "nba13_preview_latest.json").write_text(
        json.dumps(public_preview, indent=2) + "\n",
        encoding="utf-8",
    )
    for name, kind in (
        ("nba_core_manifest.json", "snapshot-pointer"),
        ("nba_core_schedule.json", "snapshot"),
        ("nba13_working_database.json", "filtered-pointer"),
        ("nba13_preview_latest.json", "snapshot-pointer"),
    ):
        entries[name] = {"kind": kind}
    _add_nba_runtime_assets(
        sources,
        entries,
        public_pointer["database_sha256"],
    )


def build_frozen_week16_assets() -> dict:
    """Reuse the verified filtered package with frozen Week-16 NFL inputs."""

    sources = _validate_local_sources(validate_nfl_revision=False)
    entries, _ = _verified_existing_assets()
    _verify_frozen_nfl_database()
    frozen_report = _read_json(FROZEN_NFL_REPORT_PATH)
    latest_report = _read_json(LATEST_NFL_REPORT_PATH)
    original_snapshot, local_snapshot = _frozen_nfl_original()
    _verify_frozen_nfl_sources(original_snapshot)
    revision = _compute_frozen_nfl_revision(original_snapshot)

    exported_nba = _read_json(EXPORT_DIR / "nba.json")
    local_nba = _read_json(SOURCES["nba.json"])
    if (
        exported_nba.get("records") != local_nba.get("records")
        or exported_nba.get("published_at") != local_nba.get("published_at")
    ):
        raise RuntimeError(
            "Existing NBA prediction export differs from the saved local snapshot."
        )
    _update_existing_nba_assets(sources, entries)

    frozen_snapshot = _frozen_nfl_snapshot_payload(
        original_snapshot,
        local_snapshot,
    )
    frozen_snapshot["revision"] = revision
    (EXPORT_DIR / "nfl.json").write_text(
        json.dumps(frozen_snapshot, separators=(",", ":")),
        encoding="utf-8",
    )
    entries["nfl.json"] = {"kind": "frozen-snapshot"}

    notice = (
        "Frozen NFL Week 17 projections: the saved export was published "
        "2027-01-01 05:55 UTC. It uses roster/depth-chart snapshots from "
        "2027-01-01 03:01 UTC and injuries from 2026-12-31 16:30 UTC. "
        "Statistical inputs were last verified through Week 16 "
        "(240 completed games) at 2027-01-01 03:15 UTC. A later schedule "
        "check found 241 completed games; player, team, and play-by-play "
        "statistics are unchanged, but dependent feature tables still end "
        "at Week 16. These saved predictions are reused, not regenerated."
    )
    freshness = {
        "season": 2026,
        "status": "FROZEN_WEEK16",
        "latest_completed_week_at_verification": 16,
        "completed_games_at_verification": 240,
        "verified_at_utc": frozen_report["started_at_utc"],
        "rosters_retrieved_at_utc": frozen_report["source_verification"][
            "verified"
        ]["rosters"]["retrieved_at_utc"],
        "depth_charts_retrieved_at_utc": frozen_report["source_verification"][
            "verified"
        ]["depth_charts"]["retrieved_at_utc"],
        "injuries_retrieved_at_utc": frozen_report["source_verification"][
            "verified"
        ]["injuries"]["retrieved_at_utc"],
        "later_schedule_week": latest_report["statistical_changes"][
            "statistics"
        ]["latest_completed_week"],
        "later_completed_games": latest_report["statistical_changes"][
            "statistics"
        ]["completed_games"],
        "prediction_published_at": original_snapshot["published_at"],
        "prediction_exported_at": original_snapshot["exported_at"],
        "prediction_record_count": len(original_snapshot["records"]),
        "prediction_records_sha256": hashlib.sha256(
            json.dumps(
                original_snapshot["records"],
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest(),
        "prediction_revision": revision,
        "notice": notice,
    }
    (EXPORT_DIR / "nfl_freshness.json").write_text(
        json.dumps(freshness, indent=2) + "\n",
        encoding="utf-8",
    )
    entries["nfl_freshness.json"] = {"kind": "freshness"}

    frozen_report["status"] = "FROZEN_WEEK16_SNAPSHOT"
    frozen_report["reason"] = notice
    frozen_report["deployment"] = {
        "revision": revision,
        "prediction_published_at": original_snapshot["published_at"],
        "prediction_exported_at": original_snapshot["exported_at"],
    }
    (EXPORT_DIR / "nfl_refresh_verification.json").write_text(
        json.dumps(frozen_report, indent=2) + "\n",
        encoding="utf-8",
    )
    entries["nfl_refresh_verification.json"] = {
        "kind": "frozen-verification"
    }

    for name, source in FROZEN_NFL_RUNTIME_FILES.items():
        shutil.copyfile(source, EXPORT_DIR / name)
        entries[name] = {"kind": "frozen-source"}

    _prediction_snapshot(
        EXPORT_DIR / "nfl.json",
        "NFL",
        revision,
    )
    for name, entry in entries.items():
        path = EXPORT_DIR / name
        if "sha256" not in entry:
            entry["size"] = path.stat().st_size
            entry["sha256"] = sha256(path)
        if path.stat().st_size > MAX_RELEASE_ASSET_BYTES:
            raise RuntimeError(
                f"{name} exceeds the 2 GiB GitHub release asset limit."
            )
    total_bytes = sum((EXPORT_DIR / name).stat().st_size for name in entries)
    if total_bytes > MAX_CLOUD_STORAGE_BYTES:
        raise RuntimeError(
            "Filtered public assets exceed Streamlit Community Cloud's 50 GiB "
            "storage limit."
        )
    freshness_path = ROOT / ASSET_TARGETS["nfl_freshness.json"]
    freshness_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(EXPORT_DIR / "nfl_freshness.json", freshness_path)
    return entries


def build_assets() -> dict:
    """Create all publication assets in EXPORT_DIR; return their manifest entries."""

    sources = _validate_local_sources()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    entries = {}

    for name in ("nfl_intelligence.duckdb", "nfl_current.duckdb"):
        target = EXPORT_DIR / name
        staging = EXPORT_DIR / f"{name}.tmp"
        stats = filtered_copy(SOURCES[name], staging, SEASONS["NFL"])
        staging.replace(target)
        entries[name] = {"kind": "filtered", "stats": stats}

    nba_target = EXPORT_DIR / "nba_working.duckdb"
    nba_staging = EXPORT_DIR / "nba_working.duckdb.tmp"
    stats = filtered_copy(sources["nba_db"], nba_staging, SEASONS["NBA"])
    nba_staging.replace(nba_target)
    entries["nba_working.duckdb"] = {"kind": "filtered", "stats": stats}

    public_core_manifest = dict(sources["core_manifest"])
    public_core_manifest["datasets"] = [
        {
            **sources["schedule_entry"],
            "path": ASSET_TARGETS["nba_core_schedule.json"],
        }
    ]
    core_manifest_path = EXPORT_DIR / "nba_core_manifest.json"
    core_manifest_path.write_text(
        json.dumps(public_core_manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    shutil.copyfile(sources["schedule_path"], EXPORT_DIR / "nba_core_schedule.json")
    entries["nba_core_manifest.json"] = {"kind": "snapshot-pointer"}
    entries["nba_core_schedule.json"] = {"kind": "snapshot"}

    public_pointer = dict(sources["pointer"])
    public_pointer["database"] = "data/nba/staging/nba_working.duckdb"
    public_pointer["database_sha256"] = sha256(nba_target)
    public_pointer["core_manifest"] = ASSET_TARGETS["nba_core_manifest.json"]
    public_pointer["core_manifest_sha256"] = sha256(core_manifest_path)
    for field in ("protected_source", "protected_source_sha256"):
        public_pointer.pop(field, None)
    (EXPORT_DIR / "nba13_working_database.json").write_text(
        json.dumps(public_pointer, indent=2) + "\n", encoding="utf-8"
    )
    entries["nba13_working_database.json"] = {"kind": "filtered-pointer"}

    public_preview = dict(sources["preview"])
    public_preview["directory"] = (
        "data/nba/reports/prospective_preview/current"
    )
    public_preview["database_sha256"] = public_pointer["database_sha256"]
    (EXPORT_DIR / "nba13_preview_latest.json").write_text(
        json.dumps(public_preview, indent=2) + "\n", encoding="utf-8"
    )
    entries["nba13_preview_latest.json"] = {"kind": "snapshot-pointer"}

    for key, (asset_name, filename) in NBA_PREVIEW_ASSETS.items():
        shutil.copyfile(sources["preview_dir"] / filename, EXPORT_DIR / asset_name)
        entries[asset_name] = {"kind": "snapshot"}

    for report_name, (directory_name, files) in NBA_REPORT_FILES.items():
        report, source_dir = sources["reports"][report_name]
        public_report = dict(report)
        public_report["output_directory"] = (
            f"data/nba/reports/public_assets/{directory_name}"
        )
        (EXPORT_DIR / report_name).write_text(
            json.dumps(public_report, indent=2) + "\n",
            encoding="utf-8",
        )
        entries[report_name] = {"kind": "report-pointer"}
        for asset_name, filename in files:
            shutil.copyfile(source_dir / filename, EXPORT_DIR / asset_name)
            entries[asset_name] = {"kind": "report-data"}

    for source_name, asset_name in NBA_STATIC_REPORTS.items():
        shutil.copyfile(
            sources["static_reports"][source_name],
            EXPORT_DIR / asset_name,
        )
        entries[asset_name] = {"kind": "report"}

    _add_nba_runtime_assets(
        sources,
        entries,
        public_pointer["database_sha256"],
    )

    for name in ("nfl.json", "nba.json"):
        shutil.copyfile(SOURCES[name], EXPORT_DIR / name)
        entries[name] = {"kind": "verbatim"}

    for name in entries:
        path = EXPORT_DIR / name
        entries[name]["size"] = path.stat().st_size
        entries[name]["sha256"] = sha256(path)
        if name.endswith(".duckdb"):
            entries[name]["content_digest"] = content_digest(path)
        if path.stat().st_size > MAX_RELEASE_ASSET_BYTES:
            raise RuntimeError(
                f"{name} exceeds the 2 GiB GitHub release asset limit."
            )
    total_bytes = sum((EXPORT_DIR / name).stat().st_size for name in entries)
    if total_bytes > MAX_CLOUD_STORAGE_BYTES:
        raise RuntimeError(
            "Filtered public assets exceed Streamlit Community Cloud's 50 GiB "
            "storage limit."
        )
    return entries


def previous_manifest() -> dict | None:
    path = EXPORT_DIR / MANIFEST_NAME
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def changed_assets(entries: dict, previous: dict | None) -> list[str]:
    if previous is None:
        return sorted(entries)
    old = previous.get("assets", {})
    changed = []
    for name, entry in entries.items():
        prior = old.get(name, {})
        key = "content_digest" if "content_digest" in entry else "sha256"
        if prior.get(key) != entry.get(key):
            changed.append(name)
    return sorted(changed)


def preserve_unchanged_database_hashes(
    entries: dict,
    previous: dict | None,
) -> None:
    """Keep release checksums aligned with unchanged, already-uploaded DuckDB files."""
    if previous is None:
        return
    old = previous.get("assets", {})
    for name, entry in entries.items():
        prior = old.get(name, {})
        if "content_digest" in entry and prior.get(
            "content_digest"
        ) == entry["content_digest"]:
            entry["sha256"] = prior["sha256"]
            entry["size"] = prior["size"]


def _github_token() -> str:
    result = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n",
        capture_output=True,
        text=True,
        cwd=ROOT,
        check=True,
    )
    for line in result.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1]
    raise RuntimeError("No GitHub credential available for release upload.")


def _api(method: str, url: str, token: str, body=None, headers=None):
    request_headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "proptheory-publish",
    }
    request_headers.update(headers or {})
    request = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers=request_headers,
    )
    try:
        with urllib.request.urlopen(request) as response:
            raw = response.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise RuntimeError(
            f"GitHub API {method} {url} failed: "
            f"{error.code} {error.read()[:300]}"
        )


def _release(token: str) -> dict:
    api = f"https://api.github.com/repos/{REPO}"
    release = _api("GET", f"{api}/releases/tags/{RELEASE_TAG}", token)
    if release is None:
        body = json.dumps(
            {
                "tag_name": RELEASE_TAG,
                "name": "PropTheory public data",
                "prerelease": True,
                "body": (
                    "Manually published filtered data for the public PropTheory site."
                ),
            }
        ).encode()
        release = _api(
            "POST",
            f"{api}/releases",
            token,
            body,
            {"Content-Type": "application/json"},
        )
    return release


def upload(names: list[str], entries: dict) -> None:
    token = _github_token()
    release = _release(token)
    api = f"https://api.github.com/repos/{REPO}"
    existing = (
        _api(
            "GET",
            f"{api}/releases/{release['id']}/assets?per_page=100",
            token,
        )
        or []
    )
    upload_base = (
        f"https://uploads.github.com/repos/{REPO}/releases/"
        f"{release['id']}/assets"
    )

    for name in names:
        for asset in existing:
            if asset["name"] == name:
                _api("DELETE", f"{api}/releases/assets/{asset['id']}", token)
        path = EXPORT_DIR / name
        with path.open("rb") as handle:
            request = urllib.request.Request(
                f"{upload_base}?name={name}",
                data=handle,
                method="POST",
                headers={
                    "Authorization": f"token {token}",
                    "Accept": "application/vnd.github+json",
                    "Content-Type": "application/octet-stream",
                    "Content-Length": str(path.stat().st_size),
                    "User-Agent": "proptheory-publish",
                },
            )
            try:
                with urllib.request.urlopen(request) as response:
                    response.read()
            except urllib.error.HTTPError as error:
                detail = error.read(300).decode("utf-8", errors="replace")
                raise RuntimeError(
                    f"GitHub release upload for {name} failed: "
                    f"{error.code} {detail}"
                ) from error
        print(f"uploaded {name} ({path.stat().st_size} bytes)")


def main(force: bool = False, frozen_week16: bool = False) -> int:
    entries = (
        build_frozen_week16_assets()
        if frozen_week16
        else build_assets()
    )
    previous = previous_manifest()
    changed = sorted(entries) if force else changed_assets(entries, previous)
    if not force:
        preserve_unchanged_database_hashes(entries, previous)
    manifest = {
        "published_at": datetime.now(timezone.utc).isoformat(),
        "seasons": {sport: list(seasons) for sport, seasons in SEASONS.items()},
        "assets": entries,
    }
    if not changed and not force:
        print("No content changes since last publication; nothing uploaded.")
        return 0

    manifest_path = EXPORT_DIR / MANIFEST_NAME
    previous_manifest_bytes = (
        manifest_path.read_bytes() if manifest_path.exists() else None
    )
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    published = False
    try:
        upload(changed, entries)
        upload([MANIFEST_NAME], entries)
        published = True
    finally:
        if not published:
            if previous_manifest_bytes is None:
                manifest_path.unlink(missing_ok=True)
            else:
                manifest_path.write_bytes(previous_manifest_bytes)
    print("changed assets:", ", ".join(changed))
    return 0


if __name__ == "__main__":
    sys.exit(
        main(
            force="--force" in sys.argv,
            frozen_week16="--frozen-week16" in sys.argv,
        )
    )
