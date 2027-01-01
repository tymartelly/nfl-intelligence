from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket
import gc
import duckdb
import pandas as pd

SEASON = 2026

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

previous = json.loads(
    Path("pre_phase18_consolidated_rebuild.json")
    .read_text(encoding="utf-8-sig")
)

for flag in (
    "integrated_candidate_validated",
    "source_manifests_refreshed",
    "central_fingerprint_refreshed",
    "live_database_unchanged",
):
    assert previous[flag], flag

assert not previous["candidate_activated"]

CANDIDATE = Path(
    previous["candidate_path"]
).resolve()

BACKUP = Path(
    previous["backup_path"]
).resolve()

OUTPUT = Path(
    "research_datasets/2026_expanded"
) / datetime.now(timezone.utc).strftime(
    "%Y%m%d_%H%M%S_%f"
)

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

before = sha(DB)
candidate_before = sha(CANDIDATE)

assert before == previous["live_database_sha256"]
assert candidate_before == previous["candidate_sha256"]
assert sha(BACKUP) == before

for path in (DB, CANDIDATE):
    assert not Path(str(path) + ".wal").exists()

OUTPUT.mkdir(
    parents=True,
    exist_ok=False,
)

print("=" * 75)
print("2026 EXPANDED POSITION RESEARCH DATASETS")
print("=" * 75)
print("Live database protection: PASS")
print("Integrated candidate protection: PASS")
print("Source manifests: RECONCILED")

connect = duckdb.connect

original_socket = socket.socket.connect
original_socket_ex = socket.socket.connect_ex
original_dns = socket.getaddrinfo

blocked = []
connections = []

def deny(*args, **kwargs):
    blocked.append("network")
    raise RuntimeError(
        "External network disabled"
    )

def guarded_connect(
    database=":memory:",
    *args,
    **kwargs,
):

    if str(database) == ":memory:":
        return connect(database, *args, **kwargs)

    path = Path(database).resolve()

    assert path in (
        DB,
        CANDIDATE,
    ), path

    assert kwargs.get("read_only") is True

    connections.append(str(path))

    return connect(
        str(CANDIDATE),
        *args,
        **kwargs,
    )

duckdb.connect = guarded_connect
socket.socket.connect = deny
socket.socket.connect_ex = deny
socket.getaddrinfo = deny

POSITIONS = (
    "QB",
    "RB",
    "WR",
    "TE",
)

EXPECTED_BLOCKS = {
    "player",
    "participation",
    "defense",
    "environment",
    "defense_coverage",
    "defense_front",
    "defense_explosive",
    "defense_situational",
}

TARGETS = {
    "QB": [
        "passing_yards",
        "passing_tds",
        "rushing_yards",
    ],
    "RB": [
        "rushing_yards",
        "receiving_yards",
        "receptions",
        "rushing_tds",
    ],
    "WR": [
        "receiving_yards",
        "receptions",
        "receiving_tds",
    ],
    "TE": [
        "receiving_yards",
        "receptions",
        "receiving_tds",
    ],
}

summaries = {}
exports = {}
all_contexts = []
game_partitions = {}

def export(frame, directory, name):

    path = directory / (
        name + ".csv"
    )

    frame.to_csv(
        path,
        index=False,
        encoding="utf-8",
    )

    exports[str(path)] = {
        "records": len(frame),
        "columns": len(frame.columns),
        "sha256": sha(path),
        "size_bytes": path.stat().st_size,
    }

    print(
        "Exported:", name,
        "| rows:", len(frame),
        "| columns:", len(frame.columns),
    )

def partition(week):

    week = int(week)

    if 1 <= week <= 4:
        return "initial_history"

    if 5 <= week <= 9:
        return "development"

    if 10 <= week <= 12:
        return "validation"

    if 13 <= week <= 14:
        return "reserved_evaluation"

    raise ValueError(
        f"Unexpected week: {week}"
    )

