"""NBA foundation ingestion and cross-source reconciliation."""

import json
import hashlib
import shutil
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

from nba.config import NBA_DATA_DIR, NBA_SEASON


REPORTS = NBA_DATA_DIR / "reports"

manifest_path = sorted(
    (NBA_DATA_DIR / "manifests").glob("core_*.json")
)[-1]

manifest = json.loads(
    manifest_path.read_text(encoding="utf-8")
)

assert manifest["season"] == NBA_SEASON

datasets = {
    item["dataset"]: item
    for item in manifest["datasets"]
}


def read_source(name):

    meta = datasets[name]

    assert meta["status"] == "PASS"
    assert meta["season"] == NBA_SEASON

    path = Path(meta["path"])
    raw = path.read_bytes()

    assert (
        hashlib.sha256(raw).hexdigest()
        == meta["sha256"]
    )

    return json.loads(raw), meta


def read_table(name, table_name=None):

    raw, meta = read_source(name)

    tables = raw.get(
        "resultSets",
        raw.get("resultSet")
    )

    if isinstance(tables, dict):
        tables = [tables]

    if not tables:
        raise ValueError(f"No tables: {name}")

    if table_name:

        matches = [
            table for table in tables
            if table["name"] == table_name
        ]

        if len(matches) != 1:
            raise ValueError(
                f"Missing table: {name}/{table_name}"
            )

        table = matches[0]

    else:
        table = tables[0]

    return pd.DataFrame(
        table["rowSet"],
        columns=table["headers"],
    ), meta


def insert_batch(conn, table, frame):

    if frame.empty:
        raise ValueError(f"Empty batch: {table}")

    columns = ", ".join(frame.columns)

    conn.register("_foundation_batch", frame)

    try:

        conn.execute(f"""
            INSERT INTO {table} ({columns})
            SELECT {columns}
            FROM _foundation_batch
        """)

    finally:
        conn.unregister("_foundation_batch")


def add_lineage(conn, name, meta, rows):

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
        name,
        NBA_SEASON,
        str(meta["source"]),
        meta["path"],
        meta["sha256"],
        meta["retrieved_at"],
        rows,
    ])


def reconcile_team_turnovers(conn):

    actual = conn.execute("""
        WITH player_totals AS (
            SELECT game_id, team_id,
                   SUM(turnovers) AS player_turnovers
            FROM nba_player_game_traditional
            WHERE participation_status = 'PLAYED'
            GROUP BY game_id, team_id
        )
        SELECT t.game_id, t.team_id,
               t.turnovers AS boxscore_turnovers,
               p.player_turnovers
        FROM nba_team_game_traditional t
        LEFT JOIN player_totals p
          ON t.game_id = p.game_id
         AND t.team_id = p.team_id
    """).df()

    logs, meta = read_table("team_game_logs")

    logs["GAME_ID"] = (
        logs["GAME_ID"].astype(str).str.zfill(10)
    )

    logs = logs.rename(columns={
        "GAME_ID": "game_id",
        "TEAM_ID": "team_id",
        "TOV": "total_team_turnovers",
    })

    logs = logs[
        logs["game_id"].isin(actual["game_id"])
    ]

    merged = actual.merge(
        logs[[
            "game_id",
            "team_id",
            "total_team_turnovers",
        ]],
        on=["game_id", "team_id"],
        how="outer",
        indicator=True,
        validate="one_to_one",
    )

    if (merged["_merge"] != "both").any():
        raise ValueError("Unmatched turnover records")

    numeric_columns = [
        "boxscore_turnovers",
        "player_turnovers",
        "total_team_turnovers",
    ]

    for column in numeric_columns:

        merged[column] = pd.to_numeric(
            merged[column],
            errors="raise",
        )

        if merged[column].isna().any():
            raise ValueError(
                f"Missing turnover values: {column}"
            )

        if (
            (merged[column] < 0).any()
            or (merged[column] % 1 != 0).any()
        ):
            raise ValueError(
                f"Invalid turnover values: {column}"
            )

    if (
        merged["boxscore_turnovers"]
        != merged["player_turnovers"]
    ).any():
        raise ValueError(
            "Traditional turnovers do not match player totals"
        )

    merged["additional_team_turnovers"] = (
        merged["total_team_turnovers"]
        - merged["boxscore_turnovers"]
    )

    if (merged["additional_team_turnovers"] < 0).any():
        raise ValueError("Negative turnover difference")

    merged["source_sha256"] = meta["sha256"]
    merged["retrieved_at"] = meta["retrieved_at"]

    result = {
        "records": len(merged),
        "boxscore_player_matches": len(merged),
        "different_source_totals": int(
            (merged["additional_team_turnovers"] > 0).sum()
        ),
        "additional_turnovers": int(
            merged["additional_team_turnovers"].sum()
        ),
        "maximum_difference": int(
            merged["additional_team_turnovers"].max()
        ),
        "status": "SOURCE_DEFINITIONS_PRESERVED",
        "official_attribution_verified": False,
    }

    print(
        "Turnover reconciliation:",
        json.dumps(result, indent=2)
    )

    return merged, meta, result


