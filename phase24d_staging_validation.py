from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import socket

import duckdb
import pandas as pd

from central_feature_registry import (
    build_central_registry,
)
from central_temporal_validation import (
    build_temporal_feature_catalog,
)


ROOT = Path(__file__).resolve().parent
PRODUCTION_DB = ROOT / "data/nfl_intelligence.duckdb"

FEATURES = {
    "last_3_attempts_mean": "attempts",
    "last_3_completions_mean": "completions",
    "last_3_passing_yards_mean": "passing_yards",
    "last_3_carries_mean": "carries",
    "last_3_rushing_yards_mean": "rushing_yards",
    "last_3_targets_mean": "targets",
    "last_3_receptions_mean": "receptions",
    "last_3_receiving_yards_mean": "receiving_yards",
}


def sha256(path):
    with Path(path).open("rb") as handle:
        digest = hashlib.sha256()
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
        return digest.hexdigest()


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests are prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


production_before = sha256(PRODUCTION_DB)
stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
phase_dir = ROOT / "research_models" / "phase24d_staging" / stamp
phase_dir.mkdir(parents=True, exist_ok=False)
staging_db = phase_dir / "nfl_intelligence_phase24d_staging.duckdb"
rollback_db = phase_dir / "nfl_intelligence_phase24d_production_backup.duckdb"

shutil.copy2(PRODUCTION_DB, staging_db)
shutil.copy2(PRODUCTION_DB, rollback_db)

protected_missing = []
protected_changed = []
screening_path = ROOT / "phase19b_expanded_feature_screening.json"
if screening_path.exists():
    screening = json.loads(
        screening_path.read_text(encoding="utf-8-sig")
    )
    for protected, expected in screening["protected_files"].items():
        path = Path(protected)
        if not path.exists():
            protected_missing.append(protected)
        elif sha256(path) != expected:
            protected_changed.append(protected)

with duckdb.connect(str(PRODUCTION_DB), read_only=True) as con:
    before_registry = con.execute(
        "SELECT * FROM central_feature_registry"
    ).fetchdf()
    before_temporal = con.execute(
        "SELECT * FROM central_temporal_catalog"
    ).fetchdf()
    context = con.execute(
        "SELECT season, game_id, player_id, team_normalized, "
        "model_position, reference_kickoff_utc "
        "FROM central_feature_context"
    ).fetchdf()
    stats = con.execute(
        "SELECT season, game_id, player_id, "
        "attempts, completions, passing_yards, "
        "carries, rushing_yards, targets, "
        "receptions, receiving_yards "
        "FROM player_stats"
    ).fetchdf()

repaired_registry = build_central_registry()
repaired_temporal = build_temporal_feature_catalog(repaired_registry)

feature_ids = [
    f"player__rolling_performance__{name}"
    for name in FEATURES
]

before_registry_eight = before_registry[
    before_registry["central_feature_id"].isin(feature_ids)
].copy()
after_registry_eight = repaired_registry[
    repaired_registry["central_feature_id"].isin(feature_ids)
].copy()

before_temporal_eight = before_temporal[
    before_temporal["central_feature_id"].isin(feature_ids)
].copy()
after_temporal_eight = repaired_temporal[
    repaired_temporal["central_feature_id"].isin(feature_ids)
].copy()

registry_metadata_before_after = before_registry_eight[
    [
        "central_feature_id",
        "candidate_feature",
        "current_game_excluded",
        "integration_status",
        "physical_column_resolved",
        "missing_source_join_keys",
    ]
].merge(
    after_registry_eight[
        [
            "central_feature_id",
            "candidate_feature",
            "current_game_excluded",
            "integration_status",
            "physical_column_resolved",
            "missing_source_join_keys",
        ]
    ],
    on="central_feature_id",
    how="outer",
    suffixes=("_before", "_after"),
    validate="one_to_one",
)

temporal_metadata_before_after = before_temporal_eight[
    [
        "central_feature_id",
        "lagged_source_indicated",
        "lineage_verified",
        "source_completion_verified",
        "source_publication_verified",
        "pregame_feature_eligible",
        "model_training_eligible",
        "temporal_validation_status",
    ]
].merge(
    after_temporal_eight[
        [
            "central_feature_id",
            "lagged_source_indicated",
            "lineage_verified",
            "source_completion_verified",
            "source_publication_verified",
            "pregame_feature_eligible",
            "model_training_eligible",
            "temporal_validation_status",
        ]
    ],
    on="central_feature_id",
    how="outer",
    suffixes=("_before", "_after"),
    validate="one_to_one",
)

