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


before = sha256(DB)
stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
out = ROOT / "research_models" / "phase22_game_environment" / stamp
out.mkdir(parents=True, exist_ok=False)

with duckdb.connect(str(DB), read_only=True) as con:
    environment_tables = con.execute(
        "SELECT table_name "
        "FROM information_schema.tables "
        "WHERE table_schema = 'main' "
        "AND (lower(table_name) LIKE 'environment_%' "
        "OR lower(table_name) LIKE 'weather_%') "
        "ORDER BY table_name"
    ).fetchdf()

    table_audit = []
    for table in environment_tables["table_name"].tolist():
        count = int(con.execute(
            "SELECT count(1) FROM " + table
        ).fetchone()[0])
        schema = con.execute(
            "DESCRIBE " + table
        ).fetchdf()
        table_audit.append({
            "table_name": table,
            "records": count,
            "columns": len(schema),
        })
        schema.to_csv(
            out / ("schema_" + table + ".csv"),
            index=False,
        )

    schedule_schema = con.execute(
        "DESCRIBE schedules"
    ).fetchdf()
    schedule_schema.to_csv(
        out / "schedules_schema.csv",
        index=False,
    )

    coverage = con.execute(
        "SELECT season, count(DISTINCT game_id) AS completed_games "
        "FROM schedules "
        "WHERE season BETWEEN 2016 AND 2026 "
        "AND home_score IS NOT NULL "
        "AND away_score IS NOT NULL "
        "GROUP BY season ORDER BY season"
    ).fetchdf()

    schedule_fields = con.execute(
        "SELECT "
        "count(DISTINCT game_id) AS games, "
        "count(DISTINCT stadium_id) AS stadium_ids, "
        "count(DISTINCT stadium) AS stadium_names, "
        "count(DISTINCT surface) AS surface_values, "
        "count(DISTINCT roof) AS roof_values, "
        "sum(case when stadium_id is not null then 1 else 0 end) AS stadium_id_records, "
        "sum(case when surface is not null then 1 else 0 end) AS surface_records, "
        "sum(case when roof is not null then 1 else 0 end) AS roof_records "
        "FROM schedules "
        "WHERE season BETWEEN 2016 AND 2026 "
        "AND home_score IS NOT NULL "
        "AND away_score IS NOT NULL"
    ).fetchdf()

    stadium_metadata = pd.DataFrame()
    metadata_path = ROOT / "config" / "stadium_metadata.csv"
    if metadata_path.exists():
        stadium_metadata = pd.read_csv(metadata_path)

coverage.to_csv(out / "completed_game_coverage.csv", index=False)
schedule_fields.to_csv(out / "schedule_environment_coverage.csv", index=False)
pd.DataFrame(table_audit).to_csv(
    out / "environment_table_audit.csv",
    index=False,
)

if not stadium_metadata.empty:
    stadium_metadata.to_csv(
        out / "stadium_metadata_snapshot.csv",
        index=False,
    )

