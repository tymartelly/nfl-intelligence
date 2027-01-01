"""Synthetic evaluation record storage contracts."""

from historical_completion_evidence import (
    parse_aware_utc,
)

from player_prediction_identity import (
    stable_identifier,
)

from player_prediction_records import (
    finite_number,
)

from player_prediction_reconciliation import (
    SyntheticOutcomeStore,
    assess_outcome_reconciliation,
)

VERSION = "1.0.0"

SUPPORTED_METRICS = (
    "absolute_error",
    "squared_error",
    "signed_error",
    "pinball_loss",
    "brier_score",
    "log_loss",
)


def build_synthetic_evaluation(
    *,
    record,
    outcome,
    metric_name,
    metric_value,
    evaluated_at_utc,
):

    assessment = assess_outcome_reconciliation(
        record,
        outcome,
    )

    if not assessment["structural_match"]:

        raise ValueError(
            "Output and outcome identities disagree"
        )

    if metric_name not in SUPPORTED_METRICS:

        raise ValueError(
            "Unsupported evaluation metric"
        )

    value = finite_number(
        metric_value,
        "metric_value",
    )

    if metric_name != "signed_error":

        if value < 0:

            raise ValueError(
                "Metric cannot be negative"
            )

    if metric_name == "brier_score":

        if value > 1:

            raise ValueError(
                "Brier score must be between zero and one"
            )

    evaluated = parse_aware_utc(
        evaluated_at_utc
    )

    observed = parse_aware_utc(
        outcome["observed_at_utc"]
    )

    if evaluated is None or observed is None:

        raise ValueError(
            "Invalid evaluation timestamp"
        )

    if evaluated < observed:

        raise ValueError(
            "Evaluation predates observed outcome"
        )

    evaluation_id = stable_identifier(
        "synthetic_evaluation_v1",
        {
            "record_id": record["record_id"],
            "outcome_id": outcome["outcome_id"],
            "metric_name": metric_name,
        },
    )

    return {
        "evaluation_id": evaluation_id,
        "record_id": record["record_id"],
        "outcome_id": outcome["outcome_id"],
        "metric_name": metric_name,
        "metric_value": value,
        "evaluated_at_utc": evaluated.isoformat(),
        "synthetic": True,
        "production_validated": False,
    }


class SyntheticEvaluationStore(
    SyntheticOutcomeStore
):

    def get_evaluations(self, record_id):

        return self._rows(
            """
            SELECT *
            FROM prediction_evaluations
            WHERE record_id = ?
            ORDER BY outcome_id, metric_name
            """,
            [record_id],
        )

    def save_evaluation(
        self,
        evaluation,
    ):

        self._require_open()

        record = self.get_record(
            evaluation["record_id"]
        )

        outcome = self.get_outcome(
            evaluation["outcome_id"]
        )

        if record is None or outcome is None:

            raise ValueError(
                "Stored output and outcome required"
            )

        canonical = build_synthetic_evaluation(
            record=record,
            outcome=outcome,
            metric_name=evaluation["metric_name"],
            metric_value=evaluation["metric_value"],
            evaluated_at_utc=evaluation[
                "evaluated_at_utc"
            ],
        )

        if evaluation != canonical:

            raise ValueError(
                "Evaluation contract mismatch"
            )

        existing = self._rows(
            """
            SELECT *
            FROM prediction_evaluations
            WHERE evaluation_id = ?
            """,
            [evaluation["evaluation_id"]],
        )

        if existing:

            if existing[0] != evaluation:

                raise ValueError(
                    "Conflicting existing evaluation"
                )

            return {
                "evaluation_id": evaluation[
                    "evaluation_id"
                ],
                "storage_status": "already_present",
                "permanent_storage": False,
            }

        self._connection.execute(
            "BEGIN TRANSACTION"
        )

        try:

            self._insert(
                "prediction_evaluations",
                evaluation,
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
            "evaluation_id": evaluation[
                "evaluation_id"
            ],
            "storage_status": "stored",
            "permanent_storage": False,
        }


def require_real_evaluation_execution():

    raise PermissionError(
        "Real historical evaluation is not authorized."
    )