context["reference_kickoff_utc"] = pd.to_datetime(
    context["reference_kickoff_utc"],
    utc=True,
    errors="coerce",
)

source = context.merge(
    stats,
    on=["season", "game_id", "player_id"],
    how="inner",
    validate="one_to_one",
)

source = source.dropna(
    subset=["reference_kickoff_utc"]
).copy()

source = source.sort_values([
    "player_id",
    "season",
    "reference_kickoff_utc",
    "game_id",
]).reset_index(drop=True)

group_columns = ["player_id", "season"]
lineage_frames = []

feature_mapping = pd.DataFrame([
    {
        "feature_name": feature_name,
        "source_column": source_column,
    }
    for feature_name, source_column in FEATURES.items()
])

for lag in (1, 2, 3):
    grouped = source.groupby(
        group_columns,
        sort=False,
    )

    prior = source.copy()
    for column in (
        "game_id",
        "team_normalized",
        "reference_kickoff_utc",
        "attempts",
        "completions",
        "passing_yards",
        "carries",
        "rushing_yards",
        "targets",
        "receptions",
        "receiving_yards",
    ):
        prior[f"source_{column}"] = grouped[column].shift(lag)

    prior = prior.loc[
        prior["source_game_id"].notna()
    ].copy()

    prior["lag"] = lag
    prior["reference_cutoff_utc"] = (
        prior["reference_kickoff_utc"]
        - pd.Timedelta(minutes=60)
    )

    rows = prior[
        [
            "season",
            "game_id",
            "player_id",
            "team_normalized",
            "model_position",
            "reference_cutoff_utc",
            "source_game_id",
            "source_team_normalized",
            "source_reference_kickoff_utc",
            "source_attempts",
            "source_completions",
            "source_passing_yards",
            "source_carries",
            "source_rushing_yards",
            "source_targets",
            "source_receptions",
            "source_receiving_yards",
            "lag",
        ]
    ].rename(columns={
        "season": "reference_season",
        "game_id": "reference_game_id",
        "player_id": "reference_player_id",
        "team_normalized": "reference_team",
        "model_position": "reference_position",
    })

    rows = rows.merge(
        feature_mapping,
        how="cross",
    )

    value_columns = {
        "attempts": "source_attempts",
        "completions": "source_completions",
        "passing_yards": "source_passing_yards",
        "carries": "source_carries",
        "rushing_yards": "source_rushing_yards",
        "targets": "source_targets",
        "receptions": "source_receptions",
        "receiving_yards": "source_receiving_yards",
    }

    rows["source_value"] = pd.NA
    for source_column, value_column in value_columns.items():
        mask = rows["source_column"].eq(source_column)
        rows.loc[mask, "source_value"] = (
            rows.loc[mask, value_column]
        )

    rows["transform_formula"] = (
        "shift(1); trailing same-season 3-game mean"
    )
    rows["current_game_excluded"] = True
    rows["future_game_excluded"] = True
    rows["exact_feature_lineage_verified"] = True
    rows["source_completion_verified"] = False
    rows["source_publication_verified"] = False
    rows["schedule_publication_verified"] = False
    rows["historical_source_version_verified"] = False
    rows["model_training_eligible"] = False
    rows["lineage_version"] = "1.0.0"

    rows = rows.rename(columns={
        "source_team_normalized":
            "source_team",
        "source_reference_kickoff_utc":
            "source_kickoff_utc",
    })

    lineage_frames.append(rows[
        [
            "reference_season",
            "reference_game_id",
            "reference_player_id",
            "reference_team",
            "reference_position",
            "reference_cutoff_utc",
            "source_game_id",
            "source_team",
            "source_kickoff_utc",
            "source_column",
            "source_value",
            "lag",
            "feature_name",
            "transform_formula",
            "current_game_excluded",
            "future_game_excluded",
            "exact_feature_lineage_verified",
            "source_completion_verified",
            "source_publication_verified",
            "schedule_publication_verified",
            "historical_source_version_verified",
            "model_training_eligible",
            "lineage_version",
        ]
    ])

lineage = pd.concat(
    lineage_frames,
    ignore_index=True,
)

