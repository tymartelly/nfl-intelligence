"""Player prediction dashboard configuration."""

from pathlib import Path
from database import CURRENT_DB_PATH

from player_model_guard import (
    get_authorization_status,
)

VERSION = "1.0.0"

DB_PATH = CURRENT_DB_PATH

DASHBOARD_TITLE = "Player Prediction Dashboard"

SUPPORTED_SEASONS = tuple(range(2016, 2027))

POSITIONS = ("QB", "RB", "WR", "TE")

POSITION_TARGETS = {
    "QB": (
        "passing_yards",
        "passing_tds",
        "passing_attempts",
        "passing_completions",
        "passing_interceptions",
        "rushing_yards",
        "rushing_attempts",
        "rushing_tds",
    ),
    "RB": (
        "rushing_yards",
        "rushing_attempts",
        "rushing_tds",
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
    ),
    "WR": (
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
        "rushing_yards",
        "rushing_attempts",
    ),
    "TE": (
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
    ),
}
UPCOMING_UNIFIED_TARGETS = {
    "QB": (
        "passing_yards",
        "passing_attempts",
        "rushing_yards",
    ),
    "RB": (
        "rushing_yards",
        "rushing_attempts",
        "receptions",
        "receiving_yards",
    ),
    "WR": (
        "receptions",
        "receiving_yards",
    ),
    "TE": (
        "receptions",
        "receiving_yards",
    ),
}

# Dashboard target name -> player_stats column holding the observed value
TARGET_SOURCE_COLUMNS = {
    "passing_attempts": "attempts",
    "passing_completions": "completions",
    "rushing_attempts": "carries",
}

TARGET_LABELS = {
    "passing_attempts": "Pass Attempts",
    "passing_completions": "Pass Completions",
    "passing_interceptions": "Interceptions Thrown",
    "rushing_attempts": "Rushing Attempts",
    "targets": "Targets",
    "passing_yards": "Passing Yards",
    "passing_tds": "Passing Touchdowns",
    "rushing_yards": "Rushing Yards",
    "rushing_tds": "Rushing Touchdowns",
    "receiving_yards": "Receiving Yards",
    "receiving_tds": "Receiving Touchdowns",
    "receptions": "Receptions",
}

DASHBOARD_SECTIONS = (
    "Statistical Overview",
    "Distribution and Uncertainty",
    "Player Performance",
    "Defensive Matchup",
    "Game Environment",
    "Participation and Availability",
    "Data Quality and Provenance",
)

DASHBOARD_MODES = (
    "Historical Research",
    "Upcoming Matchups",
)

CUTOFF_MINUTES = 60


def get_position_targets(position, mode=None):

    if position not in POSITIONS:

        raise ValueError(
            "Unsupported dashboard position"
        )

    if mode == "Upcoming Matchups":
        return UPCOMING_UNIFIED_TARGETS[position]

    return POSITION_TARGETS[position]


_AUTHORIZATION_CACHE = {}


def get_dashboard_authorization():
    # The catalog read is expensive and only depends on the catalog database
    # file, so it is reused until that file changes.
    from player_model_guard import DB_PATH as CATALOG_DB_PATH

    stat = CATALOG_DB_PATH.stat()
    key = (str(CATALOG_DB_PATH), stat.st_mtime_ns, stat.st_size)
    if key not in _AUTHORIZATION_CACHE:
        _AUTHORIZATION_CACHE.clear()
        _AUTHORIZATION_CACHE[key] = _build_dashboard_authorization()
    return dict(_AUTHORIZATION_CACHE[key])


def _build_dashboard_authorization():

    status = get_authorization_status()

    return {
        "dashboard_version": VERSION,
        "approved_training_features": status[
            "approved_training_features"
        ],
        "approved_pregame_features": status[
            "approved_pregame_features"
        ],
        "read_only_research": True,
        "historical_research_display": True,
        "synthetic_display_testing": True,
        "training_authorized": status["training_authorized"],
        "prediction_authorized": status["prediction_authorized"],
        "real_output_display_authorized": False,
        "permanent_storage_authorized": False,
        "production_ready": False,
    }


def require_real_dashboard_output():

    raise PermissionError(
        "Real statistical outputs are not authorized."
    )
