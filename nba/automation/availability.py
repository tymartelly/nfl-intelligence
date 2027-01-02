import json
from functools import lru_cache
from pathlib import Path

import pandas as pd

from nba.automation.injury_sync import fingerprint
from nba.config import BASE_DIR, resolve_portable_path

ROOT = BASE_DIR / "data" / "nba" / "automation"


@lru_cache(maxsize=8)
def _read_availability(path: str, modified_ns: int, size: int):
    frame = pd.read_csv(
        Path(path),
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

    return frame


@lru_cache(maxsize=8)
def _availability_index(
    path: str,
    modified_ns: int,
    size: int,
    expected_sha256: str,
):
    """Verify the availability file once per file version.

    Returns {(game_id, player_id, team_id): set_of_statuses} for matched,
    pregame-eligible rows. Caching is keyed on file identity, so a newly
    published file is verified and indexed on its next read.
    """
    assert fingerprint(Path(path).read_bytes()) == expected_sha256

    frame = _read_availability(path, modified_ns, size)

    eligible = frame[
        frame["identity_status"].eq("MATCHED")
        & frame["pregame_eligible"].eq(True)
    ].dropna(subset=["game_id", "player_id", "team_id", "status"])

    keys = zip(
        eligible["game_id"].astype(str),
        eligible["player_id"].astype(int),
        eligible["team_id"].astype(int),
    )

    index = {}
    for key, status in zip(keys, eligible["status"]):
        index.setdefault(key, set()).add(str(status))
    return index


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

    path = resolve_portable_path(report["availability_file"])

    stat = path.stat()
    index = _availability_index(
        str(path),
        stat.st_mtime_ns,
        stat.st_size,
        report["availability_sha256"],
    )

    statuses = index.get(
        (str(game_id), int(player_id), int(team_id)),
        set(),
    )

    if len(statuses) != 1:
        return "UNKNOWN"

    status = next(iter(statuses))

    if status not in {
        "OUT",
        "AVAILABLE",
        "QUESTIONABLE",
        "DOUBTFUL",
        "PROBABLE",
    }:
        return "UNKNOWN"

    return status

