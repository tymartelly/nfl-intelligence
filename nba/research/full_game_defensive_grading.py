
from datetime import date
import hashlib
import json

import pandas as pd
import numpy as np

from nba.research.defensive_grading import (
    get_grade,
)
from nba.config import BASE_DIR, resolve_portable_path

ROOT = BASE_DIR / "data" / "nba" / "defensive_matchups"

POSITIONS = {"PG", "SG", "SF", "PF", "C"}

TARGETS = {
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk"
}

WEIGHTS = {
    "dvp": 0.60,
    "defensive_rating": 0.15,
    "defensive_strength": 0.25,
}


def load_full_game_dvp(game_date):

    manifest = json.loads(
        (ROOT / "latest_candidate.json").read_text(
            encoding="utf-8"
        )
    )

    if manifest["season"] != "2026-27":
        raise ValueError("Incorrect season.")

    if manifest["status"] != "FULL_GAME_DVP_COLLECTED":
        raise ValueError("Unverified collection status.")

    if manifest["allowance_unit"] != "per game":
        raise ValueError("Incorrect statistical units.")

    through = date.fromisoformat(
        manifest["through_date"]
    )

    matchup_date = pd.Timestamp(game_date).date()

    if through >= matchup_date:
        raise ValueError(
            "Source contains same-day or future games."
        )

    if (matchup_date - through).days > 3:
        raise ValueError(
            "Defensive rankings are stale for this matchup."
        )

    file = resolve_portable_path(manifest["data_file"])

    digest = hashlib.sha256(
        file.read_bytes()
    ).hexdigest()

    if digest != manifest["data_sha256"]:
        raise ValueError("Source integrity failure.")

    data = pd.read_csv(file)

    assert len(data) == 1050

    assert set(data["position"]) == POSITIONS
    assert set(data["target"]) == TARGETS

    assert not data.duplicated([
        "opponent_id", "position", "target"
    ]).any()

    assert data.groupby([
        "position", "target"
    ]).size().eq(30).all()

    assert data["allowance_unit"].eq(
        "per game"
    ).all()

    assert data["season"].eq("2026-27").all()

    assert data["through_date"].eq(
        manifest["through_date"]
    ).all()

    assert data["dvp_rank"].between(1, 30).all()
    assert data["dvp_grade"].between(0, 100).all()

    ranks = data.groupby([
        "position", "target"
    ])["allowance"].rank(
        ascending=False,
        method="min"
    )

    assert ranks.eq(data["dvp_rank"]).all()

    grades = (
        data.groupby([
            "position", "target"
        ])["allowance"].rank(
            method="average"
        ) - 1
    ) / 29 * 100

    assert np.allclose(grades, data["dvp_grade"])

    return data


def get_full_game_grade(
    data,
    existing_grades,
    opponent_id,
    position,
    target,
):

    position = str(position).upper()
    target = str(target).lower()

    if position not in POSITIONS:
        return None

    if target not in TARGETS:
        return None

    matches = data[
        data["opponent_id"].eq(int(opponent_id))
        & data["position"].eq(position)
        & data["target"].eq(target)
    ]

    if len(matches) != 1:
        return None

    row = matches.iloc[0]

    existing = get_grade(
        existing_grades,
        opponent_id,
        position,
        target
    )

    if existing is None:
        return None

    drtg = float(existing["drtg_grade"])
    strength = float(existing["strength_grade"])
    dvp = float(row["dvp_grade"])

    if not all(
        np.isfinite(v) and 0 <= v <= 100
        for v in (drtg, strength, dvp)
    ):
        return None

    grade = (
        WEIGHTS["dvp"] * dvp
        + WEIGHTS["defensive_rating"] * drtg
        + WEIGHTS["defensive_strength"] * strength
    )

    return {
        "grade": grade,
        "dvp_grade": dvp,
        "drtg_grade": drtg,
        "strength_grade": strength,
        "dvp_rank": int(row["dvp_rank"]),
        "allowance": float(row["allowance"]),
        "allowance_unit": "per game",
        "position": position,
        "games": int(row["games"]),
        "through_date": row["through_date"],
        "source": "Steezanomics",
        "source_url": row["source_url"],
        "ranking_direction": "1 = most allowed",
        "validation_status":
            "PROVISIONAL_FULL_GAME_MATCHUP_GRADE",
    }