try:

    from central_position_dataset import (
        build_position_dataset,
        validate_position_dataset,
    )

    from central_feature_registry import (
        build_central_registry,
    )

    from central_matchup_spine import KEYS

    KEYS = list(KEYS)

    print("\n1. LOADING CENTRAL FEATURE REGISTRY")

    registry = build_central_registry()

    assert len(registry) == 7296

    assert not registry[
        "central_feature_id"
    ].duplicated().any()

    print("Central registry:", len(registry))
    print("Identity keys:", KEYS)

    print("\n2. BUILDING POSITION DATASETS")

    for position in POSITIONS:

        print("\n" + "=" * 75)
        print("POSITION:", position)
        print("=" * 75)

        directory = OUTPUT / position.lower()

        directory.mkdir(
            exist_ok=False,
        )

        dataset = build_position_dataset(
            SEASON,
            position,
            include_quarantined=True,
            include_defensive_categories=True,
            registry=registry,
        )

        validation = (
            validate_position_dataset(
                dataset
            )
        )

        assert dataset["research_only"]
        assert not dataset["training_authorized"]

        context = dataset[
            "context"
        ].copy()

        position_registry = dataset[
            "registry"
        ].copy()

        availability = dataset[
            "availability"
        ].copy()

        outcomes = dataset[
            "outcomes"
        ].copy()

        blocks = dataset[
            "feature_blocks"
        ]

        assert set(blocks) == EXPECTED_BLOCKS

        assert context["season"].eq(
            SEASON
        ).all()

        assert context["model_position"].eq(
            position
        ).all()

        assert not context[
            KEYS
        ].isna().any().any()

        assert not context.duplicated(
            KEYS
        ).any()

        assert context[
            "matchup_identity_valid"
        ].all()

        reference_keys = set(
            context[KEYS].itertuples(
                index=False,
                name=None,
            )
        )

        kickoff = pd.to_datetime(
            context["reference_kickoff_utc"],
            utc=True,
            errors="raise",
        )

        cutoff = pd.to_datetime(
            context["reference_cutoff_utc"],
            utc=True,
            errors="raise",
        )

        assert kickoff.notna().all()
        assert cutoff.notna().all()

        assert (
            kickoff - cutoff
        ).eq(
            pd.Timedelta(minutes=60)
        ).all()

        context["research_partition"] = (
            context["week"].map(partition)
        )

        for game_id, group in context.groupby(
            "game_id"
        ):

            partitions = group[
                "research_partition"
            ].unique()

            assert len(partitions) == 1

            current = str(partitions[0])

            if game_id in game_partitions:

                assert game_partitions[
                    game_id
                ] == current

            game_partitions[game_id] = current

        context["research_only"] = True
        context["approved_for_training"] = False
        context["approved_for_prediction"] = False

        context[
            "historical_publication_verified"
        ] = False

        context[
            "historical_completion_verified"
        ] = False

        print("Identity validation: PASS")
        print("Reference cutoff validation: PASS")
        print("Chronological partitioning: PASS")

        coverage = []
        registered = set()

        for name, block in blocks.items():

            print("\nFeature block:", name)

            assert not block.duplicated(
                KEYS
            ).any()

            assert set(
                block[KEYS].itertuples(
                    index=False,
                    name=None,
                )
            ) == reference_keys

            feature_ids = [
                column
                for column in block.columns
                if column not in KEYS
            ]

            expected_ids = set(
                position_registry.loc[
                    position_registry[
                        "feature_block"
                    ].eq(name),
                    "central_feature_id",
                ]
            )

            assert set(
                feature_ids
            ) == expected_ids

            assert not (
                registered & expected_ids
            )

            registered.update(
                expected_ids
            )

            assert not (
                set(dataset["outcome_names"])
                & set(feature_ids)
            )

            nonmissing = block[
                feature_ids
            ].notna().sum()

            for feature_id in feature_ids:

                count = int(
                    nonmissing[feature_id]
                )

                coverage.append({
                    "position": position,
                    "feature_block": name,
                    "central_feature_id":
                        feature_id,
                    "total_records": len(block),
                    "nonmissing_records": count,
                    "missing_records":
                        len(block) - count,
                    "coverage_pct":
                        round(
                            100 * count / len(block),
                            4,
                        ),
                    "research_only": True,
                    "approved_for_training": False,
                    "approved_for_prediction": False,
                })

            export(
                block,
                directory,
                "features_" + name,
            )

            print(
                "Registered features:",
                len(feature_ids),
            )

            print(
                "Features with observed values:",
                int((nonmissing > 0).sum()),
            )

            print(
                "Entirely missing features:",
                int((nonmissing == 0).sum()),
            )

        assert registered == set(
            position_registry[
                "central_feature_id"
            ]
        )

        coverage_frame = pd.DataFrame(
            coverage
        )

        target_columns = TARGETS[position]

        missing_targets = (
            set(target_columns)
            - set(outcomes.columns)
        )

        assert not missing_targets, (
            position,
            missing_targets,
            list(outcomes.columns),
        )

        labels = outcomes[
            KEYS + target_columns
        ].copy()

        assert not labels.duplicated(
            KEYS
        ).any()

        assert set(
            labels[KEYS].itertuples(
                index=False,
                name=None,
            )
        ) == reference_keys

        labels = labels.rename(
            columns={
                name: "label_" + name
                for name in target_columns
            }
        )

        labels = context[
            KEYS + [
                "week",
                "research_partition",
            ]
        ].merge(
            labels,
            on=KEYS,
            how="left",
            validate="one_to_one",
        )

        label_coverage = {}

        for target in target_columns:

            column = "label_" + target

            label_coverage[target] = {
                "nonmissing": int(
                    labels[column].notna().sum()
                ),
                "missing": int(
                    labels[column].isna().sum()
                ),
            }

        export(
            context,
            directory,
            "context",
        )

        export(
            availability,
            directory,
            "availability",
        )

        export(
            labels,
            directory,
            "labels",
        )

        export(
            position_registry,
            directory,
            "feature_registry",
        )

        export(
            coverage_frame,
            directory,
            "feature_coverage",
        )

        all_contexts.append(
            context[
                KEYS + [
                    "model_position",
                    "week",
                    "research_partition",
                ]
            ].copy()
        )

        summaries[position] = {
            "records": len(context),
            "games": int(
                context["game_id"].nunique()
            ),
            "players": int(
                context["player_id"].nunique()
            ),
            "feature_blocks": len(blocks),
            "registered_features":
                len(position_registry),
            "features_with_observed_values":
                int(
                    coverage_frame[
                        "nonmissing_records"
                    ].gt(0).sum()
                ),
            "entirely_missing_features":
                int(
                    coverage_frame[
                        "nonmissing_records"
                    ].eq(0).sum()
                ),
            "targets": target_columns,
            "target_coverage": label_coverage,
            "partition_counts":
                context[
                    "research_partition"
                ].value_counts().to_dict(),
            "recovered_game_records":
                int(
                    context["game_id"].eq(
                        "2026_14_PIT_JAX"
                    ).sum()
                ),
            "structural_validation":
                validation,
            "research_only": True,
            "training_authorized": False,
            "prediction_authorized": False,
        }

        print("\nPosition summary:")

        print(
            json.dumps(
                summaries[position],
                indent=2,
                default=str,
            )
        )

        del dataset
        del blocks
        del context
        del position_registry
        del availability
        del outcomes
        del labels
        del coverage_frame

        gc.collect()

    print("\n3. CONSOLIDATED IDENTITY VALIDATION")

    combined = pd.concat(
        all_contexts,
        ignore_index=True,
    )

    assert len(combined) == 4725

    assert combined[
        "game_id"
    ].nunique() == 208

    assert not combined.duplicated(
        KEYS
    ).any()

    recovered = int(
        combined["game_id"].eq(
            "2026_14_PIT_JAX"
        ).sum()
    )

    assert recovered == 23

    assert len(game_partitions) == 208

    with connect(
        str(CANDIDATE),
        read_only=True,
    ) as c:

        names = ", ".join(
            '"' + key.replace('"', '""') + '"'
            for key in KEYS
        )

        database_keys = set(
            c.execute(f"""
                SELECT {names}
                FROM central_feature_context
                WHERE season = 2026
            """).fetchall()
        )

    combined_keys = set(
        combined[KEYS].itertuples(
            index=False,
            name=None,
        )
    )

    assert combined_keys == database_keys

    assert sum(
        len(targets)
        for targets in TARGETS.values()
    ) == 13

    print("Central identity alignment: PASS")
    print("Player-game records:", len(combined))
    print("Completed games:", len(game_partitions))
    print("Recovered player records:", recovered)
    print("Cross-position duplicate keys: 0")
    print("Game partition overlap: 0")

