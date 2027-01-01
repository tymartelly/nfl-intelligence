"""Central feature engine source fingerprints."""

import hashlib
import json

from pathlib import Path

import duckdb

from central_feature_registry import (
    DB_PATH,
    build_central_registry,
)

VERSION = "1.0.0"

SOURCE_MANIFESTS = (
    "player_feature_source_manifest",
    "participation_source_manifest",
    "defense_source_manifest",
    "environment_source_manifest",
)

SUPPORTING_TABLES = (
    "player_feature_context",
    "player_feature_availability",
    "player_historical_actuals",
    "defense_feature_context",
    "environment_feature_context",
    "player_feature_registry",
    "participation_feature_registry",
    "defense_feature_registry",
    "environment_feature_registry",
)

CODE_FILES = (
    "central_feature_registry.py",
    "central_matchup_spine.py",
    "central_player_features.py",
    "central_defensive_features.py",
    "central_environment_features.py",
    "central_weather_features.py",
    "central_temporal_validation.py",
    "central_dataset_safety.py",
    "central_feature_quality.py",
    "central_quality_audit.py",
    "central_player_outcomes.py",
    "central_position_dataset.py",
    "central_source_fingerprint.py",
    "central_category_catalog.py",
    "sync_central_features.py",
    "central_feature_writer.py",
)


def quote(identifier):

    return (
        '"'
        + str(identifier).replace('"', '""')
        + '"'
    )


def digest_json(payload):

    encoded = json.dumps(
        payload,
        sort_keys=True,
        default=str,
        ensure_ascii=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(
        encoded
    ).hexdigest()


def fingerprint_code():

    records = {}

    for filename in CODE_FILES:

        path = Path(filename)

        if not path.is_file():

            raise FileNotFoundError(
                filename
            )

        records[filename] = (
            hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
        )

    return {
        "files": records,
        "sha256": digest_json(records),
    }


def fingerprint_table(
    connection,
    table,
    season,
    *,
    hash_content=False,
):

    schema = connection.execute(
        f"DESCRIBE {quote(table)}"
    ).fetchdf()

    columns = schema[
        "column_name"
    ].tolist()

    parameters = []

    where = ""

    if "season" in columns:

        where = "WHERE season = ?"

        parameters.append(season)

    count = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM {quote(table)}
        {where}
        """,
        parameters,
    ).fetchall()[0][0]

    result = {
        "table": table,
        "records": count,
        "schema_sha256": digest_json(
            schema.to_dict("records")
        ),
        "season_filtered":
            "season" in columns,
        "content_sha256": None,
    }

    if hash_content:

        rows = connection.execute(
            f"""
            SELECT to_json(t)
            FROM (
                SELECT *
                FROM {quote(table)}
                {where}
            ) t
            ORDER BY 1
            """,
            parameters,
        )

        digest = hashlib.sha256()

        while True:

            batch = rows.fetchmany(1000)

            if not batch:

                break

            for row in batch:

                value = str(row[0]).encode(
                    "utf-8"
                )

                digest.update(
                    len(value).to_bytes(
                        8, "big"
                    )
                )

                digest.update(value)

        result["content_sha256"] = (
            digest.hexdigest()
        )

    return result


def build_central_fingerprint(
    season,
    registry=None,
):

    if registry is None:

        registry = build_central_registry()

    source_tables = set(
        registry.loc[
            registry["candidate_feature"]
            & registry[
                "physical_column_resolved"
            ],
            "source_table",
        ].dropna()
    )

    source_tables.update(
        SUPPORTING_TABLES
    )

    source_tables.update(
        SOURCE_MANIFESTS
    )

    details = {}

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        existing = {
            row[0]
            for row in connection.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        missing = source_tables - existing

        if missing:

            raise ValueError(
                f"Missing source tables: "
                f"{sorted(missing)}"
            )

        for table in sorted(source_tables):

            hash_content = (
                table in SOURCE_MANIFESTS
                or table in SUPPORTING_TABLES
            )

            details[table] = (
                fingerprint_table(
                    connection,
                    table,
                    season,
                    hash_content=hash_content,
                )
            )

    code = fingerprint_code()

    payload = {
        "season": season,
        "fingerprint_version": VERSION,
        "duckdb_version": duckdb.__version__,
        "source_tables": details,
        "code_sha256": code["sha256"],
    }

    return {
        **payload,
        "season_fingerprint":
            digest_json(payload),
        "code_files": code["files"],
        "source_lineage_verified": False,
        "research_only": True,
        "model_training_eligible": False,
        "pregame_feature_eligible": False,
    }