def reconcile(conn):

    results = {}

    mapping = {
        "points": "PTS",
        "assists": "AST",
        "rebounds": "REB",
        "offensive_rebounds": "OREB",
        "defensive_rebounds": "DREB",
        "steals": "STL",
        "blocks": "BLK",
        "turnovers": "TOV",
        "personal_fouls": "PF",
        "field_goals_made": "FGM",
        "field_goals_attempted": "FGA",
        "three_pointers_made": "FG3M",
        "three_pointers_attempted": "FG3A",
        "free_throws_made": "FTM",
        "free_throws_attempted": "FTA",
    }

    for level in ("player", "team"):

        logs, meta = read_table(
            f"{level}_game_logs"
        )

        logs["GAME_ID"] = (
            logs["GAME_ID"].astype(str).str.zfill(10)
        )

        keys = ["GAME_ID", "TEAM_ID"]

        if level == "player":
            keys.append("PLAYER_ID")

        logs = logs[
            logs["GAME_ID"].str.startswith("00226")
        ].copy()

        if logs.duplicated(keys).any():
            raise ValueError(
                f"Duplicate {level} game-log keys"
            )

        condition = (
            "WHERE participation_status = 'PLAYED'"
            if level == "player"
            else ""
        )

        actual = conn.execute(f"""
            SELECT *
            FROM nba_{level}_game_traditional
            {condition}
        """).df()

        rename = {
            "game_id": "GAME_ID",
            "team_id": "TEAM_ID",
            "player_id": "PLAYER_ID",
        }

        actual = actual.rename(columns=rename)

        game_ids = set(actual["GAME_ID"])

        logs = logs[
            logs["GAME_ID"].isin(game_ids)
        ]

        merged = actual.merge(
            logs,
            on=keys,
            how="outer",
            indicator=True,
            validate="one_to_one",
        )

        missing = merged[
            merged["_merge"] != "both"
        ]

        matched = merged[
            merged["_merge"] == "both"
        ]

        mismatches = {}

        for destination, source in mapping.items():

            left = pd.to_numeric(
                matched[destination],
                errors="raise",
            )

            right = pd.to_numeric(
                matched[source],
                errors="raise",
            )

            equal = (
                left.eq(right).fillna(False)
                | (left.isna() & right.isna())
            )

            mismatches[destination] = int(
                (~equal).sum()
            )

        turnover_definition_differences = 0

        if level == "team":

            turnover_definition_differences = (
                mismatches.pop("turnovers")
            )

        results[level] = {
            "turnover_definition_differences":
                turnover_definition_differences,
            "staging_rows": len(actual),
            "source_rows": len(logs),
            "matched_rows": len(matched),
            "unmatched_rows": len(missing),
            "statistical_mismatches": mismatches,
        }

        if len(missing):

            missing.to_csv(
                REPORTS / f"{level}_unmatched_rows.csv",
                index=False,
            )

        print(
            level,
            json.dumps(results[level], indent=2)
        )

    return results


