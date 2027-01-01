"""Current-season empirical NBA statistical baselines."""

import pandas as pd

from nba.config import NBA_SEASON
from nba.storage.ingest_foundation import read_table

TARGETS = (
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td",
)



def load_season_history(database=None):

    import json
    import hashlib
    import duckdb

    from pathlib import Path
    from nba.config import NBA_DATA_DIR

    report = json.loads(
        (
            NBA_DATA_DIR / "reports"
            / "foundation_ingestion.json"
        ).read_text(encoding="utf-8")
    )

    if report["status"] != "FOUNDATION_LOADED":
        raise RuntimeError("Foundation not accepted")

    approved_database = Path(
        report["database"]
    ).resolve()

    database = (
        approved_database
        if database is None
        else Path(database).resolve()
    )

    if database != approved_database:
        raise ValueError("Unapproved foundation database")

    with open(database, "rb") as handle:
        digest = hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()

    validation = json.loads(
        (
            NBA_DATA_DIR / "reports"
            / "full_season_temporal_validation.json"
        ).read_text(encoding="utf-8")
    )

    if digest != validation["database_sha256"]:
        raise RuntimeError(
            "Foundation fingerprint mismatch"
        )

    with duckdb.connect(
        str(database), read_only=True
    ) as conn:

        logs = conn.execute("""
            SELECT
                y.season,
                y.game_id,
                y.player_id,
                y.team_id,
                s.game_date,
                y.minutes,
                y.pts,
                y.ast,
                y.reb,
                y.pra,
                y.fg3m,
                y.stl,
                y.blk,
                y.dd,
                y.td

            FROM nba_player_game_outcomes y

            JOIN nba_schedule s
              ON y.game_id = s.game_id
             AND y.season = s.season

            WHERE y.season = ?
              AND s.game_status = 3
              AND y.minutes > 0

            ORDER BY
                s.game_date,
                y.game_id,
                y.player_id

        """, [NBA_SEASON]).df()

    if logs.empty:
        raise RuntimeError("No authoritative outcomes")

    if not logs["season"].eq(NBA_SEASON).all():
        raise ValueError("Unexpected season")

    if not logs["game_id"].str.startswith("00226").all():
        raise ValueError("Unexpected game identifier")

    if logs.duplicated(
        ["game_id", "player_id"]
    ).any():
        raise ValueError("Duplicate outcomes")

    numeric = ["minutes"] + list(TARGETS)

    if logs[numeric].isna().any().any():
        raise ValueError("Missing outcome statistics")

    if (logs[numeric] < 0).any().any():
        raise ValueError("Negative outcome statistics")

    if not (
        logs["pra"]
        == logs["pts"] + logs["ast"] + logs["reb"]
    ).all():
        raise ValueError("Invalid PRA outcomes")

    qualifying = (
        logs[["pts", "ast", "reb", "stl", "blk"]]
        >= 10
    ).sum(axis=1)

    if not logs["dd"].eq(
        (qualifying >= 2).astype(int)
    ).all():
        raise ValueError("Invalid DD outcomes")

    if not logs["td"].eq(
        (qualifying >= 3).astype(int)
    ).all():
        raise ValueError("Invalid TD outcomes")

    logs["game_date"] = pd.to_datetime(
        logs["game_date"]
    )

    metadata = {
        "season": NBA_SEASON,
        "source": "AUTHORITATIVE_BOXSCORE_OUTCOMES",
        "database": str(database),
        "database_sha256": digest,
        "records": len(logs),
        "games": logs["game_id"].nunique(),
        "strict_training_approved": False,
    }

    return logs, metadata


def build_baselines(history, candidates, as_of):

    as_of = pd.Timestamp(as_of)

    if as_of.tzinfo is None:
        raise ValueError("Timezone-aware cutoff required")

    cutoff = as_of.tz_convert("UTC").tz_localize(None)

    history = history[
        history["game_date"] < cutoff.normalize()
    ].copy()

    results = []

    for candidate in candidates.itertuples():

        player = history[
            history["player_id"] == candidate.player_id
        ].sort_values(
            ["game_date", "game_id"]
        )

        current_team = player[
            player["team_id"] == candidate.team_id
        ]

        result = {
            "season": NBA_SEASON,
            "game_id": candidate.game_id,
            "player_id": candidate.player_id,
            "player_name": candidate.player_name,
            "team_id": candidate.team_id,
            "source_position": candidate.source_position,
            "prior_games": len(player),
            "current_team_games": len(current_team),
            "last_game_date": (
                player["game_date"].max()
                if not player.empty else None
            ),
            "projected_minutes_baseline": (
                player.tail(5)["minutes"].mean()
            ),
            "current_team_minutes_baseline": (
                current_team.tail(5)["minutes"].mean()
            ),
            "status": (
                "EMPIRICAL_BASELINE_RESEARCH"
                if len(player) >= 5
                else "INSUFFICIENT_HISTORY"
            ),
        }

        for target in TARGETS:

            result[f"season_{target}_mean"] = (
                player[target].mean()
            )

            result[f"season_{target}_std"] = (
                player[target].std()
            )

            result[f"current_team_{target}_mean"] = (
                current_team[target].mean()
            )

            for window in (3, 5, 10):

                result[f"last_{window}_{target}_mean"] = (
                    player.tail(window)[target].mean()
                )

        results.append(result)

    return pd.DataFrame(results)
