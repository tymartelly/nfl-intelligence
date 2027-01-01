from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pandas as pd
import numpy as np

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

previous = json.loads(
    Path("pre_phase18_expanded_datasets.json")
    .read_text(encoding="utf-8-sig")
)

audit = json.loads(
    Path("pre_phase18_feature_temporal_audit.json")
    .read_text(encoding="utf-8-sig")
)

assert previous["expanded_research_datasets_built"]
assert audit["feature_metadata_audit_completed"]
assert not audit["training_authorized"]

CANDIDATE = Path(
    previous["candidate_path"]
)

SOURCE = Path(
    previous["output_directory"]
)

OUTPUT = SOURCE / "independent_reconstruction_corrected_20261217_191018_351234"

OUTPUT.mkdir(
    parents=True,
    exist_ok=False,
)

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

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

WINDOWS = (3, 5, 8)

def sha(path):

    with Path(path).open("rb") as f:

        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

before = sha(DB)
candidate_before = sha(CANDIDATE)

assert before == previous[
    "live_database_sha256"
]

assert candidate_before == previous[
    "candidate_sha256"
]

assert sha(audit["audit_file"]) == audit[
    "audit_file_sha256"
]

for path in (DB, CANDIDATE):

    assert not Path(
        str(path) + ".wal"
    ).exists()

print("=" * 75)
print("2026 INDEPENDENT HISTORICAL RECONSTRUCTION")
print("=" * 75)

print("\n1. VERIFYING ORIGINAL EXPORTS")

for filename, metadata in previous[
    "exports"
].items():

    assert sha(filename) == metadata[
        "sha256"
    ]

print("Original exports verified: 52")

print("\n2. RESOLVING TEMPORAL CATALOG GAPS")

metadata = pd.read_csv(
    audit["audit_file"],
    low_memory=False,
)

unmatched = metadata.loc[
    metadata["temporal_catalog_match"]
    .eq("left_only")
].copy()

assert len(unmatched) == 5952

gap_summary = (
    unmatched.groupby(
        [
            "audit_position",
            "feature_block",
        ],
        dropna=False,
    )
    .size()
    .reset_index(
        name="unmatched_features"
    )
)

print(
    gap_summary.to_string(
        index=False
    )
)

gap_summary.to_csv(
    OUTPUT / "temporal_catalog_gaps.csv",
    index=False,
)

expected_gaps = {
    "defense_explosive": 192,
    "defense_situational": 1296,
}

for position in TARGETS:

    actual = (
        gap_summary.loc[
            gap_summary["audit_position"]
            .eq(position)
        ]
        .set_index("feature_block")[
            "unmatched_features"
        ]
        .to_dict()
    )

    assert actual == expected_gaps, (
        position,
        actual,
    )

print("Unmatched feature families: CONFIRMED")
print("Explosive defense: 192 per position")
print("Situational defense: 1296 per position")
print("Unmatched features remain quarantined")

print("\n3. INDEPENDENT FEATURE RECONSTRUCTION")

summaries = {}
exports = {}
combined_context = []

