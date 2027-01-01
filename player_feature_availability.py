
from datetime import timedelta

from prediction_pipeline import (
    _utc_datetime,
    parse_kickoff_utc,
    assert_feature_timestamps_before_cutoff,
)


AVAILABILITY_SCHEMA_VERSION = "1.0.0"

FEATURE_CUTOFF_MINUTES = 60

REQUIRED_SOURCES = (
    "schedules",
    "player_stats",
    "pbp_archive",
    "pbp_supplement",
)


def get_player_feature_cutoff(game):
    """Return the target game's information cutoff."""

    kickoff = parse_kickoff_utc(game)

    return kickoff - timedelta(
        minutes=FEATURE_CUTOFF_MINUTES
    )


def validate_timestamp(value, field_name):
    """Reject missing, invalid or timezone-naive timestamps."""

    if value is None:
        return None

    try:
        return _utc_datetime(
            value,
            field_name=field_name,
        )

    except (TypeError, ValueError):
        return None


def assess_player_feature_availability(
    game,
    source_evidence=None,
    historical_games=None,
    snapshot_captured_at=None,
):
    """Assess supplied timestamp evidence without approving model use."""

    source_evidence = source_evidence or {}
    historical_games = historical_games or []

    blockers = []
    validated_sources = {}

    result = {
        "game_id": game.get("game_id"),
        "availability_schema_version": (
            AVAILABILITY_SCHEMA_VERSION
        ),
        "feature_cutoff_utc": None,
        "timestamp_checks_passed": False,
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
        "validated_sources": [],
        "verified_historical_games": 0,
        "blockers": blockers,
    }

    try:
        cutoff = get_player_feature_cutoff(game)

    except (TypeError, ValueError):
        blockers.append("invalid_target_kickoff")
        return result

    result["feature_cutoff_utc"] = (
        cutoff.isoformat()
    )

    target_id = game.get("game_id")

    if not target_id:
        blockers.append("missing_target_game_id")

    # Validate snapshot capture time.

    captured = validate_timestamp(
        snapshot_captured_at,
        "snapshot_captured_at",
    )

    if captured is None:
        blockers.append(
            "missing_or_invalid_snapshot_timestamp"
        )

    elif captured > cutoff:
        blockers.append(
            "snapshot_captured_after_cutoff"
        )

    # Require timestamp and version evidence
    # for every source.

    for source in REQUIRED_SOURCES:

        evidence = source_evidence.get(source)

        if not isinstance(evidence, dict):
            blockers.append(
                f"missing_source_evidence:{source}"
            )
            continue

        available_at = validate_timestamp(
            evidence.get("available_at"),
            f"{source}.available_at",
        )

        version = evidence.get("source_version")

        valid = True

        if available_at is None:
            blockers.append(
                f"missing_source_timestamp:{source}"
            )
            valid = False

        elif available_at > cutoff:
            blockers.append(
                f"source_after_cutoff:{source}"
            )
            valid = False

        elif (
            captured is not None
            and available_at > captured
        ):
            blockers.append(
                f"source_after_snapshot:{source}"
            )
            valid = False

        if not isinstance(version, str) or not version.strip():
            blockers.append(
                f"missing_source_version:{source}"
            )
            valid = False

        if valid:
            validated_sources[source] = available_at

    result["validated_sources"] = sorted(
        validated_sources
    )

    # Reuse existing cutoff assertion only after
    # explicitly checking for missing timestamps.

    if validated_sources:

        try:
            assert_feature_timestamps_before_cutoff(
                validated_sources,
                cutoff,
            )

        except (TypeError, ValueError):
            blockers.append(
                "existing_cutoff_assertion_failed"
            )

    # Historical game completion evidence.

    if not historical_games:
        blockers.append(
            "historical_game_lineage_unavailable"
        )

    seen_game_ids = set()

    for historical in historical_games:

        historical_id = historical.get("game_id")

        if not historical_id:
            blockers.append(
                "missing_historical_game_id"
            )
            continue

        if historical_id == target_id:
            blockers.append(
                "current_game_in_historical_inputs"
            )
            continue

        if historical_id in seen_game_ids:
            blockers.append(
                f"duplicate_historical_game:{historical_id}"
            )
            continue

        seen_game_ids.add(historical_id)

        completed = validate_timestamp(
            historical.get("game_completed_at_utc"),
            "game_completed_at_utc",
        )

        available = validate_timestamp(
            historical.get("stats_available_at_utc"),
            "stats_available_at_utc",
        )

        if completed is None:
            blockers.append(
                f"missing_game_completion:{historical_id}"
            )
            continue

        if available is None:
            blockers.append(
                f"missing_stats_availability:{historical_id}"
            )
            continue

        if completed > cutoff:
            blockers.append(
                f"game_completed_after_cutoff:{historical_id}"
            )
            continue

        if available > cutoff:
            blockers.append(
                f"stats_available_after_cutoff:{historical_id}"
            )
            continue

        if available < completed:
            blockers.append(
                f"stats_timestamp_before_completion:{historical_id}"
            )
            continue

        if captured is not None and available > captured:
            blockers.append(
                f"stats_available_after_snapshot:{historical_id}"
            )
            continue

        result["verified_historical_games"] += 1

    result["timestamp_checks_passed"] = (
        len(blockers) == 0
    )

    # Timestamp checks alone do not prove that
    # feature values were derived from these exact
    # historical records or immutable snapshots.

    blockers.append(
        "feature_lineage_not_yet_verified"
    )

    return result
