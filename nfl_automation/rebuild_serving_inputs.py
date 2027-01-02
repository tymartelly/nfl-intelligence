
from pathlib import Path
from datetime import datetime, timezone

import hashlib
import json
import shutil
import traceback

import duckdb
import pandas as pd

from prediction_pbp_archive import (
    archive_pbp_file,
    PBP_PROJECTION_COLUMNS
)

from pbp_supplement_archive import (
    archive_supplement_file,
    REQUIRED_SUPPLEMENT_COLUMNS,
    OPTIONAL_SUPPLEMENT_COLUMNS
)

from player_usage import build_player_game_usage

from defense_position import calculate_position_defense

ROOT = Path(__file__).resolve().parents[1]

LIVE = ROOT / "data/current/nfl_current.duckdb"
ARCHIVE = ROOT / "data/nfl_intelligence.duckdb"

STATE = ROOT / "data/current/feature_rebuilds/step7"

SEASON = 2026

def digest(path):

    with Path(path).open("rb") as file:

        return hashlib.file_digest(
            file, "sha256"
        ).hexdigest()

def utc_now():

    return datetime.now(
        timezone.utc
    ).isoformat()

def require_candidate(path):

    path = Path(path).resolve()

    if path in (
        LIVE.resolve(),
        ARCHIVE.resolve()
    ):

        raise PermissionError(
            "Ingestion must use an isolated candidate."
        )

    if not path.is_relative_to(
        STATE.resolve()
    ):

        raise PermissionError(
            "Candidate outside Step 7 working directory."
        )

    if not path.is_file():

        raise FileNotFoundError(path)

    return path

def verified_pbp_source():

    report = json.loads(
        (
            STATE
            / "latest_refresh_verification.json"
        ).read_text(encoding="utf-8")
    )

    evidence = report[
        "source_verification"
    ]["verified"]["play_by_play"]

    source = Path(evidence["path"])

    assert source.is_file()

    assert digest(source) == evidence["sha256"]

    manifest = json.loads(
        Path(evidence["report"]).read_text(
            encoding="utf-8"
        )
    )

    matches = [
        item
        for item in manifest["results"]
        if item.get("dataset") == "play_by_play"
        and item.get("staged_status") == "staged_verified"
        and item.get("content_sha256") == evidence["sha256"]
    ]

    assert len(matches) == 1

    return source, evidence

def prepare_pbp(source, directory):

    frame = pd.read_csv(
        source,
        low_memory=False
    )

    required = set(
        PBP_PROJECTION_COLUMNS
    ) | set(
        REQUIRED_SUPPLEMENT_COLUMNS
    )

    missing = required - set(frame.columns)

    if missing:

        raise ValueError(
            f"Missing PBP fields: {sorted(missing)}"
        )

    frame = frame.loc[
        frame["season"].eq(SEASON)
    ].copy()

    assert not frame.empty

    keys = [
        "season",
        "game_id",
        "play_id"
    ]

    assert not frame[keys].isna().any().any()

    assert not frame.duplicated(keys).any()

    assert frame["season"].eq(SEASON).all()

    supplement_columns = (
        list(REQUIRED_SUPPLEMENT_COLUMNS)
        + list(OPTIONAL_SUPPLEMENT_COLUMNS)
    )

    for column in supplement_columns:

        if column in frame and column != "game_id":

            frame[column] = pd.to_numeric(
                frame[column],
                errors="raise"
            )

    destination = directory / "pbp_2026.parquet"

    frame.to_parquet(
        destination,
        index=False
    )

    return destination, frame

def verify_game_coverage(database, frame):

    from nfl_automation.statistical_checkpoint import (
        latest_fully_completed_week
    )

    with duckdb.connect(
        str(database),
        read_only=True
    ) as connection:

        cutoff = latest_fully_completed_week(connection)

        games = connection.execute("""
            SELECT game_id
            FROM schedules
            WHERE season = 2026
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
              AND week <= ?
        """, [cutoff]).fetchall()

    completed = {
        row[0] for row in games
    }

    missing = completed - set(
        frame["game_id"]
    )

    if missing:

        raise ValueError(
            f"Completed games missing PBP: {sorted(missing)}"
        )

    return len(completed)

def ingest_pbp(database, directory):

    database = require_candidate(database)

    source, evidence = verified_pbp_source()

    parquet, frame = prepare_pbp(
        source,
        directory
    )

    completed = verify_game_coverage(
        database,
        frame
    )

    source_version = (
        "verified-csv-sha256:"
        + evidence["sha256"]
    )

    archive_result = archive_pbp_file(
        parquet,
        SEASON,
        source_version=source_version,
        retrieved_at_utc=evidence["retrieved_at_utc"],
        database_path=database,
        memory_limit="512MB",
        temp_directory=directory / "duckdb_temp"
    )

    supplement_result = archive_supplement_file(
        parquet,
        SEASON,
        source_version=source_version,
        retrieved_at_utc=evidence["retrieved_at_utc"],
        database_path=database,
        temp_directory=directory / "duckdb_temp",
        memory_limit="512MB"
    )

    assert (
        archive_result.source_file_sha256
        == supplement_result.source_file_sha256
    )

    assert (
        archive_result.archived_row_count
        == supplement_result.archived_row_count
        == len(frame)
    )

    source_hash = archive_result.source_file_sha256

    with duckdb.connect(
        str(database),
        read_only=True
    ) as connection:

        joined = connection.execute("""
            SELECT COUNT(*)
            FROM prediction_pbp_archive a
            JOIN prediction_pbp_supplement s
              ON a.season = s.season
             AND a.game_id = s.game_id
             AND a.play_id = s.play_id
             AND a.source_file_sha256 =
                 s.source_file_sha256
            WHERE a.season = 2026
              AND a.source_file_sha256 = ?
        """, [source_hash]).fetchone()[0]

    assert joined == len(frame)

    return {
        "completed_games": completed,
        "source_csv_sha256": evidence["sha256"],
        "derived_parquet_sha256": source_hash,
        "archive_rows": archive_result.archived_row_count,
        "supplement_rows": supplement_result.archived_row_count,
        "joined_rows": joined,
        "archive_created": archive_result.created,
        "supplement_created": supplement_result.created
    }

