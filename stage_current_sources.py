"""Stage current nflverse source files and verify them against local archives.

Raw files are written once to data/source_verification/<stamp>/staged/ (a
versioned, git-ignored evidence location). The protected production database
and the existing local archives are opened read-only and never modified.
Differences are determined by row content, not by modification timestamps.
Publication time is not authenticated by this process.
"""

import hashlib
import io
import json
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "nfl_intelligence.duckdb"
OUT_BASE = ROOT / "data" / "source_verification"
BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/"
SEASON = 2026

NGS_REQUIRED = ["season", "week", "player_gsis_id", "team_abbr"]

SOURCES = {
    "play_by_play": {
        "path": "pbp/play_by_play_2026.csv",
        "required": ["game_id", "play_id", "season", "week"],
        "key": ["game_id", "play_id"],
        "season": 2026,
        "local_parquet": "data/prediction_pbp_staging/play_by_play_2026.parquet",
    },
    "schedules": {
        "path": "schedules/games.csv",
        "required": ["game_id", "season", "week", "home_team", "away_team"],
        "key": ["game_id"],
        "season": 2026,
        "local_table": "schedules",
    },
    "team_stats": {
        "path": "stats_team/stats_team_week_2026.csv",
        "required": ["season", "week", "team"],
        "key": ["season", "week", "team"],
        "season": 2026,
        "local_table": "team_stats",
    },
    "player_stats": {
        "path": "stats_player/stats_player_week_2026.csv",
        "required": ["season", "week", "player_id"],
        "key": ["season", "week", "player_id"],
        "season": 2026,
        "local_table": "player_stats",
    },
    "rosters": {
        "path": "rosters/roster_2026.csv",
        "required": ["season", "team", "gsis_id"],
        "key": ["season", "team", "gsis_id"],
        "season": 2026,
        "local_table": "rosters",
    },
    "nextgen_stats_passing": {
        "path": "nextgen_stats/ngs_passing.csv",
        "required": NGS_REQUIRED,
        "key": ["season", "week", "player_gsis_id"],
        "season": 2026,
    },
    "nextgen_stats_receiving": {
        "path": "nextgen_stats/ngs_receiving.csv",
        "required": NGS_REQUIRED,
        "key": ["season", "week", "player_gsis_id"],
        "season": 2026,
    },
    "nextgen_stats_rushing": {
        "path": "nextgen_stats/ngs_rushing.csv",
        "required": NGS_REQUIRED,
        "key": ["season", "week", "player_gsis_id"],
        "season": 2026,
    },
    "play_by_play_2025": {
        "path": "pbp/play_by_play_2025.csv",
        "required": ["game_id", "play_id", "season", "week"],
        "key": ["game_id", "play_id"],
        "season": 2025,
        "local_parquet": "data/prediction_pbp_staging/play_by_play_2025.parquet",
    },
    "injuries": {
        "path": "injuries/injuries_2026.csv",
        "required": ["season", "week", "gsis_id", "team", "report_status"],
        "key": ["season", "week", "team", "gsis_id"],
        "season": 2026,
        "local_parquet": "data/participation/raw/injuries_2026.parquet",
    },
    "depth_charts": {
        "path": "depth_charts/depth_charts_2026.csv",
        "required": ["dt", "team", "gsis_id", "pos_abb", "pos_rank"],
        "key": ["dt", "team", "gsis_id", "pos_abb", "pos_rank"],
        "season": None,
        "local_parquet": "data/participation/raw/depth_charts_2026.parquet",
    },
}


def normalize(frame, columns):

    out = pd.DataFrame(index=frame.index)

    for column in columns:
        series = frame[column]
        if pd.api.types.is_datetime64_any_dtype(series):
            series = series.dt.strftime("%Y-%m-%d")
        numeric = pd.to_numeric(series, errors="coerce")
        if numeric.notna().sum() >= series.notna().sum() and series.notna().any():
            out[column] = numeric.round(6).map(
                lambda v: "" if pd.isna(v) else repr(float(v))
            )
        else:
            out[column] = series.map(
                lambda v: "" if pd.isna(v) else str(v).strip()
            )

    return out


def compare_content(local, remote, key):

    common = [c for c in remote.columns if c in local.columns]
    key = [k for k in key if k in common]
    value_columns = [c for c in common if c not in key]

    if not key:
        return {"comparable": False, "reason": "no_common_key"}

    nl = normalize(local, common)
    nr = normalize(remote, common)

    nl["_k"] = nl[key].agg("|".join, axis=1)
    nr["_k"] = nr[key].agg("|".join, axis=1)

    local_dups = int(nl["_k"].duplicated().sum())
    remote_dups = int(nr["_k"].duplicated().sum())

    nl = nl.drop_duplicates("_k").set_index("_k")
    nr = nr.drop_duplicates("_k").set_index("_k")

    only_local = nl.index.difference(nr.index)
    only_remote = nr.index.difference(nl.index)
    shared = nl.index.intersection(nr.index)

    differing_rows = 0
    differing_columns = {}

    if len(shared) and value_columns:
        a = nl.loc[shared, value_columns]
        b = nr.loc[shared, value_columns]
        diff = a.ne(b)
        differing_rows = int(diff.any(axis=1).sum())
        differing_columns = {
            c: int(n) for c, n in diff.sum().items() if n
        }

    identical = (
        len(only_local) == 0
        and len(only_remote) == 0
        and differing_rows == 0
    )

    return {
        "comparable": True,
        "compared_columns": len(common),
        "key": key,
        "local_rows": int(len(local)),
        "remote_rows": int(len(remote)),
        "local_duplicate_keys": local_dups,
        "remote_duplicate_keys": remote_dups,
        "keys_only_in_local": int(len(only_local)),
        "keys_only_in_remote": int(len(only_remote)),
        "shared_keys": int(len(shared)),
        "shared_rows_with_content_difference": differing_rows,
        "differing_columns": dict(
            sorted(differing_columns.items(), key=lambda i: -i[1])[:15]
        ),
        "content_identical": identical,
    }


