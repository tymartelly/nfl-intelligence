"""Historical evidence source registry."""

from dataclasses import dataclass, asdict

import pandas as pd

VERSION = "1.0.0"


@dataclass(frozen=True)
class EvidenceSource:

    source_id: str
    source_name: str
    evidence_categories: tuple
    disposition: str
    limitations: str
    documentation_reviewed: bool = True
    historical_coverage_verified: bool = False
    publication_verified: bool = False
    acquisition_authorized: bool = False
    training_authorized: bool = False
    registry_version: str = VERSION


SOURCES = (

    EvidenceSource(
        "nfl_gamebooks",
        "NFL Official Gamebooks",
        ("game_completion", "inactive_players"),
        "priority_investigation",
        "Actual start semantics, coverage and reuse "
        "permissions require verification.",
    ),

    EvidenceSource(
        "nflverse",
        "nflverse Repositories",
        ("statistics", "schedule", "source_version"),
        "retain",
        "Current archives may contain historical corrections.",
    ),

    EvidenceSource(
        "github_releases",
        "GitHub Releases API",
        ("publication_metadata", "asset_version"),
        "retain",
        "Current release assets may not preserve prior versions.",
    ),

    EvidenceSource(
        "github_commits",
        "GitHub Commits API",
        ("file_version", "repository_timestamp"),
        "retain",
        "Commit time alone does not prove public availability.",
    ),

    EvidenceSource(
        "espn",
        "ESPN Historical Records",
        ("game_status", "game_identity"),
        "supplemental",
        "Historical completion timestamps and reuse "
        "permissions remain unverified.",
    ),

    EvidenceSource(
        "nfl_injury_reports",
        "NFL Official Injury Reports",
        ("injury_status", "inactive_players"),
        "priority_investigation",
        "Game-specific publication evidence is required.",
    ),

    EvidenceSource(
        "nflverse_rosters",
        "nflverse Roster Archives",
        ("roster_membership", "player_identity"),
        "retain",
        "Weekly membership does not establish game-day status.",
    ),

    EvidenceSource(
        "pfr",
        "Pro Football Reference",
        ("supplemental_statistics",),
        "exclude_direct_acquisition",
        "Direct automated acquisition is not approved.",
    ),
)


def build_evidence_registry():

    frame = pd.DataFrame(
        [asdict(source) for source in SOURCES]
    )

    if frame["source_id"].duplicated().any():
        raise ValueError("Duplicate evidence source")

    return frame


def get_evidence_source(source_id):

    for source in SOURCES:

        if source.source_id == source_id:
            return source

    raise KeyError(source_id)


def get_verified_evidence_sources():

    return []


def require_acquisition_authorization(source_id):

    get_evidence_source(source_id)

    raise PermissionError(
        "External evidence acquisition is not authorized."
    )
