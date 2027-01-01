from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data/nfl_intelligence.duckdb"


def sha256(path):
    with Path(path).open("rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


def table_exists(con, table):
    row = con.execute(
        "SELECT count(1) FROM information_schema.tables "
        "WHERE table_schema = 'main' AND table_name = ?",
        [table],
    ).fetchone()
    return bool(row and row[0])


before = sha256(DB)

participation_tables = [
    "participation_snap_history",
    "participation_lagged_features",
    "participation_depth_roles",
    "participation_injury_reports",
    "participation_play_actuals",
    "participation_advanced_actuals",
]

stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
out = (
    ROOT
    / "research_models"
    / "phase20_player_participation_usage"
    / stamp
)
out.mkdir(parents=True, exist_ok=False)

with duckdb.connect(str(DB), read_only=True) as con:
    table_audit = []
    for table in participation_tables:
        exists = table_exists(con, table)
        record = {"table_name": table, "exists": exists}
        if exists:
            record["records"] = int(
                con.execute(
                    "SELECT count(1) FROM " + table
                ).fetchone()[0]
            )
            record["columns"] = int(
                con.execute(
                    "SELECT count(1) FROM information_schema.columns "
                    "WHERE table_schema = 'main' AND table_name = ?",
                    [table],
                ).fetchone()[0]
            )
        table_audit.append(record)

    snap_exists = table_exists(con, "participation_snap_history")
    lagged_exists = table_exists(con, "participation_lagged_features")

    snap_coverage = pd.DataFrame()
    if snap_exists:
        snap_coverage = con.execute(
            "SELECT season, count(1) AS records, "
            "count(DISTINCT game_id) AS games, "
            "count(DISTINCT player_id) AS players "
            "FROM participation_snap_history "
            "GROUP BY season ORDER BY season"
        ).fetchdf()
        snap_columns = con.execute(
            "DESCRIBE participation_snap_history"
        ).fetchdf()
    else:
        snap_columns = pd.DataFrame()

    lagged_coverage = pd.DataFrame()
    lagged_columns = pd.DataFrame()
    if lagged_exists:
        lagged_coverage = con.execute(
            "SELECT season, count(1) AS records, "
            "count(DISTINCT game_id) AS games, "
            "count(DISTINCT player_id) AS players "
            "FROM participation_lagged_features "
            "GROUP BY season ORDER BY season"
        ).fetchdf()
        lagged_columns = con.execute(
            "DESCRIBE participation_lagged_features"
        ).fetchdf()

    stats_columns = [
        "attempts",
        "completions",
        "passing_yards",
        "passing_tds",
        "passing_interceptions",
        "carries",
        "rushing_yards",
        "rushing_tds",
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
        "receiving_air_yards",
        "target_share",
        "air_yards_share",
        "wopr",
    ]
    coverage_sql = ", ".join(
        "sum(case when "
        + column
        + " is not null then 1 else 0 end) AS "
        + column
        + "_nonmissing"
        for column in stats_columns
    )
    observed_usage = con.execute(
        "SELECT season, count(1) AS records, "
        + coverage_sql
        + " FROM player_stats "
        + "WHERE season BETWEEN 2016 AND 2026 "
        + "AND position IN ('QB','RB','WR','TE','FB') "
        + "GROUP BY season ORDER BY season"
    ).fetchdf()

    schedule_coverage = con.execute(
        "SELECT count(1) AS completed_games "
        "FROM schedules "
        "WHERE season BETWEEN 2016 AND 2026 "
        "AND home_score is not null "
        "AND away_score is not null"
    ).fetchone()[0]

snap_raw = []
for path in sorted((ROOT / "data/participation/raw").glob("snap_counts_*.parquet")):
    frame = pd.read_parquet(path)
    snap_raw.append({
        "file": path.name,
        "records": len(frame),
        "columns": len(frame.columns),
        "sha256": sha256(path),
        "has_offense_snaps": "offense_snaps" in frame.columns,
        "has_offense_pct": "offense_pct" in frame.columns,
        "has_defense_snaps": "defense_snaps" in frame.columns,
        "has_defense_pct": "defense_pct" in frame.columns,
    })

feature_families = [
    {
        "family": "offensive_snaps",
        "classification": "observed_if_source_record_and_player_match",
        "status": "available" if snap_exists else "unavailable",
    },
    {
        "family": "defensive_snaps",
        "classification": "observed_if_source_record_and_player_match",
        "status": "available" if snap_exists else "unavailable",
    },
    {
        "family": "snap_percentages",
        "classification": "observed_source_measurement",
        "status": "available" if snap_exists else "unavailable",
    },
    {
        "family": "routes_run",
        "classification": "not_present_in_verified_historical_archive",
        "status": "unavailable",
    },
    {
        "family": "route_participation",
        "classification": "not_present_in_verified_historical_archive",
        "status": "unavailable",
    },
    {
        "family": "targets",
        "classification": "observed_player_stat",
        "status": "available",
    },
    {
        "family": "target_share",
        "classification": "derived_from_targets_and_team_targets",
        "status": "available",
    },
    {
        "family": "carries",
        "classification": "observed_player_stat",
        "status": "available",
    },
    {
        "family": "carry_share",
        "classification": "derived_from_carries_and_team_carries",
        "status": "available",
    },
    {
        "family": "touches",
        "classification": "derived_carries_plus_receptions",
        "status": "available",
    },
    {
        "family": "opportunity_share",
        "classification": "derived_carries_plus_targets",
        "status": "available",
    },
    {
        "family": "air_yards",
        "classification": "observed_player_stat",
        "status": "available",
    },
    {
        "family": "air_yards_share",
        "classification": "derived_from_air_yards_and_team_air_yards",
        "status": "available",
    },
    {
        "family": "average_depth_of_target",
        "classification": "derived_receiving_air_yards_divided_by_targets",
        "status": "available",
    },
    {
        "family": "receiving_involvement",
        "classification": "observed_and_derived_metrics",
        "status": "available",
    },
    {
        "family": "passing_involvement",
        "classification": "observed_and_derived_metrics",
        "status": "available",
    },
    {
        "family": "rushing_involvement",
        "classification": "observed_and_derived_metrics",
        "status": "available",
    },
    {
        "family": "historical_workload_trends",
        "classification": "prior_game_only_lagged_research_feature",
        "status": "available" if lagged_exists else "unavailable",
    },
    {
        "family": "role_consistency",
        "classification": "historical_variability_or_role_proxy",
        "status": "available" if lagged_exists else "partially_available",
    },
    {
        "family": "usage_volatility",
        "classification": "derived_prior_game_variability",
        "status": "available" if lagged_exists else "unavailable",
    },
    {
        "family": "historical_availability",
        "classification": "observed_snap_or_roster_proxy",
        "status": "available" if snap_exists else "unavailable",
    },
]

snap_coverage.to_csv(out / "snap_history_coverage.csv", index=False)
lagged_coverage.to_csv(out / "lagged_feature_coverage.csv", index=False)
observed_usage.to_csv(out / "observed_usage_coverage.csv", index=False)
snap_columns.to_csv(out / "snap_history_schema.csv", index=False)
lagged_columns.to_csv(out / "lagged_feature_schema.csv", index=False)
pd.DataFrame(feature_families).to_csv(
    out / "phase20_feature_family_audit.csv",
    index=False,
)

report = {
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "phase": "20",
    "objective": "Player participation and usage intelligence",
    "database": str(DB),
    "database_sha256_before": before,
    "database_sha256_after": sha256(DB),
    "database_unchanged": before == sha256(DB),
    "network_requests": 0,
    "completed_schedule_games": int(schedule_coverage),
    "participation_tables": table_audit,
    "raw_snap_archives": snap_raw,
    "feature_families": feature_families,
    "training_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "acceptance": {
        "participation_sources_audited": True,
        "observed_vs_derived_labels_present": True,
        "unavailable_data_not_fabricated": True,
        "target_game_leakage_prevention_verified": False,
        "strict_temporal_validation_passed": False,
    },
    "output_directory": str(out),
}

report_path = out / "phase20_player_participation_usage_report.json"
report_path.write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print(json.dumps({
    "database_unchanged": report["database_unchanged"],
    "output_directory": str(out),
    "report": str(report_path),
    "completed_schedule_games": int(schedule_coverage),
    "raw_snap_archives": len(snap_raw),
    "feature_families": len(feature_families),
}, indent=2))
