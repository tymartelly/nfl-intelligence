"""Dataset-specific historical source policies."""

import pandas as pd

VERSION = "1.0.0"

POLICIES = {

    "player_stats": (
        "historical_version_required",
        "Original statistics version must be established.",
    ),

    "team_stats": (
        "historical_version_required",
        "Original statistics version must be established.",
    ),

    "play_by_play": (
        "historical_version_required",
        "Postgame corrections may alter historical records.",
    ),

    "schedules": (
        "historical_snapshot_required",
        "Current schedules do not establish prior availability.",
    ),

    "snap_counts": (
        "publication_evidence_required",
        "Original publication time remains unverified.",
    ),

    "weekly_rosters": (
        "publication_evidence_required",
        "Roster membership is not game-day active status.",
    ),

    "injury_reports": (
        "publication_evidence_required",
        "Modification time is not necessarily publication.",
    ),

    "depth_charts": (
        "publication_evidence_required",
        "Historical source versions must be established.",
    ),

    "next_gen_stats": (
        "publication_evidence_required",
        "Historical release timing must be verified.",
    ),

    "observed_weather": (
        "retrospective_research_only",
        "Observed conditions are not pregame forecasts.",
    ),

    "historical_weather_forecast": (
        "publication_evidence_required",
        "Forecast initialization is not public availability.",
    ),

    "live_weather_forecast": (
        "publication_evidence_required",
        "Snapshot timing and freshness require verification.",
    ),

    "pfr_direct": (
        "direct_acquisition_restricted",
        "Direct automated acquisition is not approved.",
    ),
}


def assess_source_policy(
    dataset,
    season,
):

    if type(season) is not int or not 2016 <= season <= 2026:
        raise ValueError("Unsupported historical season")

    if dataset == "play_participation":

        if season >= 2023:

            classification = (
                "season_end_publication_restricted"
            )

            reason = (
                "Documented season-end publication policy "
                "for the FTN-sourced participation dataset."
            )

        else:

            classification = (
                "publication_evidence_required"
            )

            reason = (
                "Earlier participation publication timing "
                "remains unverified."
            )

    elif dataset in POLICIES:

        classification, reason = POLICIES[dataset]

    else:

        classification = "unknown_source_restricted"

        reason = (
            "No reviewed publication policy for this source."
        )

    return {
        "dataset": dataset,
        "season": season,
        "policy_classification": classification,
        "reason": reason,
        "publication_verified": False,
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
        "research_only": True,
        "policy_version": VERSION,
    }


def assess_source_dependencies(
    datasets,
    season,
):

    if isinstance(datasets, str):
        raise TypeError("Expected dataset collection")

    datasets = list(datasets)

    if not datasets:
        raise ValueError("Missing source dependencies")

    records = [
        assess_source_policy(dataset, season)
        for dataset in sorted(set(datasets))
    ]

    return {
        "season": season,
        "dependencies": records,
        "season_end_restriction_present": any(
            record["policy_classification"]
            == "season_end_publication_restricted"
            for record in records
        ),
        "unknown_source_present": any(
            record["policy_classification"]
            == "unknown_source_restricted"
            for record in records
        ),
        "dependency_lineage_verified": False,
        "model_training_eligible": False,
        "pregame_feature_eligible": False,
    }


def build_source_policy_catalog():

    datasets = sorted(
        set(POLICIES) | {"play_participation"}
    )

    return pd.DataFrame([
        assess_source_policy(dataset, season)
        for season in range(2016, 2027)
        for dataset in datasets
    ])


def get_approved_source_policies():

    return []
