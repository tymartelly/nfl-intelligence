"""Phase 5 participation feature registry."""

import pandas as pd

from player_participation_dataset import KEYS

VERSION = "1.0.0"

TABLE_MAP = {
    "snap_history": "participation_snap_history",
    "depth_roles": "participation_depth_roles",
    "injury_reports": "participation_injury_reports",
    "play_participation": "participation_play_actuals",
    "advanced_context": "participation_advanced_actuals",
    "lagged_features": "participation_lagged_features",
}

METADATA_COLUMNS = {
    "research_only",
    "publication_time_verified",
    "pregame_feature_eligible",
    "model_training_eligible",
}


def classify_feature(family, column):

    if (
        column.endswith("_schema_version")
        or column.endswith("_data_type")
        or column.endswith("_source")
        or column.endswith("_research_only")
        or column.endswith("_cutoff_utc")
    ):
        return "metadata"

    if family in (
        "snap_history",
        "lagged_features",
    ):
        return "lagged_research_candidate"

    if family in (
        "depth_roles",
        "injury_reports",
    ):
        return "unverified_temporal_observation"

    return "retrospective_observation"


def build_participation_registry(datasets):

    families = dict(datasets["families"])

    families["lagged_features"] = (
        datasets["lagged_features"]
    )

    records = []

    for family, frame in families.items():

        for column in frame.columns:

            if column in KEYS:
                continue

            if column in METADATA_COLUMNS:
                continue

            classification = classify_feature(
                family, column
            )

            records.append({
                "feature_name": column,
                "feature_family": family,
                "storage_table": TABLE_MAP[family],
                "data_type": str(frame[column].dtype),
                "classification": classification,
                "registry_version": VERSION,
                "nonmissing_records": int(
                    frame[column].notna().sum()
                ),
                "total_records": len(frame),
                "research_only": True,
                "publication_time_verified": False,
                "pregame_feature_eligible": False,
                "model_training_eligible": False,
            })

    registry = pd.DataFrame(records)

    if registry["feature_name"].duplicated().any():

        raise ValueError(
            "Duplicate participation feature names"
        )

    return registry


def get_approved_participation_features(registry):

    return registry.loc[
        registry["pregame_feature_eligible"]
        & registry["model_training_eligible"],
        "feature_name",
    ].tolist()
