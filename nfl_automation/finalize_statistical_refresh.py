
from pathlib import Path
from datetime import datetime, timezone

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import traceback

import duckdb
import pandas as pd

from nfl_automation import rebuild_serving_inputs as ingestion
from nfl_automation import statistical_checkpoint as checkpoint
from nfl_automation import verify_refresh as verification

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "data/current/nfl_current.duckdb"
ARCHIVE = ROOT / "data/nfl_intelligence.duckdb"
STATE = ROOT / "data/current/feature_rebuilds/step7"

SEASON = 2026

TASKS = (
    "NFL Intelligence - Daily Statistics",
    "NFL Intelligence - Roster and Schedule Sync",
    "NFL Intelligence - Injury Reports",
)

COMPONENTS = (
    "defense_against_positions",
    "offensive_epa",
    "defensive_epa",
    "opponent_defense",
    "target_share",
    "red_zone_usage",
    "offensive_tendencies",
    "season_average",
)

def utc_now():

    return datetime.now(timezone.utc).isoformat()

def digest(path):

    with Path(path).open("rb") as handle:

        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest()

def save_json(path, payload):

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary = path.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(
            payload,
            indent=2,
            default=str
        ),
        encoding="utf-8"
    )

    temporary.replace(path)

def load_json(path):

    return json.loads(
        Path(path).read_text(
            encoding="utf-8"
        )
    )

def quote(name):

    return '"' + str(name).replace('"', '""') + '"'

def run_command(arguments):

    print(
        "Executing:",
        subprocess.list2cmdline(
            [str(value) for value in arguments]
        ),
        flush=True
    )

    subprocess.run(
        [str(value) for value in arguments],
        cwd=ROOT,
        check=True
    )

def python_script(filename, *arguments):

    run_command([
        sys.executable,
        str(ROOT / filename),
        *arguments
    ])

def powershell(command):

    run_command([
        "powershell.exe",
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        "$ErrorActionPreference='Stop'; " + command
    ])

def table_columns(connection, table):

    return [
        row[0]
        for row in connection.execute(
            f"DESCRIBE {quote(table)}"
        ).fetchall()
    ]

def completed_games(connection):

    cutoff = checkpoint.latest_fully_completed_week(connection)

    return connection.execute("""
        SELECT
            COUNT(DISTINCT game_id),
            MAX(week)
        FROM schedules
        WHERE season = 2026
          AND game_type = 'REG'
          AND home_score IS NOT NULL
          AND away_score IS NOT NULL
          AND week <= ?
    """, [cutoff]).fetchall()[0]

def assert_no_wal(path):

    if Path(str(path) + ".wal").exists():

        raise RuntimeError(
            f"Active WAL detected: {path}"
        )

def preserve_history(candidate, original, tables):

    with duckdb.connect(
        str(candidate),
        read_only=True
    ) as connection:

        escaped = str(original).replace("'", "''")

        connection.execute(
            f"ATTACH '{escaped}' AS original (READ_ONLY)"
        )

        for table in tables:

            columns = table_columns(
                connection,
                table
            )

            if "season" not in columns:

                continue

            identifier = quote(table)

            old = (
                f"SELECT * FROM original.main.{identifier} "
                "WHERE season IS DISTINCT FROM 2026"
            )

            new = (
                f"SELECT * FROM main.{identifier} "
                "WHERE season IS DISTINCT FROM 2026"
            )

            difference = connection.execute(
                f"""
                SELECT COUNT(*)
                FROM (
                    ({old} EXCEPT ALL {new})
                    UNION ALL
                    ({new} EXCEPT ALL {old})
                )
                """
            ).fetchall()[0][0]

            if difference:

                raise RuntimeError(
                    f"Historical records changed: {table}"
                )

    return True


