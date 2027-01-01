import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd

from nba.config import NBA_DATA_DIR, NBA_SEASON


def read_table(record, table_name=None):

    path = Path(record["path"])

    actual_hash = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    if actual_hash != record["sha256"]:
        raise RuntimeError(
            f"Fingerprint mismatch: {path}"
        )

    raw = json.loads(
        path.read_text(encoding="utf-8")
    )

    tables = raw.get(
        "resultSets", raw.get("resultSet")
    )

    if isinstance(tables, dict):
        tables = [tables]

    if table_name:
        table = next(
            item for item in tables
            if item["name"] == table_name
        )
    else:
        table = tables[0]

    return pd.DataFrame(
        table["rowSet"],
        columns=table["headers"],
    )


def main():

    manifest_path = sorted(
        (NBA_DATA_DIR / "manifests").glob(
            "core_*.json"
        ),
        reverse=True,
    )[0]

    manifest = json.loads(
        manifest_path.read_text(
            encoding="utf-8"
        )
    )

    if manifest["season"] != NBA_SEASON:
        raise RuntimeError("Season mismatch.")

    records = {
        item["dataset"]: item
        for item in manifest["datasets"]
        if item["status"] == "PASS"
    }

    roster_frames = []

    for name, record in records.items():

        if not name.startswith("roster_"):
            continue

        frame = read_table(
            record, "CommonTeamRoster"
        )

        frame["SOURCE_DATASET"] = name

        frame["SOURCE_RETRIEVED_AT"] = (
            record["retrieved_at"]
        )

        roster_frames.append(frame)

    if len(roster_frames) != 30:
        raise RuntimeError(
            "Expected 30 team roster datasets."
        )

    rosters = pd.concat(
        roster_frames,
        ignore_index=True,
    )

    rosters = rosters.rename(columns={
        "TeamID": "TEAM_ID",
        "PLAYER": "PLAYER_NAME",
        "POSITION": "SOURCE_POSITION",
    })

    if set(rosters["SEASON"].astype(str)) != {"2026"}:
        raise RuntimeError(
            "Unexpected roster season."
        )

    logs = read_table(
        records["player_game_logs"]
    )

    logs["GAME_ID"] = (
        logs["GAME_ID"].astype(str)
    )

    logs = logs[
        logs["GAME_ID"].str.startswith("00226")
    ].copy()

    logs["GAME_DATE"] = pd.to_datetime(
        logs["GAME_DATE"]
    )

    duplicate_logs = int(
        logs.duplicated(
            ["GAME_ID", "PLAYER_ID"]
        ).sum()
    )

    if duplicate_logs:
        raise RuntimeError(
            f"Duplicate player-game rows: {duplicate_logs}"
        )

    if logs[["PLAYER_ID", "TEAM_ID", "GAME_DATE"]].isna().any().any():
        raise RuntimeError("Missing player-game identifiers.")

    history = (
        logs.groupby(
            ["PLAYER_ID", "TEAM_ID"],
            as_index=False,
        )
        .agg(
            FIRST_OBSERVED_GAME=(
                "GAME_DATE", "min"
            ),
            LAST_OBSERVED_GAME=(
                "GAME_DATE", "max"
            ),
            GAMES_PLAYED=(
                "GAME_ID", "nunique"
            ),
        )
    )

    roster_ids = set(rosters["PLAYER_ID"])
    historical_ids = set(logs["PLAYER_ID"])

    all_ids = roster_ids | historical_ids

    multi_team = (
        history.groupby("PLAYER_ID")["TEAM_ID"]
        .nunique()
    )

    roster_conflicts = (
        rosters.groupby("PLAYER_ID")["TEAM_ID"]
        .nunique()
    )

    registry = []

    for player_id in sorted(all_ids):

        current = rosters[
            rosters["PLAYER_ID"] == player_id
        ]

        played = logs[
            logs["PLAYER_ID"] == player_id
        ].sort_values("GAME_DATE")

        names = sorted(
            set(current["PLAYER_NAME"].dropna())
            | set(played["PLAYER_NAME"].dropna())
        )

        teams = sorted(
            set(current["TEAM_ID"].dropna())
        )

        positions = sorted(
            set(current["SOURCE_POSITION"].dropna())
        )

        exact_positions = [
            position for position in positions
            if position in ("PG", "SG", "SF", "PF", "C")
        ]

        primary = (
            exact_positions[0]
            if len(positions) == 1
            and len(exact_positions) == 1
            else None
        )

        registry.append({
            "PLAYER_ID": int(player_id),
            "PLAYER_NAME": (
                current["PLAYER_NAME"].iloc[0]
                if not current.empty
                else played["PLAYER_NAME"].iloc[-1]
            ),
            "OBSERVED_NAMES": "|".join(names),
            "CURRENT_ROSTER_TEAM_ID": (
                int(teams[0])
                if len(teams) == 1
                else None
            ),
            "SOURCE_POSITION": "|".join(positions),
            "PRIMARY_POSITION": primary,
            "POSITION_STATUS": (
                "EXACT_SOURCE_LABEL"
                if primary
                else "UNRESOLVED"
            ),
            "ON_CURRENT_ROSTER": (
                player_id in roster_ids
            ),
            "HAS_GAME_HISTORY": (
                player_id in historical_ids
            ),
            "SEASON": NBA_SEASON,
        })

    registry = pd.DataFrame(registry)

    output = NBA_DATA_DIR / "registry"

    output.mkdir(
        parents=True, exist_ok=True
    )

    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    run_dir = output / run_id
    run_dir.mkdir(exist_ok=False)

    registry.to_csv(
        run_dir / "player_registry.csv",
        index=False,
    )

    rosters.to_csv(
        run_dir / "roster_snapshot.csv",
        index=False,
    )

    history.to_csv(
        run_dir / "player_team_history.csv",
        index=False,
    )

    report = {
        "season": NBA_SEASON,
        "source_manifest": str(manifest_path),
        "roster_teams": int(
            rosters["TEAM_ID"].nunique()
        ),
        "roster_rows": len(rosters),
        "unique_roster_players": len(roster_ids),
        "unique_historical_players": len(historical_ids),
        "total_unique_players": len(all_ids),
        "historical_player_game_rows": len(logs),
        "duplicate_player_game_rows": duplicate_logs,
        "players_observed_on_multiple_teams": int(
            (multi_team > 1).sum()
        ),
        "conflicting_current_rosters": int(
            (roster_conflicts > 1).sum()
        ),
        "historical_players_not_on_current_rosters": len(
            historical_ids - roster_ids
        ),
        "exact_position_labels": int(
            registry["PRIMARY_POSITION"].notna().sum()
        ),
        "unresolved_positions": int(
            registry["PRIMARY_POSITION"].isna().sum()
        ),
        "source_position_distribution": {
            str(key): int(value)
            for key, value in rosters[
                "SOURCE_POSITION"
            ].value_counts(dropna=False).items()
        },
    }

    (run_dir / "registry_report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=2))
    print("\nRegistry directory:", run_dir)


if __name__ == "__main__":
    main()
