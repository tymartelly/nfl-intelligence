"""Shared statistical engine safety checks."""

import inspect
import pandas as pd
import pytest

from nba.features.shared_features import (
    build_shared_features,
    CANDIDATE_COLUMNS,
)

from nba.features.feature_registry import (
    RESEARCH_CANDIDATE_FEATURES,
    STRICT_APPROVED_FEATURES,
    QUARANTINED_FEATURES,
    TRAINING_APPROVED,
    TARGETS,
)


def candidate():

    return pd.DataFrame([{
        "season": "2026-27",
        "game_id": "0022600500",
        "player_id": 1,
        "team_id": 10,
        "opponent_id": 20,
        "game_date": "2026-12-30",
        "scheduled_tipoff_utc": "2026-12-30T23:00:00Z",
        "is_home": 1,
    }])


CUTOFF = "2026-12-29T22:00:00Z"


def test_no_dynamic_execution():

    source = inspect.getsource(build_shared_features)

    assert "exec(" not in source
    assert "getsource(" not in source


def test_cutoff_required():

    with pytest.raises(ValueError):

        build_shared_features(None, candidate())


def test_timezone_required():

    with pytest.raises(ValueError):

        build_shared_features(
            None,
            candidate(),
            as_of="2026-12-29",
        )


def test_previous_season_rejected():

    frame = candidate()
    frame["season"] = "2025-26"

    with pytest.raises(ValueError):

        build_shared_features(None, frame, CUTOFF)


def test_started_game_rejected():

    with pytest.raises(ValueError):

        build_shared_features(
            None,
            candidate(),
            "2026-12-31T00:00:00Z",
        )


def test_duplicate_candidates_rejected():

    frame = pd.concat([candidate(), candidate()])

    with pytest.raises(ValueError):

        build_shared_features(None, frame, CUTOFF)


def test_missing_identity_rejected():

    frame = candidate()
    frame["player_id"] = None

    with pytest.raises(ValueError):

        build_shared_features(None, frame, CUTOFF)


def test_missing_columns_rejected():

    frame = candidate().drop(columns=["team_id"])

    with pytest.raises(ValueError):

        build_shared_features(None, frame, CUTOFF)


def test_empty_candidates_rejected():

    frame = pd.DataFrame(columns=CANDIDATE_COLUMNS)

    with pytest.raises(ValueError):

        build_shared_features(None, frame, CUTOFF)


def test_no_direct_target_features():

    assert not set(TARGETS).intersection(
        RESEARCH_CANDIDATE_FEATURES
    )


def test_no_quarantined_features():

    assert not set(QUARANTINED_FEATURES).intersection(
        RESEARCH_CANDIDATE_FEATURES
    )


def test_training_gate_remains_closed():

    assert STRICT_APPROVED_FEATURES == ()
    assert TRAINING_APPROVED is False