def replace_season(connection, table, frame, keys):

    if frame.empty:
        raise ValueError(f"Empty replacement: {table}")

    if not frame["season"].eq(SEASON).all():
        raise ValueError(f"Invalid season: {table}")

    if frame[keys].isna().any().any():
        raise ValueError(f"Missing keys: {table}")

    if frame.duplicated(keys).any():
        raise ValueError(f"Duplicate keys: {table}")

    columns = table_columns(connection, table)

    missing = set(columns) - set(frame.columns)

    if missing:
        raise ValueError(
            f"{table}: missing physical columns "
            f"{sorted(missing)}"
        )

    for flag in (
        "model_training_eligible",
        "pregame_feature_eligible",
        "publication_time_verified"
    ):

        if flag in frame:

            if frame[flag].fillna(False).any():

                raise ValueError(
                    f"Unexpected eligibility flag: "
                    f"{table}.{flag}"
                )

    frame = frame[columns].copy()

    selected = ", ".join(
        quote(column) for column in columns
    )

    connection.register(
        "_step7_incoming",
        frame
    )

    try:

        connection.execute(
            f"DELETE FROM {quote(table)} "
            "WHERE season = 2026"
        ).fetchall()

        connection.execute(
            f"""
            INSERT INTO {quote(table)}
            ({selected})
            SELECT {selected}
            FROM _step7_incoming
            """
        ).fetchall()

        rows = connection.execute(
            f"""
            SELECT COUNT(*)
            FROM {quote(table)}
            WHERE season = 2026
            """
        ).fetchall()

        count = rows[0][0]

        if count != len(frame):

            raise RuntimeError(
                f"Materialization mismatch: {table}"
            )

        difference = connection.execute(
            f"""
            SELECT COUNT(*)
            FROM (
                (
                    SELECT {selected}
                    FROM {quote(table)}
                    WHERE season = 2026

                    EXCEPT ALL

                    SELECT {selected}
                    FROM _step7_incoming
                )

                UNION ALL

                (
                    SELECT {selected}
                    FROM _step7_incoming

                    EXCEPT ALL

                    SELECT {selected}
                    FROM {quote(table)}
                    WHERE season = 2026
                )
            )
            """
        ).fetchall()[0][0]

        if difference:

            raise RuntimeError(
                f"Inserted records differ from "
                f"validated source: {table}"
            )

    except Exception:

        # The caller owns the transaction and rollback.
        # Do not mask the original error with unregister.
        raise

    else:

        connection.unregister(
            "_step7_incoming"
        )

    print(
        f"{table}: {count:,} records materialized",
        flush=True
    )

    return count



def align_defense(candidate, defense):

    from defense_game_context import align_position_defense

    original_connect = duckdb.connect

    def candidate_connect(
        database=":memory:",
        *args,
        **kwargs
    ):

        if str(database) != ":memory:":

            resolved = Path(database).resolve()

            if resolved in (
                LIVE.resolve(),
                ARCHIVE.resolve()
            ):

                database = str(candidate)

                kwargs["read_only"] = True

        return original_connect(
            database,
            *args,
            **kwargs
        )

    duckdb.connect = candidate_connect

    try:

        return align_position_defense(
            defense
        )

    finally:

        duckdb.connect = original_connect

def materialize_defense(candidate, defense):

    defense = align_defense(
        candidate,
        defense
    )

    keys = [
        "season",
        "game_id",
        "defense_team",
        "model_position"
    ]

    with duckdb.connect(
        str(candidate)
    ) as connection:

        connection.execute(
            "BEGIN TRANSACTION"
        )

        try:

            count = replace_season(
                connection,
                "defense_actual_position",
                defense,
                keys
            )

            games, week = completed_games(
                connection
            )

            if count != games * 8:

                raise RuntimeError(
                    "Incomplete position-defense coverage"
                )

            connection.execute("COMMIT").fetchall()

        except Exception:

            connection.execute("ROLLBACK").fetchall()

            raise

        connection.execute("CHECKPOINT").fetchall()

    return count

def validate_serving_tables(candidate):

    with duckdb.connect(
        str(candidate),
        read_only=True
    ) as connection:

        games, week = completed_games(
            connection
        )

        if not games or not week:

            raise RuntimeError(
                "No completed regular-season games"
            )

        counts = {}

        for table in (
            "player_stats",
            "team_stats",
            "prediction_pbp_archive",
            "prediction_pbp_supplement",
            "defense_actual_position"
        ):

            count = connection.execute(
                f"SELECT COUNT(*) FROM {quote(table)} "
                "WHERE season = 2026"
            ).fetchall()[0][0]

            if count <= 0:

                raise RuntimeError(
                    f"Missing serving records: {table}"
                )

            counts[table] = count

        if counts["defense_actual_position"] != games * 8:

            raise RuntimeError(
                "Incomplete defensive position data"
            )

        coverage = {}

        for table in (
            "player_feature_context",
            "defense_feature_context",
            "central_feature_context"
        ):

            count, maximum = connection.execute(
                f"""
                SELECT COUNT(*), MAX(week)
                FROM {quote(table)}
                WHERE season = 2026
                """
            ).fetchall()[0]

            coverage[table] = {
                "records": count,
                "latest_week": maximum,
                "current": maximum == week
            }

        return {
            "completed_games": games,
            "latest_completed_week": week,
            "serving_counts": counts,
            "research_feature_coverage": coverage,
            "research_features_current": all(
                item["current"]
                for item in coverage.values()
            )
        }

