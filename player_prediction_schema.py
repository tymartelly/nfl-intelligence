"""Synthetic statistical output database schemas."""

import duckdb

from player_prediction_storage_config import (
    TABLE_NAMES,
    SCHEMA_VERSION,
)

SCHEMA_STATEMENTS = (

    """
    CREATE TABLE prediction_runs (
        run_id VARCHAR PRIMARY KEY,
        created_at_utc TIMESTAMPTZ NOT NULL,
        validation_tier VARCHAR NOT NULL,
        schema_version VARCHAR NOT NULL,
        synthetic BOOLEAN NOT NULL CHECK (synthetic),
        training_authorized BOOLEAN NOT NULL
            CHECK (NOT training_authorized),
        prediction_authorized BOOLEAN NOT NULL
            CHECK (NOT prediction_authorized)
    )
    """,

    """
    CREATE TABLE prediction_models (
        model_id VARCHAR PRIMARY KEY,
        model_name VARCHAR NOT NULL,
        model_version VARCHAR NOT NULL,
        model_family VARCHAR NOT NULL,
        synthetic BOOLEAN NOT NULL CHECK (synthetic),
        fitted BOOLEAN NOT NULL CHECK (NOT fitted),
        empirically_validated BOOLEAN NOT NULL
            CHECK (NOT empirically_validated)
    )
    """,

    """
    CREATE TABLE prediction_records (
        record_id VARCHAR PRIMARY KEY,
        logical_record_id VARCHAR NOT NULL,
        record_version INTEGER NOT NULL
            CHECK (record_version >= 1),
        previous_record_id VARCHAR
            REFERENCES prediction_records(record_id),
        run_id VARCHAR NOT NULL
            REFERENCES prediction_runs(run_id),
        model_id VARCHAR NOT NULL
            REFERENCES prediction_models(model_id),
        game_id VARCHAR NOT NULL,
        player_id VARCHAR NOT NULL,
        position VARCHAR NOT NULL
            CHECK (position IN ('QB','RB','WR','TE')),
        target_name VARCHAR NOT NULL,
        created_at_utc TIMESTAMPTZ NOT NULL,
        reference_kickoff_utc TIMESTAMPTZ NOT NULL,
        reference_cutoff_utc TIMESTAMPTZ NOT NULL,
        expected_value DOUBLE NOT NULL
            CHECK (isfinite(expected_value)),
        median_value DOUBLE NOT NULL
            CHECK (isfinite(median_value)),
        standard_deviation DOUBLE NOT NULL
            CHECK (
                isfinite(standard_deviation)
                AND standard_deviation >= 0
            ),
        synthetic BOOLEAN NOT NULL CHECK (synthetic),
        research_only BOOLEAN NOT NULL
            CHECK (research_only),
        pregame_eligible BOOLEAN NOT NULL
            CHECK (NOT pregame_eligible),
        production_eligible BOOLEAN NOT NULL
            CHECK (NOT production_eligible),
        UNIQUE (logical_record_id, record_version),
        CHECK (
            reference_cutoff_utc =
            reference_kickoff_utc - INTERVAL '60 minutes'
        ),
        CHECK (created_at_utc <= reference_cutoff_utc),
        CHECK (
            (record_version = 1 AND previous_record_id IS NULL)
            OR
            (record_version > 1 AND previous_record_id IS NOT NULL)
        )
    )
    """,

    """
    CREATE TABLE prediction_distributions (
        record_id VARCHAR NOT NULL
            REFERENCES prediction_records(record_id),
        quantile DOUBLE NOT NULL
            CHECK (quantile > 0 AND quantile < 1),
        quantile_value DOUBLE NOT NULL
            CHECK (isfinite(quantile_value)),
        PRIMARY KEY (record_id, quantile)
    )
    """,

    """
    CREATE TABLE prediction_feature_provenance (
        record_id VARCHAR NOT NULL
            REFERENCES prediction_records(record_id),
        feature_id VARCHAR NOT NULL,
        feature_version VARCHAR NOT NULL,
        source_version VARCHAR NOT NULL,
        lineage_verified BOOLEAN NOT NULL
            CHECK (NOT lineage_verified),
        PRIMARY KEY (record_id, feature_id)
    )
    """,

    """
    CREATE TABLE prediction_evidence_links (
        record_id VARCHAR NOT NULL
            REFERENCES prediction_records(record_id),
        evidence_record_id VARCHAR NOT NULL,
        evidence_type VARCHAR NOT NULL,
        evidence_verified BOOLEAN NOT NULL
            CHECK (NOT evidence_verified),
        PRIMARY KEY (record_id, evidence_record_id)
    )
    """,

    """
    CREATE TABLE prediction_actual_outcomes (
        outcome_id VARCHAR PRIMARY KEY,
        game_id VARCHAR NOT NULL,
        player_id VARCHAR NOT NULL,
        target_name VARCHAR NOT NULL,
        outcome_version INTEGER NOT NULL
            CHECK (outcome_version >= 1),
        observed_value DOUBLE NOT NULL
            CHECK (isfinite(observed_value)),
        observed_at_utc TIMESTAMPTZ NOT NULL,
        source_version VARCHAR NOT NULL,
        synthetic BOOLEAN NOT NULL CHECK (synthetic),
        UNIQUE (
            game_id,
            player_id,
            target_name,
            outcome_version
        )
    )
    """,

    """
    CREATE TABLE prediction_evaluations (
        evaluation_id VARCHAR PRIMARY KEY,
        record_id VARCHAR NOT NULL
            REFERENCES prediction_records(record_id),
        outcome_id VARCHAR NOT NULL
            REFERENCES prediction_actual_outcomes(outcome_id),
        metric_name VARCHAR NOT NULL,
        metric_value DOUBLE NOT NULL
            CHECK (isfinite(metric_value)),
        evaluated_at_utc TIMESTAMPTZ NOT NULL,
        synthetic BOOLEAN NOT NULL CHECK (synthetic),
        production_validated BOOLEAN NOT NULL
            CHECK (NOT production_validated)
    )
    """,
)


def get_schema_definitions():

    return {
        "schema_version": SCHEMA_VERSION,
        "table_names": TABLE_NAMES,
        "statements": SCHEMA_STATEMENTS,
        "permanent_schema_authorized": False,
    }


def create_synthetic_database():

    connection = duckdb.connect(":memory:")

    try:

        connection.execute("BEGIN TRANSACTION")

        for statement in SCHEMA_STATEMENTS:

            connection.execute(statement)

        connection.execute("COMMIT")

    except Exception:

        connection.close()
        raise

    return connection
