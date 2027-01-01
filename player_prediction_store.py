"""Transactional in-memory synthetic output storage."""

from player_prediction_schema import (
    create_synthetic_database,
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

from player_prediction_storage_config import (
    TABLE_NAMES,
)

from historical_completion_evidence import (
    parse_aware_utc,
)

VERSION = "1.0.0"


def normalize_row(row):

    normalized = {}

    for key, value in row.items():

        if key.endswith("_utc") and value is not None:

            parsed = parse_aware_utc(value)

            if parsed is None:

                raise ValueError(
                    f"Invalid timestamp: {key}"
                )

            value = parsed.isoformat()

        normalized[key] = value

    return normalized


class SyntheticPredictionStore:

    def __init__(self):

        self._connection = create_synthetic_database()

        self.closed = False

    def __enter__(self):

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):

        self.close()

    def close(self):

        if not self.closed:

            self._connection.close()

            self.closed = True

    def _require_open(self):

        if self.closed:

            raise RuntimeError(
                "Storage connection is closed"
            )

    def _rows(self, query, parameters=None):

        self._require_open()

        cursor = self._connection.execute(
            query,
            parameters or [],
        )

        columns = [
            item[0]
            for item in cursor.description
        ]

        return [
            normalize_row(
                dict(zip(columns, row))
            )
            for row in cursor.fetchall()
        ]

    def _insert(self, table, row):

        if table not in TABLE_NAMES:

            raise ValueError(
                "Unsupported storage table"
            )

        columns = list(row)

        placeholders = ", ".join(
            ["?"] * len(columns)
        )

        self._connection.execute(
            f"""
            INSERT INTO {table} (
                {", ".join(columns)}
            )
            VALUES ({placeholders})
            """,
            list(row.values()),
        )

    def _insert_or_verify(
        self,
        table,
        key,
        row,
    ):

        allowed_keys = {
            "prediction_models": "model_id",
            "prediction_runs": "run_id",
        }

        if allowed_keys.get(table) != key:

            raise ValueError(
                "Unsupported metadata identity"
            )

        existing = self._rows(
            f"""
            SELECT *
            FROM {table}
            WHERE {key} = ?
            """,
            [row[key]],
        )

        if existing:

            if existing[0] != normalize_row(row):

                raise ValueError(
                    f"Conflicting metadata: {table}"
                )

            return

        self._insert(table, row)

    def get_record(self, record_id):

        rows = self._rows(
            """
            SELECT *
            FROM prediction_records
            WHERE record_id = ?
            """,
            [record_id],
        )

        return rows[0] if rows else None

    def get_version_history(
        self,
        logical_record_id,
    ):

        return self._rows(
            """
            SELECT *
            FROM prediction_records
            WHERE logical_record_id = ?
            ORDER BY record_version
            """,
            [logical_record_id],
        )

    def get_record_bundle(self, record_id):

        record = self.get_record(record_id)

        if record is None:

            raise KeyError(record_id)

        return {
            "record": record,

            "distribution_records": self._rows(
                """
                SELECT *
                FROM prediction_distributions
                WHERE record_id = ?
                ORDER BY quantile
                """,
                [record_id],
            ),

            "feature_provenance": self._rows(
                """
                SELECT *
                FROM prediction_feature_provenance
                WHERE record_id = ?
                ORDER BY feature_id
                """,
                [record_id],
            ),

            "evidence_links": self._rows(
                """
                SELECT *
                FROM prediction_evidence_links
                WHERE record_id = ?
                ORDER BY evidence_record_id
                """,
                [record_id],
            ),

            "model": self._rows(
                """
                SELECT *
                FROM prediction_models
                WHERE model_id = ?
                """,
                [record["model_id"]],
            )[0],

            "run": self._rows(
                """
                SELECT *
                FROM prediction_runs
                WHERE run_id = ?
                """,
                [record["run_id"]],
            )[0],
        }

    def table_counts(self):

        return {
            table: self._connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            for table in TABLE_NAMES
        }

    def save(
        self,
        package,
        model,
        run,
        features,
        evidence,
    ):

        self._require_open()

        record = package["record"]

        canonical_model = (
            build_synthetic_model_metadata(
                model_id=model["model_id"],
                model_name=model["model_name"],
                model_version=model["model_version"],
                model_family=model["model_family"],
            )
        )

        canonical_run = (
            build_synthetic_run_metadata(
                run_id=run["run_id"],
                created_at_utc=run["created_at_utc"],
                validation_tier=run["validation_tier"],
            )
        )

        if model != canonical_model:

            raise ValueError(
                "Invalid model metadata"
            )

        if normalize_row(run) != canonical_run:

            raise ValueError(
                "Invalid execution metadata"
            )

        validate_metadata_alignment(
            package,
            model,
            run,
        )

        predecessor = None

        if record["previous_record_id"] is not None:

            predecessor = self.get_record(
                record["previous_record_id"]
            )

            if predecessor is None:

                raise ValueError(
                    "Previous record is not stored"
                )

        distribution_rows = package[
            "distribution_records"
        ]

        quantiles = {
            row["quantile"]: row["quantile_value"]
            for row in distribution_rows
        }

        if len(quantiles) != len(distribution_rows):

            raise ValueError(
                "Duplicate distribution quantile"
            )

        canonical = build_synthetic_output_record(
            game_id=record["game_id"],
            player_id=record["player_id"],
            position=record["position"],
            target_name=record["target_name"],
            model_id=record["model_id"],
            run_id=record["run_id"],
            validation_tier=package["validation_tier"],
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

        if package != canonical:

            raise ValueError(
                "Output package contract mismatch"
            )

        record_id = record["record_id"]

        provenance = sorted(
            build_feature_provenance(
                record_id,
                features,
            ),
            key=lambda row: row["feature_id"],
        )

        evidence_links = sorted(
            build_evidence_links(
                record_id,
                evidence,
            ),
            key=lambda row: row["evidence_record_id"],
        )

        existing = self.get_record(record_id)

        if existing is not None:

            bundle = self.get_record_bundle(
                record_id
            )

            expected_bundle = {
                "record": normalize_row(record),
                "distribution_records": distribution_rows,
                "feature_provenance": provenance,
                "evidence_links": evidence_links,
                "model": canonical_model,
                "run": canonical_run,
            }

            if bundle != expected_bundle:

                raise ValueError(
                    "Conflicting existing output record"
                )

            return {
                "record_id": record_id,
                "storage_status": "already_present",
                "permanent_storage": False,
            }

        history = self.get_version_history(
            record["logical_record_id"]
        )

        validate_version_chain(
            history + [record]
        )

        self._connection.execute(
            "BEGIN TRANSACTION"
        )

        try:

            self._insert_or_verify(
                "prediction_models",
                "model_id",
                model,
            )

            self._insert_or_verify(
                "prediction_runs",
                "run_id",
                run,
            )

            self._insert(
                "prediction_records",
                record,
            )

            for row in distribution_rows:

                self._insert(
                    "prediction_distributions",
                    row,
                )

            for row in provenance:

                self._insert(
                    "prediction_feature_provenance",
                    row,
                )

            for row in evidence_links:

                self._insert(
                    "prediction_evidence_links",
                    row,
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
            "record_id": record_id,
            "storage_status": "stored",
            "permanent_storage": False,
        }


def require_real_storage_execution():

    raise PermissionError(
        "Real statistical output storage is not authorized."
    )