finally:

    duckdb.connect = connect
    socket.socket.connect = original_socket
    socket.socket.connect_ex = original_socket_ex
    socket.getaddrinfo = original_dns

assert sha(DB) == before
assert sha(CANDIDATE) == candidate_before
assert sha(BACKUP) == before

assert not blocked

for path in (DB, CANDIDATE):
    assert not Path(
        str(path) + ".wal"
    ).exists()

for filename, metadata in exports.items():

    assert sha(
        Path(filename)
    ) == metadata["sha256"]

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": SEASON,
    "output_directory": str(OUTPUT.resolve()),
    "candidate_path": str(CANDIDATE),
    "candidate_sha256": candidate_before,
    "live_database_sha256": before,
    "positions": summaries,
    "exports": exports,
    "exported_files": len(exports),
    "player_records": len(combined),
    "completed_games": len(game_partitions),
    "recovered_player_records": recovered,
    "prediction_targets": 13,
    "feature_blocks_per_position": 8,
    "partition_counts": combined[
        "research_partition"
    ].value_counts().to_dict(),
    "game_partition_overlap": 0,
    "central_identity_alignment": True,
    "structural_validation_passed": True,
    "expanded_research_datasets_built": True,
    "feature_level_temporal_audit_completed": False,
    "strict_temporal_validation_passed": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "approved_training_features": 0,
    "research_only": True,
    "training_authorized": False,
    "prediction_authorized": False,
    "model_training_executed": False,
    "forecast_generation_executed": False,
    "candidate_activated": False,
    "candidate_unchanged": True,
    "live_database_unchanged": True,
    "read_only_connections": len(connections),
    "blocked_network_calls": len(blocked),
}

Path(
    "pre_phase18_expanded_datasets.json"
).write_text(
    json.dumps(
        report,
        indent=2,
        default=str,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("EXPANDED 2026 RESEARCH DATASETS: PASS")
print("=" * 75)
print("Positions:", len(summaries))
print("Player records:", len(combined))
print("Completed games:", len(game_partitions))
print("Prediction targets: 13")
print("Feature blocks per position: 8")
print("Exported files:", len(exports))
print("Recovered player records:", recovered)
print("Central identity alignment: PASS")
print("Game partition overlap: 0")
print("Candidate unchanged: True")
print("Live database unchanged: True")
print("Approved training features: 0")
print("Training executed: False")
print("Forecast generation: False")
print("Output directory:", OUTPUT)
print("Report: pre_phase18_expanded_datasets.json")
