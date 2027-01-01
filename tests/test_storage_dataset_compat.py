import pytest

import player_dashboard_config as dashboard
import player_dataset_config as dataset_config
import player_model_registry as registry
import player_prediction_storage_config as storage
from player_historical_dataset import build_historical_dataset
from player_prediction_identity import build_logical_record_id
from player_prediction_outcomes import (
    SUPPORTED_TARGETS,
    build_outcome_id,
    build_synthetic_outcome,
)
from player_prediction_records import validate_distribution


def pairs(table):
    return {
        (position, target)
        for position, targets in table.items()
        for target in targets
    }


CANONICAL = pairs(registry.POSITION_TARGETS)
QUANTILES = {
    0.05: 0, 0.10: 0, 0.25: 1, 0.50: 2, 0.75: 3, 0.90: 4, 0.95: 5,
}


def test_all_configs_cover_the_same_25_pairs():
    assert len(CANONICAL) == 25
    assert pairs(dashboard.POSITION_TARGETS) == CANONICAL
    assert pairs(dataset_config.POSITION_TARGETS) == CANONICAL
    assert pairs(storage.POSITION_TARGETS) == CANONICAL
    assert storage.get_storage_policy()[
        "supported_position_target_pairs"
    ] == 25


def test_legacy_13_pair_schema_is_preserved():
    for legacy in (
        dataset_config.LEGACY_POSITION_TARGETS,
        storage.LEGACY_POSITION_TARGETS,
    ):
        assert len(pairs(legacy)) == 13
        assert pairs(legacy) <= CANONICAL
    for position in dataset_config.POSITIONS:
        default = dataset_config.get_position_targets(position)
        assert default == dataset_config.LEGACY_POSITION_TARGETS[position]
        assert set(default) <= set(
            dataset_config.get_position_targets(position, "2.0.0")
        )
    with pytest.raises(ValueError):
        dataset_config.get_position_targets("QB", "9.9.9")


def test_source_columns_resolve_for_every_target():
    for target in dataset_config.PLAYER_STATS_TARGETS:
        assert target in {t for _, t in CANONICAL}
    assert dataset_config.TARGET_SOURCE_COLUMNS == (
        dashboard.TARGET_SOURCE_COLUMNS
    )


def test_identities_unique_for_25_pairs_and_deterministic():
    ids = {}
    for position, target in CANONICAL:
        args = ("g1", "p1", position, target, "m1", "retrospective")
        record_id = build_logical_record_id(*args)
        assert record_id == build_logical_record_id(*args)
        ids[(position, target)] = record_id
    assert len(set(ids.values())) == 25


def test_unsupported_pair_rejected():
    with pytest.raises(ValueError):
        build_logical_record_id(
            "g1", "p1", "QB", "receptions", "m1", "retrospective"
        )
    with pytest.raises(ValueError):
        build_logical_record_id(
            "g1", "p1", "TE", "passing_yards", "m1", "retrospective"
        )


def test_outcome_ids_cover_all_targets():
    targets = {target for _, target in CANONICAL}
    assert SUPPORTED_TARGETS == targets
    assert len({
        build_outcome_id("synthetic_g", "synthetic_p", t, 1)
        for t in targets
    }) == len(targets)
    with pytest.raises(ValueError):
        build_synthetic_outcome(
            game_id="synthetic_g",
            player_id="synthetic_p",
            target_name="passing_attempts",
            observed_value=-1,
            observed_at_utc="2024-01-01T00:00:00+00:00",
            source_version="v1",
        )


def test_count_targets_reject_noninteger_or_missing_values():
    counts = {
        t for t, kind in (
            (target, kind)
            for targets in registry.POSITION_TARGETS.values()
            for target, kind in targets.items()
        ) if kind == "count"
    }
    for target in counts:
        validate_distribution(target, 2.0, 2, 1.0, dict(QUANTILES))
        with pytest.raises(ValueError):
            validate_distribution(
                target, 2.0, 2, 1.0, {**QUANTILES, 0.25: 1.5}
            )
        with pytest.raises(ValueError):
            validate_distribution(target, None, 2, 1.0, dict(QUANTILES))


def test_v2_dataset_outcomes_for_te_and_legacy_unchanged():
    v2 = build_historical_dataset(
        2022, "TE", target_schema_version="2.0.0"
    )
    legacy = build_historical_dataset(2022, "TE")
    expected = dataset_config.get_position_targets("TE", "2.0.0")
    assert tuple(v2["target_names"]) == expected
    assert list(v2["outcomes"].columns) == (
        list(dataset_config.DATASET_KEYS) + list(expected)
    )
    assert not v2["outcomes"].duplicated(
        list(dataset_config.DATASET_KEYS)
    ).any()
    assert v2["outcomes"]["targets"].notna().all()
    assert tuple(legacy["target_names"]) == (
        dataset_config.LEGACY_POSITION_TARGETS["TE"]
    )
    for column in dataset_config.LEGACY_POSITION_TARGETS["TE"]:
        assert v2["outcomes"][column].equals(legacy["outcomes"][column])
