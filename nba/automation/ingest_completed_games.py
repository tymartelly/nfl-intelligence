"""Incremental current-season NBA game ingestion."""

from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import shutil

import duckdb

from nba.data.collect_historical import get_games, collect
from nba.storage.ingest_historical import (
    ENDPOINTS,
    verified_frames,
    destination,
    insert_frame,
)
from nba.storage.ingest_foundation import (
    reconcile_team_turnovers,
    read_table,
    insert_batch,
    add_lineage,
)
from nba.calibration.reconciliation import reconcile_calibration
from nba.activate_experimental import verify_protected

ROOT = Path("data/nba")
REPORTS = ROOT / "reports"
POINTER = REPORTS / "nba13_working_database.json"

def fingerprint(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()

def main():

    verify_protected()

    report = json.loads(
        POINTER.read_text(encoding="utf-8-sig")
    )

    assert report["season"] == "2026-27"

    original = Path(report["database"])

    assert fingerprint(original) == report["database_sha256"]

    with duckdb.connect(str(original), read_only=True) as conn:

        stored = {
            row[0]
            for row in conn.execute("""
                SELECT DISTINCT game_id
                FROM nba_team_game_traditional
            """).fetchall()
        }

        before = conn.execute("""
            SELECT COUNT(*)
            FROM nba_player_game_outcomes
        """).fetchone()[0]

    games = get_games()

    completed = {
        game["game_id"] for game in games
    }

    assert stored.issubset(completed)

    missing = [
        game for game in games
        if game["game_id"] not in stored
    ]

    print("Stored games:", len(stored))
    print("Completed games:", len(completed))
    print("New games:", len(missing))

    if not missing:
        print("PASS: No new games require ingestion.")
        return

    for game in missing:

        for name, module, cls in ENDPOINTS:

            status = collect(game, name, module, cls)

            if status not in ("PASS", "SKIPPED"):
                raise RuntimeError(
                    f"Unverified endpoint: "
                    f"{game['game_id']} {name} {status}"
                )

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    staged = ROOT / "staging" / (
        f"nba_incremental_{stamp}.duckdb"
    )

    shutil.copy2(original, staged)

    unmapped = Counter()
    counts = Counter()

    allowed_derived = {
        "nba_team_game_traditional.total_team_turnovers",
        "nba_team_game_traditional.additional_team_turnovers",
        "nba_team_game_traditional.turnover_log_source_sha256",
        "nba_team_game_traditional.turnover_log_retrieved_at",
    }

    with duckdb.connect(str(staged)) as conn:

        conn.execute("BEGIN TRANSACTION")

        try:

            for game in missing:

                game_id = game["game_id"]

                for name, module, cls in ENDPOINTS:

                    frames, meta, raw_path = verified_frames(
                        game_id, name, module, cls
                    )

                    for frame in frames:

                        table = destination(name, frame)

                        if table is None:
                            continue

                        counts[table] += insert_frame(
                            conn, table, frame,
                            game_id, meta, unmapped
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
                        "2026-27",
                        "NBA_STATS",
                        str(raw_path),
                        meta["sha256"],
                        meta["retrieved_at"],
                        sum(len(frame) for frame in frames),
                    ])

                print("PASS: Inserted", game_id)

            unexpected = {
                key: value
                for key, value in unmapped.items()
                if key not in allowed_derived
            }

            assert not unexpected, unexpected

            actual = {
                row[0]
                for row in conn.execute("""
                    SELECT DISTINCT game_id
                    FROM nba_team_game_traditional
                """).fetchall()
            }

            assert actual == completed

            invalid_team_counts = conn.execute("""
                SELECT game_id
                FROM nba_team_game_traditional
                GROUP BY game_id
                HAVING COUNT(*) != 2
                    OR COUNT(DISTINCT team_id) != 2
            """).fetchall()

            assert not invalid_team_counts

            reconciliation = reconcile_calibration(conn)

            turnovers, meta, turnover_result = (
                reconcile_team_turnovers(conn)
            )

            assert (
                reconciliation["team"]["turnover_definition_differences"]
                == turnover_result["different_source_totals"]
            )

            conn.register("_automatic_turnovers", turnovers)

            conn.execute("""
                UPDATE nba_team_game_traditional AS t
                SET
                    total_team_turnovers =
                        r.total_team_turnovers,
                    additional_team_turnovers =
                        r.additional_team_turnovers,
                    turnover_log_source_sha256 =
                        r.source_sha256,
                    turnover_log_retrieved_at =
                        r.retrieved_at
                FROM _automatic_turnovers AS r
                WHERE t.game_id = r.game_id
                  AND t.team_id = r.team_id
                  AND t.total_team_turnovers IS NULL
            """)

            conn.unregister("_automatic_turnovers")

            invalid = conn.execute("""
                SELECT COUNT(*)
                FROM nba_team_game_traditional
                WHERE total_team_turnovers IS NULL
                   OR additional_team_turnovers IS NULL
                   OR turnover_log_source_sha256 IS NULL
                   OR turnover_log_retrieved_at IS NULL
                   OR additional_team_turnovers < 0
                   OR total_team_turnovers !=
                      turnovers + additional_team_turnovers
            """).fetchone()[0]

            assert invalid == 0

            add_lineage(
                conn,
                "team_game_logs:turnover_reconciliation",
                meta,
                len(turnovers),
            )

            # Update observed player-team history.
            import pandas as pd

            logs, log_meta = read_table("player_game_logs")

            logs["GAME_ID"] = (
                logs["GAME_ID"].astype(str).str.zfill(10)
            )

            logs = logs[
                logs["GAME_ID"].str.startswith("00226")
            ].copy()

            logs["GAME_DATE"] = pd.to_datetime(
                logs["GAME_DATE"], errors="raise"
            )

            players = (
                logs.sort_values("GAME_DATE")
                .drop_duplicates("PLAYER_ID", keep="last")
                [["PLAYER_ID", "PLAYER_NAME"]]
                .rename(columns={
                    "PLAYER_ID": "player_id",
                    "PLAYER_NAME": "player_name",
                })
            )

            existing = {
                row[0] for row in conn.execute("""
                    SELECT player_id FROM nba_players
                """).fetchall()
            }

            players = players[
                ~players["player_id"].isin(existing)
            ].copy()

            if not players.empty:

                players["source"] = "NBA_GAME_LOGS"
                players["retrieved_at"] = log_meta["retrieved_at"]

                insert_batch(conn, "nba_players", players)

            history = logs.groupby(
                ["PLAYER_ID", "TEAM_ID"],
                as_index=False,
            ).agg(
                first_observed_game=("GAME_DATE", "min"),
                last_observed_game=("GAME_DATE", "max"),
                games_observed=("GAME_ID", "nunique"),
            ).rename(columns={
                "PLAYER_ID": "player_id",
                "TEAM_ID": "team_id",
            })

            history["season"] = "2026-27"

            conn.execute("""
                DELETE FROM nba_player_team_history
                WHERE season = '2026-27'
            """)

            insert_batch(
                conn,
                "nba_player_team_history",
                history,
            )

            add_lineage(
                conn, "player_game_logs",
                log_meta, len(logs)
            )

            after = conn.execute("""
                SELECT COUNT(*)
                FROM nba_player_game_outcomes
            """).fetchone()[0]

            assert after > before

            conn.execute("COMMIT")

        except BaseException:

            conn.execute("ROLLBACK")
            raise

    verify_protected()

    assert fingerprint(original) == report["database_sha256"]

    # Save a verified candidate without publishing it yet.
    result = {
        "status": "INCREMENTAL_INGESTION_VERIFIED",
        "season": "2026-27",
        "database": str(staged.resolve()),
        "database_sha256": fingerprint(staged),
        "previous_database": str(original.resolve()),
        "previous_database_sha256": fingerprint(original),
        "completed_games": len(completed),
        "new_game_ids": [
            game["game_id"] for game in missing
        ],
        "historical_outcomes": after,
        "previous_outcomes": before,
        "inserted_rows": dict(counts),
        "reconciliation": reconciliation,
        "strict_training_approved": False,
        "model_training_performed": False,
        "published": False,
    }

    output = REPORTS / "automatic_ingestion_candidate.json"

    temporary = output.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8",
    )

    temporary.replace(output)

    print(json.dumps(result, indent=2))
    print("PASS: Incremental database verified.")
    print("PASS: Previous database preserved.")

if __name__ == "__main__":
    main()