for position, targets in TARGETS.items():

    print("\n" + "=" * 75)
    print("POSITION:", position)
    print("=" * 75)

    directory = SOURCE / position.lower()

    context = pd.read_csv(
        directory / "context.csv",
        dtype={"player_id": str},
        low_memory=False,
    )

    labels = pd.read_csv(
        directory / "labels.csv",
        dtype={"player_id": str},
        low_memory=False,
    )

    label_columns = [
        "label_" + target
        for target in targets
    ]

    context_columns = KEYS + [
        "model_position",
        "week",
        "reference_kickoff_utc",
        "reference_cutoff_utc",
        "research_partition",
    ]

    frame = context[
        context_columns
    ].merge(
        labels[KEYS + label_columns],
        on=KEYS,
        how="inner",
        validate="one_to_one",
    )

    assert len(frame) == len(context)
    assert not frame.duplicated(KEYS).any()
    assert not frame[label_columns].isna().any().any()

    frame["reference_kickoff_utc"] = (
        pd.to_datetime(
            frame["reference_kickoff_utc"],
            utc=True,
            errors="raise",
        )
    )

    frame["reference_cutoff_utc"] = (
        pd.to_datetime(
            frame["reference_cutoff_utc"],
            utc=True,
            errors="raise",
        )
    )

    assert (
        frame["reference_kickoff_utc"]
        - frame["reference_cutoff_utc"]
    ).eq(
        pd.Timedelta(minutes=60)
    ).all()

    frame = frame.sort_values([
        "season",
        "player_id",
        "model_position",
        "reference_kickoff_utc",
        "game_id",
    ]).reset_index(drop=True)

    features = frame[
        context_columns
    ].copy()

    group_keys = [
        "season",
        "player_id",
        "model_position",
    ]

    grouped = frame.groupby(
        group_keys,
        sort=False,
    )

    features["prior_appearance_count"] = (
        grouped.cumcount()
    )

    feature_names = [
        "prior_appearance_count"
    ]

    for target in targets:

        label = "label_" + target

        frame[label] = pd.to_numeric(
            frame[label],
            errors="raise",
        )

        assert np.isfinite(
            frame[label].to_numpy(
                dtype=float
            )
        ).all()

        for window in WINDOWS:

            mean_name = (
                f"{target}_prior_{window}_mean"
            )

            std_name = (
                f"{target}_prior_{window}_std"
            )

            features[mean_name] = (
                grouped[label].transform(
                    lambda s: s.shift(1)
                    .rolling(
                        window,
                        min_periods=1,
                    )
                    .mean()
                )
            )

            features[std_name] = (
                grouped[label].transform(
                    lambda s: s.shift(1)
                    .rolling(
                        window,
                        min_periods=2,
                    )
                    .apply(lambda values: float(np.std(values[~np.isnan(values)], ddof=1)), raw=True)
                )
            )

            feature_names.extend([
                mean_name,
                std_name,
            ])

        season_name = (
            f"{target}_prior_season_mean"
        )

        features[season_name] = (
            grouped[label].transform(
                lambda s: s.shift(1)
                .expanding(
                    min_periods=1
                )
                .mean()
            )
        )

        feature_names.append(
            season_name
        )

    print(
        "Reconstructed features:",
        len(feature_names),
    )

    print("\nIndependent row-level verification")

    comparisons = 0
    chronology_checks = 0

    def check(actual, expected):

        global comparisons

        if pd.isna(expected):

            assert pd.isna(actual), (
                actual,
                expected,
            )

        else:

            assert np.isclose(
                float(actual),
                float(expected),
                rtol=1e-9,
                atol=1e-9,
            ), (
                actual,
                expected,
            )

        comparisons += 1

    for _, group in grouped:

        indices = group.index.to_list()

        times = group[
            "reference_kickoff_utc"
        ]

        assert not times.duplicated().any()

        for offset, index in enumerate(indices):

            history = group.iloc[:offset]

            cutoff = frame.at[
                index,
                "reference_cutoff_utc",
            ]

            if len(history):

                assert history[
                    "reference_kickoff_utc"
                ].lt(cutoff).all()

                chronology_checks += len(
                    history
                )

            check(
                features.at[
                    index,
                    "prior_appearance_count",
                ],
                len(history),
            )

            for target in targets:

                values = history[
                    "label_" + target
                ].to_numpy(dtype=float)

                for window in WINDOWS:

                    recent = values[-window:]

                    expected_mean = (
                        float(np.mean(recent))
                        if len(recent)
                        else np.nan
                    )

                    expected_std = (
                        float(
                            np.std(
                                recent,
                                ddof=1,
                            )
                        )
                        if len(recent) >= 2
                        else np.nan
                    )

                    check(
                        features.at[
                            index,
                            f"{target}_prior_{window}_mean",
                        ],
                        expected_mean,
                    )

                    check(
                        features.at[
                            index,
                            f"{target}_prior_{window}_std",
                        ],
                        expected_std,
                    )

                expected_season = (
                    float(np.mean(values))
                    if len(values)
                    else np.nan
                )

                check(
                    features.at[
                        index,
                        f"{target}_prior_season_mean",
                    ],
                    expected_season,
                )

    first = features[
        "prior_appearance_count"
    ].eq(0)

    subsequent = ~first

    statistical_features = [
        name for name in feature_names
        if name != "prior_appearance_count"
    ]

    assert features.loc[
        first,
        statistical_features,
    ].isna().all().all()

    mean_features = [
        name for name in feature_names
        if name.endswith("_mean")
    ]

    assert not features.loc[
        subsequent,
        mean_features,
    ].isna().any().any()

    assert not np.isinf(
        features[feature_names]
        .to_numpy(dtype=float)
    ).any()

    assert not (
        set(label_columns)
        & set(features.columns)
    )

    features["research_only"] = True

    features[
        "current_game_excluded"
    ] = True

    features[
        "prior_kickoff_before_cutoff_verified"
    ] = True

    features[
        "historical_completion_verified"
    ] = False

    features[
        "historical_publication_verified"
    ] = False

    features[
        "approved_for_training"
    ] = False

    features[
        "approved_for_prediction"
    ] = False

    output_features = OUTPUT / (
        position.lower()
        + "_independent_features.csv"
    )

    output_labels = OUTPUT / (
        position.lower()
        + "_independent_labels.csv"
    )

    features.to_csv(
        output_features,
        index=False,
    )

    frame[
        KEYS + [
            "week",
            "research_partition",
        ] + label_columns
    ].to_csv(
        output_labels,
        index=False,
    )

    for path in (
        output_features,
        output_labels,
    ):

        exports[str(path)] = {
            "sha256": sha(path),
            "records": len(frame),
            "size_bytes": path.stat().st_size,
        }

    combined_context.append(
        features[
            KEYS + [
                "research_partition",
            ]
        ].copy()
    )

    summaries[position] = {
        "records": len(frame),
        "features": len(feature_names),
        "feature_names": feature_names,
        "first_appearances": int(first.sum()),
        "subsequent_appearances": int(
            subsequent.sum()
        ),
        "independent_comparisons": comparisons,
        "prior_game_chronology_checks":
            chronology_checks,
        "comparison_mismatches": 0,
        "current_game_excluded": True,
        "historical_completion_verified": False,
        "historical_publication_verified": False,
        "training_authorized": False,
    }

    print("Records:", len(frame))
    print("First appearances:", int(first.sum()))
    print("Independent comparisons:", comparisons)
    print("Chronology checks:", chronology_checks)
    print("Comparison mismatches: 0")
    print("Current-game exclusion: PASS")
    print("Outcome isolation: PASS")

