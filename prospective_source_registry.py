"""Prospective evidence source registry."""

import pandas as pd

VERSION = "1.0.0"

SOURCE_DEFINITIONS = (
    ("nflverse", "schedules", "critical"),
    ("nflverse", "player_stats", "critical"),
    ("nflverse", "team_stats", "critical"),
    ("nflverse", "play_by_play", "critical"),
    ("nflverse", "weekly_rosters", "critical"),
    ("nflverse", "injury_reports", "critical"),
    ("nflverse", "snap_counts", "high"),
    ("nflverse", "depth_charts", "high"),
    ("nflverse", "play_participation", "high"),
    ("open_meteo", "weather_forecasts", "supplemental"),
)


def build_prospective_source_registry():

    return pd.DataFrame([
        {
            "source_id": source,
            "dataset_id": dataset,
            "collection_priority": priority,
            "content_hash_required": True,
            "utc_capture_required": True,
            "source_version_required": True,
            "availability_verified": False,
            "source_permissions_verified": False,
            "acquisition_authorized": False,
            "storage_authorized": False,
            "training_authorized": False,
            "prediction_authorized": False,
            "registry_version": VERSION,
        }
        for source, dataset, priority
        in SOURCE_DEFINITIONS
    ])


def get_prospective_source(source_id, dataset_id):

    registry = build_prospective_source_registry()

    matches = registry.loc[
        registry["source_id"].eq(source_id)
        & registry["dataset_id"].eq(dataset_id)
    ]

    if len(matches) != 1:
        raise KeyError(
            f"Unregistered source: {source_id}/{dataset_id}"
        )

    return matches.iloc[0].to_dict()


def require_source_acquisition(*args, **kwargs):

    raise PermissionError(
        "Source acquisition requires explicit approval."
    )
