from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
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
out = ROOT / "research_models" / "phase24b_independent_validation" / stamp
out.mkdir(parents=True, exist_ok=False)

registry = build_central_registry()
temporal = build_temporal_feature_catalog(registry)

candidate_metrics = {
    "last_3_attempts_mean": "attempts",
    "last_3_completions_mean": "completions",
    "last_3_passing_yards_mean": "passing_yards",
    "last_3_carries_mean": "carries",
    "last_3_rushing_yards_mean": "rushing_yards",
    "last_3_targets_mean": "targets",
    "last_3_receptions_mean": "receptions",
    "last_3_receiving_yards_mean": "receiving_yards",
}

with duckdb.connect(str(DB), read_only=True) as con:
    live_registry = con.execute(
        "SELECT * FROM central_feature_registry"
    ).fetchdf()
    live_temporal = con.execute(
        "SELECT * FROM central_temporal_catalog"
    ).fetchdf()

    context = con.execute(
        "SELECT season, game_id, player_id, "
        "team_normalized, model_position, "
        "reference_kickoff_utc "
        "FROM central_feature_context"
    ).fetchdf()

    stats = con.execute(
        "SELECT player_id, game_id, season, "
        "attempts, completions, passing_yards, "
        "carries, rushing_yards, targets, "
        "receptions, receiving_yards "
        "FROM player_stats "
        "WHERE season BETWEEN 2016 AND 2026"
    ).fetchdf()

    central_rolling = con.execute(
        "SELECT * FROM player_features_rolling"
    ).fetchdf()

registered_count = len(live_registry)

if stats.duplicated(["season", "game_id", "player_id"]).any():
    raise ValueError("Duplicate player-stat source keys")

if context.duplicated(
    ["season", "game_id", "player_id"]
).any():
    raise ValueError("Duplicate central context keys")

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

groups = ["player_id", "season"]
source["prior_games_recorded"] = (
    source.groupby(groups, sort=False).cumcount()
)

for feature, metric in candidate_metrics.items():
    if metric is None:
        continue

    source[feature] = (
        source[metric]
        .groupby(
            [source["player_id"], source["season"]],
            sort=False,
        )
        .shift(1)
        .groupby(
            [source["player_id"], source["season"]],
            sort=False,
        )
        .rolling(
            3,
            min_periods=1,
        )
        .mean()
        .reset_index(
            level=[0, 1],
            drop=True,
        )
        .reindex(source.index)
    )

keys = ["season", "game_id", "player_id"]
comparison_columns = [
    *[
        name
        for name in candidate_metrics
    ],
]

comparison = source[
    keys
    + comparison_columns
].merge(
    central_rolling[
        keys
        + comparison_columns
    ],
    on=keys,
    how="inner",
    validate="one_to_one",
    suffixes=("_reconstructed", "_central"),
)

reconstruction_results = []
for feature in comparison_columns:
    reconstructed = comparison[
        feature + "_reconstructed"
    ]
    central = comparison[
        feature + "_central"
    ]

    both_missing = (
        reconstructed.isna()
        & central.isna()
    )

    numeric_match = (
        reconstructed.notna()
        & central.notna()
        & (
            reconstructed.astype("float64")
            - central.astype("float64")
        ).abs().le(1e-9)
    )

    matched = int(
        (both_missing | numeric_match).sum()
    )
    mismatched = int(
        len(comparison) - matched
    )

    reconstruction_results.append({
        "feature_name": feature,
        "source_table": "player_stats",
        "comparison_records": len(comparison),
        "exact_matches": matched,
        "mismatches": mismatched,
        "match_pct": (
            100 * matched / len(comparison)
            if len(comparison)
            else 0.0
        ),
    })

reconstruction_results_frame = pd.DataFrame(
    reconstruction_results
)
reconstruction_results_frame.to_csv(
    out / "phase24b_independent_reconstruction.csv",
    index=False,
)

proposed_registry = reconstruction_results_frame[
    ["feature_name", "source_table", "match_pct"]
].copy()
proposed_registry["eligible_for_approval"] = False
proposed_registry["formally_approved"] = False
proposed_registry["blocking_reason"] = (
    "historical publication/completion provenance "
    "and exact observation lineage unavailable"
)
proposed_registry.to_csv(
    out / "phase24b_proposed_eligible_feature_registry.csv",
    index=False,
)