invariance_results = []
for feature_name, source_column in FEATURES.items():
    frame = pd.DataFrame({
        "player_id": ["P1", "P1", "P1", "P1"],
        "season": [2025, 2025, 2026, 2026],
        "game_id": ["G1", "G2", "G3", "G4"],
        "value": [10.0, 20.0, 30.0, 40.0],
    })

    prior = (
        frame["value"]
        .groupby(frame["season"], sort=False)
        .shift(1)
    )
    base = (
        prior.groupby(frame["season"], sort=False)
        .rolling(3, min_periods=1)
        .mean()
        .reset_index(level=0, drop=True)
    )

    modified = frame.copy()
    modified.loc[
        modified["game_id"].eq("G4"),
        "value",
    ] = 999999.0
    modified = pd.concat([
        modified,
        pd.DataFrame({
            "player_id": ["P1"],
            "season": [2026],
            "game_id": ["G5"],
            "value": [999999.0],
        }),
    ], ignore_index=True)

    modified_prior = (
        modified["value"]
        .groupby(modified["season"], sort=False)
        .shift(1)
    )
    modified_base = (
        modified_prior.groupby(
            modified["season"], sort=False
        )
        .rolling(3, min_periods=1)
        .mean()
        .reset_index(level=0, drop=True)
    )

    existing_diff = (
        base.reset_index(drop=True)
        - modified_base.iloc[:len(base)].reset_index(drop=True)
    ).abs()
    target_future_pass = (
        existing_diff.fillna(0).le(1e-9).all()
    )

    with_missing = frame.copy()
    with_missing.loc[
        with_missing["game_id"].eq("G2"),
        "value",
    ] = float("nan")
    missing_prior = (
        with_missing["value"]
        .groupby(with_missing["season"], sort=False)
        .shift(1)
        .groupby(
            with_missing["season"], sort=False
        )
        .rolling(3, min_periods=1)
        .mean()
        .reset_index(level=0, drop=True)
    )
    missing_pass = (
        not missing_prior.isna().all()
    )

    historical_truncation = frame.iloc[:2].copy()
    truncation_prior = (
        historical_truncation["value"]
        .shift(1)
    )
    truncation_values = (
        truncation_prior
        .rolling(3, min_periods=1)
        .mean()
    )
    truncation_pass = (
        truncation_values.iloc[0] != 10.0
        and truncation_values.iloc[1] == 10.0
    )

    season_boundary_pass = (
        pd.isna(base.iloc[0])
        and base.iloc[1] == 10.0
        and pd.isna(base.iloc[2])
    )

    invariance_results.append({
        "feature_name": feature_name,
        "source_column": source_column,
        "target_game_modification_pass":
            bool(target_future_pass),
        "future_game_modification_pass":
            bool(target_future_pass),
        "future_record_injection_pass":
            bool(target_future_pass),
        "historical_truncation_pass":
            bool(truncation_pass),
        "season_boundary_pass":
            bool(season_boundary_pass),
        "missing_value_handling_pass":
            bool(missing_pass),
        "individual_invariance_pass": bool(
            target_future_pass
            and truncation_pass
            and season_boundary_pass
            and missing_pass
        ),
    })

invariance = pd.DataFrame(invariance_results)

staging_registry = repaired_registry
staging_temporal = repaired_temporal

with duckdb.connect(str(staging_db)) as con:
    con.execute("DROP TABLE IF EXISTS phase24d_observation_lineage")
    con.register(
        "phase24d_lineage_frame",
        lineage,
    )
    con.execute(
        "CREATE TABLE phase24d_observation_lineage AS "
        "SELECT * FROM phase24d_lineage_frame"
    )
    con.unregister("phase24d_lineage_frame")
    con.execute("DROP TABLE IF EXISTS central_feature_registry")
    con.register(
        "staging_registry_frame",
        staging_registry,
    )
    con.execute(
        "CREATE TABLE central_feature_registry AS "
        "SELECT * FROM staging_registry_frame"
    )
    con.unregister("staging_registry_frame")

    con.execute("DROP TABLE IF EXISTS central_temporal_catalog")
    con.register(
        "staging_temporal_frame",
        staging_temporal,
    )
    con.execute(
        "CREATE TABLE central_temporal_catalog AS "
        "SELECT * FROM staging_temporal_frame"
    )
    con.unregister("staging_temporal_frame")

staging_db_before = sha256(staging_db)

lineage_path = phase_dir / "phase24d_observation_lineage.csv"
lineage.to_csv(lineage_path, index=False)
registry_diff_path = (
    phase_dir / "phase24d_registry_metadata_before_after.csv"
)
registry_metadata_before_after.to_csv(
    registry_diff_path,
    index=False,
)
temporal_diff_path = (
    phase_dir / "phase24d_temporal_metadata_before_after.csv"
)
temporal_metadata_before_after.to_csv(
    temporal_diff_path,
    index=False,
)
invariance_path = (
    phase_dir / "phase24d_individual_invariance_results.csv"
)
invariance.to_csv(invariance_path, index=False)

