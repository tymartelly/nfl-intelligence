"""Integrity auditing for synthetic statistical output storage."""

from collections import defaultdict

from historical_completion_evidence import (
    parse_aware_utc,
)

from player_prediction_storage_config import (
    TABLE_NAMES,
)

from player_prediction_identity import (
    validate_version_chain,
)

from player_prediction_records import (
    build_synthetic_output_record,
)

from player_prediction_metadata import (
    build_synthetic_model_metadata,
    build_synthetic_run_metadata,
    validate_metadata_alignment,
)

from player_prediction_provenance import (
    build_feature_provenance,
    build_evidence_links,
)

from player_prediction_outcomes import (
    validate_outcome_history,
)

from player_prediction_reconciliation import (
    assess_outcome_reconciliation,
)

from player_prediction_evaluation_records import (
    build_synthetic_evaluation,
    SyntheticEvaluationStore,
)

VERSION = "1.0.0"


def require_synthetic_store(store):

    if not isinstance(
        store,
        SyntheticEvaluationStore,
    ):

        raise PermissionError(
            "Only synthetic evaluation storage is supported"
        )

    store._require_open()


def audit_storage_integrity(store):

    require_synthetic_store(store)

    issues = []

    def check(label, function):

        try:

            result = function()

            if result is False:

                raise ValueError(
                    "Validation returned false"
                )

        except Exception as exc:

            issues.append({
                "check": label,
                "error": str(exc),
            })

    tables = {
        table: store._rows(
            f"SELECT * FROM {table}"
        )
        for table in TABLE_NAMES
    }

    records = tables["prediction_records"]

    models = {
        row["model_id"]: row
        for row in tables["prediction_models"]
    }

    runs = {
        row["run_id"]: row
        for row in tables["prediction_runs"]
    }

    record_index = {
        row["record_id"]: row
        for row in records
    }

    outcomes = {
        row["outcome_id"]: row
        for row in tables[
            "prediction_actual_outcomes"
        ]
    }

    record_groups = defaultdict(list)

    outcome_groups = defaultdict(list)

    outcome_matches = defaultdict(list)

    for record in records:

        record_groups[
            record["logical_record_id"]
        ].append(record)

        identity = tuple(
            record[key]
            for key in (
                "game_id",
                "player_id",
                "target_name",
            )
        )

        outcome_matches[identity].append(
            record
        )

    for outcome in outcomes.values():

        identity = tuple(
            outcome[key]
            for key in (
                "game_id",
                "player_id",
                "target_name",
            )
        )

        outcome_groups[identity].append(
            outcome
        )

    def require_equal(actual, expected):

        if actual != expected:

            raise ValueError(
                "Canonical contract mismatch"
            )

        return True

    # Validate all model metadata.

    for model_id, model in models.items():

        check(
            f"model:{model_id}",
            lambda model=model: require_equal(
                model,
                build_synthetic_model_metadata(
                    model_id=model["model_id"],
                    model_name=model["model_name"],
                    model_version=model["model_version"],
                    model_family=model["model_family"],
                ),
            ),
        )

    # Validate all execution metadata.

    for run_id, run in runs.items():

        check(
            f"run:{run_id}",
            lambda run=run: require_equal(
                run,
                build_synthetic_run_metadata(
                    run_id=run["run_id"],
                    created_at_utc=run["created_at_utc"],
                    validation_tier=run["validation_tier"],
                ),
            ),
        )

    # Validate complete output version chains.

    for logical_id, history in record_groups.items():

        check(
            f"version_chain:{logical_id}",
            lambda history=history:
                validate_version_chain(history),
        )

    def validate_record(record):

        record_id = record["record_id"]

        bundle = store.get_record_bundle(
            record_id
        )

        run = bundle["run"]

        model = bundle["model"]

        predecessor = record_index.get(
            record["previous_record_id"]
        )

        distributions = bundle[
            "distribution_records"
        ]

        quantiles = {
            row["quantile"]: row["quantile_value"]
            for row in distributions
        }

        if len(quantiles) != len(distributions):

            raise ValueError(
                "Duplicate quantiles"
            )

        canonical = build_synthetic_output_record(
            game_id=record["game_id"],
            player_id=record["player_id"],
            position=record["position"],
            target_name=record["target_name"],
            model_id=record["model_id"],
            run_id=record["run_id"],
            validation_tier=run["validation_tier"],
            created_at_utc=record["created_at_utc"],
            reference_kickoff_utc=record[
                "reference_kickoff_utc"
            ],
            expected_value=record["expected_value"],
            median_value=record["median_value"],
            standard_deviation=record[
                "standard_deviation"
            ],
            quantiles=quantiles,
            record_version=record["record_version"],
            previous_record=predecessor,
        )

        require_equal(
            record,
            canonical["record"],
        )

        require_equal(
            distributions,
            canonical["distribution_records"],
        )

        validate_metadata_alignment(
            canonical,
            model,
            run,
        )

        provenance = bundle[
            "feature_provenance"
        ]

        evidence = bundle[
            "evidence_links"
        ]

        require_equal(
            provenance,
            build_feature_provenance(
                record_id,
                provenance,
            ),
        )

        require_equal(
            evidence,
            build_evidence_links(
                record_id,
                evidence,
            ),
        )

        return True

    for record in records:

        check(
            f"output:{record['record_id']}",
            lambda record=record:
                validate_record(record),
        )

    # Detect missing parent records.

    for table in (
        "prediction_distributions",
        "prediction_feature_provenance",
        "prediction_evidence_links",
        "prediction_evaluations",
    ):

        for row in tables[table]:

            if row["record_id"] not in record_index:

                issues.append({
                    "check": f"orphan:{table}",
                    "error": row["record_id"],
                })

    # Validate outcome version histories.

    for identity, history in outcome_groups.items():

        check(
            f"outcome_history:{identity}",
            lambda history=history:
                validate_outcome_history(history),
        )

    # Require a structurally matching stored output.

    for outcome_id, outcome in outcomes.items():

        identity = tuple(
            outcome[key]
            for key in (
                "game_id",
                "player_id",
                "target_name",
            )
        )

        matching = outcome_matches.get(
            identity,
            [],
        )

        if not any(
            assess_outcome_reconciliation(
                record,
                outcome,
            )["structural_match"]
            for record in matching
        ):

            issues.append({
                "check": f"outcome:{outcome_id}",
                "error": "No matching stored output",
            })

    # Validate evaluation contracts.

    def validate_evaluation(evaluation):

        record = record_index[
            evaluation["record_id"]
        ]

        outcome = outcomes[
            evaluation["outcome_id"]
        ]

        canonical = build_synthetic_evaluation(
            record=record,
            outcome=outcome,
            metric_name=evaluation["metric_name"],
            metric_value=evaluation["metric_value"],
            evaluated_at_utc=evaluation[
                "evaluated_at_utc"
            ],
        )

        return require_equal(
            evaluation,
            canonical,
        )

    for evaluation in tables[
        "prediction_evaluations"
    ]:

        check(
            f"evaluation:{evaluation['evaluation_id']}",
            lambda evaluation=evaluation:
                validate_evaluation(evaluation),
        )

    # Detect unreferenced model and execution metadata.

    used_models = {
        row["model_id"]
        for row in records
    }

    used_runs = {
        row["run_id"]
        for row in records
    }

    for model_id in set(models) - used_models:

        issues.append({
            "check": "unreferenced_model",
            "error": model_id,
        })

    for run_id in set(runs) - used_runs:

        issues.append({
            "check": "unreferenced_run",
            "error": run_id,
        })

    counts = {
        table: len(rows)
        for table, rows in tables.items()
    }

    return {
        "integrity_version": VERSION,
        "tables_audited": len(tables),
        "table_counts": counts,
        "total_records": sum(counts.values()),
        "logical_record_groups": len(record_groups),
        "outcome_groups": len(outcome_groups),
        "integrity_passed": not issues,
        "issue_count": len(issues),
        "issues": issues,
        "synthetic_only": True,
        "permanent_storage_authorized": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "production_authorized": False,
    }


def require_storage_integrity(store):

    report = audit_storage_integrity(
        store
    )

    if not report["integrity_passed"]:

        raise ValueError(
            f"Storage integrity failed: {report['issues']}"
        )

    return report


def require_production_storage():

    raise PermissionError(
        "Production storage is not authorized."
    )
