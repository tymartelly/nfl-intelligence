import pytest

from central_feature_registry import (
    build_central_registry,
)
from central_temporal_validation import (
    build_temporal_feature_catalog,
)
from dataset_temporal_validation import (
    validate_dataset_manifest,
)


EIGHT_FEATURE_IDS = [
    "player__rolling_performance__last_3_attempts_mean",
    "player__rolling_performance__last_3_completions_mean",
    "player__rolling_performance__last_3_passing_yards_mean",
    "player__rolling_performance__last_3_carries_mean",
    "player__rolling_performance__last_3_rushing_yards_mean",
    "player__rolling_performance__last_3_targets_mean",
    "player__rolling_performance__last_3_receptions_mean",
    "player__rolling_performance__last_3_receiving_yards_mean",
]


def test_minimal_eight_feature_dataset_remains_unapproved():
    registry = build_central_registry()
    temporal = build_temporal_feature_catalog(registry)

    result = validate_dataset_manifest(
        dataset_id="phase24f_minimal_eight",
        dataset_fingerprint="verified-fingerprint-placeholder",
        validation_tier="strict_point_in_time",
        feature_ids=EIGHT_FEATURE_IDS,
        record_count=65129,
        duplicate_keys=0,
        source_versions={
            "player_stats": "unverified",
        },
        cutoff_utc="60_minutes_before_kickoff",
        target_columns=["passing_yards"],
        predictor_columns=[
            "last_3_passing_yards_mean",
        ],
        registry=registry,
        temporal_catalog=temporal,
    )

    assert result.passed is False
    assert result.eligible_features == 0
    assert result.formal_approved_features == 0
    assert result.unresolved_features > 0


def test_target_predictor_overlap_is_rejected():
    registry = build_central_registry()
    temporal = build_temporal_feature_catalog(registry)

    with pytest.raises(ValueError, match="cannot overlap"):
        validate_dataset_manifest(
            dataset_id="overlap-test",
            dataset_fingerprint="fingerprint",
            feature_ids=EIGHT_FEATURE_IDS,
            record_count=65129,
            duplicate_keys=0,
            source_versions={
                "player_stats": "unverified",
            },
            cutoff_utc="60_minutes_before_kickoff",
            target_columns=["passing_yards"],
            predictor_columns=["passing_yards"],
            registry=registry,
            temporal_catalog=temporal,
        )


def test_unregistered_feature_is_not_silently_added():
    registry = build_central_registry()
    temporal = build_temporal_feature_catalog(registry)

    result = validate_dataset_manifest(
        dataset_id="manifest-tamper-test",
        dataset_fingerprint="fingerprint",
        feature_ids=[
            *EIGHT_FEATURE_IDS,
            "future__unregistered__feature",
        ],
        record_count=65129,
        duplicate_keys=0,
        source_versions={
            "player_stats": "unverified",
        },
        cutoff_utc="60_minutes_before_kickoff",
        target_columns=["passing_yards"],
        predictor_columns=[
            "last_3_passing_yards_mean",
        ],
        registry=registry,
        temporal_catalog=temporal,
    )

    assert result.passed is False
    assert any(
        reason.startswith(
            "feature_not_approved_for_chronological_research"
        )
        for reason in result.reasons
    )


def test_chronological_tier_accepts_the_eight_verified_features():
    registry = build_central_registry()
    temporal = build_temporal_feature_catalog(registry)

    result = validate_dataset_manifest(
        dataset_id="chronological_eight",
        dataset_fingerprint="verified-chronological-fingerprint",
        validation_tier="chronological_research",
        feature_ids=EIGHT_FEATURE_IDS,
        record_count=65129,
        duplicate_keys=0,
        source_versions={
            "player_stats": "historical_archive_without_point_in_time_auth",
        },
        cutoff_utc="60_minutes_before_kickoff",
        target_columns=["passing_yards"],
        predictor_columns=[
            "last_3_passing_yards_mean",
        ],
        registry=registry,
        temporal_catalog=temporal,
    )

    assert result.passed is True
    assert result.eligible_features == 8
    assert result.formal_approved_features == 8


@pytest.mark.parametrize(
    "tier",
    ["", "unknown_tier", None],
)
def test_missing_or_unknown_validation_tier_is_rejected(tier):
    with pytest.raises(ValueError):
        validate_dataset_manifest(
            dataset_id="invalid-tier",
            dataset_fingerprint="fingerprint",
            validation_tier=tier,
            feature_ids=EIGHT_FEATURE_IDS,
            record_count=65129,
            duplicate_keys=0,
            source_versions={
                "player_stats": "historical_archive",
            },
            cutoff_utc="60_minutes_before_kickoff",
            target_columns=["passing_yards"],
            predictor_columns=[
                "last_3_passing_yards_mean",
            ],
        )
