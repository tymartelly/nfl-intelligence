import json
from pathlib import Path

import pandas as pd

from nba.automation.injury_sync import fingerprint

ROOT = Path("data/nba/automation")


def get_availability(game_id, player_id, team_id):

    pointer = ROOT / "latest_normalized_injuries.json"

    if not pointer.exists():
        return "UNKNOWN"

    report = json.loads(
        pointer.read_text(encoding="utf-8-sig")
    )

    assert report["season"] == "2026-27"

    assert report["status"] == (
        "OFFICIAL_INJURY_NORMALIZATION_PASS"
    )

    download = json.loads(
        (ROOT / "latest_injury_download.json")
        .read_text(encoding="utf-8-sig")
    )

    if report["source_sha256"] != download["sha256"]:
        return "UNKNOWN"

    now = pd.Timestamp.now(tz="UTC")

    published = pd.Timestamp(
        report["publication_et"]
    ).tz_convert("UTC")

    retrieved = pd.Timestamp(
        report["retrieved_at"]
    ).tz_convert("UTC")

    if not published <= retrieved <= now:
        return "UNKNOWN"

    if now - published > pd.Timedelta(minutes=30):
        return "STALE"

    path = Path(report["availability_file"])

    assert fingerprint(path.read_bytes()) == (
        report["availability_sha256"]
    )

    frame = pd.read_csv(
        path,
        dtype={"game_id": str},
    )

    if "team_id" not in frame.columns:

        required = {
            "team",
            "home",
            "away",
            "home_team_id",
            "away_team_id",
        }

        assert required.issubset(frame.columns), (
            f"Missing team fields: {required - set(frame.columns)}"
        )

        frame["team_id"] = pd.Series(
            pd.NA,
            index=frame.index,
            dtype="Int64",
        )

        home = frame["team"].eq(frame["home"])
        away = frame["team"].eq(frame["away"])

        assert not (home & away).any()

        frame.loc[home, "team_id"] = pd.to_numeric(
            frame.loc[home, "home_team_id"]
        ).astype("Int64")

        frame.loc[away, "team_id"] = pd.to_numeric(
            frame.loc[away, "away_team_id"]
        ).astype("Int64")

        assert frame["team_id"].notna().all()

    matches = frame[
        frame["game_id"].eq(str(game_id))
        & frame["player_id"].eq(int(player_id))
        & frame["team_id"].eq(int(team_id))
        & frame["identity_status"].eq("MATCHED")
        & frame["pregame_eligible"].eq(True)
    ]

    if matches.empty:
        return "UNKNOWN"

    statuses = matches["status"].unique()

    if len(statuses) != 1:
        return "UNKNOWN"

    status = str(statuses[0])

    if status not in {
        "OUT",
        "AVAILABLE",
        "QUESTIONABLE",
        "DOUBTFUL",
        "PROBABLE",
    }:
        return "UNKNOWN"

    return status