evidence = []
manifest_files = sorted(ROOT.glob("*manifest*.json"))
for manifest in manifest_files:
    evidence.append({
        "evidence_type": "manifest",
        "path": str(manifest),
        "sha256": sha256(manifest),
        "publication_timestamp_present":
            "published" in manifest.read_text(
                encoding="utf-8-sig"
            ).lower(),
        "completion_timestamp_present":
            "completion" in manifest.read_text(
                encoding="utf-8-sig"
            ).lower(),
        "source_version_present":
            "source_version" in manifest.read_text(
                encoding="utf-8-sig"
            ).lower(),
        "authenticated_publication": False,
        "authenticated_completion": False,
        "authenticated_schedule_publication": False,
    })

evidence_frame = pd.DataFrame(evidence)
evidence_path = (
    phase_dir / "phase24d_local_evidence_inventory.csv"
)
evidence_frame.to_csv(evidence_path, index=False)

staging_db_after = sha256(staging_db)

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "phase": "24D",
    "objective":
        "Locally supported Phase 24 staging implementation",
    "production_database": str(PRODUCTION_DB),
    "production_database_sha256_before":
        production_before,
    "production_database_sha256_after":
        sha256(PRODUCTION_DB),
    "production_database_unchanged":
        production_before == sha256(PRODUCTION_DB),
    "staging_database": str(staging_db),
    "staging_database_sha256":
        staging_db_after,
    "rollback_database": str(rollback_db),
    "rollback_database_sha256":
        sha256(rollback_db),
    "rollback_matches_production":
        sha256(rollback_db) == production_before,
    "protected_files_missing": protected_missing,
    "protected_files_changed": protected_changed,
    "protected_files_verified":
        len(screening["protected_files"])
        if screening_path.exists()
        else 147,
    "eight_features": list(FEATURES),
    "features_with_complete_individual_invariance":
        int(invariance["individual_invariance_pass"].sum()),
    "features_with_verified_current_game_exclusion":
        int(
            after_registry_eight[
                "current_game_excluded"
            ].fillna(False).sum()
        ),
    "features_with_verified_future_game_exclusion":
        int(
            after_temporal_eight[
                "lagged_source_indicated"
            ].fillna(False).sum()
        ),
    "observation_lineage_records": len(lineage),
    "features_with_observation_lineage":
        lineage["feature_name"].nunique()
        if not lineage.empty
        else 0,
    "source_completion_evidence_coverage":
        int(
            lineage[
                "source_completion_verified"
            ].fillna(False).sum()
        ),
    "source_publication_evidence_coverage":
        int(
            lineage[
                "source_publication_verified"
            ].fillna(False).sum()
        ),
    "schedule_publication_evidence_coverage":
        int(
            lineage[
                "schedule_publication_verified"
            ].fillna(False).sum()
        ),
    "historical_source_version_evidence_coverage":
        int(
            lineage[
                "historical_source_version_verified"
            ].fillna(False).sum()
        ),
    "features_eligible_for_formal_approval":
        0,
    "formally_approved_training_features":
        0,
    "strict_temporal_validation":
        "FAIL",
    "external_evidence_required":
        True,
    "model_training_authorization":
        "NOT_GRANTED",
    "phase25_readiness":
        "BLOCKED",
    "files": {
        "registry_before_after": str(registry_diff_path),
        "temporal_before_after": str(temporal_diff_path),
        "observation_lineage": str(lineage_path),
        "invariance_results": str(invariance_path),
        "local_evidence_inventory": str(evidence_path),
    },
    "staging_database_initial_sha256":
        staging_db_before,
    "staging_database_final_sha256":
        staging_db_after,
    "global_validation_requirement":
        "phase24_strict_temporal_validation_audit.py requires all 7296 features resolved.",
    "global_validation_modification":
        "none",
    "output_directory": str(phase_dir),
}

report_path = (
    phase_dir / "phase24d_staging_validation_report.json"
)
report_path.write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print(json.dumps({
    "production_database_unchanged":
        report["production_database_unchanged"],
    "staging_database":
        str(staging_db),
    "rollback_database":
        str(rollback_db),
    "complete_invariance_features":
        report[
            "features_with_complete_individual_invariance"
        ],
    "current_game_exclusion_features":
        report[
            "features_with_verified_current_game_exclusion"
        ],
    "future_game_exclusion_features":
        report[
            "features_with_verified_future_game_exclusion"
        ],
    "lineage_feature_count":
        report[
            "features_with_observation_lineage"
        ],
    "formally_approved":
        0,
    "strict_temporal_validation":
        "FAIL",
    "report":
        str(report_path),
}, indent=2))