print("\n4. CONSOLIDATED RECONSTRUCTION VALIDATION")

combined = pd.concat(
    combined_context,
    ignore_index=True,
)

assert len(combined) == 4725

assert combined[
    "game_id"
].nunique() == 208

assert not combined.duplicated(
    KEYS
).any()

assert combined.groupby(
    "game_id"
)["research_partition"].nunique().eq(1).all()

assert len(exports) == 8

assert sha(DB) == before
assert sha(CANDIDATE) == candidate_before

for path in (DB, CANDIDATE):

    assert not Path(
        str(path) + ".wal"
    ).exists()

for filename, info in previous[
    "exports"
].items():

    assert sha(filename) == info["sha256"]

total_comparisons = sum(
    item["independent_comparisons"]
    for item in summaries.values()
)

total_features = sum(
    item["features"]
    for item in summaries.values()
)

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "positions": summaries,
    "output_directory": str(OUTPUT.resolve()),
    "exports": exports,
    "player_records": len(combined),
    "completed_games": 208,
    "position_specific_features": total_features,
    "independent_comparisons": total_comparisons,
    "comparison_mismatches": 0,
    "unmatched_temporal_features": len(unmatched),
    "unmatched_feature_families_confirmed": True,
    "unmatched_features_quarantined": True,
    "independent_lag_reconstruction_completed": True,
    "reconstructed_subset_current_game_excluded": True,
    "expanded_feature_equivalence_verified": False,
    "full_feature_level_temporal_audit_completed": False,
    "strict_temporal_validation_passed": False,
    "historical_completion_verified": False,
    "historical_publication_verified": False,
    "approved_training_features": 0,
    "training_authorized": False,
    "prediction_authorized": False,
    "model_training_executed": False,
    "forecast_generation_executed": False,
    "candidate_activated": False,
    "candidate_unchanged": True,
    "live_database_unchanged": True,
    "original_exports_unchanged": True,
}

Path(
    "pre_phase18_independent_reconstruction.json"
).write_text(
    json.dumps(
        report,
        indent=2,
        default=str,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("INDEPENDENT HISTORICAL RECONSTRUCTION: PASS")
print("=" * 75)
print("Positions:", len(summaries))
print("Player records:", len(combined))
print("Completed games: 208")
print("Position-specific features:", total_features)
print("Independent comparisons:", total_comparisons)
print("Comparison mismatches: 0")
print("Unmatched temporal features: 5952")
print("Current-game exclusion: PASS")
print("Exported baseline files:", len(exports))
print("Original exports unchanged: True")
print("Live database unchanged: True")
print("Candidate unchanged: True")
print("Approved training features: 0")
print("Training executed: False")
print("Report: pre_phase18_independent_reconstruction.json")
