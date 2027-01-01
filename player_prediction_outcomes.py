"""Synthetic observed outcome record contracts."""

from historical_completion_evidence import (
    parse_aware_utc,
)

from player_prediction_identity import (
    stable_identifier,
    require_text,
)

from player_prediction_provenance import (
    require_synthetic_identifier,
)

from player_prediction_records import (
    finite_number,
    COUNT_TARGETS,
)

from player_prediction_storage_config import (
    POSITION_TARGETS,
)

VERSION = "1.0.0"

SUPPORTED_TARGETS = {
    target
    for targets in POSITION_TARGETS.values()
    for target in targets
}


def build_outcome_id(
    game_id,
    player_id,
    target_name,
    outcome_version,
):

    require_synthetic_identifier(
        game_id, "game_id"
    )

    require_synthetic_identifier(
        player_id, "player_id"
    )

    if target_name not in SUPPORTED_TARGETS:

        raise ValueError("Unsupported outcome target")

    if (
        type(outcome_version) is not int
        or outcome_version < 1
    ):

        raise ValueError("Invalid outcome version")

    return stable_identifier(
        "synthetic_observed_outcome_v1",
        {
            "game_id": game_id,
            "player_id": player_id,
            "target_name": target_name,
            "outcome_version": outcome_version,
        },
    )


def build_synthetic_outcome(
    *,
    game_id,
    player_id,
    target_name,
    observed_value,
    observed_at_utc,
    source_version,
    outcome_version=1,
):

    outcome_id = build_outcome_id(
        game_id,
        player_id,
        target_name,
        outcome_version,
    )

    value = finite_number(
        observed_value,
        "observed_value",
    )

    if not value.is_integer():

        raise ValueError(
            "Observed NFL counting statistics "
            "must be integers"
        )

    if target_name in COUNT_TARGETS:

        if value < 0:

            raise ValueError(
                "Observed counts cannot be negative"
            )

    observed = parse_aware_utc(
        observed_at_utc
    )

    if observed is None:

        raise ValueError(
            "Timezone-aware observation required"
        )

    require_text(
        source_version,
        "source_version",
    )

    return {
        "outcome_id": outcome_id,
        "game_id": game_id,
        "player_id": player_id,
        "target_name": target_name,
        "outcome_version": outcome_version,
        "observed_value": value,
        "observed_at_utc": observed.isoformat(),
        "source_version": source_version,
        "synthetic": True,
    }


def validate_outcome_history(outcomes):

    ordered = sorted(
        outcomes,
        key=lambda row: row["outcome_version"],
    )

    if not ordered:

        return True

    identity = tuple(
        ordered[0][key]
        for key in (
            "game_id",
            "player_id",
            "target_name",
        )
    )

    previous_time = None

    for version, row in enumerate(
        ordered,
        start=1,
    ):

        current_identity = tuple(
            row[key]
            for key in (
                "game_id",
                "player_id",
                "target_name",
            )
        )

        if current_identity != identity:

            raise ValueError(
                "Mixed outcome identities"
            )

        if row["outcome_version"] != version:

            raise ValueError(
                "Missing or duplicate outcome version"
            )

        canonical = build_synthetic_outcome(
            game_id=row["game_id"],
            player_id=row["player_id"],
            target_name=row["target_name"],
            observed_value=row["observed_value"],
            observed_at_utc=row["observed_at_utc"],
            source_version=row["source_version"],
            outcome_version=version,
        )

        if row != canonical:

            raise ValueError(
                "Outcome contract mismatch"
            )

        observed = parse_aware_utc(
            row["observed_at_utc"]
        )

        if (
            previous_time is not None
            and observed <= previous_time
        ):

            raise ValueError(
                "Outcome revision chronology invalid"
            )

        previous_time = observed

    return True


def require_real_outcome_storage():

    raise PermissionError(
        "Real outcome storage is not authorized."
    )
