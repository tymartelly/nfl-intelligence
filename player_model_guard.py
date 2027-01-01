"""Centralized statistical model authorization safeguards."""

from central_feature_registry import DB_PATH

from player_feature_eligibility import (
    build_feature_eligibility_catalog,
)

from operational_authorization_assessment import (
    assess_authorization,
)
from player_model_registry import (
    get_model_definition,
)
from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH,
    STRICT_POINT_IN_TIME,
    CHRONOLOGICAL_RESEARCH_FEATURE_IDS,
    normalize_validation_tier,
)

VERSION = "1.0.0"


class ModelAuthorizationError(PermissionError):
    pass


def assess_feature_request(
    feature_ids,
    database_path=DB_PATH,
    validation_tier=STRICT_POINT_IN_TIME,
):
    validation_tier = normalize_validation_tier(
        validation_tier
    )

    if isinstance(feature_ids, str):

        raise TypeError(
            "Feature IDs must be a collection, "
            "not a single string."
        )

    requested = list(feature_ids)

    if any(
        not isinstance(item, str)
        or not item.strip()
        for item in requested
    ):

        raise ValueError(
            "Invalid feature identifier"
        )

    catalog = build_feature_eligibility_catalog(
        database_path
    )

    known = set(
        catalog["central_feature_id"]
    )

    if validation_tier == CHRONOLOGICAL_RESEARCH:
        approved = set(
            CHRONOLOGICAL_RESEARCH_FEATURE_IDS
        )
    else:
        approved = set(
            catalog.loc[
                catalog["model_training_eligible"],
                "central_feature_id",
            ]
        )

    unique_requested = set(requested)

    unknown = sorted(
        unique_requested - known
    )

    restricted = sorted(
        (unique_requested & known) - approved
    )

    duplicates = (
        len(requested) - len(unique_requested)
    )

    reasons = []

    if not requested:
        reasons.append("empty_feature_selection")

    if unknown:
        reasons.append("unknown_features")

    if restricted:
        reasons.append("restricted_features")

    if duplicates:
        reasons.append("duplicate_features")

    feature_valid = (
        bool(requested)
        and not unknown
        and not restricted
        and duplicates == 0
    )

    # Only feature eligibility is known here; every other prerequisite is
    # unknown, so the assessment fails closed.
    authorization = assess_authorization(
        "training",
        {"feature_eligibility": feature_valid},
        validation_tier,
    )
    reasons.extend(authorization["reasons"])

    return {
        "authorization_assessment": authorization,
        "requested_features": len(requested),
        "unique_requested_features": (
            len(unique_requested)
        ),
        "unknown_features": unknown,
        "restricted_features": restricted,
        "duplicate_features": duplicates,
        "approved_requested_features": sorted(
            unique_requested & approved
        ),
        "feature_selection_valid": (
            bool(requested)
            and not unknown
            and not restricted
            and duplicates == 0
        ),
        "authorization_reasons": reasons,
        "training_authorized": authorization["authorized"],
        "prediction_authorized": False,
        "research_only": True,
        "guard_version": VERSION,
    }


def assess_model_request(
    position,
    outcome,
    feature_ids,
    database_path=DB_PATH,
    validation_tier=STRICT_POINT_IN_TIME,
):

    definition = get_model_definition(
        position,
        outcome,
    )

    assessment = assess_feature_request(
        feature_ids,
        database_path,
        validation_tier=validation_tier,
    )

    assessment["model_id"] = definition.model_id
    assessment["position"] = definition.position
    assessment["outcome"] = definition.outcome
    assessment["validation_tier"] = validation_tier

    return assessment


def require_training_authorization(
    position,
    outcome,
    feature_ids,
    database_path=DB_PATH,
    validation_tier=STRICT_POINT_IN_TIME,
):

    assessment = assess_model_request(
        position,
        outcome,
        feature_ids,
        database_path,
        validation_tier=validation_tier,
    )

    if not assessment["training_authorized"]:
        raise ModelAuthorizationError(
            "Training denied: "
            + "; ".join(
                assessment["authorization_reasons"]
            )
        )

    return assessment


def require_prediction_authorization(
    *args,
    **kwargs,
):

    # Evidence facts are never supplied here, so every prerequisite is
    # unknown and the request is denied unless a decision and all evidence
    # exist.
    assessment = assess_authorization("prediction", {})

    if not assessment["authorized"]:
        raise ModelAuthorizationError(
            "Prediction denied: "
            + "; ".join(assessment["reasons"])
        )

    return assessment


def get_authorization_status(
    database_path=DB_PATH,
):

    catalog = build_feature_eligibility_catalog(
        database_path
    )

    return {
        "registry_definitions": len(catalog),
        "candidate_features": int(
            catalog["candidate_feature"].sum()
        ),
        "approved_training_features": int(
            catalog["model_training_eligible"].sum()
        ),
        "approved_pregame_features": int(
            catalog["pregame_feature_eligible"].sum()
        ),
        "training_authorized": assess_authorization(
            "training", {}
        )["authorized"],
        "prediction_authorized": assess_authorization(
            "prediction", {}
        )["authorized"],
        "guard_version": VERSION,
    }
