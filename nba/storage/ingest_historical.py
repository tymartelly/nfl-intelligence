"""Verified 2026-27 NBA historical staging ingestion."""

import json
import hashlib
import re
import math
from collections import Counter
from datetime import datetime, timezone

import duckdb
import pandas as pd

from nba.config import NBA_DATA_DIR, NBA_SEASON
from nba.data.probe_game_data import ENDPOINTS
from nba.storage.probe_ingestion import parse_endpoint
from nba.storage.initialize import initialize_statistical_schema


ROOT = NBA_DATA_DIR / "raw" / NBA_SEASON / "historical_games"
REPORTS = NBA_DATA_DIR / "reports"
STAGING = NBA_DATA_DIR / "staging"

ALIASES = {
    "player_id": "personId",
    "team_id": "teamId",
    "source_position": "position",
    "source_comment": "comment",
    "rebounds": "reboundsTotal",
    "offensive_rebounds": "reboundsOffensive",
    "defensive_rebounds": "reboundsDefensive",
    "personal_fouls": "foulsPersonal",
    "plus_minus": "plusMinusPoints",
    "player_impact_estimate": "PIE",
    "source_team_id": "teamId",
    "offensive_player_id": "personIdOff",
    "defensive_player_id": "personIdDef",
    "matchup_potential_assists_raw": "matchupPotentialAssists",
    "matchup_field_goal_percentage": "matchupFieldGoalsPercentage",
    "matchup_three_pointers_percentage": "matchupThreePointersPercentage",
    "help_field_goal_percentage": "helpFieldGoalsPercentage",
    "game_clock": "clock",
    "player_name_initial": "playerNameI",
    "sub_type": "subType",
    "uncontested_field_goal_percentage":
        "uncontestedFieldGoalsPercentage",
}


