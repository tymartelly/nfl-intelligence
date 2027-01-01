from pathlib import Path

from player_dashboard_config import (
    get_dashboard_authorization,
)

VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")

DASHBOARD_TITLE = "Individual Player Analysis"

SUPPORTED_SEASONS = tuple(range(2016, 2027))

POSITIONS = ("QB", "RB", "WR", "TE")

ROLLING_WINDOWS = (3, 5, 8)

POSITION_METRICS = {
    "QB": (
        "attempts",
        "completions",
        "passing_yards",
        "passing_tds",
        "passing_interceptions",
        "carries",
        "rushing_yards",
        "rushing_tds",
    ),
    "RB": (
        "carries",
        "rushing_yards",
        "rushing_tds",
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
    ),
    "WR": (
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
        "carries",
        "rushing_yards",
    ),
    "TE": (
        "targets",
        "receptions",
        "receiving_yards",
        "receiving_tds",
    ),
}

DASHBOARD_SECTIONS = (
    "Career Overview",
    "Performance Trends",
    "Usage and Opportunity",
    "Consistency and Variability",
    "Opponent Analysis",
    "Environmental Analysis",
    "Roles and Availability",
    "Player Comparisons",
    "Data Quality and Provenance",
)


def get_position_metrics(position):

    if position not in POSITIONS:
        raise ValueError(
            f"Unsupported position: {position}"
        )

    return POSITION_METRICS[position]


def get_individual_analysis_policy():

    authorization = get_dashboard_authorization()

    return {
        "version": VERSION,
        "research_only": True,
        "historical_analysis_authorized": True,
        "synthetic_testing_authorized": True,
        "approved_training_features":
            authorization["approved_training_features"],
        "approved_pregame_features":
            authorization["approved_pregame_features"],
        "training_authorized": False,
        "prediction_authorized": False,
        "permanent_storage_authorized": False,
        "production_ready": False,
    }


def validate_season(season):

    if (
        type(season) is not int
        or season not in SUPPORTED_SEASONS
    ):
        raise ValueError(
            f"Unsupported season: {season}"
        )

    return season


def validate_position(position):

    if position not in POSITIONS:
        raise ValueError(
            f"Unsupported position: {position}"
        )

    return position
