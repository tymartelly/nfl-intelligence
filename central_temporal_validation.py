"""Central point-in-time and leakage validation."""

import pandas as pd

from central_feature_registry import (
    build_central_registry,
)

VERSION = "1.0.0"

CUTOFF_MINUTES = 60

FORBIDDEN_SOURCE_TABLES = {
    "player_historical_actuals",
    "game_weather_history",
    "game_weather_hourly",
    "prediction_market_snapshots",
}

FORBIDDEN_MARKET_COLUMNS = {
    "vegas_wp",
    "spread_line",
    "total_line",
    "home_moneyline",
    "away_moneyline",
    "home_spread_odds",
    "away_spread_odds",
    "over_odds",
    "under_odds",
}


def parse_utc(value):

    try:

        timestamp = pd.Timestamp(value)

        if pd.isna(timestamp):

            return None

        if timestamp.tzinfo is None:

            return None

        return timestamp.tz_convert("UTC")

    except (TypeError, ValueError, OverflowError):

        return None


def explicitly_true(value):

    if pd.isna(value):

        return False

    return (
        isinstance(value, bool)
        and value
    ) or (
        type(value).__name__ == "bool_"
        and bool(value)
    )


def is_forbidden_source(table, column):

    table = str(table or "").lower()

    column = str(column or "").lower()

    if table in FORBIDDEN_SOURCE_TABLES:

        return True

    if table.startswith((
        "defense_actual_",
        "environment_actual_",
    )):

        return True

    if column in FORBIDDEN_MARKET_COLUMNS:

        return True

    if any(
        token in column
        for token in (
            "vegas_wp",
            "moneyline",
            "spread_line",
            "total_line",
        )
    ):

        return True

    return False


def assess_source_observation(
    reference_game_id,
    reference_kickoff_utc,
    observation,
):

    reasons = []

    kickoff = parse_utc(
        reference_kickoff_utc
    )

    if kickoff is None:

        reasons.append(
            "invalid_reference_kickoff"
        )

        cutoff = None

    else:

        cutoff = kickoff - pd.Timedelta(
            minutes=CUTOFF_MINUTES
        )

    source_game_id = observation.get(
        "source_game_id"
    )

    if not reference_game_id:

        reasons.append(
            "missing_reference_game_id"
        )

    if not source_game_id:

        reasons.append(
            "missing_source_game_id"
        )

    elif source_game_id == reference_game_id:

        reasons.append(
            "reference_game_outcome_leakage"
        )

    completed = parse_utc(
        observation.get(
            "source_game_completed_at_utc"
        )
    )

    published = parse_utc(
        observation.get(
            "source_available_at_utc"
        )
    )

    if completed is None:

        reasons.append(
            "source_completion_unverified"
        )

    if published is None:

        reasons.append(
            "source_publication_unverified"
        )

    if cutoff is not None:

        if (
            completed is not None
            and completed > cutoff
        ):

            reasons.append(
                "source_completed_after_cutoff"
            )

        if (
            published is not None
            and published > cutoff
        ):

            reasons.append(
                "source_published_after_cutoff"
            )

    if (
        completed is not None
        and published is not None
        and published < completed
    ):

        reasons.append(
            "publication_precedes_completion"
        )

    if not explicitly_true(
        observation.get(
            "completion_time_verified"
        )
    ):

        reasons.append(
            "completion_evidence_missing"
        )

    if not explicitly_true(
        observation.get(
            "publication_time_verified"
        )
    ):

        reasons.append(
            "publication_evidence_missing"
        )

    return {
        "reference_cutoff_utc": cutoff,
        "temporal_checks_passed": not reasons,
        "reasons": reasons,
    }


