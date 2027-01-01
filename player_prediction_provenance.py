"""Synthetic statistical output provenance contracts."""

from player_prediction_identity import require_text

VERSION = "1.0.0"

EVIDENCE_TYPES = (
    "game_completion",
    "source_publication",
    "schedule_snapshot",
    "player_population",
    "observation_lineage",
    "prospective_snapshot",
)


def require_synthetic_identifier(value, field):

    require_text(value, field)

    if not value.startswith("synthetic_"):

        raise PermissionError(
            f"Only synthetic {field} values are authorized"
        )

    return value


def build_feature_provenance(
    record_id,
    features,
):

    require_text(record_id, "record_id")

    records = []
    seen = set()

    for feature in features:

        feature_id = require_synthetic_identifier(
            feature["feature_id"],
            "feature_id",
        )

        if feature_id in seen:

            raise ValueError(
                "Duplicate feature provenance"
            )

        seen.add(feature_id)

        records.append({
            "record_id": record_id,
            "feature_id": feature_id,
            "feature_version": require_text(
                feature["feature_version"],
                "feature_version",
            ),
            "source_version": require_text(
                feature["source_version"],
                "source_version",
            ),
            "lineage_verified": False,
        })

    if not records:

        raise ValueError(
            "Feature provenance cannot be empty"
        )

    return records


def build_evidence_links(
    record_id,
    evidence,
):

    require_text(record_id, "record_id")

    records = []
    seen = set()

    for item in evidence:

        evidence_id = require_synthetic_identifier(
            item["evidence_record_id"],
            "evidence_record_id",
        )

        evidence_type = item["evidence_type"]

        if evidence_type not in EVIDENCE_TYPES:

            raise ValueError(
                "Unsupported evidence type"
            )

        if evidence_id in seen:

            raise ValueError(
                "Duplicate evidence reference"
            )

        seen.add(evidence_id)

        records.append({
            "record_id": record_id,
            "evidence_record_id": evidence_id,
            "evidence_type": evidence_type,
            "evidence_verified": False,
        })

    if not records:

        raise ValueError(
            "Evidence references cannot be empty"
        )

    return records


def summarize_provenance(features, evidence):

    return {
        "feature_references": len(features),
        "evidence_references": len(evidence),
        "verified_feature_references": sum(
            row["lineage_verified"]
            for row in features
        ),
        "verified_evidence_references": sum(
            row["evidence_verified"]
            for row in evidence
        ),
        "training_authorized": False,
        "prediction_authorized": False,
        "provenance_version": VERSION,
    }