def normalized(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def clean(value):

    if isinstance(value, str):
        if not value.strip():
            return None

    if value is None or pd.isna(value):
        return None

    if hasattr(value, "item"):
        value = value.item()

    if isinstance(value, float) and not math.isfinite(value):
        return None

    return value


def minutes_value(value):

    value = clean(value)

    if value is None or value == "":
        return None

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()

    if ":" in text:
        minutes, seconds = text.split(":")
        return float(minutes) + float(seconds) / 60

    match = re.fullmatch(
        r"PT(?:(\d+(?:\.\d+)?)M)?(?:(\d+(?:\.\d+)?)S)?",
        text,
    )

    if match:
        return (
            float(match.group(1) or 0)
            + float(match.group(2) or 0) / 60
        )

    return float(text)


def verified_frames(game_id, name, module, cls):

    folder = ROOT / game_id

    raw_path = folder / f"{name}.json"
    meta_path = folder / f"{name}.metadata.json"

    meta = json.loads(
        meta_path.read_text(encoding="utf-8")
    )

    raw = raw_path.read_bytes()

    if meta["season"] != NBA_SEASON:
        raise ValueError("Invalid season")

    if meta["status"] != "PASS":
        raise ValueError("Unverified source")

    if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
        raise ValueError("Source fingerprint mismatch")

    frames = parse_endpoint(raw, module, cls)

    actual = [
        {
            "rows": len(frame),
            "columns": list(frame.columns),
        }
        for frame in frames
    ]

    expected = [
        {
            "rows": table["rows"],
            "columns": table["columns"],
        }
        for table in meta["tables"]
    ]

    if actual != expected:
        raise ValueError("Source schema mismatch")

    for frame in frames:

        if "gameId" in frame.columns:

            ids = set(
                frame["gameId"].dropna().astype(str)
            )

            if ids and ids != {game_id}:
                raise ValueError("Game identity mismatch")

    return frames, meta, raw_path


def destination(name, frame):

    columns = set(frame.columns)

    if name == "matchups":

        if {"personIdOff", "personIdDef"}.issubset(columns):
            return "nba_player_game_matchups"

    elif name == "play_by_play":

        if "actionNumber" in columns:
            return "nba_play_by_play"

    elif "startersBench" not in columns:

        if "personId" in columns:
            return f"nba_player_game_{name}"

        if "teamId" in columns:
            return f"nba_team_game_{name}"

    return None


def insert_frame(conn, table, frame, game_id, meta, unmapped):

    # Quarantine invalid player identities in hustle data.
    # Preserve the original raw response unchanged.
    if table in {
        "nba_player_game_hustle",
        "nba_team_game_hustle",
    }:


        identity = (
            "personId"
            if table == "nba_player_game_hustle"
            else "teamId"
        )

        if identity not in frame.columns:
            raise ValueError(
                f"{game_id}: Missing {identity} in {table}"
            )

        ids = pd.to_numeric(
            frame[identity], errors="coerce"
        )

        invalid = (
            ids.isna()
            | ids.le(0)
            | ids.mod(1).ne(0)
        )

        if invalid.any():

            quarantine = (
                REPORTS / "quarantined_hustle_rows"
            )

            quarantine.mkdir(
                parents=True, exist_ok=True
            )

            rejected = frame.loc[invalid].copy()

            rejected["quarantine_reason"] = (
                "INVALID_HUSTLE_IDENTITY"
            )

            rejected["source_sha256"] = meta["sha256"]

            rejected.to_csv(
                quarantine / f"{game_id}_{table}.csv",
                index=False,
            )

            print(
                f"QUARANTINED: {game_id} | "
                f"{int(invalid.sum())} invalid hustle identity rows"
            )

            frame = frame.loc[~invalid].copy()

        if frame.empty:
            return 0

        if frame[identity].duplicated().any():
            raise ValueError(
                f"{game_id}: Duplicate valid hustle identities"
            )



    schema = conn.execute(
        f"DESCRIBE {table}"
    ).fetchall()

    source_columns = {
        normalized(column): column
        for column in frame.columns
    }

    fixed = {
        "season": NBA_SEASON,
        "game_id": game_id,
        "source_sha256": meta["sha256"],
        "retrieved_at": meta["retrieved_at"],
        "publication_time": None,
        "temporal_status": "UNVERIFIED",
    }

    mappings = {}

    column_types = {
        column: dtype
        for column, dtype, *_ in schema
    }

    for column, *_ in schema:

        if column in fixed:
            continue

        if column in {
            "source_row_number",
            "participation_status",
        }:
            continue

        source_name = ALIASES.get(column, column)

        source = source_columns.get(
            normalized(source_name)
        )

        if source is None:

            source = source_columns.get(
                normalized(column)
            )

        if source is None:

            unmapped[f"{table}.{column}"] += 1

        else:
            mappings[column] = source

    rows = []

    for index, source_row in enumerate(
        frame.to_dict("records")
    ):

        row = dict(fixed)

        for column, source in mappings.items():

            value = clean(source_row[source])

            if column in {"minutes", "matchup_minutes"}:
                value = minutes_value(value)

            dtype = column_types[column]

            try:

                if value is not None:

                    if dtype in {
                        "INTEGER", "BIGINT",
                        "SMALLINT", "TINYINT",
                    }:

                        from decimal import Decimal

                        number = Decimal(str(value))

                        if (
                            not number.is_finite()
                            or number != number.to_integral_value()
                        ):
                            raise ValueError(
                                "Invalid integer value"
                            )

                        value = int(number)

                    elif dtype in {
                        "DOUBLE", "FLOAT", "REAL"
                    }:

                        value = float(value)

                        if not math.isfinite(value):
                            raise ValueError(
                                "Nonfinite numeric value"
                            )

                    elif dtype == "BOOLEAN":

                        if str(value).lower() in {
                            "true", "1", "1.0"
                        }:
                            value = True

                        elif str(value).lower() in {
                            "false", "0", "0.0"
                        }:
                            value = False

                        else:
                            raise ValueError(
                                "Invalid boolean value"
                            )

            except Exception as exc:

                raise ValueError(
                    f"{game_id} | {table}.{column} | "
                    f"source={source} | "
                    f"value={value!r} | type={dtype}"
                ) from exc

            row[column] = value

        if table == "nba_play_by_play":
            row["source_row_number"] = index + 1

        if table == "nba_player_game_traditional":

            minutes = row.get("minutes")

            if minutes is not None and minutes > 0:
                row["participation_status"] = "PLAYED"

            elif row.get("source_comment"):
                row["participation_status"] = "DNP"

            else:
                row["participation_status"] = "UNKNOWN"

        rows.append(row)

    if not rows:
        return 0

    columns = list(rows[0])

    values = [
        [row.get(column) for column in columns]
        for row in rows
    ]

    names = ", ".join(columns)
    placeholders = ", ".join("?" for _ in columns)

    batch = pd.DataFrame(
        rows,
        columns=columns,
        dtype=object,
    )

    conn.register("_nba_ingestion_batch", batch)

    try:

        conn.execute(f"""
            INSERT INTO {table} ({names})
            SELECT {names}
            FROM _nba_ingestion_batch
        """)

    except Exception as exc:

        raise RuntimeError(
            f"{game_id} | {table} | "
            f"Bulk insertion failed: {exc}"
        ) from exc

    finally:

        try:
            conn.unregister("_nba_ingestion_batch")
        except duckdb.TransactionException:
            pass

    return len(rows)


def main():

    validation = json.loads(
        (REPORTS / "historical_record_validation.json")
        .read_text(encoding="utf-8")
    )

    if validation["season"] != NBA_SEASON:
        raise RuntimeError("Validation season mismatch")

    if validation["issue_count"] != 0:
        raise RuntimeError("Unresolved source validation issues")

    games = validation["verified_game_ids"]

    if not games or len(games) != len(set(games)):
        raise RuntimeError("Invalid verified game list")

    STAGING.mkdir(parents=True, exist_ok=True)

    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    db_path = STAGING / f"nba_stage_{run_id}.duckdb"

    conn = duckdb.connect(str(db_path))

    counts = Counter()
    unmapped = Counter()
    ignored = Counter()
    failures = []
    completed = []

    try:

        initialize_statistical_schema(conn)

        for index, game_id in enumerate(games, 1):

            if not re.fullmatch(r"00226\d{5}", game_id):
                raise ValueError("Invalid regular-season game ID")

            game_counts = Counter()

            conn.execute("BEGIN TRANSACTION")

            try:

                for name, module, cls in ENDPOINTS:

                    frames, meta, raw_path = verified_frames(
                        game_id, name, module, cls
                    )

                    for frame in frames:

                        table = destination(name, frame)

                        if table is None:

                            ignored[name] += len(frame)
                            continue

                        game_counts[table] += insert_frame(
                            conn,
                            table,
                            frame,
                            game_id,
                            meta,
                            unmapped,
                        )

                    conn.execute("""
                        INSERT INTO nba_source_lineage (
                            dataset_name,
                            season,
                            source,
                            source_path,
                            source_sha256,
                            retrieved_at,
                            row_count
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, [
                        f"{name}:{game_id}",
                        NBA_SEASON,
                        "NBA_STATS",
                        str(raw_path),
                        meta["sha256"],
                        meta["retrieved_at"],
                        sum(len(frame) for frame in frames),
                    ])

                conn.execute("COMMIT")

                counts.update(game_counts)
                completed.append(game_id)

                print(
                    f"{index}/{len(games)} "
                    f"{game_id} PASS",
                    flush=True,
                )

            except Exception as exc:

                conn.execute("ROLLBACK")

                failures.append({
                    "game_id": game_id,
                    "error": repr(exc),
                })

                print(
                    f"{game_id} FAIL: {exc}",
                    flush=True,
                )

                if len(failures) >= 3:
                    print("Stopping after three failures.")
                    break

        outcomes = conn.execute("""
            SELECT
                COUNT(*) AS player_games,
                COUNT(pts) AS pts,
                COUNT(ast) AS ast,
                COUNT(reb) AS reb,
                COUNT(pra) AS pra,
                COUNT(fg3m) AS fg3m,
                COUNT(stl) AS stl,
                COUNT(blk) AS blk,
                COUNT(dd) AS dd,
                COUNT(td) AS td
            FROM nba_player_game_outcomes
        """).fetchone()

        report = {
            "season": NBA_SEASON,
            "database": str(db_path),
            "selected_games": len(games),
            "completed_games": len(completed),
            "completed_game_ids": completed,
            "failed_games": failures,
            "table_rows": dict(counts),
            "unmapped_columns": dict(unmapped),
            "ignored_auxiliary_rows": dict(ignored),
            "outcome_coverage": dict(zip(
                [
                    "player_games",
                    "PTS", "AST", "REB", "PRA",
                    "3PM", "STL", "BLK", "DD", "TD",
                ],
                outcomes,
            )),
            "status": (
                "REVIEW_REQUIRED"
                if failures or unmapped
                else "STAGING_LOADED"
            ),
            "training_approved": False,
        }

    finally:
        conn.close()

    path = REPORTS / f"staging_ingestion_{run_id}.json"

    path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n", json.dumps(report, indent=2))
    print("\nReport:", path)


if __name__ == "__main__":
    main()
