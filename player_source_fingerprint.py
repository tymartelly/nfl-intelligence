
import hashlib
import json
import re

from pathlib import Path

import duckdb

from prediction_pbp_archive import feature_filter_version


DEFAULT_DB_PATH = Path("data/nfl_intelligence.duckdb")

FINGERPRINT_VERSION = "1.0.0"

SOURCE_TABLES = (
    "schedules",
    "player_stats",
    "prediction_pbp_archive",
    "prediction_pbp_supplement",
)

ARCHIVE_MANIFESTS = {
    "prediction_pbp_archive":
        "prediction_pbp_archive_manifest",
    "prediction_pbp_supplement":
        "prediction_pbp_supplement_manifest",
}

FEATURE_MODULES = (
    "team_identity.py",
    "player_identity.py",
    "player_usage.py",
    "player_opportunity.py",
    "research_pbp.py",
    "prediction_features.py",
    "prediction_pbp_archive.py",
    "player_situational_usage.py",
    "player_feature_base.py",
    "player_rolling_features.py",
    "player_season_features.py",
    "player_variability.py",
    "player_role_trends.py",
    "player_feature_registry.py",
    "player_feature_dataset.py",
)


def canonical_json(value):

    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=str,
        allow_nan=False,
    )


def sha256_json(value):

    return hashlib.sha256(
        canonical_json(value).encode("utf-8")
    ).hexdigest()


def quote_identifier(value):

    return '"' + value.replace('"', '""') + '"'


def get_feature_code_fingerprint():

    root = Path(__file__).resolve().parent

    module_hashes = {}

    for filename in FEATURE_MODULES:

        path = root / filename

        if not path.is_file():
            raise FileNotFoundError(path)

        module_hashes[filename] = (
            hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
        )

    return {
        "module_hashes": module_hashes,
        "sha256": sha256_json(module_hashes),
    }


def get_latest_archive_hash(
    connection,
    manifest_table,
    season,
):

    if manifest_table not in ARCHIVE_MANIFESTS.values():
        raise ValueError("Unsupported archive manifest")

    table_sql = quote_identifier(manifest_table)

    rows = connection.execute(f"""
        SELECT source_file_sha256
        FROM {table_sql}
        WHERE season = ?
        ORDER BY
            retrieved_at_utc DESC,
            source_file_sha256 DESC
        LIMIT 1
    """, [season]).fetchall()

    if not rows:
        raise ValueError(
            f"Missing archive manifest: "
            f"{manifest_table}, {season}"
        )

    digest = str(rows[0][0]).lower()

    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError(
            f"Invalid archive SHA-256: {manifest_table}"
        )

    return digest


def fingerprint_source_table(
    connection,
    table,
    season,
):

    if table not in SOURCE_TABLES:
        raise ValueError(
            f"Unsupported source table: {table}"
        )

    table_sql = quote_identifier(table)

    schema = connection.execute(f"""
        DESCRIBE SELECT *
        FROM {table_sql}
    """).fetchall()

    columns = [
        (row[0], row[1])
        for row in schema
    ]

    parameters = [season]

    conditions = ["season = ?"]

    archive_hash = None

    if table in ARCHIVE_MANIFESTS:

        archive_hash = get_latest_archive_hash(
            connection,
            ARCHIVE_MANIFESTS[table],
            season,
        )

        conditions.append(
            "source_file_sha256 = ?"
        )

        parameters.append(archive_hash)

    where_sql = " AND ".join(conditions)

    digest = hashlib.sha256()

    digest.update(
        canonical_json({
            "table": table,
            "season": season,
            "columns": columns,
            "archive_hash": archive_hash,
        }).encode("utf-8")
    )

    row_count = 0

    result = connection.execute(f"""
        SELECT row_json
        FROM (
            SELECT to_json(t) AS row_json
            FROM {table_sql} AS t
            WHERE {where_sql}
        ) AS source_rows
        ORDER BY row_json
    """, parameters)

    while True:

        rows = result.fetchmany(4096)

        if not rows:
            break

        for (row_json,) in rows:

            encoded = row_json.encode("utf-8")

            digest.update(
                len(encoded).to_bytes(8, "big")
            )

            digest.update(encoded)

            row_count += 1

    if row_count == 0:
        raise ValueError(
            f"Empty source: {table}, {season}"
        )

    return {
        "table": table,
        "season": season,
        "row_count": row_count,
        "column_count": len(columns),
        "archive_hash": archive_hash,
        "sha256": digest.hexdigest(),
    }


def build_season_fingerprint(
    season,
    database_path=DEFAULT_DB_PATH,
):

    season = int(season)

    database_path = Path(database_path)

    if not database_path.is_file():
        raise FileNotFoundError(database_path)

    connection = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        connection.execute("BEGIN TRANSACTION")

        sources = {}

        for table in SOURCE_TABLES:

            sources[table] = fingerprint_source_table(
                connection,
                table,
                season,
            )

        connection.execute("COMMIT")

    except Exception:

        connection.execute("ROLLBACK")
        raise

    finally:

        connection.close()

    feature_code = get_feature_code_fingerprint()

    payload = {
        "season": season,
        "fingerprint_version": FINGERPRINT_VERSION,
        "garbage_time_filter_version":
            feature_filter_version(),
        "duckdb_version": duckdb.__version__,
        "feature_code_sha256":
            feature_code["sha256"],
        "sources": sources,
    }

    return {
        **payload,
        "feature_module_hashes":
            feature_code["module_hashes"],
        "season_fingerprint": sha256_json(payload),
        "source_lineage_verified": False,
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
    }
