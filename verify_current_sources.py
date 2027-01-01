"""Verify the unverified source datasets against the public nflverse releases.

Read-only with respect to the production database. Evidence is written to
data/source_verification/<timestamp>/source_verification.json (git-ignored).
Classification here means only what can be shown: the remote asset exists, its
HTTP version headers were recorded, the schema is compatible, identifiers are
present and local rows agree. It is not authentication of publication time.
"""

import hashlib
import io
import json
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import duckdb
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "nfl_intelligence.duckdb"
OUT_BASE = ROOT / "data" / "source_verification"
BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/"

SEASON = 2026

SOURCES = {
    "nextgen_stats_passing": {
        "path": "nextgen_stats/ngs_passing.csv",
        "required": ["season", "week", "player_gsis_id", "team_abbr"],
        "local": None,
    },
    "nextgen_stats_receiving": {
        "path": "nextgen_stats/ngs_receiving.csv",
        "required": ["season", "week", "player_gsis_id", "team_abbr"],
        "local": None,
    },
    "nextgen_stats_rushing": {
        "path": "nextgen_stats/ngs_rushing.csv",
        "required": ["season", "week", "player_gsis_id", "team_abbr"],
        "local": None,
    },
    "play_by_play_2025": {
        "path": "pbp/play_by_play_2025.csv",
        "required": ["game_id", "play_id", "season", "week", "posteam", "defteam"],
        "local": "data/prediction_pbp_staging/play_by_play_2025.parquet",
        "season": 2025,
    },
    "injuries": {
        "path": "injuries/injuries_2026.csv",
        "required": ["season", "week", "gsis_id", "team", "report_status"],
        "local": "data/participation/raw/injuries_2026.parquet",
        "season": 2026,
    },
    "depth_charts": {
        "path": "depth_charts/depth_charts_2026.csv",
        "required": ["dt", "team", "gsis_id", "pos_abb", "pos_rank"],
        "local": "data/participation/raw/depth_charts_2026.parquet",
        "season": None,
    },
}


def fetch(path):

    response = requests.get(BASE_URL + path, timeout=300)

    return response


def utc(value):

    return pd.Timestamp(value).tz_convert("UTC") if pd.Timestamp(value).tzinfo else pd.Timestamp(value, tz="UTC")


def verify_source(name, spec, freshness, response):

    result = {"dataset": name, "url": BASE_URL + spec["path"]}
    result["http_status"] = response.status_code

    if response.status_code != 200:
        result["status"] = "unavailable"
        result["reason"] = f"HTTP {response.status_code}"
        return result

    content = response.content
    last_modified = response.headers.get("Last-Modified")
    result["last_modified"] = (
        parsedate_to_datetime(last_modified).astimezone(timezone.utc).isoformat()
        if last_modified else None
    )
    result["etag"] = response.headers.get("ETag")
    result["content_sha256"] = hashlib.sha256(content).hexdigest()
    result["content_bytes"] = len(content)

    remote = pd.read_csv(io.BytesIO(content), low_memory=False)
    result["remote_columns"] = len(remote.columns)
    missing = [c for c in spec["required"] if c not in remote.columns]
    result["missing_required_columns"] = missing

    season = spec.get("season", SEASON)
    season_rows = (
        remote if season is None else remote[remote["season"] == season]
    )
    result["remote_season_rows"] = int(len(season_rows))
    result["remote_latest_week"] = (
        int(season_rows["week"].max())
        if "week" in season_rows.columns and len(season_rows)
        else None
    )
    if "dt" in season_rows.columns:
        result["remote_latest_dt"] = str(season_rows["dt"].max())
    result["remote_season_ids_null_rate"] = {
        c: float(season_rows[c].isna().mean())
        for c in spec["required"] if c in remote.columns
    }

    row = freshness.get(name, {})
    result["recorded_retrieved_at"] = row.get("retrieved_at")
    result["recorded_latest_week"] = row.get("latest_week")

    reasons = []

    if missing:
        reasons.append(f"schema_missing:{missing}")

    local_path = spec["local"]

    if local_path:
        local_file = ROOT / local_path
        result["local_file"] = local_path
        result["local_present"] = local_file.exists()

        if local_file.exists():
            local = pd.read_parquet(local_file)
            result["local_rows"] = int(len(local))
            result["local_columns"] = int(len(local.columns))
            result["local_latest_week"] = (
                int(local[local["season"] == season]["week"].max())
                if "week" in local.columns and "season" in local.columns
                else None
            )
            if "dt" in local.columns:
                result["local_latest_dt"] = str(local["dt"].max())
            result["column_sets_equal"] = set(local.columns) == set(remote.columns)
            result["extra_remote_columns"] = sorted(set(remote.columns) - set(local.columns))
            result["extra_local_columns"] = sorted(set(local.columns) - set(remote.columns))

            if len(local) != len(season_rows):
                reasons.append(
                    f"row_count_differs:local={len(local)},remote={len(season_rows)}"
                )
        else:
            reasons.append("local_copy_missing")

    if row.get("latest_week") is not None and result["remote_latest_week"] is not None:
        if int(row["latest_week"]) != result["remote_latest_week"]:
            reasons.append(
                f"latest_week_differs:recorded={int(row['latest_week'])},"
                f"remote={result['remote_latest_week']}"
            )

    retrieved = row.get("retrieved_at")

    if retrieved and result["last_modified"]:
        if utc(result["last_modified"]) > utc(retrieved):
            reasons.append("remote_modified_after_local_retrieval")

    result["status"] = "verified_current" if not reasons else "differs"
    result["reasons"] = reasons
    result["publication_time_authenticated"] = False

    return result


def main():

    with duckdb.connect(str(DB), read_only=True) as connection:
        freshness = {
            r["dataset_name"]: {
                k: (None if pd.isna(v) else v) for k, v in r.items()
            }
            for r in connection.execute(
                "select dataset_name, retrieved_at, latest_week from dataset_freshness"
            ).df().to_dict("records")
        }

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = OUT_BASE / stamp
    out.mkdir(parents=True, exist_ok=False)

    results = []

    for name, spec in SOURCES.items():
        results.append(verify_source(name, spec, freshness, fetch(spec["path"])))

    report = {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "results": results,
        "database_written": False,
    }

    (out / "source_verification.json").write_text(
        json.dumps(report, indent=2, default=str), encoding="utf-8"
    )

    for r in results:
        print(r["dataset"], r["status"], r.get("reasons"))

    print(out)


if __name__ == "__main__":
    main()
