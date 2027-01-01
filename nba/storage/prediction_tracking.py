
import duckdb
import math
import re

from datetime import datetime, timezone
from pathlib import Path

from nba.config import NBA_DATA_DIR, NBA_SEASON

TRACKING_DB = (
    NBA_DATA_DIR / "tracking" / "nba_predictions.duckdb"
)

TARGETS = (
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td",
)

RUN_COLUMNS = (
    "run_id", "season", "created_at",
    "feature_cutoff", "model_version",
    "model_registry_sha256",
    "feature_snapshot_sha256",
    "schedule_snapshot_sha256",
    "roster_snapshot_sha256",
    "validation_tier",
)

PREDICTION_COLUMNS = (
    "prediction_id", "run_id", "season",
    "game_id", "player_id", "team_id",
    "opponent_id", "position", "target",
    "model_version", "generated_at",
    "scheduled_tipoff_utc", "projected_value",
    "projected_minutes", "interval_80_lower",
    "interval_80_upper", "prior_player_games",
    "availability_status", "conditional_on_playing",
)

THRESHOLD_COLUMNS = (
    "prediction_id", "threshold",
    "probability_yes", "probability_no",
    "simulations",
)

OUTCOME_COLUMNS = (
    "prediction_id", "actual_value",
    "actual_minutes", "participation_status",
    "recorded_at", "source_sha256",
)


def utc_now():
    return datetime.now(timezone.utc)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_hash(value):
    require(
        isinstance(value, str)
        and re.fullmatch(r"[a-fA-F0-9]{64}", value),
        "Invalid SHA256 fingerprint",
    )


def aware(value):
    require(
        isinstance(value, datetime)
        and value.utcoffset() is not None,
        "Timezone-aware datetime required",
    )
    return value.astimezone(timezone.utc)


def insert_rows(conn, table, columns, rows):
    if not rows:
        return

    placeholders = ", ".join("?" for _ in columns)
    names = ", ".join(columns)

    conn.executemany(
        f"INSERT INTO {table} ({names}) "
        f"VALUES ({placeholders})",
        [[row[column] for column in columns]
         for row in rows],
    )


