"""Observation-level lineage for historical player research."""

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
import hashlib
import json

from player_temporal_policy import (
    PREGAME_CUTOFF_MINUTES,
)

VERSION = "1.0.0"


@dataclass(frozen=True)
class ObservationLineage:

    central_feature_id: str

    reference_game_id: str
    reference_player_id: str
    reference_kickoff_utc: str

    source_game_id: str
    source_table: str
    source_record_id: str
    source_version: str

    source_completion_utc: str | None = None
    source_publication_utc: str | None = None

    completion_evidence_id: str | None = None
    publication_evidence_id: str | None = None
    schedule_evidence_id: str | None = None

    completion_verified: bool = False
    publication_verified: bool = False
    schedule_verified: bool = False

    lineage_version: str = VERSION


def parse_utc(value):

    if not value:
        return None

    try:

        timestamp = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )

    except (ValueError, TypeError):

        return None

    if timestamp.utcoffset() is None:
        return None

    return timestamp.astimezone(timezone.utc)


def build_lineage_id(observation):

    payload = json.dumps(
        asdict(observation),
        sort_keys=True,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()


def assess_observation(observation):

    reasons = []

    required_fields = (
        "central_feature_id",
        "reference_game_id",
        "reference_player_id",
        "source_game_id",
        "source_table",
        "source_record_id",
        "source_version",
    )

    for field in required_fields:

        value = getattr(observation, field)

        if not isinstance(value, str) or not value.strip():

            reasons.append(
                f"missing_{field}"
            )

    kickoff = parse_utc(
        observation.reference_kickoff_utc
    )

    completion = parse_utc(
        observation.source_completion_utc
    )

    publication = parse_utc(
        observation.source_publication_utc
    )

    cutoff = (
        kickoff - timedelta(
            minutes=PREGAME_CUTOFF_MINUTES
        )
        if kickoff is not None
        else None
    )

    if kickoff is None:

        reasons.append(
            "reference_kickoff_unavailable"
        )

    if (
        observation.reference_game_id
        == observation.source_game_id
    ):

        reasons.append(
            "current_game_observation"
        )

    if (
        observation.schedule_verified is not True
        or not observation.schedule_evidence_id
    ):

        reasons.append(
            "schedule_evidence_unverified"
        )

    if (
        observation.completion_verified is not True
        or not observation.completion_evidence_id
    ):

        reasons.append(
            "completion_evidence_unverified"
        )

    if (
        observation.publication_verified is not True
        or not observation.publication_evidence_id
    ):

        reasons.append(
            "publication_evidence_unverified"
        )

    if completion is None:

        reasons.append(
            "completion_timestamp_unavailable"
        )

    if publication is None:

        reasons.append(
            "publication_timestamp_unavailable"
        )

    if cutoff is not None:

        if (
            completion is not None
            and completion > cutoff
        ):

            reasons.append(
                "completion_after_cutoff"
            )

        if (
            publication is not None
            and publication > cutoff
        ):

            reasons.append(
                "publication_after_cutoff"
            )

    if (
        completion is not None
        and publication is not None
        and publication < completion
    ):

        reasons.append(
            "publication_before_completion"
        )

    return {
        "lineage_id": build_lineage_id(
            observation
        ),
        "central_feature_id": (
            observation.central_feature_id
        ),
        "reference_game_id": (
            observation.reference_game_id
        ),
        "source_game_id": (
            observation.source_game_id
        ),
        "reference_cutoff_utc": (
            cutoff.isoformat()
            if cutoff is not None
            else None
        ),
        "structural_checks_passed": (
            len(reasons) == 0
        ),
        "validation_reasons": reasons,
        "independent_evidence_verified": False,
        "research_only": True,
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
        "lineage_version": VERSION,
    }


def assess_feature_observations(
    observations,
    *,
    expected_observation_count,
):

    observations = list(observations)

    assessments = [
        assess_observation(item)
        for item in observations
    ]

    identities = {
        (
            item.central_feature_id,
            item.reference_game_id,
            item.reference_player_id,
            item.reference_kickoff_utc,
        )
        for item in observations
    }

    source_keys = {
        (
            item.source_table,
            item.source_record_id,
            item.source_game_id,
        )
        for item in observations
    }

    count_matches = (
        expected_observation_count > 0
        and len(observations)
        == expected_observation_count
    )

    identity_consistent = (
        len(identities) == 1
    )

    duplicates = (
        len(observations) - len(source_keys)
    )

    structurally_valid = sum(
        item["structural_checks_passed"]
        for item in assessments
    )

    return {
        "expected_observations": (
            expected_observation_count
        ),
        "provided_observations": (
            len(observations)
        ),
        "structurally_valid_observations": (
            structurally_valid
        ),
        "observation_count_matches": count_matches,
        "reference_identity_consistent": (
            identity_consistent
        ),
        "duplicate_observations": duplicates,
        "structural_checks_passed": (
            count_matches
            and identity_consistent
            and duplicates == 0
            and structurally_valid
            == len(observations)
        ),
        "lineage_independently_verified": False,
        "research_only": True,
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
        "observations": assessments,
    }
