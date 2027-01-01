"""Free-source inputs for the role-change and Next Gen Stats feature groups.

Retrospective research sources only. Next Gen Stats come from the free nflverse
archive and are stored with a fingerprint outside the protected database.
Depth-chart history comes from the already staged, hash-verified nflverse file.
Nothing here authenticates when a value was published.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from team_identity import normalize_team

ROOT = Path(__file__).resolve().parent
STORE = ROOT / "data" / "contextual_sources"
STAGING_ROOT = ROOT / "data" / "source_verification"
NGS_TYPES = ("passing", "receiving", "rushing")
NGS_COLUMNS = {
    "passing": (
        "avg_time_to_throw", "avg_completed_air_yards", "avg_intended_air_yards",
        "aggressiveness", "expected_completion_percentage",
        "completion_percentage_above_expectation",
    ),
    "receiving": (
        "avg_cushion", "avg_separation", "percent_share_of_intended_air_yards",
        "catch_percentage", "avg_yac", "avg_expected_yac", "avg_yac_above_expectation",
    ),
    "rushing": (
        "efficiency", "percent_attempts_gte_eight_defenders", "avg_time_to_los",
        "avg_rush_yards", "expected_rush_yards", "rush_yards_over_expected",
        "rush_yards_over_expected_per_att", "rush_pct_over_expected",
    ),
}
NGS_TYPES_BY_POSITION = {
    "QB": ("passing",), "RB": ("rushing", "receiving"),
    "WR": ("receiving", "rushing"), "TE": ("receiving", "rushing"),
}
DEPTH_URL = "https://github.com/nflverse/nflverse-data/releases/download/depth_charts/depth_charts_{season}.csv"


def _sha256(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def refresh_ngs(season=2026, store=STORE):
    """Download the season's NGS tables and record fingerprints; no database writes."""
    import nflreadpy as nfl

    store = Path(store)
    store.mkdir(parents=True, exist_ok=True)
    retrieved = datetime.now(timezone.utc).isoformat()
    manifest = {"season": season, "retrieved_at_utc": retrieved, "files": {},
                "source": "nflreadpy.load_nextgen_stats (nflverse archive)"}
    for stat_type in NGS_TYPES:
        data = nfl.load_nextgen_stats(seasons=[season], stat_type=stat_type).to_pandas()
        columns = ["season", "season_type", "week", "team_abbr", "player_gsis_id",
                   *NGS_COLUMNS[stat_type]]
        path = store / f"ngs_{stat_type}_{season}.parquet"
        data[columns].to_parquet(path, index=False)
        manifest["files"][stat_type] = {
            "file": path.name, "sha256": _sha256(path), "rows": int(len(data)),
        }
    (store / f"ngs_manifest_{season}.json").write_text(json.dumps(manifest, indent=2))
    return manifest


def load_ngs(season=2026, store=STORE):
    """Verified weekly NGS rows per type (regular season, week > 0) and provenance."""
    store = Path(store)
    manifest = json.loads((store / f"ngs_manifest_{season}.json").read_text())
    frames = {}
    for stat_type, meta in manifest["files"].items():
        path = store / meta["file"]
        if _sha256(path) != meta["sha256"]:
            raise ValueError(f"NGS {stat_type} fingerprint mismatch")
        frame = pd.read_parquet(path)
        frame = frame[
            frame["season"].eq(season) & frame["season_type"].eq("REG") & frame["week"].gt(0)
        ].copy()
        frame["player_gsis_id"] = frame["player_gsis_id"].astype("string").str.strip()
        frame = frame[frame["player_gsis_id"].notna() & frame["player_gsis_id"].ne("")]
        frame["week"] = frame["week"].astype(int)
        for column in NGS_COLUMNS[stat_type]:
            values = pd.to_numeric(frame[column], errors="raise").astype(float)
            frame[column] = values.where(np.isfinite(values))
        if frame.duplicated(["player_gsis_id", "week"]).any():
            raise ValueError(f"Duplicate NGS {stat_type} player-week records")
        frames[stat_type] = frame.sort_values(["player_gsis_id", "week"]).reset_index(drop=True)
    return frames, {"sha256": {t: m["sha256"] for t, m in manifest["files"].items()},
                    "retrieved_at_utc": manifest["retrieved_at_utc"]}