def _append_run(conn, run, predictions, thresholds):

    now = utc_now()

    run = dict(run)
    predictions = [dict(row) for row in predictions]
    thresholds = [dict(row) for row in thresholds]

    require(predictions, "Empty prediction run")

    require(
        run["season"] == NBA_SEASON,
        "Invalid season",
    )

    require(
        run["validation_tier"]
        == "EXPERIMENTAL_UNVALIDATED",
        "Invalid validation tier",
    )

    for column in (
        "model_registry_sha256",
        "feature_snapshot_sha256",
        "schedule_snapshot_sha256",
        "roster_snapshot_sha256",
    ):
        validate_hash(run[column])

    cutoff = aware(run["feature_cutoff"])

    require(cutoff <= now, "Future feature cutoff")

    run["created_at"] = now

    ids = set()
    groups = {}

    for row in predictions:

        require(
            row["season"] == NBA_SEASON,
            "Invalid prediction season",
        )

        require(
            str(row["game_id"]).startswith("00226"),
            "Invalid game season",
        )

        require(
            row["run_id"] == run["run_id"],
            "Run identity mismatch",
        )

        require(
            row["model_version"] == run["model_version"],
            "Model version mismatch",
        )

        require(
            row["target"] in TARGETS,
            "Invalid statistical target",
        )

        require(
            now < aware(row["scheduled_tipoff_utc"]),
            "Game has reached scheduled tipoff",
        )

        require(
            row["prediction_id"] not in ids,
            "Duplicate prediction identity",
        )

        require(
            row["conditional_on_playing"] is True,
            "Participation condition required",
        )

        row["generated_at"] = now

        ids.add(row["prediction_id"])

        key = (row["game_id"], row["player_id"])

        groups.setdefault(key, []).append(row)

    for key, rows in groups.items():

        require(
            len(rows) == len(TARGETS)
            and {row["target"] for row in rows}
            == set(TARGETS),
            "All nine categories required per player",
        )

        for column in (
            "team_id", "opponent_id",
            "scheduled_tipoff_utc", "position",
        ):
            require(
                len({row[column] for row in rows}) == 1,
                "Inconsistent player-game identity",
            )

    by_prediction = {key: [] for key in ids}

    for row in thresholds:

        require(
            row["prediction_id"] in ids,
            "Threshold references another run",
        )

        by_prediction[row["prediction_id"]].append(row)

    for row in predictions:

        lines = sorted(
            by_prediction[row["prediction_id"]],
            key=lambda item: item["threshold"],
        )

        require(lines, "Missing threshold probabilities")

        from nba.models.joint_probability import THRESHOLDS

        require(
            {float(item["threshold"]) for item in lines}
            == set(THRESHOLDS[row["target"]]),
            "Incomplete or unexpected standard thresholds",
        )

        for item in lines:

            yes = float(item["probability_yes"])
            no = float(item["probability_no"])

            require(
                math.isfinite(yes)
                and math.isfinite(no)
                and 0 <= yes <= 1
                and 0 <= no <= 1
                and abs(yes + no - 1) <= 1e-8,
                "Invalid threshold probability",
            )

            require(
                item["simulations"] == 10000,
                "Unexpected simulation count",
            )

        if row["target"] in ("dd", "td"):

            require(
                abs(
                    float(row["projected_value"])
                    - float(lines[0]["probability_yes"])
                ) <= 1e-8,
                "Binary projection probability mismatch",
            )

        require(
            len({item["threshold"] for item in lines})
            == len(lines),
            "Duplicate thresholds",
        )

        if row["target"] in ("dd", "td"):

            require(
                len(lines) == 1
                and lines[0]["threshold"] == 1,
                "Binary targets require threshold 1",
            )

            require(
                0 <= row["projected_value"] <= 1,
                "Binary projection must be a probability",
            )

        for first, second in zip(lines, lines[1:]):

            require(
                second["probability_yes"]
                <= first["probability_yes"] + 1e-12,
                "Threshold probability is not monotonic",
            )

    conn.execute("BEGIN TRANSACTION")

    try:

        insert_rows(
            conn, "nba_prediction_runs",
            RUN_COLUMNS, [run],
        )

        insert_rows(
            conn, "nba_prediction_records",
            PREDICTION_COLUMNS, predictions,
        )

        insert_rows(
            conn, "nba_prediction_thresholds",
            THRESHOLD_COLUMNS, thresholds,
        )

        require(
            all(
                utc_now()
                < aware(row["scheduled_tipoff_utc"])
                for row in predictions
            ),
            "Tipoff reached during prediction write",
        )

        conn.execute("COMMIT")

    except Exception:

        conn.execute("ROLLBACK")
        raise

    return {
        "run_id": run["run_id"],
        "predictions": len(predictions),
        "thresholds": len(thresholds),
    }


def append_predictions(run, predictions, thresholds):

    # Live activation remains blocked until NBA-13.
    raise RuntimeError(
        "Experimental live inference is disabled. "
        "NBA-13 prospective safeguards are required."
    )