def build_defense(database):

    database = require_candidate(database)

    usage = build_player_game_usage(
        database_path=database,
        start_season=SEASON,
        end_season=SEASON
    )

    assert not usage.empty

    assert usage["season"].eq(SEASON).all()

    from team_identity import normalize_team

    usage = usage.copy()

    if "team_normalized" not in usage.columns:

        if "team" not in usage.columns:

            raise ValueError(
                "Missing source team column"
            )

        usage["team_normalized"] = (
            usage["team"].map(normalize_team)
        )

    if usage["team_normalized"].isna().any():

        raise ValueError(
            "Unresolved normalized team identities"
        )

    print(
        "Team identity normalization: PASS",
        flush=True
    )

    defense = calculate_position_defense(usage)

    keys = [
        "season",
        "game_id",
        "defense_team",
        "model_position"
    ]

    assert not defense.empty

    assert defense["season"].eq(SEASON).all()

    assert not defense[keys].isna().any().any()

    assert not defense.duplicated(keys).any()

    assert not defense[
        "model_training_eligible"
    ].any()

    assert not defense[
        "pregame_feature_eligible"
    ].any()

    return defense

def run():

    STATE.mkdir(
        parents=True,
        exist_ok=True
    )

    run_id = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%S%fZ")

    directory = (
        STATE
        / "ingestion_tests"
        / run_id
    )

    directory.mkdir(
        parents=True,
        exist_ok=False
    )

    candidate = (
        directory
        / "nfl_ingestion_candidate.duckdb"
    )

    archive_before = digest(ARCHIVE)
    live_before = digest(LIVE)

    report = {
        "season": SEASON,
        "statistical_components": 8,
        "required_prediction_routes": 10,
        "weather_enabled": False,
        "historical_matchups_enabled": False,
        "automatic_model_training": False,
        "live_database_published": False,
        "started_at_utc": utc_now(),
        "status": "STARTED"
    }

    try:

        if Path(str(LIVE) + ".wal").exists():

            raise RuntimeError(
                "Live database has a WAL file. "
                "Close active database writers first."
            )

        print(
            "Creating isolated database candidate",
            flush=True
        )

        shutil.copy2(
            LIVE,
            candidate
        )

        assert digest(candidate) == live_before

        assert digest(LIVE) == live_before

        print(
            "Ingesting verified 2026 play-by-play",
            flush=True
        )

        report["pbp"] = ingest_pbp(
            candidate,
            directory
        )

        print(
            "Calculating 2026 defensive position statistics",
            flush=True
        )

        defense = build_defense(candidate)

        defense_path = (
            directory
            / "defense_position_candidate.parquet"
        )

        defense.to_parquet(
            defense_path,
            index=False
        )

        report["defense"] = {
            "records": len(defense),
            "games": int(
                defense["game_id"].nunique()
            ),
            "positions": sorted(
                defense["model_position"].unique()
            ),
            "output": str(defense_path),
            "sha256": digest(defense_path),
            "materialized_into_database": False
        }

        assert digest(ARCHIVE) == archive_before

        assert digest(LIVE) == live_before

        report["protected_archive_unchanged"] = True

        report["live_database_unchanged"] = True

        report["candidate"] = str(candidate)

        report["candidate_sha256"] = digest(candidate)

        report["status"] = "ISOLATED_INGESTION_PASS"

        report["finished_at_utc"] = utc_now()

        print()
        print("=== STEP 7 INGESTION TEST SUMMARY ===")
        print("Season: 2026 ONLY")
        print("Statistical components: 8")
        print("Required prediction routes: 10")

        print(
            "Completed games:",
            report["pbp"]["completed_games"]
        )

        print(
            "PBP archive rows:",
            report["pbp"]["archive_rows"]
        )

        print(
            "PBP supplement rows:",
            report["pbp"]["supplement_rows"]
        )

        print(
            "Verified joined rows:",
            report["pbp"]["joined_rows"]
        )

        print(
            "Defensive position records:",
            len(defense)
        )

        print("Weather: EXCLUDED")
        print("Historical matchups: EXCLUDED")
        print("Automatic model training: DISABLED")
        print("Protected archive unchanged: True")
        print("Live database unchanged: True")
        print("Isolated ingestion: PASS")
        print("Live publication: NOT PERFORMED")
        print("Scheduled tasks: UNCHANGED")

    except Exception as exc:

        report["status"] = "FAILED"

        report["error"] = str(exc)

        report["traceback"] = traceback.format_exc()

        raise

    finally:

        report_path = directory / "report.json"

        report_path.write_text(
            json.dumps(
                report,
                indent=2,
                default=str
            ),
            encoding="utf-8"
        )

        (
            STATE
            / "latest_ingestion_test.json"
        ).write_text(
            json.dumps(
                report,
                indent=2,
                default=str
            ),
            encoding="utf-8"
        )

        print("Report:", report_path)

if __name__ == "__main__":

    run()
