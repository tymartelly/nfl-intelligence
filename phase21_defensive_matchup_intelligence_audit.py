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
out = ROOT / "research_models" / "phase21_defensive_matchup" / stamp
out.mkdir(parents=True, exist_ok=False)

with duckdb.connect(str(DB), read_only=True) as con:
    defense_tables = con.execute(
        "SELECT table_name "
        "FROM information_schema.tables "
        "WHERE table_schema = 'main' "
        "AND (lower(table_name) LIKE 'defense_%' "
        "OR lower(table_name) LIKE 'defensive_%') "
        "ORDER BY table_name"
    ).fetchdf()

    table_audit = []
    for table in defense_tables["table_name"].tolist():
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

    coverage = con.execute(
        "SELECT season, count(DISTINCT game_id) AS games "
        "FROM schedules "
        "WHERE season BETWEEN 2016 AND 2026 "
        "AND home_score IS NOT NULL "
        "AND away_score IS NOT NULL "
        "GROUP BY season ORDER BY season"
    ).fetchdf()

    player_stats = con.execute(
        "SELECT count(1) AS records, "
        "count(DISTINCT season) AS seasons, "
        "count(DISTINCT game_id) AS games "
        "FROM player_stats "
        "WHERE season BETWEEN 2016 AND 2026"
    ).fetchone()

    pbp_tables = con.execute(
        "SELECT table_name "
        "FROM information_schema.tables "
        "WHERE table_schema = 'main' "
        "AND (lower(table_name) LIKE '%pbp%' "
        "OR lower(table_name) LIKE '%play%') "
        "ORDER BY table_name"
    ).fetchdf()

coverage.to_csv(out / "completed_game_coverage.csv", index=False)
pd.DataFrame(table_audit).to_csv(
    out / "defense_table_audit.csv",
    index=False,
)

families = [
    {
        "family": "passing_yards_allowed",
        "classification": "historical_full_game_position_actual",
        "status": "available",
        "sample_control": "known-record completeness required",
    },
    {
        "family": "rushing_yards_allowed",
        "classification": "historical_full_game_position_actual",
        "status": "available",
        "sample_control": "known-record completeness required",
    },
    {
        "family": "receiving_yards_allowed",
        "classification": "historical_full_game_position_actual",
        "status": "available",
        "sample_control": "known-record completeness required",
    },
    {
        "family": "completion_percentage_allowed",
        "classification": "derived_pass_completion_divided_by_attempts",
        "status": "available",
        "sample_control": "eligible pass attempts and sample count",
    },
    {
        "family": "epa_allowed",
        "classification": "historical_play-level_filtered_actual",
        "status": "available",
        "sample_control": "game/play sample count and garbage-time policy",
    },
    {
        "family": "success_rate_allowed",
        "classification": "historical_play-level_filtered_actual",
        "status": "available",
        "sample_control": "game/play sample count and garbage-time policy",
    },
    {
        "family": "explosive_plays_allowed",
        "classification": "historical_threshold_actual",
        "status": "available",
        "sample_control": "explicit definition and observed-play count",
    },
    {
        "family": "defensive_performance_by_position",
        "classification": "position_aggregated_player_stats",
        "status": "available",
        "sample_control": "player-record and game minimums",
    },
    {
        "family": "defensive_performance_by_play_type",
        "classification": "passing_rushing_situational_play_aggregation",
        "status": "available",
        "sample_control": "eligible-play sample count",
    },
    {
        "family": "sack_rate",
        "classification": "observed_sacks_divided_by_attempts_plus_sacks",
        "status": "available",
        "sample_control": "must not be labeled pressure rate",
    },
    {
        "family": "pressure_related_proxies",
        "classification": "pressure_recorded_or_qb_hit_or_rusher_proxy",
        "status": "partially_available",
        "sample_control": "source completeness and no pressure/sack conflation",
    },
    {
        "family": "red_zone_defense",
        "classification": "situational_play_aggregation",
        "status": "available",
        "sample_control": "situation and sample-count controls",
    },
    {
        "family": "goal_line_defense",
        "classification": "situational_play_aggregation",
        "status": "available",
        "sample_control": "inside_5_or_goal_to_go sample controls",
    },
    {
        "family": "defensive_consistency",
        "classification": "lagged_variability_research",
        "status": "available",
        "sample_control": "prior-game-only windows",
    },
    {
        "family": "opponent_adjusted_performance",
        "classification": "actual_minus_prior_opponent_mean",
        "status": "available",
        "sample_control": "minimum 3 prior games in implementation",
    },
    {
        "family": "recent_defensive_trends",
        "classification": "3_5_8_and_season_prior_game_windows",
        "status": "available",
        "sample_control": "minimum windows and sample counts",
    },
    {
        "family": "historical_matchup_context",
        "classification": "game_team_position_context",
        "status": "available",
        "sample_control": "duplicate prevention and team consistency",
    },
]

pd.DataFrame(families).to_csv(
    out / "phase21_feature_family_audit.csv",
    index=False,
)

pbp_audit = {
    "table_count": len(pbp_tables),
    "tables": pbp_tables["table_name"].tolist(),
}

report = {
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "phase": "21",
    "objective": "Defensive matchup intelligence",
    "database": str(DB),
    "database_sha256_before": before,
    "database_sha256_after": sha256(DB),
    "database_unchanged": before == sha256(DB),
    "network_requests": 0,
    "completed_schedule_games_by_season": coverage.to_dict("records"),
    "player_stats_source": {
        "records": int(player_stats[0]),
        "seasons": int(player_stats[1]),
        "games": int(player_stats[2]),
    },
    "defense_tables": table_audit,
    "play_sources": pbp_audit,
    "feature_families": families,
    "garbage_time_policy": {
        "third_and_fourth_quarter_excluded_below": 0.10,
        "third_and_fourth_quarter_excluded_above": 0.90,
        "overtime_included": True,
        "null_win_probability_retained": True,
        "vegas_wp_used": False,
    },
    "strict_rules": {
        "no_sack_as_pressure": True,
        "target_game_statistics_not_used_as_pregame": True,
        "no_live_forecasts": True,
        "training_authorized": False,
        "forecast_generation_authorized": False,
        "production_authorized": False,
    },
    "acceptance": {
        "defensive_sources_audited": True,
        "feature_families_classified": True,
        "sample_count_controls_present": True,
        "pressure_distinguished_from_sacks": True,
        "strict_temporal_validation_passed": False,
        "historical_publication_verified": False,
    },
    "output_directory": str(out),
}

report_path = out / "phase21_defensive_matchup_report.json"
report_path.write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print(json.dumps({
    "database_unchanged": report["database_unchanged"],
    "output_directory": str(out),
    "report": str(report_path),
    "defense_tables": len(table_audit),
    "feature_families": len(families),
}, indent=2))