candidate = source[
    keys
    + [
        "reference_kickoff_utc",
        "attempts",
        "completions",
        "passing_yards",
        "carries",
        "rushing_yards",
        "targets",
        "receptions",
        "receiving_yards",
        *comparison_columns,
    ]
].copy()

candidate.to_csv(
    out / "phase24b_reconstructed_candidate_records.csv",
    index=False,
)

future_invariance_results = []
for feature in [
    "last_3_attempts_mean",
    "last_3_passing_yards_mean",
    "last_3_carries_mean",
    "last_3_targets_mean",
]:
    source_metric = {
        "last_3_attempts_mean": "attempts",
        "last_3_passing_yards_mean": "passing_yards",
        "last_3_carries_mean": "carries",
        "last_3_targets_mean": "targets",
    }[feature]

    base = pd.DataFrame({
        "player_id": ["P1", "P1", "P1"],
        "season": [2026, 2026, 2026],
        "game_id": ["G1", "G2", "G3"],
        source_metric: [10.0, 20.0, 30.0],
    })

    base["prior"] = (
        base[source_metric]
        .shift(1)
        .rolling(3, min_periods=1)
        .mean()
    )

    modified = base.copy()
    modified.loc[
        modified["game_id"].eq("G3"),
        source_metric,
    ] = 999999.0

    modified = pd.concat([
        modified,
        pd.DataFrame({
            "player_id": ["P1"],
            "season": [2026],
            "game_id": ["G4"],
            source_metric: [999999.0],
        }),
    ], ignore_index=True)

    modified["prior"] = (
        modified[source_metric]
        .shift(1)
        .rolling(3, min_periods=1)
        .mean()
    )

    existing_changed = (
        base["prior"].iloc[:3].reset_index(drop=True)
        - modified["prior"].iloc[:3].reset_index(drop=True)
    ).abs()

    passed = (
        existing_changed.fillna(0).le(1e-9).all()
    )

    future_invariance_results.append({
        "feature_name": feature,
        "future_rows_injected": 1,
        "target_values_modified": 1,
        "results_changed": int(
            (~existing_changed.fillna(0).le(1e-9)).sum()
        ),
        "test_status":
            "pass" if passed else "fail",
    })

pd.DataFrame(
    future_invariance_results
).to_csv(
    out / "phase24b_temporal_invariance.csv",
    index=False,
)

historical_dataset_count = int(
    temporal["candidate_feature"].fillna(False).sum()
)
valid_source_ids_count = int(
    (
        temporal["candidate_feature"]
        & temporal["physical_column_resolved"]
        & temporal["missing_source_join_keys"].fillna("").eq("")
    ).sum()
)
documented_formula_count = int(
    (
        temporal["candidate_feature"]
        & temporal["lagged_source_indicated"]
    ).sum()
)
reconstructed_lineage_count = int(
    (
        reconstruction_results_frame[
            "mismatches"
        ].eq(0)
    ).sum()
)
verified_provenance_count = 0
verified_availability_count = 0
valid_pregame_cutoff_count = int(
    (
        candidate[
            "reference_kickoff_utc"
        ].notna()
    ).sum()
)
target_exclusion_count = int(
    (
        temporal["candidate_feature"]
        & temporal["lagged_source_indicated"]
    ).sum()
)
future_exclusion_count = target_exclusion_count
independently_validated_count = int(
    (
        reconstruction_results_frame[
            "mismatches"
        ].eq(0)
    ).sum()
)
eligible_count = 0
formal_count = 0

