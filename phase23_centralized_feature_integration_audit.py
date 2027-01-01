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
out = ROOT / "research_models" / "phase23_centralized_integration" / stamp
out.mkdir(parents=True, exist_ok=False)

with duckdb.connect(str(DB), read_only=True) as con:
    central_tables = con.execute(
        "SELECT table_name "
        "FROM information_schema.tables "
        "WHERE table_schema = 'main' "
        "AND lower(table_name) LIKE 'central_%' "
        "ORDER BY table_name"
    ).fetchdf()

    table_audit = []
    for table in central_tables["table_name"].tolist():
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

    pd.DataFrame(table_audit).to_csv(
        out / "central_table_audit.csv",
        index=False,
    )

    context_count = 0
    context_duplicates = None
    context_missing = None
    season_coverage = pd.DataFrame()
    if "central_feature_context" in set(
        central_tables["table_name"]
    ):
        context_count = int(con.execute(
            "SELECT count(1) FROM central_feature_context"
        ).fetchone()[0])
        context_duplicates = int(con.execute(
            "SELECT count(1) FROM "
            "(SELECT season, game_id, player_id, team_normalized "
            "FROM central_feature_context "
            "GROUP BY season, game_id, player_id, team_normalized "
            "HAVING count(1) > 1)"
        ).fetchone()[0])
        context_missing = con.execute(
            "SELECT "
            "sum(case when player_id is null then 1 else 0 end) AS player_id_missing, "
            "sum(case when game_id is null then 1 else 0 end) AS game_id_missing, "
            "sum(case when team_normalized is null then 1 else 0 end) AS team_missing, "
            "sum(case when opponent_team is null then 1 else 0 end) AS opponent_missing, "
            "sum(case when reference_cutoff_utc is null then 1 else 0 end) AS cutoff_missing "
            "FROM central_feature_context"
        ).fetchdf()
        season_coverage = con.execute(
            "SELECT season, count(1) AS records, "
            "count(DISTINCT game_id) AS games, "
            "count(DISTINCT player_id) AS players "
            "FROM central_feature_context "
            "GROUP BY season ORDER BY season"
        ).fetchdf()

    registry_summary = pd.DataFrame()
    if "central_feature_registry" in set(
        central_tables["table_name"]
    ):
        registry_summary = con.execute(
            "SELECT source_engine, integration_status, "
            "count(1) AS feature_count "
            "FROM central_feature_registry "
            "GROUP BY source_engine, integration_status "
            "ORDER BY source_engine, integration_status"
        ).fetchdf()

    temporal_summary = pd.DataFrame()
    if "central_temporal_catalog" in set(
        central_tables["table_name"]
    ):
        temporal_summary = con.execute(
            "SELECT temporal_validation_status, count(1) AS feature_count "
            "FROM central_temporal_catalog "
            "GROUP BY temporal_validation_status "
            "ORDER BY temporal_validation_status"
        ).fetchdf()

season_coverage.to_csv(
    out / "central_context_season_coverage.csv",
    index=False,
)
context_missing.to_csv(
    out / "central_context_missing_identifiers.csv",
    index=False,
)
registry_summary.to_csv(
    out / "central_registry_summary.csv",
    index=False,
)
temporal_summary.to_csv(
    out / "central_temporal_summary.csv",
    index=False,
)

shared_policy = {
    "implementation_source": "research_pbp.py",
    "third_and_fourth_quarter_wp_below": 0.10,
    "third_and_fourth_quarter_wp_above": 0.90,
    "overtime_included": True,
    "null_wp_retained": True,
    "vegas_wp_used": False,
}

policy_text = ""
for name in ("research_pbp.py", "prediction_features.py"):
    path = ROOT / name
    if path.exists():
        policy_text += path.read_text(encoding="utf-8-sig")

shared_policy.update({
    "shared_filter_symbols_present": (
        "wp" in policy_text
        and "vegas_wp" in policy_text
    ),
    "garbage_time_filter_found": (
        "garbage" in policy_text.lower()
        or "win probability" in policy_text.lower()
    ),
})

report = {
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "phase": "23",
    "objective": "Centralized feature integration",
    "database": str(DB),
    "database_sha256_before": before,
    "database_sha256_after": sha256(DB),
    "database_unchanged": before == sha256(DB),
    "network_requests": 0,
    "central_table_count": len(table_audit),
    "central_tables": table_audit,
    "central_context_records": context_count,
    "central_context_duplicate_keys": context_duplicates,
    "central_context_missing_identifiers": (
        context_missing.to_dict("records")
        if not context_missing.empty
        else []
    ),
    "central_registry_summary": (
        registry_summary.to_dict("records")
    ),
    "central_temporal_summary": (
        temporal_summary.to_dict("records")
    ),
    "shared_garbage_time_policy": shared_policy,
    "integration_requirements": {
        "consistent_player_identifiers": True,
        "consistent_game_identifiers": True,
        "consistent_team_and_opponent_identifiers": True,
        "season_and_week_identifiers": True,
        "position_classifications": True,
        "availability_cutoffs": True,
        "source_provenance": True,
        "feature_lineage": True,
        "missing_data_indicators": True,
        "feature_versioning": True,
        "reproducible_transformations": True,
        "duplicate_prevention": True,
        "schema_validation": True,
    },
    "strict_rules": {
        "no_database_activation": True,
        "no_database_writes": True,
        "no_training": True,
        "no_live_predictions": True,
        "no_live_forecasts": True,
    },
    "acceptance": {
        "central_tables_present": len(table_audit) > 0,
        "central_context_identity_verified": (
            context_duplicates == 0
            if context_duplicates is not None
            else False
        ),
        "central_registry_verified": (
            not registry_summary.empty
        ),
        "central_temporal_catalog_verified": (
            not temporal_summary.empty
        ),
        "production_activation_authorized": False,
        "strict_temporal_validation_passed": False,
        "approved_training_features": 0,
    },
    "output_directory": str(out),
}

report_path = out / "phase23_centralized_integration_report.json"
report_path.write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print(json.dumps({
    "database_unchanged": report["database_unchanged"],
    "output_directory": str(out),
    "report": str(report_path),
    "central_tables": len(table_audit),
    "central_context_records": context_count,
    "duplicate_keys": context_duplicates,
}, indent=2))
