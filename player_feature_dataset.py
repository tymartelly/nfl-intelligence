
import pandas as pd

from player_role_trends import (
    build_player_role_trends,
)

from player_feature_registry import (
    build_feature_registry,
    get_candidate_feature_columns,
    get_approved_pregame_columns,
    OUTCOME_COLUMNS,
)


PLAYER_DATASET_SCHEMA_VERSION = "1.0.0"

DATASET_KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

CONTEXT_COLUMNS = [
    "week",
    "season_type",
    "player_display_name",
    "model_position",
    "opponent_team",
    "game_order_timestamp",
]


def partition_player_dataset(players):
    """Separate historical research features from actuals."""

    if players.columns.duplicated().any():
        raise ValueError("Duplicate dataset columns")

    missing_keys = [
        column for column in DATASET_KEYS
        if column not in players.columns
    ]

    if missing_keys:
        raise ValueError(
            f"Missing dataset keys: {missing_keys}"
        )

    if players[DATASET_KEYS].isna().any().any():
        raise ValueError("Missing dataset identifiers")

    if players.duplicated(DATASET_KEYS).any():
        raise ValueError("Duplicate player-game records")

    registry = build_feature_registry(
        players.columns
    )

    candidates = get_candidate_feature_columns(
        registry
    )

    approved = get_approved_pregame_columns(
        registry
    )

    if approved:
        raise ValueError(
            "Unexpected approved pregame features"
        )

    if set(candidates) & OUTCOME_COLUMNS:
        raise ValueError(
            "Historical outcome leakage"
        )

    outcome_columns = sorted(OUTCOME_COLUMNS)

    missing_outcomes = [
        column for column in outcome_columns
        if column not in players.columns
    ]

    if missing_outcomes:
        raise ValueError(
            f"Missing historical outcomes: {missing_outcomes}"
        )

    # Historical research features.
    candidate_features = players[
        DATASET_KEYS + candidates
    ].copy()

    # Actual recorded outcomes, stored separately.
    historical_actuals = players[
        DATASET_KEYS + outcome_columns
    ].copy()

    # Descriptive historical context.
    player_context = players[
        DATASET_KEYS + CONTEXT_COLUMNS
    ].copy()

    # Explicit eligibility status.
    availability = players[
        DATASET_KEYS
    ].copy()

    availability["pregame_feature_eligible"] = False

    availability["model_training_eligible"] = False

    availability["availability_status"] = (
        "historical_research_only"
    )

    availability["availability_reason"] = (
        "point_in_time_lineage_not_verified"
    )

    availability["dataset_schema_version"] = (
        PLAYER_DATASET_SCHEMA_VERSION
    )

    datasets = {
        "candidate_features": candidate_features,
        "historical_actuals": historical_actuals,
        "player_context": player_context,
        "availability": availability,
        "feature_registry": registry,
    }

    for name, frame in datasets.items():

        if name == "feature_registry":
            continue

        if len(frame) != len(players):
            raise ValueError(
                f"Record count changed: {name}"
            )

        if frame.duplicated(DATASET_KEYS).any():
            raise ValueError(
                f"Duplicate records: {name}"
            )

        if not frame[DATASET_KEYS].equals(
            players[DATASET_KEYS]
        ):
            raise ValueError(
                f"Dataset key alignment failed: {name}"
            )

    return datasets


def build_partitioned_player_dataset(
    start_season=2016,
    end_season=2026,
):
    """Build partitioned historical research datasets."""

    players, diagnostics = build_player_role_trends(
        start_season=start_season,
        end_season=end_season,
    )

    datasets = partition_player_dataset(players)

    diagnostics["source_records"] = len(players)

    diagnostics["source_columns"] = len(
        players.columns
    )

    diagnostics["candidate_feature_count"] = (
        len(datasets["candidate_features"].columns)
        - len(DATASET_KEYS)
    )

    diagnostics["historical_outcome_count"] = (
        len(datasets["historical_actuals"].columns)
        - len(DATASET_KEYS)
    )

    diagnostics["approved_pregame_features"] = 0

    diagnostics["approved_training_features"] = 0

    diagnostics["dataset_schema_version"] = (
        PLAYER_DATASET_SCHEMA_VERSION
    )

    return datasets, diagnostics
