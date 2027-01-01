"""Synthetic outcome reconciliation and storage."""

from historical_completion_evidence import (
    parse_aware_utc,
)

from player_prediction_outcomes import (
    build_synthetic_outcome,
    validate_outcome_history,
)

from player_prediction_store import (
    SyntheticPredictionStore,
)

VERSION = "1.0.0"

IDENTITY_FIELDS = (
    "game_id",
    "player_id",
    "target_name",
)


def assess_outcome_reconciliation(
    record,
    outcome,
):

    reasons = []

    for field in IDENTITY_FIELDS:

        if record[field] != outcome[field]:

            reasons.append(
                f"{field}_mismatch"
            )

    if record["synthetic"] is not True:

        reasons.append(
            "nonsynthetic_output"
        )

    if outcome["synthetic"] is not True:

        reasons.append(
            "nonsynthetic_outcome"
        )

    kickoff = parse_aware_utc(
        record["reference_kickoff_utc"]
    )

    observed = parse_aware_utc(
        outcome["observed_at_utc"]
    )

    if kickoff is None or observed is None:

        reasons.append(
            "invalid_observation_chronology"
        )

    elif observed <= kickoff:

        reasons.append(
            "outcome_not_after_kickoff"
        )

    return {
        "record_id": record["record_id"],
        "outcome_id": outcome["outcome_id"],
        "structural_match": not reasons,
        "reasons": tuple(reasons),
        "game_completion_verified": False,
        "outcome_publication_verified": False,
        "outcome_authenticated": False,
        "empirical_validation_complete": False,
        "production_validated": False,
        "reconciliation_version": VERSION,
    }


class SyntheticOutcomeStore(
    SyntheticPredictionStore
):

    def get_outcome(self, outcome_id):

        rows = self._rows(
            """
            SELECT *
            FROM prediction_actual_outcomes
            WHERE outcome_id = ?
            """,
            [outcome_id],
        )

        return rows[0] if rows else None

    def get_outcome_history(
        self,
        game_id,
        player_id,
        target_name,
    ):

        return self._rows(
            """
            SELECT *
            FROM prediction_actual_outcomes
            WHERE game_id = ?
              AND player_id = ?
              AND target_name = ?
            ORDER BY outcome_version
            """,
            [
                game_id,
                player_id,
                target_name,
            ],
        )

    def save_outcome(
        self,
        record_id,
        outcome,
    ):

        self._require_open()

        record = self.get_record(record_id)

        if record is None:

            raise ValueError(
                "Stored output record required"
            )

        canonical = build_synthetic_outcome(
            game_id=outcome["game_id"],
            player_id=outcome["player_id"],
            target_name=outcome["target_name"],
            observed_value=outcome["observed_value"],
            observed_at_utc=outcome["observed_at_utc"],
            source_version=outcome["source_version"],
            outcome_version=outcome["outcome_version"],
        )

        if outcome != canonical:

            raise ValueError(
                "Outcome contract mismatch"
            )

        assessment = assess_outcome_reconciliation(
            record,
            outcome,
        )

        if not assessment["structural_match"]:

            raise ValueError(
                str(assessment["reasons"])
            )

        existing = self.get_outcome(
            outcome["outcome_id"]
        )

        if existing is not None:

            if existing != outcome:

                raise ValueError(
                    "Conflicting existing outcome"
                )

            return {
                "outcome_id": outcome["outcome_id"],
                "storage_status": "already_present",
                "permanent_storage": False,
            }

        history = self.get_outcome_history(
            outcome["game_id"],
            outcome["player_id"],
            outcome["target_name"],
        )

        validate_outcome_history(
            history + [outcome]
        )

        self._connection.execute(
            "BEGIN TRANSACTION"
        )

        try:

            self._insert(
                "prediction_actual_outcomes",
                outcome,
            )

            self._connection.execute(
                "COMMIT"
            )

        except Exception:

            self._connection.execute(
                "ROLLBACK"
            )

            raise

        return {
            "outcome_id": outcome["outcome_id"],
            "storage_status": "stored",
            "permanent_storage": False,
        }
