from nba.storage.ingest_foundation import reconcile, read_table


def reconcile_calibration(conn):
    result = reconcile(conn)

    player = result["player"]
    team = result["team"]

    assert player["unmatched_rows"] == 1
    assert player["source_rows"] == player["matched_rows"] + 1
    assert player["matched_rows"] == player["staging_rows"]
    assert player["staging_rows"] > 0
    assert team["unmatched_rows"] == 0
    assert team["matched_rows"] == team["source_rows"] == team["staging_rows"]

    assert all(
        value == 0
        for section in result.values()
        for value in section["statistical_mismatches"].values()
    )

    record = conn.execute("""
        SELECT
            participation_status,
            minutes,
            points,
            assists,
            rebounds,
            three_pointers_made,
            steals,
            blocks,
            turnovers
        FROM nba_player_game_traditional
        WHERE game_id = ?
          AND player_id = ?
          AND team_id = ?
    """, [
        "0022600309",
        201599,
        1610612740,
    ]).fetchall()

    assert len(record) == 1
    assert record[0][0] == "UNKNOWN"
    assert all(value == 0 for value in record[0][1:])

    logs, meta = read_table("player_game_logs")

    logs = logs.rename(columns={
        "GAME_ID": "game_id",
        "PLAYER_ID": "player_id",
        "TEAM_ID": "team_id",
    })

    logs["game_id"] = (
        logs["game_id"].astype(str).str.zfill(10)
    )

    logs = logs[
        logs["game_id"].str.startswith("00226")
    ].copy()

    keys = ["game_id", "player_id", "team_id"]

    for key in ["player_id", "team_id"]:
        logs[key] = logs[key].astype("int64")

    played = conn.execute("""
        SELECT game_id, player_id, team_id
        FROM nba_player_game_traditional
        WHERE participation_status = 'PLAYED'
    """).fetchdf()

    comparison = logs.merge(
        played,
        on=keys,
        how="outer",
        indicator=True,
        validate="one_to_one",
    )

    unmatched = comparison[
        comparison["_merge"] != "both"
    ]

    assert len(unmatched) == 1

    row = unmatched.iloc[0]

    assert row["game_id"] == "0022600309"
    assert int(row["player_id"]) == 201599
    assert int(row["team_id"]) == 1610612740
    assert row["_merge"] == "left_only"
    assert float(row["MIN"]) == 0

    assert all(
        float(row[column]) == 0
        for column in [
            "PTS", "AST", "REB", "FG3M",
            "STL", "BLK", "TOV"
        ]
    )

    player["documented_participation_exceptions"] = 1
    player["unexpected_unmatched_rows"] = 0
    team["unexpected_unmatched_rows"] = 0

    print("PASS: Known participation exception verified.")
    print("PASS: Zero unexpected unmatched records.")
    print("PASS: Zero statistical mismatches.")

    return result
