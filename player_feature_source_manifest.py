
import re

from datetime import datetime, timezone

from player_source_fingerprint import (
    canonical_json,
    sha256_json,
    FINGERPRINT_VERSION,
)

from player_feature_storage_config import (
    MANIFEST_TABLE,
)


SOURCE_MANIFEST_TABLE = (
    "player_feature_source_manifest"
)

SOURCE_MANIFEST_VERSION = "1.0.0"


def create_source_manifest(connection):

    connection.execute(f"""
        CREATE TABLE IF NOT EXISTS
        {SOURCE_MANIFEST_TABLE} (
            build_id VARCHAR PRIMARY KEY,
            season INTEGER NOT NULL,
            captured_at_utc VARCHAR NOT NULL,
            season_fingerprint VARCHAR NOT NULL,
            fingerprint_version VARCHAR NOT NULL,
            feature_code_sha256 VARCHAR NOT NULL,
            source_details_json VARCHAR NOT NULL,
            source_manifest_version VARCHAR NOT NULL,
            source_lineage_verified BOOLEAN NOT NULL
        )
    """).fetchall()


def validate_fingerprint(fingerprint, season):

    if fingerprint["season"] != season:
        raise ValueError("Fingerprint season mismatch")

    if (
        fingerprint["fingerprint_version"]
        != FINGERPRINT_VERSION
    ):
        raise ValueError("Fingerprint version mismatch")

    for field in (
        "season_fingerprint",
        "feature_code_sha256",
    ):

        if not re.fullmatch(
            r"[0-9a-f]{64}",
            fingerprint[field],
        ):
            raise ValueError(
                f"Invalid SHA-256: {field}"
            )

    payload = {
        key: fingerprint[key]
        for key in (
            "season",
            "fingerprint_version",
            "garbage_time_filter_version",
            "duckdb_version",
            "feature_code_sha256",
            "sources",
        )
    }

    if (
        sha256_json(payload)
        != fingerprint["season_fingerprint"]
    ):
        raise ValueError(
            "Fingerprint payload integrity mismatch"
        )

    if (
        sha256_json(
            fingerprint["feature_module_hashes"]
        )
        != fingerprint["feature_code_sha256"]
    ):
        raise ValueError(
            "Feature code fingerprint mismatch"
        )

    for field in (
        "source_lineage_verified",
        "pregame_feature_eligible",
        "model_training_eligible",
    ):

        if fingerprint.get(field) is not False:
            raise ValueError(
                f"Invalid eligibility flag: {field}"
            )


def record_source_fingerprint(
    connection,
    build_id,
    season,
    fingerprint,
):

    """
    Record a fingerprint inside the caller's
    existing storage transaction.

    This function does not commit transactions.
    """

    validate_fingerprint(
        fingerprint,
        season,
    )

    build = connection.execute(f"""
        SELECT
            season,
            storage_mode,
            pregame_feature_eligible,
            model_training_eligible,
            source_lineage_verified
        FROM {MANIFEST_TABLE}
        WHERE build_id = ?
    """, [build_id]).fetchall()

    if len(build) != 1:
        raise ValueError(
            "Matching player feature build not found"
        )

    if build[0] != (
        season,
        "historical_research_only",
        False,
        False,
        False,
    ):
        raise ValueError(
            "Invalid player feature build"
        )

    create_source_manifest(connection)

    existing = connection.execute(f"""
        SELECT COUNT(*)
        FROM {SOURCE_MANIFEST_TABLE}
        WHERE build_id = ?
    """, [build_id]).fetchall()[0][0]

    if existing:
        raise ValueError(
            "Build fingerprint already recorded"
        )

    connection.execute(f"""
        INSERT INTO {SOURCE_MANIFEST_TABLE}
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [
        build_id,
        season,
        datetime.now(timezone.utc).isoformat(),
        fingerprint["season_fingerprint"],
        fingerprint["fingerprint_version"],
        fingerprint["feature_code_sha256"],
        canonical_json(fingerprint),
        SOURCE_MANIFEST_VERSION,
        False,
    ]).fetchall()


def get_latest_build_fingerprint(
    connection,
    season,
):

    tables = {
        row[0]
        for row in connection.execute(
            "SHOW TABLES"
        ).fetchall()
    }

    if MANIFEST_TABLE not in tables:
        return None

    builds = connection.execute(f"""
        SELECT build_id, created_at_utc
        FROM {MANIFEST_TABLE}
        WHERE season = ?
        ORDER BY
            created_at_utc DESC,
            build_id DESC
        LIMIT 1
    """, [season]).fetchall()

    if not builds:
        return None

    build_id, created_at = builds[0]

    result = {
        "build_id": build_id,
        "season": season,
        "created_at_utc": created_at,
        "season_fingerprint": None,
        "fingerprint_version": None,
        "fingerprint_available": False,
    }

    if SOURCE_MANIFEST_TABLE not in tables:
        return result

    rows = connection.execute(f"""
        SELECT
            season_fingerprint,
            fingerprint_version
        FROM {SOURCE_MANIFEST_TABLE}
        WHERE build_id = ?
          AND season = ?
    """, [
        build_id,
        season,
    ]).fetchall()

    if rows:

        result.update({
            "season_fingerprint": rows[0][0],
            "fingerprint_version": rows[0][1],
            "fingerprint_available": True,
        })

    return result


def assess_season_update(
    connection,
    season,
    current_fingerprint,
):

    validate_fingerprint(
        current_fingerprint,
        season,
    )

    previous = get_latest_build_fingerprint(
        connection,
        season,
    )

    if previous is None:

        status = "new_season"
        action = "build"

    elif not previous["fingerprint_available"]:

        status = "baseline_missing"
        action = "rebuild"

    elif (
        previous["fingerprint_version"]
        != current_fingerprint["fingerprint_version"]
    ):

        status = "fingerprint_version_changed"
        action = "review"

    elif (
        previous["season_fingerprint"]
        != current_fingerprint["season_fingerprint"]
    ):

        status = "source_changed"
        action = "rebuild"

    else:

        status = "unchanged"
        action = "skip"

    return {
        "season": season,
        "status": status,
        "action": action,
        "previous_build": previous,
        "current_fingerprint":
            current_fingerprint["season_fingerprint"],
        "pregame_feature_eligible": False,
        "model_training_eligible": False,
    }