def main():

    reconciliation = json.loads(
        (REPORTS / "staging_reconciliation.json")
        .read_text(encoding="utf-8")
    )

    assert (
        reconciliation["internal_reconciliation"]
        == "PASS"
    )

    original = Path(reconciliation["database"])

    assert original.is_file()
    assert original.parent.resolve() == (
        NBA_DATA_DIR / "staging"
    ).resolve()

    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    destination = original.parent / (
        f"nba_foundation_{run_id}.duckdb"
    )

    shutil.copy2(original, destination)

    conn = duckdb.connect(str(destination))

    try:

        external = reconcile(conn)

        turnover_rows, turnover_meta, turnover_result = (
            reconcile_team_turnovers(conn)
        )

        if (
            external["team"]["turnover_definition_differences"]
            != turnover_result["different_source_totals"]
        ):
            raise ValueError(
                "Turnover reconciliation count mismatch"
            )

        mismatch_count = sum(
            item["unmatched_rows"]
            + sum(
                item["statistical_mismatches"].values()
            )
            for item in external.values()
        )


        # Preserve raw mismatch counts and permit only
        # the explicitly verified zero-minute exception.

        raw_mismatch_count = mismatch_count
        explained_participation_exceptions = 0

        if mismatch_count == 1:

            exception_path = (
                REPORTS / "participation_exception.json"
            )

            if exception_path.is_file():

                exception = json.loads(
                    exception_path.read_text(
                        encoding="utf-8"
                    )
                )

                unknown = conn.execute("""
                    SELECT game_id, player_id, team_id,
                           minutes, source_sha256
                    FROM nba_player_game_traditional
                    WHERE participation_status = 'UNKNOWN'
                """).fetchall()

                events = conn.execute("""
                    SELECT description, source_sha256
                    FROM nba_play_by_play
                    WHERE game_id = '0022600309'
                      AND player_id = 201599
                      AND action_type = 'Substitution'
                """).fetchall()

                logs, _ = read_table("player_game_logs")

                logs["GAME_ID"] = (
                    logs["GAME_ID"].astype(str).str.zfill(10)
                )

                logs = logs[
                    logs["GAME_ID"].str.startswith("00226")
                ].copy()

                source_keys = set(
                    zip(
                        logs["GAME_ID"],
                        logs["PLAYER_ID"],
                        logs["TEAM_ID"],
                    )
                )

                played_keys = set(conn.execute("""
                    SELECT game_id, player_id, team_id
                    FROM nba_player_game_traditional
                    WHERE participation_status = 'PLAYED'
                      AND minutes > 0
                """).fetchall())

                expected_key = (
                    "0022600309", 201599, 1610612740
                )

                source_record = logs[
                    (logs["GAME_ID"] == expected_key[0])
                    & (logs["PLAYER_ID"] == expected_key[1])
                    & (logs["TEAM_ID"] == expected_key[2])
                ]

                zero_columns = [
                    "MIN", "PTS", "AST", "REB",
                    "OREB", "DREB", "STL", "BLK",
                    "TOV", "PF", "FGM", "FGA",
                    "FG3M", "FG3A", "FTM", "FTA",
                ]

                if (
                    exception["season"] == NBA_SEASON
                    and exception["game_id"] == expected_key[0]
                    and exception["player_id"] == expected_key[1]
                    and exception["team_id"] == expected_key[2]
                    and exception["training_eligible"] is False
                    and len(unknown) == 1
                    and tuple(unknown[0][:3]) == expected_key
                    and unknown[0][3] == 0
                    and unknown[0][4] == exception["boxscore_sha256"]
                    and len(events) == 1
                    and "FOR Jordan" in events[0][0]
                    and events[0][1] == exception["play_by_play_sha256"]
                    and source_keys - played_keys == {expected_key}
                    and not played_keys - source_keys
                    and len(source_record) == 1
                    and source_record[zero_columns]
                        .apply(pd.to_numeric, errors="raise")
                        .eq(0).all().all()
                    and external["player"]["unmatched_rows"] == 1
                    and external["team"]["unmatched_rows"] == 0
                    and all(
                        value == 0
                        for item in external.values()
                        for value in item[
                            "statistical_mismatches"
                        ].values()
                    )
                ):
                    explained_participation_exceptions = 1
                    mismatch_count -= 1

                    print(
                        "PASS: Verified zero-minute "
                        "participation exception."
                    )

        if mismatch_count:

            result = {
                "status": "REVIEW_REQUIRED",
                "external_reconciliation": external,
                "mismatch_count": mismatch_count,
                "training_approved": False,
            }

            (REPORTS / "foundation_ingestion.json").write_text(
                json.dumps(result, indent=2),
                encoding="utf-8",
            )

            print("STOP: Reconciliation requires review.")
            return

        conn.execute("BEGIN TRANSACTION")

        try:

            # Preserve both team turnover definitions.

            conn.execute("""
                ALTER TABLE nba_team_game_traditional
                ADD COLUMN total_team_turnovers INTEGER
            """)

            conn.execute("""
                ALTER TABLE nba_team_game_traditional
                ADD COLUMN additional_team_turnovers INTEGER
            """)

            conn.execute("""
                ALTER TABLE nba_team_game_traditional
                ADD COLUMN turnover_log_source_sha256 VARCHAR
            """)

            conn.execute("""
                ALTER TABLE nba_team_game_traditional
                ADD COLUMN turnover_log_retrieved_at TIMESTAMPTZ
            """)

            conn.register(
                "_turnover_reconciliation",
                turnover_rows,
            )

            try:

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
                    FROM _turnover_reconciliation AS r
                    WHERE t.game_id = r.game_id
                      AND t.team_id = r.team_id
                """)

            finally:

                conn.unregister(
                    "_turnover_reconciliation"
                )

            invalid_turnovers = conn.execute("""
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

            if invalid_turnovers:
                raise ValueError(
                    "Invalid preserved turnover totals"
                )

            add_lineage(
                conn,
                "team_game_logs:turnover_reconciliation",
                turnover_meta,
                len(turnover_rows),
            )

            # Teams

            raw, meta = read_source("teams")

            if isinstance(raw, dict):
                raw = raw["teams"]

            teams = pd.DataFrame(raw)

            teams = teams.rename(columns={
                "id": "team_id",
                "full_name": "team_name",
            })

            teams = teams[
                [
                    "team_id",
                    "abbreviation",
                    "team_name",
                    "city",
                ]
            ].copy()

            teams["source"] = "NBA_STATIC"
            teams["retrieved_at"] = meta["retrieved_at"]

            assert len(teams) == 30
            assert teams["team_id"].is_unique

            insert_batch(conn, "nba_teams", teams)

            add_lineage(
                conn, "teams", meta, len(teams)
            )

            # Player identities and observed team history

            logs, meta = read_table(
                "player_game_logs"
            )

            logs["GAME_ID"] = (
                logs["GAME_ID"]
                .astype(str)
                .str.zfill(10)
            )

            logs = logs[
                logs["GAME_ID"].str.startswith("00226")
            ].copy()

            logs["GAME_DATE"] = pd.to_datetime(
                logs["GAME_DATE"],
                errors="raise",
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

            players["source"] = "NBA_GAME_LOGS"
            players["retrieved_at"] = meta["retrieved_at"]

            roster_batches = []
            roster_players = []

            for name in sorted(datasets):

                if not name.startswith("roster_"):
                    continue

                roster, roster_meta = read_table(
                    name,
                    "CommonTeamRoster",
                )

                roster = roster.rename(columns={
                    "TeamID": "team_id",
                    "PLAYER_ID": "player_id",
                    "PLAYER": "player_name",
                    "POSITION": "source_position",
                })

                roster["season"] = NBA_SEASON
                roster["source"] = "NBA_ROSTER"
                roster["retrieved_at"] = (
                    roster_meta["retrieved_at"]
                )

                roster["source_sha256"] = (
                    roster_meta["sha256"]
                )

                roster_players.append(
                    roster[
                        [
                            "player_id",
                            "player_name",
                            "source",
                            "retrieved_at",
                        ]
                    ]
                )

                roster_batches.append(
                    roster[
                        [
                            "season",
                            "player_id",
                            "team_id",
                            "source_position",
                            "source",
                            "retrieved_at",
                            "source_sha256",
                        ]
                    ]
                )

                add_lineage(
                    conn,
                    name,
                    roster_meta,
                    len(roster),
                )

            roster = pd.concat(
                roster_batches,
                ignore_index=True,
            )

            players = pd.concat(
                [players] + roster_players,
                ignore_index=True,
            ).drop_duplicates(
                "player_id",
                keep="last",
            )

            insert_batch(
                conn, "nba_players", players
            )

            insert_batch(
                conn, "nba_roster_snapshots", roster
            )

            history = logs.groupby(
                ["PLAYER_ID", "TEAM_ID"],
                as_index=False,
            ).agg(
                first_observed_game=("GAME_DATE", "min"),
                last_observed_game=("GAME_DATE", "max"),
                games_observed=("GAME_ID", "nunique"),
            )

            history = history.rename(columns={
                "PLAYER_ID": "player_id",
                "TEAM_ID": "team_id",
            })

            history["season"] = NBA_SEASON

            insert_batch(
                conn,
                "nba_player_team_history",
                history,
            )

            add_lineage(
                conn,
                "player_game_logs",
                meta,
                len(logs),
            )

            # Preserve source positions without inventing
            # precise five-position classifications.

            positions = roster[
                [
                    "season",
                    "player_id",
                    "source_position",
                    "source",
                    "retrieved_at",
                    "source_sha256",
                ]
            ].copy()

            positions["classification_method"] = (
                "SOURCE_ONLY"
            )

            positions["temporal_status"] = (
                "UNVERIFIED"
            )

            insert_batch(
                conn,
                "nba_player_positions",
                positions,
            )

            # Regular-season schedule

            raw, meta = read_source(
                "league_schedule"
            )

            games = []

            for day in raw["leagueSchedule"]["gameDates"]:

                for game in day["games"]:

                    game_id = str(game["gameId"])

                    if not game_id.startswith("00226"):
                        continue

                    tipoff = pd.to_datetime(
                        game["gameDateTimeUTC"],
                        utc=True,
                        errors="raise",
                    )

                    status = int(game["gameStatus"])

                    home = game["homeTeam"]
                    away = game["awayTeam"]

                    games.append({
                        "season": NBA_SEASON,
                        "game_id": game_id,
                        "game_date": pd.to_datetime(
                            day["gameDate"]
                        ).date(),
                        "scheduled_tipoff_utc": tipoff,
                        "home_team_id": home["teamId"],
                        "away_team_id": away["teamId"],
                        "game_status": str(status),
                        "home_score": (
                            home.get("score")
                            if status == 3 else None
                        ),
                        "away_score": (
                            away.get("score")
                            if status == 3 else None
                        ),
                        "retrieved_at": meta["retrieved_at"],
                        "source_sha256": meta["sha256"],
                    })

            schedule = pd.DataFrame(games)

            assert schedule["game_id"].is_unique

            insert_batch(
                conn,
                "nba_schedule",
                schedule,
            )

            add_lineage(
                conn,
                "league_schedule",
                meta,
                len(schedule),
            )

            # Verify historical games against the schedule.

            invalid_schedule = conn.execute("""
                SELECT COUNT(*)
                FROM nba_team_game_traditional t
                LEFT JOIN nba_schedule s
                  ON t.game_id = s.game_id
                WHERE s.game_id IS NULL
                   OR t.team_id NOT IN (
                       s.home_team_id,
                       s.away_team_id
                   )
                   OR s.game_status != '3'
                   OR t.points IS DISTINCT FROM (
                       CASE
                           WHEN t.team_id = s.home_team_id
                           THEN s.home_score
                           ELSE s.away_score
                       END
                   )
            """).fetchone()[0]

            if invalid_schedule:
                raise ValueError(
                    f"Schedule mismatches: {invalid_schedule}"
                )

            conn.execute("COMMIT")

        except Exception:

            conn.execute("ROLLBACK")
            raise

        tables = [
            "nba_teams",
            "nba_players",
            "nba_roster_snapshots",
            "nba_player_team_history",
            "nba_player_positions",
            "nba_schedule",
            "nba_source_lineage",
            "nba_player_game_outcomes",
        ]

        counts = {
            table: conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            for table in tables
        }

        result = {
            "season": NBA_SEASON,
            "database": str(destination),
            "external_reconciliation": external,
            "mismatch_count": mismatch_count,
            "raw_mismatch_count": raw_mismatch_count,
            "explained_participation_exceptions": explained_participation_exceptions,
            "schedule_mismatches": invalid_schedule,
            "turnover_reconciliation": turnover_result,
            "invalid_turnovers": invalid_turnovers,
            "table_rows": counts,
            "status": "FOUNDATION_LOADED",
            "training_approved": False,
        }

        path = REPORTS / "foundation_ingestion.json"

        path.write_text(
            json.dumps(result, indent=2),
            encoding="utf-8",
        )

        print(json.dumps(result, indent=2))
        print("Report:", path)

    finally:
        conn.close()


if __name__ == "__main__":
    main()
