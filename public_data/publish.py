"""Manually export 2026 NFL and 2026-27 NBA data and upload it to GitHub.

Run locally after refreshing data:

    .venv\\Scripts\\python.exe -m public_data.publish

Protected sources are read-only. Existing predictions are exported only when
their snapshots are complete and current; this command never generates them.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import duckdb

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
NBA_PREVIEW_PATH = ROOT / "data" / "nba" / "reports" / "nba13_preview_latest.json"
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


def _validate_local_sources() -> dict:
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

    _prediction_snapshot(SOURCES["nfl.json"], "NFL", revision("NFL"))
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
        "reports": reports,
        "static_reports": static_reports,
    }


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
    existing = _api("GET", f"{api}/releases/{release['id']}/assets", token) or []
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
            with urllib.request.urlopen(request) as response:
                response.read()
        print(f"uploaded {name} ({path.stat().st_size} bytes)")


def main(force: bool = False) -> int:
    entries = build_assets()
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
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    upload(changed, entries)
    upload([MANIFEST_NAME], entries)
    print("changed assets:", ", ".join(changed))
    return 0


if __name__ == "__main__":
    sys.exit(main(force="--force" in sys.argv))
