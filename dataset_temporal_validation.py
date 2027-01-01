"""Dataset-specific temporal validation for player research datasets."""

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd

from central_feature_registry import (
    build_central_registry,
)
from central_temporal_validation import (
    build_temporal_feature_catalog,
)
from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH,
    STRICT_POINT_IN_TIME,
    CHRONOLOGICAL_RESEARCH_FEATURE_IDS,
    normalize_validation_tier,
)


VERSION = "1.0.0"


@dataclass(frozen=True)
class DatasetValidationResult:
    dataset_id: str
    dataset_fingerprint: str
    feature_count: int
    record_count: int
    duplicate_keys: int
    unresolved_features: int
    rejected_features: int
    eligible_features: int
    formal_approved_features: int
    passed: bool
    reasons: tuple


def validate_dataset_manifest(
    *,
    dataset_id,
    dataset_fingerprint,
    validation_tier=CHRONOLOGICAL_RESEARCH,
    feature_ids,
    record_count,
    duplicate_keys,
    source_versions,
    cutoff_utc,
    target_columns,
    predictor_columns,
    registry=None,
    temporal_catalog=None,
):
    validation_tier = normalize_validation_tier(
        validation_tier
    )
    if not isinstance(dataset_id, str) or not dataset_id.strip():
        raise ValueError("Dataset identifier is required")

    if not isinstance(dataset_fingerprint, str) or not dataset_fingerprint.strip():
        raise ValueError("Dataset fingerprint is required")

    feature_ids = list(dict.fromkeys(feature_ids))
    if not feature_ids:
        raise ValueError("Dataset feature manifest cannot be empty")

    if record_count < 1:
        raise ValueError("Dataset record count must be positive")

    if duplicate_keys != 0:
        raise ValueError("Duplicate player-game keys are prohibited")

    if not source_versions:
        raise ValueError("Source versions are required")

    if not cutoff_utc:
        raise ValueError("Prediction cutoff policy is required")

    overlap = set(target_columns).intersection(
        set(predictor_columns)
    )
    if overlap:
        raise ValueError(
            "Predictor and target columns cannot overlap: "
            + repr(sorted(overlap))
        )

    if validation_tier == CHRONOLOGICAL_RESEARCH:
        allowed = set(
            CHRONOLOGICAL_RESEARCH_FEATURE_IDS
        )
        unauthorized = sorted(
            set(feature_ids) - allowed
        )
        if unauthorized:
            return DatasetValidationResult(
                dataset_id=dataset_id,
                dataset_fingerprint=dataset_fingerprint,
                feature_count=len(feature_ids),
                record_count=record_count,
                duplicate_keys=duplicate_keys,
                unresolved_features=len(feature_ids),
                rejected_features=len(unauthorized),
                eligible_features=0,
                formal_approved_features=0,
                passed=False,
                reasons=tuple(
                    "feature_not_approved_for_chronological_research:"
                    + feature_id
                    for feature_id in unauthorized
                ),
            )

    if registry is None:
        registry = build_central_registry()

    if temporal_catalog is None:
        temporal_catalog = build_temporal_feature_catalog(registry)

    registry_ids = set(
        registry["central_feature_id"].tolist()
    )
    temporal = temporal_catalog.set_index(
        "central_feature_id",
        drop=False,
    )

    if validation_tier == CHRONOLOGICAL_RESEARCH:
        chrono_reasons = []
        unresolved = 0
        rejected = 0

        for feature_id in feature_ids:
            if feature_id not in registry_ids:
                unresolved += 1
                chrono_reasons.append(
                    "missing_registered_feature:" + feature_id
                )
                continue

            row = registry.loc[
                registry["central_feature_id"].eq(feature_id)
            ].iloc[0]

            if not bool(row["candidate_feature"]):
                rejected += 1
                chrono_reasons.append(
                    "non_candidate:" + feature_id
                )
                continue

            if not bool(row["physical_column_resolved"]):
                unresolved += 1
                chrono_reasons.append(
                    "physical_source_unresolved:" + feature_id
                )
                continue

            missing_keys = str(
                row["missing_source_join_keys"] or ""
            ).strip()
            if missing_keys:
                unresolved += 1
                chrono_reasons.append(
                    "missing_join_keys:" + feature_id
                )
                continue

            temporal_row = temporal.loc[feature_id]
            if not bool(
                temporal_row["chronological_research_eligible"]
            ):
                unresolved += 1
                chrono_reasons.append(
                    "chronological_validation_failed:"
                    + feature_id
                )

        eligible = (
            len(feature_ids)
            - unresolved
            - rejected
        )
        eligible = max(eligible, 0)

        return DatasetValidationResult(
            dataset_id=dataset_id,
            dataset_fingerprint=dataset_fingerprint,
            feature_count=len(feature_ids),
            record_count=record_count,
            duplicate_keys=duplicate_keys,
            unresolved_features=unresolved,
            rejected_features=rejected,
            eligible_features=eligible,
            formal_approved_features=(
                eligible if eligible == len(feature_ids) else 0
            ),
            passed=(
                unresolved == 0
                and rejected == 0
                and eligible == len(feature_ids)
            ),
            reasons=tuple(
                dict.fromkeys(chrono_reasons)
            ),
        )

    reasons = []
    missing = sorted(set(feature_ids) - registry_ids)
    if missing:
        reasons.append(
            "missing_registered_features:"
            + ",".join(missing[:20])
        )

    unresolved = 0
    rejected = 0

    for feature_id in feature_ids:
        if feature_id not in registry_ids:
            unresolved += 1
            continue

        row = registry.loc[
            registry["central_feature_id"].eq(feature_id)
        ].iloc[0]

        if not bool(row["candidate_feature"]):
            rejected += 1
            reasons.append(
                "non_candidate:" + feature_id
            )
            continue

        if not bool(row["physical_column_resolved"]):
            unresolved += 1
            reasons.append(
                "physical_source_unresolved:" + feature_id
            )
            continue

        missing_keys = str(
            row["missing_source_join_keys"] or ""
        ).strip()
        if missing_keys:
            unresolved += 1
            reasons.append(
                "missing_join_keys:" + feature_id
            )
            continue

        temporal_row = temporal.loc[feature_id]

        if not bool(
            temporal_row["lagged_source_indicated"]
        ):
            unresolved += 1
            reasons.append(
                "current_game_exclusion_unverified:"
                + feature_id
            )

        if not bool(
            temporal_row["lineage_verified"]
        ):
            unresolved += 1
            reasons.append(
                "observation_lineage_unverified:"
                + feature_id
            )

        if not bool(
            temporal_row["source_completion_verified"]
        ):
            unresolved += 1
            reasons.append(
                "source_completion_unverified:"
                + feature_id
            )

        if not bool(
            temporal_row["source_publication_verified"]
        ):
            unresolved += 1
            reasons.append(
                "source_publication_unverified:"
                + feature_id
            )

    eligible = len(feature_ids) - unresolved - rejected
    eligible = max(eligible, 0)

    return DatasetValidationResult(
        dataset_id=dataset_id,
        dataset_fingerprint=dataset_fingerprint,
        feature_count=len(feature_ids),
        record_count=record_count,
        duplicate_keys=duplicate_keys,
        unresolved_features=unresolved,
        rejected_features=rejected,
        eligible_features=eligible,
        formal_approved_features=0,
        passed=(
            unresolved == 0
            and rejected == 0
            and eligible == len(feature_ids)
        ),
        reasons=tuple(dict.fromkeys(reasons)),
    )