def verify_models():

    return verification.verify_models()

def verify_archive(expected):

    if digest(ARCHIVE) != expected:

        raise RuntimeError(
            "Protected archive fingerprint changed"
        )

def publish(
    candidate,
    live_hash,
    archive_hash,
    directory
):

    verify_archive(archive_hash)

    assert_no_wal(LIVE)
    assert_no_wal(candidate)

    if digest(LIVE) != live_hash:

        raise RuntimeError(
            "Live database changed during candidate build"
        )

    backup = directory / "live_before_publication.duckdb"

    shutil.copy2(
        LIVE,
        backup
    )

    if digest(backup) != live_hash:

        raise RuntimeError(
            "Publication backup verification failed"
        )

    candidate_hash = digest(candidate)

    temporary = LIVE.with_name(
        "nfl_current.step7_publish.duckdb"
    )

    shutil.copy2(
        candidate,
        temporary
    )

    if digest(temporary) != candidate_hash:

        raise RuntimeError(
            "Publication copy verification failed"
        )

    replaced = False

    try:

        if digest(LIVE) != live_hash:

            raise RuntimeError(
                "Live database changed before publication"
            )

        os.replace(
            temporary,
            LIVE
        )

        replaced = True

        if digest(LIVE) != candidate_hash:

            raise RuntimeError(
                "Published fingerprint mismatch"
            )

        validate_serving_tables(LIVE)

        verify_archive(archive_hash)

    except Exception:

        if replaced:

            recovery = LIVE.with_name(
                "nfl_current.step7_recovery.duckdb"
            )

            shutil.copy2(
                backup,
                recovery
            )

            os.replace(
                recovery,
                LIVE
            )

            if digest(LIVE) != live_hash:

                raise RuntimeError(
                    "Rollback verification failed"
                )

        raise

    return {
        "published": True,
        "backup": str(backup),
        "backup_sha256": live_hash,
        "published_sha256": candidate_hash
    }

def build_candidate(directory, reuse=False):

    candidate = (
        directory
        / "nfl_final_candidate.duckdb"
    )

    live_hash = digest(LIVE)

    if reuse:

        previous = load_json(
            STATE / "latest_ingestion_test.json"
        )

        if previous["status"] != "ISOLATED_INGESTION_PASS":

            raise RuntimeError(
                "Previous ingestion test did not pass"
            )

        source = Path(previous["candidate"])

        if digest(source) != previous["candidate_sha256"]:

            raise RuntimeError(
                "Previous candidate changed"
            )

        shutil.copy2(
            source,
            candidate
        )

        defense_path = Path(
            previous["defense"]["output"]
        )

        if digest(defense_path) != previous["defense"]["sha256"]:

            raise RuntimeError(
                "Defensive checkpoint changed"
            )

        defense = pd.read_parquet(
            defense_path
        )

        # Ensure the previous candidate has not
        # fallen behind the live source tables.

        with duckdb.connect(
            str(candidate),
            read_only=True
        ) as connection:

            escaped = str(LIVE).replace("'", "''")

            connection.execute(
                f"ATTACH '{escaped}' AS live_source "
                "(READ_ONLY)"
            )

            for table in (
                "player_stats",
                "team_stats",
                "schedules"
            ):

                identifier = quote(table)

                old = (
                    f"SELECT * FROM main.{identifier}"
                )

                new = (
                    f"SELECT * FROM "
                    f"live_source.main.{identifier}"
                )

                difference = connection.execute(
                    f"""
                    SELECT COUNT(*) FROM (
                        ({old} EXCEPT ALL {new})
                        UNION ALL
                        ({new} EXCEPT ALL {old})
                    )
                    """
                ).fetchall()[0][0]

                if difference:

                    raise RuntimeError(
                        f"Checkpoint is stale: {table}"
                    )

        pbp_report = previous["pbp"]

    else:

        shutil.copy2(
            LIVE,
            candidate
        )

        if digest(candidate) != live_hash:

            raise RuntimeError(
                "Candidate copy mismatch"
            )

        pbp_report = ingestion.ingest_pbp(
            candidate,
            directory
        )

        defense = ingestion.build_defense(
            candidate
        )

    records = materialize_defense(
        candidate,
        defense
    )

    return candidate, {
        "pbp": pbp_report,
        "defensive_records_materialized": records,
        "reused_verified_ingestion": reuse
    }

