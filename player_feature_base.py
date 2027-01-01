
import pandas as pd

from player_opportunity import build_player_opportunity
from player_situational_usage import (
    build_player_situational_usage,
    KEYS,
)


PLAYER_FEATURE_BASE_VERSION = "1.0.0"


def build_player_feature_base(
    start_season=2016,
    end_season=2026,
):
    """Combine historical player usage datasets."""

    players = build_player_opportunity(
        start_season=start_season,
        end_season=end_season,
    )

    situational, diagnostics = (
        build_player_situational_usage(
            start_season=start_season,
            end_season=end_season,
        )
    )

    if players.duplicated(KEYS).any():
        raise ValueError(
            "Duplicate normalized player opportunity keys"
        )

    if situational.duplicated(KEYS).any():
        raise ValueError(
            "Duplicate situational usage keys"
        )

    # Preserve full-game statistics and distinguish
    # competitive-play statistics with a prefix.

    situational = situational.drop(
        columns=["pregame_feature_eligible"],
        errors="ignore",
    )

    rename_columns = {
        column: f"filtered_{column}"
        for column in situational.columns
        if column not in KEYS
        and not column.startswith("situational_")
    }

    situational = situational.rename(
        columns=rename_columns
    )

    # Measure PBP identities outside the offensive
    # player-game dataset.

    identity_comparison = situational[KEYS].merge(
        players[KEYS],
        on=KEYS,
        how="left",
        indicator=True,
        validate="one_to_one",
    )

    unmatched_pbp_records = int(
        identity_comparison["_merge"]
        .eq("left_only")
        .sum()
    )

    original_count = len(players)

    players = players.merge(
        situational,
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    players["situational_data_available"] = (
        players["_merge"].eq("both")
    )

    players["situational_coverage_status"] = (
        "matched_filtered_events"
    )

    unmatched = players["_merge"].eq("left_only")

    postseason = players["season_type"].eq("POST")

    players.loc[
        unmatched,
        "situational_coverage_status",
    ] = "no_matched_filtered_events"

    players.loc[
        unmatched & postseason,
        "situational_coverage_status",
    ] = "postseason_not_supported"

    players = players.drop(columns="_merge")

    # Do not fill missing situational metrics with
    # zero. Unavailable data is not zero usage.

    players["player_feature_base_version"] = (
        PLAYER_FEATURE_BASE_VERSION
    )

    players["player_feature_data_type"] = (
        "historical_game_actual"
    )

    players["pregame_feature_eligible"] = False

    if len(players) != original_count:
        raise ValueError(
            "Player feature integration changed row count"
        )

    if players.duplicated(KEYS).any():
        raise ValueError(
            "Duplicate integrated player records"
        )

    integration_diagnostics = {
        "original_player_records": original_count,
        "integrated_player_records": len(players),
        "situational_records": len(situational),
        "matched_player_records": int(
            players["situational_data_available"].sum()
        ),
        "unmatched_pbp_records": unmatched_pbp_records,
        "coverage_status": (
            players["situational_coverage_status"]
            .value_counts()
            .to_dict()
        ),
        "season_diagnostics": diagnostics,
    }

    return players, integration_diagnostics