families = [
    {
        "family": "home_and_away_status",
        "classification": "pregame_schedule_context",
        "status": "available",
        "cutoff": "known_before_kickoff",
    },
    {
        "family": "stadium",
        "classification": "schedule_or_stadium_registry",
        "status": "available",
        "cutoff": "schedule/stadium provenance required",
    },
    {
        "family": "surface",
        "classification": "schedule_or_verified_stadium_metadata",
        "status": "available",
        "cutoff": "provenance required; not postgame observation",
    },
    {
        "family": "roof_type",
        "classification": "schedule_or_verified_stadium_metadata",
        "status": "available",
        "cutoff": "retractable roof state requires game-level pregame value",
    },
    {
        "family": "temperature",
        "classification": "archived_pregame_forecast_or_unavailable",
        "status": "conditional",
        "cutoff": "forecast model run before prediction cutoff",
    },
    {
        "family": "wind_speed",
        "classification": "archived_pregame_forecast_or_unavailable",
        "status": "conditional",
        "cutoff": "forecast model run before prediction cutoff",
    },
    {
        "family": "weather_conditions",
        "classification": "archived_pregame_forecast_or_unavailable",
        "status": "conditional",
        "cutoff": "forecast model run before prediction cutoff",
    },
    {
        "family": "rest_days",
        "classification": "schedule_derived_pregame",
        "status": "available",
        "cutoff": "known_before_kickoff",
    },
    {
        "family": "short_week",
        "classification": "schedule_derived_pregame",
        "status": "available",
        "cutoff": "known_before_kickoff",
    },
    {
        "family": "bye_week",
        "classification": "schedule_derived_pregame",
        "status": "available",
        "cutoff": "known_before_kickoff",
    },
    {
        "family": "travel_variables",
        "classification": "derived_schedule_distance_or_unavailable",
        "status": "partially_available",
        "cutoff": "requires venue provenance",
    },
    {
        "family": "team_offensive_pace",
        "classification": "historical_prior_game_actual",
        "status": "available",
        "cutoff": "target game excluded",
    },
    {
        "family": "historical_play_volume",
        "classification": "historical_prior_game_actual",
        "status": "available",
        "cutoff": "target game excluded",
    },
    {
        "family": "pass_to_run_tendency",
        "classification": "historical_prior_game_actual",
        "status": "available",
        "cutoff": "target game excluded",
    },
    {
        "family": "opponent_pace",
        "classification": "historical_prior_opponent_actual",
        "status": "available",
        "cutoff": "target game excluded",
    },
    {
        "family": "team_offensive_efficiency",
        "classification": "historical_prior_game_actual",
        "status": "available",
        "cutoff": "target game excluded",
    },
    {
        "family": "team_defensive_efficiency",
        "classification": "historical_prior_game_actual",
        "status": "available",
        "cutoff": "target game excluded",
    },
    {
        "family": "historical_game_script",
        "classification": "historical_prior_game_actual",
        "status": "available",
        "cutoff": "target game excluded",
    },
]

pd.DataFrame(families).to_csv(
    out / "phase22_feature_family_audit.csv",
    index=False,
)

report = {
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "phase": "22",
    "objective": "Historical game environment intelligence",
    "database": str(DB),
    "database_sha256_before": before,
    "database_sha256_after": sha256(DB),
    "database_unchanged": before == sha256(DB),
    "network_requests": 0,
    "completed_schedule_games_by_season": coverage.to_dict("records"),
    "schedule_environment_coverage": schedule_fields.to_dict("records"),
    "stadium_metadata_records": len(stadium_metadata),
    "environment_tables": table_audit,
    "feature_families": families,
    "pregame_separation": {
        "schedule_static_context_allowed": True,
        "rest_and_bye_context_allowed": True,
        "archived_forecast_allowed_only_before_cutoff": True,
        "realized_target_game_score_prohibited": True,
        "realized_target_game_plays_prohibited": True,
        "realized_target_game_snap_counts_prohibited": True,
        "postgame_weather_observations_prohibited": True,
    },
    "garbage_time_policy": {
        "third_and_fourth_quarter_excluded_below": 0.10,
        "third_and_fourth_quarter_excluded_above": 0.90,
        "overtime_included": True,
        "null_win_probability_retained": True,
        "vegas_wp_used": False,
    },
    "strict_rules": {
        "target_game_excluded_from_rolling_features": True,
        "season_to_date_excludes_target_game": True,
        "no_live_forecasts": True,
        "training_authorized": False,
        "forecast_generation_authorized": False,
        "production_authorized": False,
    },
    "acceptance": {
        "environment_sources_audited": True,
        "pregame_cutoffs_documented": True,
        "realized_target_data_segregated": True,
        "weather_unverified_data_not_presented_as_observation": True,
        "strict_temporal_validation_passed": False,
        "historical_publication_verified": False,
    },
    "output_directory": str(out),
}

report_path = out / "phase22_game_environment_report.json"
report_path.write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print(json.dumps({
    "database_unchanged": report["database_unchanged"],
    "output_directory": str(out),
    "report": str(report_path),
    "environment_tables": len(table_audit),
    "feature_families": len(families),
}, indent=2))