def ngs_values(frames, player_id, target_week, position, size):
    """{(type, metric): (mean or None, weeks)} over the player's earlier NGS weeks."""
    result = {}
    for stat_type in NGS_TYPES_BY_POSITION[position]:
        rows = frames[stat_type]
        rows = rows[rows["player_gsis_id"].eq(player_id) & rows["week"].lt(target_week)]
        rows = rows.sort_values("week")
        rows = rows.tail(size) if size is not None else rows
        for metric in NGS_COLUMNS[stat_type]:
            values = rows[metric].dropna()
            result[(stat_type, metric)] = (
                float(values.mean()) if len(values) else None, rows.loc[values.index, "week"].tolist(),
            )
    return result


def normalize_depth(frame, season=2026):
    frame = frame[["dt", "team", "gsis_id", "pos_abb", "pos_rank"]].copy()
    frame["team"] = frame["team"].map(normalize_team)
    frame["gsis_id"] = frame["gsis_id"].astype("string").str.strip()
    frame["dt"] = pd.to_datetime(frame["dt"], utc=True, errors="coerce")
    frame["pos_rank"] = pd.to_numeric(frame["pos_rank"], errors="coerce")
    return frame[
        frame["dt"].notna() & frame["team"].notna()
        & frame["dt"].ge(pd.Timestamp(f"{season}-01-01", tz="UTC"))
        & frame["dt"].lt(pd.Timestamp(f"{season + 2}-01-01", tz="UTC"))
    ].reset_index(drop=True)


def load_depth_history(season=2026, staging_root=STAGING_ROOT):
    """Latest hash-verified staged depth-chart history for ``season`` and provenance."""
    best = None
    for report_path in Path(staging_root).glob("*/staged_source_verification.json"):
        report = json.loads(report_path.read_text(encoding="utf-8"))
        for item in report.get("results", []):
            if (
                item.get("dataset") == "depth_charts"
                and item.get("url") == DEPTH_URL.format(season=season)
                and item.get("staged_status") == "staged_verified"
            ):
                if best is None or str(report_path) > str(best[0]):
                    best = (report_path, item)
    if best is None:
        raise ValueError("No verified staged depth-chart history")
    report_path, item = best
    path = report_path.parent / "staged" / "depth_charts.csv"
    if _sha256(path) != item.get("content_sha256"):
        raise ValueError("Depth-chart history fingerprint mismatch")
    frame = normalize_depth(pd.read_csv(
        path, low_memory=False, usecols=["dt", "team", "gsis_id", "pos_abb", "pos_rank"]), season)
    return frame, {
        "sha256": item["content_sha256"], "retrieved_at_utc": item.get("retrieved_at_utc"),
        "source": item.get("url"),
    }


def depth_rank_as_of(depth, team, player_id, position, as_of):
    """(rank or None, snapshot time) from the team's latest snapshot at or before ``as_of``."""
    rows = depth[depth["team"].eq(team) & depth["dt"].le(as_of)]
    if rows.empty:
        return None, None
    latest = rows["dt"].max()
    mine = rows[
        rows["dt"].eq(latest) & rows["pos_abb"].eq(position)
        & rows["gsis_id"].eq(player_id) & rows["pos_rank"].notna()
    ]
    return (float(mine["pos_rank"].min()) if len(mine) else None), latest


def depth_rank_batch(rows, depth):
    """Vectorized depth_rank_as_of for rows with team, player_id, position, cutoff_utc."""
    snapshots = depth[["team", "dt"]].drop_duplicates().sort_values("dt")
    snapshots["dt"] = snapshots["dt"].astype("datetime64[ns, UTC]")
    left = rows[["team", "player_id", "position", "cutoff_utc"]].copy()
    left["cutoff_utc"] = left["cutoff_utc"].astype("datetime64[ns, UTC]")
    left["_order"] = np.arange(len(left))
    merged = pd.merge_asof(
        left.sort_values("cutoff_utc"), snapshots.rename(columns={"dt": "snapshot"}),
        left_on="cutoff_utc", right_on="snapshot", by="team", direction="backward",
    )
    ranks = depth.dropna(subset=["gsis_id", "pos_rank"]).groupby(
        ["team", "dt", "gsis_id", "pos_abb"], as_index=False)["pos_rank"].min()
    ranks["dt"] = ranks["dt"].astype("datetime64[ns, UTC]")
    merged = merged.merge(
        ranks, how="left", left_on=["team", "snapshot", "player_id", "position"],
        right_on=["team", "dt", "gsis_id", "pos_abb"],
    ).sort_values("_order")
    return merged["pos_rank"].to_numpy()
