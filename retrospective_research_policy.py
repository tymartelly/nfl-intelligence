"""Retrospective statistical research policy."""

from validation_tier_policy import (
    DEVELOPMENT_SEASONS,
    VALIDATION_SEASONS,
)

VERSION = "1.0.0"

PERMITTED_RESEARCH_TASKS = (
    "descriptive_statistics",
    "feature_coverage",
    "missingness_analysis",
    "distribution_analysis",
    "correlation_analysis",
    "population_analysis",
    "data_quality_analysis",
    "methodology_development",
)

REQUIRED_DISCLOSURES = (
    "Historical publication times are unverified.",
    "Historical archives may contain later corrections.",
    "Pregame player availability is not authenticated.",
    "Publication delays may introduce retrospective bias.",
    "Results do not establish point-in-time performance.",
    "Results are not production validation.",
)


def assess_retrospective_request(
    task,
    season,
    current_game_excluded=False,
    chronological_separation_verified=False,
):

    reasons = []

    if task not in PERMITTED_RESEARCH_TASKS:
        reasons.append("unsupported_research_task")

    if (
        type(season) is not int
        or season not in (
            DEVELOPMENT_SEASONS + VALIDATION_SEASONS
        )
    ):
        reasons.append("season_not_authorized")

    if current_game_excluded is not True:
        reasons.append("current_game_exclusion_required")

    if chronological_separation_verified is not True:
        reasons.append("chronological_separation_required")

    return {
        "validation_tier": "retrospective",
        "task": task,
        "season": season,
        "request_policy_compatible": not reasons,
        "reasons": tuple(reasons),
        "required_disclosures": REQUIRED_DISCLOSURES,
        "historical_publication_verified": False,
        "pregame_population_verified": False,
        "strict_validation_equivalent": False,
        "execution_authorized": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "production_authorized": False,
        "policy_version": VERSION,
    }


def require_retrospective_execution(*args, **kwargs):

    raise PermissionError(
        "Retrospective execution requires separate approval."
    )