def assess_feature_lineage(
    feature,
    reference,
    observations=None,
    *,
    lineage_complete=False,
):

    reasons = []

    observations = list(
        observations or []
    )

    if not explicitly_true(
        feature.get("candidate_feature")
    ):

        reasons.append(
            "not_a_candidate_feature"
        )

    if is_forbidden_source(
        feature.get("source_table"),
        feature.get("source_feature_name"),
    ):

        reasons.append(
            "forbidden_direct_feature_source"
        )

    if not explicitly_true(
        feature.get("current_game_excluded")
    ):

        reasons.append(
            "current_game_exclusion_unverified"
        )

    if not explicitly_true(
        reference.get(
            "schedule_publication_verified"
        )
    ):

        reasons.append(
            "reference_schedule_unverified"
        )

    if not explicitly_true(
        reference.get(
            "matchup_identity_valid"
        )
    ):

        reasons.append(
            "invalid_matchup_identity"
        )

    if not lineage_complete:

        reasons.append(
            "feature_lineage_incomplete"
        )

    if not observations:

        reasons.append(
            "no_source_observation_evidence"
        )

    for observation in observations:

        result = assess_source_observation(
            reference.get("game_id"),
            reference.get(
                "reference_kickoff_utc"
            ),
            observation,
        )

        reasons.extend(
            result["reasons"]
        )

    reasons = sorted(set(reasons))

    temporal_checks_passed = not reasons

    if not explicitly_true(
        feature.get(
            "publication_time_verified"
        )
    ):

        reasons.append(
            "registry_publication_unverified"
        )

    if not explicitly_true(
        feature.get(
            "model_training_eligible"
        )
    ):

        reasons.append(
            "training_approval_missing"
        )

    if not explicitly_true(
        feature.get(
            "pregame_feature_eligible"
        )
    ):

        reasons.append(
            "pregame_approval_missing"
        )

    # This research-stage module never grants
    # production or model-training approval.

    reasons.append(
        "central_approval_stage_disabled"
    )

    return {
        "central_feature_id":
            feature.get("central_feature_id"),
        "reference_game_id":
            reference.get("game_id"),
        "source_observation_count":
            len(observations),
        "temporal_checks_passed":
            temporal_checks_passed,
        "lineage_complete":
            bool(lineage_complete),
        "eligibility_status":
            "research_only",
        "eligibility_reasons":
            ";".join(sorted(set(reasons))),
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
        "validation_version": VERSION,
    }


def build_temporal_feature_catalog(
    registry=None,
):

    if registry is None:

        registry = build_central_registry()

    catalog = registry.copy()

    catalog["forbidden_direct_source"] = [
        is_forbidden_source(table, column)
        for table, column in zip(
            catalog["source_table"],
            catalog["source_feature_name"],
        )
    ]

    catalog["lagged_source_indicated"] = (
        catalog["current_game_excluded"]
        .fillna(False)
        .astype(bool)
    )

    catalog["lineage_verified"] = False

    catalog["source_completion_verified"] = False

    catalog["source_publication_verified"] = False

    catalog["temporal_validation_status"] = (
        "requires_observation_lineage"
    )

    catalog.loc[
        ~catalog["candidate_feature"],
        "temporal_validation_status",
    ] = "excluded_non_candidate"

    catalog.loc[
        catalog["candidate_feature"]
        & ~catalog["lagged_source_indicated"],
        "temporal_validation_status",
    ] = "current_game_exclusion_unverified"

    catalog.loc[
        catalog["candidate_feature"]
        & catalog["forbidden_direct_source"],
        "temporal_validation_status",
    ] = "forbidden_direct_source"

    catalog["pregame_feature_eligible"] = False

    catalog["model_training_eligible"] = False

    catalog["temporal_validation_version"] = VERSION

    from dual_validation_tiers import (
        CHRONOLOGICAL_RESEARCH_FEATURE_IDS,
        classify_feature_approval,
    )

    chronological_ids = set(
        CHRONOLOGICAL_RESEARCH_FEATURE_IDS
    )

    catalog[
        "chronological_research_eligible"
    ] = False
    catalog[
        "chronological_research_training_approved"
    ] = False
    catalog[
        "strict_point_in_time_eligible"
    ] = False
    catalog[
        "strict_point_in_time_training_approved"
    ] = False
    catalog[
        "historical_source_authentication_status"
    ] = "unresolved"
    catalog[
        "historical_publication_authentication_status"
    ] = "unresolved"
    catalog[
        "historical_completion_authentication_status"
    ] = "unresolved"
    catalog[
        "schedule_publication_authentication_status"
    ] = "unresolved"

    chronological = (
        catalog["central_feature_id"].isin(
            chronological_ids
        )
    )

    catalog.loc[
        chronological,
        "chronological_research_eligible",
    ] = True
    catalog.loc[
        chronological,
        "chronological_research_training_approved",
    ] = True
    catalog.loc[
        chronological,
        "temporal_validation_status",
    ] = "chronological_research_approved"

    return catalog


def get_approved_feature_ids():

    return []


def require_training_approval(feature_ids):

    requested = set(feature_ids)

    approved = set(
        get_approved_feature_ids()
    )

    unauthorized = requested - approved

    if unauthorized:

        raise PermissionError(
            f"{len(unauthorized)} features lack "
            "central training approval"
        )

    if not requested:

        raise ValueError(
            "No training features requested"
        )

    return True