def reconcile_outcomes(conn, source_conn):

    pending = conn.execute("""
        SELECT
            p.prediction_id,
            p.game_id,
            p.player_id,
            p.team_id,
            p.target,
            p.generated_at,
            p.scheduled_tipoff_utc AS prediction_tipoff
        FROM nba_prediction_records p
        LEFT JOIN nba_prediction_outcomes o
            USING (prediction_id)
        WHERE o.prediction_id IS NULL
    """).fetchdf()

    if pending.empty:
        return {"inserted": 0, "pending": 0}

    completed = source_conn.execute("""
        SELECT
            p.game_id,
            p.player_id,
            p.team_id,
            p.participation_status,
            p.minutes,
            p.source_sha256,
            p.retrieved_at,
            o.pts, o.ast, o.reb, o.pra,
            o.fg3m, o.stl, o.blk, o.dd, o.td
        FROM nba_player_game_traditional p
        JOIN nba_schedule s
            ON s.game_id = p.game_id
            AND s.season = p.season
        LEFT JOIN nba_player_game_outcomes o
            ON o.game_id = p.game_id
            AND o.player_id = p.player_id
            AND o.team_id = p.team_id
            AND o.season = p.season
        WHERE p.season = ?
          AND s.game_status = 3
          AND s.scheduled_tipoff_utc IS NOT NULL
          AND s.retrieved_at > s.scheduled_tipoff_utc
          AND p.retrieved_at > s.scheduled_tipoff_utc
          AND s.retrieved_at <= CURRENT_TIMESTAMP
          AND p.retrieved_at <= CURRENT_TIMESTAMP
    """, [NBA_SEASON]).fetchdf()

    # Require retrieval after the original prediction tipoff.
    completed = completed.merge(
        pending[
            ["game_id", "player_id", "team_id",
             "prediction_tipoff"]
        ].drop_duplicates(),
        on=["game_id", "player_id", "team_id"],
        how="inner",
        validate="one_to_one",
    )

    completed = completed[
        completed["retrieved_at"]
        > completed["prediction_tipoff"]
    ].drop(columns=["prediction_tipoff"])

    require(
        not completed.duplicated(
            ["game_id", "player_id", "team_id"]
        ).any(),
        "Duplicate authoritative outcomes",
    )

    merged = pending.merge(
        completed,
        on=["game_id", "player_id", "team_id"],
        how="left",
        validate="many_to_one",
    )

    import pandas as pd

    records = []

    for _, row in merged.iterrows():

        if pd.isna(row["source_sha256"]):
            continue

        if pd.isna(row["retrieved_at"]):
            continue

        if row["retrieved_at"] <= row["generated_at"]:
            continue

        if row["retrieved_at"] > utc_now():
            continue

        status = row["participation_status"]

        if status == "PLAYED":

            value = row[row["target"]]

            if pd.isna(value) or pd.isna(row["minutes"]):
                continue

            actual_value = float(value)
            actual_minutes = float(row["minutes"])

        elif status == "DNP":

            actual_value = None
            actual_minutes = None

        else:

            # Unresolved participation stays pending.
            continue

        validate_hash(row["source_sha256"])

        records.append({
            "prediction_id": row["prediction_id"],
            "actual_value": actual_value,
            "actual_minutes": actual_minutes,
            "participation_status": status,
            "recorded_at": utc_now(),
            "source_sha256": row["source_sha256"],
        })

    conn.execute("BEGIN TRANSACTION")

    try:

        insert_rows(
            conn,
            "nba_prediction_outcomes",
            OUTCOME_COLUMNS,
            records,
        )

        conn.execute("COMMIT")

    except Exception:

        conn.execute("ROLLBACK")
        raise

    return {
        "inserted": len(records),
        "pending": len(pending) - len(records),
    }


def read_performance():

    with duckdb.connect(
        str(TRACKING_DB), read_only=True
    ) as conn:

        return {
            "predictions": conn.execute(
                "SELECT COUNT(*) "
                "FROM nba_prediction_records"
            ).fetchone()[0],

            "outcomes": conn.execute(
                "SELECT COUNT(*) "
                "FROM nba_prediction_outcomes"
            ).fetchone()[0],

            "weekly_points": conn.execute(
                "SELECT * "
                "FROM nba_weekly_point_performance"
            ).fetchdf(),

            "weekly_thresholds": conn.execute(
                "SELECT * "
                "FROM nba_weekly_threshold_performance"
            ).fetchdf(),

            "participation": conn.execute(
                "SELECT participation_status, "
                "COUNT(*) AS records "
                "FROM nba_prediction_outcomes "
                "GROUP BY participation_status"
            ).fetchdf(),
        }