def load_local(spec, connection, season):

    if "local_table" in spec:
        table = spec["local_table"]
        columns = [
            r[0] for r in connection.execute(f"describe {table}").fetchall()
        ]
        if "season" in columns and season is not None:
            return connection.execute(
                f"select * from {table} where season = ?", [season]
            ).df()
        return connection.execute(f"select * from {table}").df()

    if "local_parquet" in spec:
        path = ROOT / spec["local_parquet"]
        if path.exists():
            frame = pd.read_parquet(path)
            if season is not None and "season" in frame.columns:
                frame = frame[frame["season"] == season]
            return frame

    return None


def verify(name, spec, connection, staged_dir):

    retrieved_at = datetime.now(timezone.utc)
    response = requests.get(BASE_URL + spec["path"], timeout=600)

    result = {
        "dataset": name,
        "url": BASE_URL + spec["path"],
        "http_status": response.status_code,
        "retrieved_at_utc": retrieved_at.isoformat(),
        "publication_time_authenticated": False,
    }

    if response.status_code != 200:
        result["availability"] = "unavailable"
        result["staged_status"] = "not_staged"
        return result

    result["availability"] = "available"
    content = response.content
    last_modified = response.headers.get("Last-Modified")
    result["source_last_modified_utc"] = (
        parsedate_to_datetime(last_modified).astimezone(timezone.utc).isoformat()
        if last_modified else None
    )
    result["etag"] = response.headers.get("ETag")
    result["content_sha256"] = hashlib.sha256(content).hexdigest()
    result["content_bytes"] = len(content)

    staged = staged_dir / f"{name}.csv"
    staged.write_bytes(content)
    result["staged_file"] = str(staged.relative_to(ROOT))

    remote = pd.read_csv(io.BytesIO(content), low_memory=False)
    season = spec["season"]

    if season is not None and "season" in remote.columns:
        remote = remote[remote["season"] == season]

    result["remote_columns"] = int(len(remote.columns))
    result["remote_rows"] = int(len(remote))
    missing = [c for c in spec["required"] if c not in remote.columns]
    result["missing_required_columns"] = missing
    result["required_field_null_rate"] = {
        c: round(float(remote[c].isna().mean()), 6)
        for c in spec["required"] if c in remote.columns
    }

    key = [k for k in spec["key"] if k in remote.columns]
    result["duplicate_key_rows"] = (
        int(remote.duplicated(key).sum()) if key else None
    )

    if "season" in remote.columns and len(remote):
        result["latest_season"] = int(remote["season"].max())
    if "week" in remote.columns and len(remote):
        result["latest_week"] = int(remote["week"].max())
    if "dt" in remote.columns and len(remote):
        result["latest_dt"] = str(remote["dt"].max())

    local = load_local(spec, connection, season)

    if local is None:
        result["local_archive"] = None
        result["comparison"] = {
            "comparable": False,
            "reason": "no_local_copy_exists",
        }
    else:
        result["local_archive"] = spec.get("local_table") or spec.get("local_parquet")
        result["local_columns_only"] = sorted(set(local.columns) - set(remote.columns))
        result["remote_columns_only"] = sorted(set(remote.columns) - set(local.columns))
        result["comparison"] = compare_content(local, remote, spec["key"])

    modified_ok = (
        result["source_last_modified_utc"] is None
        or pd.Timestamp(result["source_last_modified_utc"])
        <= pd.Timestamp(result["retrieved_at_utc"])
    )

    problems = []
    id_fields = [
        c for c in spec["required"]
        if c in ("game_id", "play_id", "gsis_id", "player_id",
                 "player_gsis_id", "team", "team_abbr", "season", "week")
        and c in remote.columns
    ]
    null_ids = {
        c: int(remote[c].isna().sum())
        for c in id_fields if remote[c].isna().any()
    }
    result["null_identifier_rows"] = null_ids
    if missing:
        problems.append("missing_required_columns")
    if result["duplicate_key_rows"]:
        problems.append("duplicate_keys")
    if not modified_ok:
        problems.append("source_modified_after_retrieval")

    result["staged_checks_passed"] = not problems
    result["staged_problems"] = problems
    result["staged_status"] = (
        "staged_verified" if not problems else "staged_with_issues"
    )
    result["documented_identifier_gaps"] = bool(null_ids)

    comparison = result["comparison"]
    if not comparison.get("comparable"):
        result["archive_vs_staged"] = "not_comparable_no_archive_copy"
    elif comparison["content_identical"]:
        result["archive_vs_staged"] = "identical_content"
    else:
        result["archive_vs_staged"] = "content_differs"

    return result


def main():

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = OUT_BASE / stamp
    staged_dir = out / "staged"
    staged_dir.mkdir(parents=True, exist_ok=False)

    results = []

    with duckdb.connect(str(DB), read_only=True) as connection:
        for name, spec in SOURCES.items():
            result = verify(name, spec, connection, staged_dir)
            results.append(result)
            print(name, result["staged_status"], result.get("archive_vs_staged"))

    report = {
        "staged_at_utc": datetime.now(timezone.utc).isoformat(),
        "results": results,
        "database_written": False,
        "note": (
            "Archive freshness (protected DB / local parquet) and staged "
            "freshness are reported separately."
        ),
    }

    (out / "staged_source_verification.json").write_text(
        json.dumps(report, indent=2, default=str), encoding="utf-8"
    )

    print(out)


if __name__ == "__main__":
    main()