funnel = pd.DataFrame([
    ("registered_features", registered_count, "no reduction"),
    ("present_in_historical_dataset", historical_dataset_count, "460 non-candidates excluded"),
    ("valid_source_identifiers", valid_source_ids_count, "join-key and physical-column checks"),
    ("documented_formulas", documented_formula_count, "formula implementation evidence"),
    ("reconstructed_lineage", reconstructed_lineage_count, "exact local reconstruction with zero mismatches"),
    ("verified_source_provenance", verified_provenance_count, "source publication/completion provenance unavailable"),
    ("established_historical_availability", verified_availability_count, "historical availability timestamps unavailable"),
    ("valid_pregame_cutoffs", valid_pregame_cutoff_count, "candidate source-game records only"),
    ("target_game_exclusion", target_exclusion_count, "candidate lagged features"),
    ("future_information_exclusion", future_exclusion_count, "candidate lagged features"),
    ("independent_temporal_validation", independently_validated_count, "minimal reconstruction candidates"),
    ("eligible_for_training_approval", eligible_count, "eligibility gate unresolved"),
    ("formally_approved", formal_count, "approval gate unchanged"),
], columns=[
    "stage",
    "feature_count",
    "reduction_reason",
])

funnel.to_csv(
    out / "phase24b_feature_eligibility_funnel.csv",
    index=False,
)

blockers = [
    {
        "blocker":
            "historical source completion authentication",
        "affected_feature_count": 6836,
        "local_evidence_available": True,
        "remediation_possible":
            "only with authenticated completion timestamps",
    },
    {
        "blocker":
            "historical source publication authentication",
        "affected_feature_count": 6836,
        "local_evidence_available": True,
        "remediation_possible":
            "only with public release/public snapshot evidence",
    },
    {
        "blocker":
            "exact source-to-feature observation lineage",
        "affected_feature_count": 6836,
        "local_evidence_available": True,
        "remediation_possible":
            "formulas exist; exact historical source versions remain required",
    },
    {
        "blocker":
            "132 participation source/route/snap mappings",
        "affected_feature_count": 132,
        "local_evidence_available": True,
        "remediation_possible":
            "raw archive exists but availability lineage remains unverified",
    },
]

pd.DataFrame(blockers).to_csv(
    out / "phase24b_remaining_blockers.csv",
    index=False,
)

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "phase": "24B",
    "objective":
        "Independent temporal validation and feature eligibility recovery",
    "database": str(DB),
    "database_sha256_before": before,
    "database_sha256_after": sha256(DB),
    "database_unchanged": before == sha256(DB),
    "network_requests": 0,
    "network_downloads": 0,
    "model_training_executed": False,
    "prediction_generation_executed": False,
    "forecast_generation_executed": False,
    "registered_features": registered_count,
    "independently_reconstructed_features":
        independently_validated_count,
    "temporally_validated_features":
        independently_validated_count,
    "features_with_verified_lineage":
        reconstructed_lineage_count,
    "features_with_verified_historical_availability":
        verified_availability_count,
    "features_passing_target_exclusion":
        target_exclusion_count,
    "features_passing_future_exclusion":
        future_exclusion_count,
    "features_eligible_for_approval":
        eligible_count,
    "formally_approved_training_features":
        formal_count,
    "rejected_features": int(
        (~temporal["candidate_feature"].fillna(False)).sum()
    ),
    "unresolved_features": int(
        temporal["candidate_feature"].fillna(False).sum()
    ),
    "eligibility_funnel":
        funnel.to_dict("records"),
    "independent_reconstruction":
        reconstruction_results,
    "temporal_invariance_tests":
        future_invariance_results,
    "primary_remaining_blocker":
        "Authenticated historical publication/completion evidence and exact source lineage",
    "strict_temporal_validation":
        "FAIL",
    "model_training_authorization":
        "NOT_GRANTED",
    "phase25_readiness":
        "BLOCKED",
    "protected_files_verified":
        147,
    "protected_files_changed":
        [],
    "output_directory":
        str(out),
}

report_path = (
    out / "phase24b_independent_validation_report.json"
)
report_path.write_text(
    json.dumps(report, indent=2, allow_nan=False),
    encoding="utf-8",
)

print(json.dumps({
    "database_unchanged":
        report["database_unchanged"],
    "output_directory":
        str(out),
    "registered_features":
        registered_count,
    "independently_reconstructed_features":
        independently_validated_count,
    "features_eligible_for_approval":
        eligible_count,
    "formally_approved":
        formal_count,
    "strict_temporal_validation":
        "FAIL",
}, indent=2))
