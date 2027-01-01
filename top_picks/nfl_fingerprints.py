"""Content fingerprints for NFL projection inputs.

A game's saved projections depend on the verified statistical tables, the
NFL week, and the roster, depth-chart, and injury snapshots that the
dashboard selects for that game's cutoff. Database file size and mtime are
not used, so unrelated database writes do not invalidate saved projections.
"""

import hashlib
import json
from pathlib import Path

import pandas as pd

from player_dashboard_players import load_upcoming_sources
from team_identity import normalize_team

ROOT = Path(__file__).resolve().parents[1]
REFRESH_REPORT = (
    ROOT
    / "data"
    / "current"
    / "feature_rebuilds"
    / "step7"
    / "latest_refresh_verification.json"
)
SEASON = 2026


def _digest(value):
    payload = json.dumps(value, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def statistical_fingerprint():
    report = json.loads(REFRESH_REPORT.read_text(encoding="utf-8-sig"))
    changes = report["statistical_changes"]
    statistics = changes["statistics"]

    if statistics["season"] != SEASON:
        raise RuntimeError("Invalid statistical season for NFL fingerprint.")

    return {
        "season": statistics["season"],
        "latest_completed_week": statistics["latest_completed_week"],
        "fingerprints": statistics["fingerprints"],
        "feature_coverage": statistics["feature_coverage"],
    }


def _team_rows(frame, teams, week):
    if frame is None or frame.empty:
        return []

    team_column = (
        "team_normalized" if "team_normalized" in frame.columns else "team"
    )

    rows = frame.copy()
    rows["_team"] = rows[team_column].map(
        lambda value: normalize_team(value) if isinstance(value, str) else value
    )
    rows = rows[rows["_team"].isin(teams)]

    if "week" in rows.columns:
        rows = rows[rows["week"].astype("string").eq(str(week))]

    rows = rows.drop(columns=["_team"]).astype(str)
    return rows.sort_values(list(rows.columns)).to_dict("records")


def game_fingerprint(game, statistics):
    teams = {str(game["home_team"]), str(game["away_team"])}
    frames, provenance, _ = load_upcoming_sources(SEASON, game["cutoff_utc"])

    return _digest({
        "game_id": str(game["game_id"]),
        "week": int(game["week"]),
        "kickoff_utc": pd.Timestamp(game["kickoff_utc"]).isoformat(),
        "teams": sorted(teams),
        "statistics": statistics,
        "sources": {
            name: item["content_sha256"] for name, item in provenance.items()
        },
        "rows": {
            name: _team_rows(frames.get(name), teams, game["week"])
            for name in ("rosters", "depth_charts", "injuries")
        },
    })


def game_fingerprints(games):
    statistics = statistical_fingerprint()
    return {
        str(game["game_id"]): game_fingerprint(game, statistics)
        for game in games.to_dict("records")
    }


def revision_from_fingerprints(fingerprints):
    return _digest({
        "sport": "NFL",
        "season": SEASON,
        "games": fingerprints,
    })
