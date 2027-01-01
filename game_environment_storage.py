"""Game environment storage preparation and lineage."""

import hashlib
import json

from pathlib import Path

import duckdb

from game_environment_source import KEYS

from player_source_fingerprint import (
    build_season_fingerprint,
)

DB_PATH = Path("data/nfl_intelligence.duckdb")

VERSION = "1.0.0"

FAMILIES = (
    "volume",
    "pace",
    "tendencies",
    "script",
    "efficiency",
    "scoring",
    "schedule",
    "weather",
    "offensive_line",
    "personnel",
)

ACTUAL_TABLES = {
    family: f"environment_actual_{family}"
    for family in FAMILIES
}

HISTORY_TABLES = {
    family: f"environment_history_{family}"
    for family in (*FAMILIES, "opponent")
}

CONTEXT_TABLE = "environment_feature_context"

REGISTRY_TABLE = "environment_feature_registry"

BUILD_MANIFEST = "environment_build_manifest"

SOURCE_MANIFEST = "environment_source_manifest"

DEPENDENCY_TABLES = (
    "defense_feature_context",
    "game_weather_history",
    "participation_advanced_actuals",
    "participation_injury_reports",
)

CODE_FILES = (
    "game_environment_source.py",
    "game_environment_metrics.py",
    "game_environment_external.py",
    "game_environment_history.py",
    "game_environment_storage.py",
    "research_pbp.py",
    "prediction_features.py",
    "prediction_pbp_archive.py",
    "team_identity.py",
)


def file_sha256(path):

    digest = hashlib.sha256()

    with Path(path).open("rb") as stream:

        for block in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):

            digest.update(block)

    return digest.hexdigest()


def hash_dependency_table(
    connection,
    table,
    season,
):

    digest = hashlib.sha256()

    schema = connection.execute(
        f"DESCRIBE {table}"
    ).fetchall()

    digest.update(
        json.dumps(
            schema,
            default=str,
        ).encode("utf-8")
    )

    cursor = connection.execute(
        f"""
        SELECT to_json(t) AS row_json
        FROM {table} t
        WHERE season = ?
        ORDER BY row_json
        """,
        [season],
    )

    count = 0

    while True:

        rows = cursor.fetchmany(1000)

        if not rows:
            break

        for row in rows:

            digest.update(
                row[0].encode("utf-8")
            )

            digest.update(b"\n")

            count += 1

    return {
        "row_count": count,
        "sha256": digest.hexdigest(),
    }


def build_environment_fingerprint(season):

    dependencies = {}

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        for table in DEPENDENCY_TABLES:

            dependencies[table] = (
                hash_dependency_table(
                    connection,
                    table,
                    season,
                )
            )

    details = {
        "season": int(season),
        "fingerprint_version": VERSION,
        "core_source": build_season_fingerprint(
            season
        ),
        "dependency_tables": dependencies,
        "code_hashes": {
            filename: file_sha256(filename)
            for filename in CODE_FILES
        },
    }

    payload = json.dumps(
        details,
        sort_keys=True,
        default=str,
        separators=(",", ":"),
    )

    return {
        "season": int(season),
        "fingerprint_version": VERSION,
        "season_fingerprint": hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest(),
        "source_details": details,
        "publication_time_verified": False,
        "model_training_eligible": False,
    }


def validate_environment_datasets(datasets):

    season = datasets["season"]

    context = datasets["context"]

    if context.duplicated(KEYS).any():
        raise ValueError("Duplicate context")

    if context[KEYS].isna().any().any():
        raise ValueError("Null context keys")

    for layer in ("actuals", "history"):

        for family, frame in (
            datasets[layer].items()
        ):

            if frame.duplicated(KEYS).any():

                raise ValueError(
                    f"Duplicate keys: {layer}/{family}"
                )

            if frame[KEYS].isna().any().any():

                raise ValueError(
                    f"Null keys: {layer}/{family}"
                )

            if not frame["season"].eq(season).all():

                raise ValueError(
                    "Unexpected season"
                )

            matched = frame[KEYS].merge(
                context[KEYS],
                on=KEYS,
                how="left",
                indicator=True,
            )

            if not matched["_merge"].eq("both").all():

                raise ValueError(
                    f"Orphan records: {layer}/{family}"
                )

            for flag in (
                "publication_time_verified",
                "pregame_feature_eligible",
                "model_training_eligible",
            ):

                if not frame[flag].eq(False).all():

                    raise ValueError(
                        f"Invalid eligibility: {flag}"
                    )

            if not frame["research_only"].eq(True).all():

                raise ValueError(
                    "Non-research record detected"
                )

    registry = datasets["registry"]

    if registry.duplicated(
        ["feature_family", "feature_name"]
    ).any():

        raise ValueError(
            "Duplicate feature registry records"
        )

    for flag in (
        "publication_time_verified",
        "pregame_feature_eligible",
        "model_training_eligible",
    ):

        if not registry[flag].eq(False).all():

            raise ValueError(
                "Invalid registry eligibility"
            )


def prepare_environment_storage(datasets):

    validate_environment_datasets(
        datasets
    )

    tables = {}

    for family, frame in (
        datasets["actuals"].items()
    ):

        tables[
            ACTUAL_TABLES[family]
        ] = frame.copy()

    for family, frame in (
        datasets["history"].items()
    ):

        tables[
            HISTORY_TABLES[family]
        ] = frame.copy()

    tables[CONTEXT_TABLE] = (
        datasets["context"].copy()
    )

    tables[REGISTRY_TABLE] = (
        datasets["registry"].copy()
    )

    return tables
