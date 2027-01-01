"""Dual validation tiers for chronological research and strict point-in-time work."""

VERSION = "1.0.0"

CHRONOLOGICAL_RESEARCH = "chronological_research"
STRICT_POINT_IN_TIME = "strict_point_in_time"

VALIDATION_TIERS = (
    CHRONOLOGICAL_RESEARCH,
    STRICT_POINT_IN_TIME,
)

CHRONOLOGICAL_RESEARCH_FEATURE_IDS = (
    "player__rolling_performance__last_3_attempts_mean",
    "player__rolling_performance__last_3_completions_mean",
    "player__rolling_performance__last_3_passing_yards_mean",
    "player__rolling_performance__last_3_carries_mean",
    "player__rolling_performance__last_3_rushing_yards_mean",
    "player__rolling_performance__last_3_targets_mean",
    "player__rolling_performance__last_3_receptions_mean",
    "player__rolling_performance__last_3_receiving_yards_mean",
    "player__rolling_performance__last_5_attempts_mean",
    "player__rolling_performance__last_5_carries_mean",
    "player__rolling_performance__last_5_targets_mean",
    "player__rolling_performance__last_5_receptions_mean",
    "player__rolling_performance__last_5_receiving_yards_mean",
    "player__season_performance__std_attempts_mean",
    "player__season_performance__std_carries_mean",
    "player__season_performance__std_targets_mean",
    "player__season_performance__std_receptions_mean",
    "player__season_performance__std_receiving_yards_mean",
    "player__historical_coverage__prior_games_recorded",
    "player__historical_coverage__std_games_recorded",
)


def normalize_validation_tier(validation_tier):
    if not isinstance(validation_tier, str):
        raise ValueError("Validation tier is required")

    tier = validation_tier.strip().lower()
    if tier not in VALIDATION_TIERS:
        raise ValueError(
            f"Unknown validation tier: {validation_tier}"
        )
    return tier


def classify_feature_approval(
    *,
    feature_id,
    current_game_excluded,
    future_game_excluded,
    transformation_lineage_verified,
    historical_source_version_verified=False,
    source_publication_verified=False,
    source_completion_verified=False,
    schedule_publication_verified=False,
):
    chronological_reasons = []

    if not current_game_excluded:
        chronological_reasons.append(
            "current_game_exclusion_unverified"
        )
    if not future_game_excluded:
        chronological_reasons.append(
            "future_game_exclusion_unverified"
        )
    if not transformation_lineage_verified:
        chronological_reasons.append(
            "transformation_lineage_unverified"
        )

    chronological_eligible = not chronological_reasons

    strict_reasons = list(
        chronological_reasons
    )

    if not historical_source_version_verified:
        strict_reasons.append(
            "historical_source_version_unverified"
        )
    if not source_publication_verified:
        strict_reasons.append(
            "source_publication_unverified"
        )
    if not source_completion_verified:
        strict_reasons.append(
            "source_completion_unverified"
        )
    if not schedule_publication_verified:
        strict_reasons.append(
            "schedule_publication_unverified"
        )

    strict_eligible = not strict_reasons

    return {
        "feature_id": feature_id,
        "validation_tier_version": VERSION,
        "chronological_research_eligible":
            chronological_eligible,
        "chronological_research_training_approved":
            chronological_eligible,
        "chronological_research_blockers":
            tuple(chronological_reasons),
        "strict_point_in_time_eligible":
            strict_eligible,
        "strict_point_in_time_training_approved":
            strict_eligible,
        "strict_point_in_time_blockers":
            tuple(strict_reasons),
    }
