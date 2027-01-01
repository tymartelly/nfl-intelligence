"""Permanent shared NBA statistical feature interface."""

import pandas as pd

from nba.config import NBA_SEASON

from nba.features.historical_features import (
    calculate_features,
)


CANDIDATE_COLUMNS = (
    "season",
    "game_id",
    "player_id",
    "team_id",
    "opponent_id",
    "game_date",
    "scheduled_tipoff_utc",
    "is_home",
)


def build_shared_features(conn, candidates=None, as_of=None):

    if candidates is None:

        if as_of is not None:
            raise ValueError("Historical cutoff not supported")

        return calculate_features(conn)

    if as_of is None:
        raise ValueError("Upcoming cutoff required")

    as_of = pd.Timestamp(as_of)

    if as_of.tzinfo is None:
        raise ValueError("Timezone-aware cutoff required")

    missing = set(CANDIDATE_COLUMNS) - set(candidates.columns)

    if missing:
        raise ValueError(f"Missing candidate columns: {missing}")

    candidates = candidates[list(CANDIDATE_COLUMNS)].copy()

    if candidates.empty:
        raise ValueError("No upcoming candidates")

    if candidates.isna().any().any():
        raise ValueError("Missing candidate identity or schedule")

    if set(candidates["season"]) != {NBA_SEASON}:
        raise ValueError("Unexpected season")

    if not candidates["game_id"].astype(str).str.startswith(
        "00226"
    ).all():
        raise ValueError("Unexpected game identifiers")

    if candidates.duplicated(
        ["game_id", "player_id"]
    ).any():
        raise ValueError("Duplicate candidate keys")

    if not (
        pd.to_datetime(
            candidates["scheduled_tipoff_utc"],
            utc=True,
        ) > as_of
    ).all():
        raise ValueError("Candidate game already started")

    conn.register("_shared_candidates", candidates)

    try:

        result = calculate_features(
            conn,
            prospective=True,
            as_of=as_of.to_pydatetime(),
        )

    finally:

        conn.unregister("_shared_candidates")

    if len(result) != len(candidates):
        raise RuntimeError("Candidate row count mismatch")

    return result