def runtime_gate(candidate):

    result = validate_serving_tables(
        candidate
    )

    if not result["research_features_current"]:

        raise RuntimeError(
            "Player, defensive or central research "
            "features require a new materialization. "
            "Publication blocked rather than serving "
            "a partially refreshed dataset."
        )

    return result

def run(reuse=False, publish_live=False):

    STATE.mkdir(
        parents=True,
        exist_ok=True
    )

    run_id = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%S%fZ")

    directory = STATE / "finalization" / run_id

    directory.mkdir(
        parents=True,
        exist_ok=False
    )

    report = {
        "season": SEASON,
        "components": COMPONENTS,
        "component_count": len(COMPONENTS),
        "weather_enabled": False,
        "historical_matchups_enabled": False,
        "automatic_model_training": False,
        "previous_season_fallback": False,
        "experimental_projection_only": True,
        "independent_validation_established": False,
        "started_at_utc": utc_now(),
        "status": "STARTED",
        "database_published": False,
        "scheduled_tasks_reactivated": False,
        "website_runtime_verified": False
    }

    archive_hash = digest(ARCHIVE)
    live_hash = digest(LIVE)

    try:

        assert_no_wal(LIVE)

        report["models_before"] = verify_models()

        print(
            "CHECKPOINT 1: Model verification complete",
            flush=True
        )

        candidate, build = build_candidate(
            directory,
            reuse=reuse
        )

        report["build"] = build

        report["candidate"] = str(candidate)

        print(
            "CHECKPOINT 2: Serving inputs materialized",
            flush=True
        )

        preserve_history(
            candidate,
            LIVE,
            (
                "prediction_pbp_archive",
                "prediction_pbp_supplement",
                "defense_actual_position",
                "player_stats",
                "team_stats",
                "schedules"
            )
        )

        report["historical_records_preserved"] = True

        report["validation"] = runtime_gate(
            candidate
        )

        print(
            "CHECKPOINT 3: Data coverage verified",
            flush=True
        )

        report["models_after"] = verify_models()

        if report["models_before"] != report["models_after"]:

            raise RuntimeError(
                "Model artifacts or contracts changed"
            )

        verify_archive(archive_hash)

        report["protected_archive_unchanged"] = True

        report["models_preserved"] = True

        report["candidate_sha256"] = digest(
            candidate
        )

        if publish_live:

            report["publication"] = publish(
                candidate,
                live_hash,
                archive_hash,
                directory
            )

            report["database_published"] = True

            checkpoint.advance_published_checkpoint(
                report["publication"],
                report["validation"],
                archive_hash
            )

            report["statistical_checkpoint_advanced"] = True

        else:

            if digest(LIVE) != live_hash:

                raise RuntimeError(
                    "Live database changed unexpectedly"
                )

        report["status"] = (
            "SERVING_INPUT_PUBLICATION_PASS"
            if publish_live
            else "SERVING_INPUT_CANDIDATE_PASS"
        )

        print(
            "CHECKPOINT 4:",
            report["status"],
            flush=True
        )

    except Exception as error:

        report["status"] = "FAILED"

        report["error"] = str(error)

        report["traceback"] = traceback.format_exc()

        raise

    finally:

        report["finished_at_utc"] = utc_now()

        save_json(
            directory / "final_report.json",
            report
        )

        save_json(
            STATE / "latest_finalization.json",
            report
        )

        print()
        print("=== STEP 7 FINALIZATION SUMMARY ===")
        print("Status:", report["status"])
        print("Season: 2026 ONLY")
        print("Statistical components: 8")
        print("Weather: EXCLUDED")
        print("Historical matchups: EXCLUDED")
        print("Automatic model training: DISABLED")

        print(
            "Database published:",
            report["database_published"]
        )

        print(
            "Website runtime verified:",
            report["website_runtime_verified"]
        )

        print(
            "Scheduled tasks reactivated:",
            report["scheduled_tasks_reactivated"]
        )

        print(
            "Report:",
            directory / "final_report.json"
        )

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--reuse-ingestion",
        action="store_true"
    )

    parser.add_argument(
        "--publish",
        action="store_true"
    )

    args = parser.parse_args()

    run(
        reuse=args.reuse_ingestion,
        publish_live=args.publish
    )
