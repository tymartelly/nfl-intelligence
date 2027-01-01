import hashlib
import json
import unicodedata
from pathlib import Path

import pandas as pd

from nba.config import BASE_DIR, resolve_portable_path

ROOT = BASE_DIR / "data" / "nba" / "depth_charts"
POSITIONS = ("PG", "SG", "SF", "PF", "C")


def normalize(name):
    name = unicodedata.normalize("NFKD", str(name))

    key = "".join(
        c.lower() for c in name
        if c.isascii() and c.isalnum()
    )

    return {
        "bobbyportisjr": "bobbyportis"
    }.get(key, key)


def load_positions(database_sha256):

    report = json.loads(
        (ROOT / "latest_candidate.json")
        .read_text(encoding="utf-8")
    )

    assert report["season"] == "2026-27"
    assert report["teams_collected"] == 30
    assert report["status"] == "DEPTH_CHART_COLLECTION_COMPLETE"

    assert (
        report["database_sha256"].lower()
        == database_sha256.lower()
    ), "Depth charts and official roster snapshots differ."

    folder = resolve_portable_path(report["output_directory"])

    position_file = folder / "player_positions.csv"

    assert hashlib.sha256(
        position_file.read_bytes()
    ).hexdigest() == report["position_file_sha256"]

    for filename, expected in report.get(
        "runtime_asset_sha256", {}
    ).items():
        path = folder / filename
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, (
            f"NBA depth-chart asset checksum mismatch: {path}"
        )

    players = pd.read_csv(position_file)

    roster = pd.read_csv(
        folder / "espn_rosters.csv",
        dtype={"espn_id": str}
    )

    depth = pd.read_csv(
        folder / "espn_depth_charts.csv",
        dtype={"espn_id": str}
    )

    roster["identity_key"] = (
        roster["player_name"].map(normalize)
    )

    records = []

    for player in players.to_dict("records"):

        matches = roster[
            roster["identity_key"].eq(
                normalize(player["player_name"])
            )
        ].drop_duplicates(["espn_id", "team_id"])

        record = {
            "player_id": int(player["player_id"]),
            "team_id": int(player["team_id"]),
            "_espn_position": None,
            "_espn_secondary": "",
            "_espn_rank": 999,
            "_espn_starter": False,
            "_team_conflict": False,
            "_identity_unverified": len(matches) != 1
        }

        if len(matches) == 1:

            match = matches.iloc[0]

            record["_team_conflict"] = (
                int(match["team_id"])
                != int(player["team_id"])
            )

            chart = depth[
                depth["espn_id"].eq(match["espn_id"])
                & depth["team_id"].eq(match["team_id"])
            ].copy()

            if not chart.empty:

                chart["_order"] = chart["position"].map(
                    {p: i for i, p in enumerate(POSITIONS)}
                )

                chart = chart.sort_values(
                    ["depth_rank", "_order"]
                )

                first = chart.iloc[0]

                record["_espn_position"] = first["position"]

                record["_espn_secondary"] = "|".join(
                    chart["position"].iloc[1:].unique()
                )

                record["_espn_rank"] = int(first["depth_rank"])

                record["_espn_starter"] = (
                    int(first["depth_rank"]) == 1
                )

            else:

                for position in (
                    match["roster_position"],
                    player["source_position"]
                ):

                    if position in POSITIONS:
                        record["_espn_position"] = position
                        break

        records.append(record)

    result = pd.DataFrame(records)

    assert not result.duplicated(
        ["player_id", "team_id"]
    ).any()

    return result


def apply_positions(available, database_sha256):

    positions = load_positions(database_sha256)

    result = available.merge(
        positions,
        on=["player_id", "team_id"],
        how="left",
        validate="many_to_one"
    )

    result["_team_conflict"] = (
        result["_team_conflict"].fillna(True)
    )

    result["_identity_unverified"] = (
        result["_identity_unverified"].fillna(True)
    )

    result["_espn_rank"] = (
        result["_espn_rank"].fillna(999)
    )

    result["_espn_starter"] = (
        result["_espn_starter"].fillna(False)
    )

    result["display_position"] = (
        result["_espn_position"].fillna(
            result["display_position"]
        )
    )

    return result

