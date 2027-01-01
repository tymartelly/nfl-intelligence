"""Candidate historical observation relationships."""

from pathlib import Path

import duckdb
import pandas as pd

VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")

SUPPORTED_WINDOWS = (3, 5, 8)


def build_candidate_lineage(
    season,
    window=8,
    database_path=DB_PATH,
):

    if type(season) is not int or not 2016 <= season <= 2024:
        raise ValueError(
            "Development and validation seasons only"
        )

    if window not in SUPPORTED_WINDOWS:
        raise ValueError("Unsupported rolling window")

    connection = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        context = connection.execute("""
            SELECT
                season,
                game_id,
                player_id,
                team_normalized,
                model_position,
                reference_kickoff_utc
            FROM central_feature_context
            WHERE season = ?
        """, [season]).fetchdf()

    finally:

        connection.close()

    keys = [
        "season",
        "game_id",
        "player_id",
        "team_normalized",
    ]

    if context.duplicated(keys).any():
        raise ValueError("Duplicate context records")

    if context[keys].isna().any().any():
        raise ValueError("Missing context identifiers")

    context["reference_kickoff_utc"] = (
        pd.to_datetime(
            context["reference_kickoff_utc"],
            utc=True,
            errors="coerce",
        )
    )

    context = context.dropna(
        subset=["reference_kickoff_utc"]
    )

    records = []

    for player_id, group in context.groupby(
        "player_id",
        sort=False,
    ):

        group = group.sort_values(
            ["reference_kickoff_utc", "game_id"]
        )

        rows = list(
            group.itertuples(index=False)
        )

        for reference in rows:

            cutoff = (
                reference.reference_kickoff_utc
                - pd.Timedelta(minutes=60)
            )

            previous = [
                source
                for source in rows
                if (
                    source.game_id != reference.game_id
                    and source.reference_kickoff_utc
                    < cutoff
                )
            ]

            previous = previous[-window:]

            for lag, source in enumerate(
                reversed(previous),
                start=1,
            ):

                records.append({
                    "season": season,
                    "player_id": player_id,
                    "model_position": (
                        reference.model_position
                    ),
                    "reference_game_id": (
                        reference.game_id
                    ),
                    "reference_team": (
                        reference.team_normalized
                    ),
                    "source_game_id": source.game_id,
                    "source_team": (
                        source.team_normalized
                    ),
                    "source_scheduled_kickoff_utc": (
                        source.reference_kickoff_utc
                    ),
                    "reference_cutoff_utc": cutoff,
                    "candidate_lag": lag,
                    "requested_window": window,
                    "current_game_excluded": True,
                    "source_completion_verified": False,
                    "source_publication_verified": False,
                    "exact_feature_lineage_verified": False,
                    "model_training_eligible": False,
                    "research_only": True,
                    "lineage_version": VERSION,
                })

    return pd.DataFrame(records)


def summarize_candidate_lineage(lineage):

    if lineage.empty:

        return {
            "candidate_relationships": 0,
            "reference_player_games": 0,
            "verified_relationships": 0,
        }

    reference_keys = [
        "season",
        "player_id",
        "reference_game_id",
        "reference_team",
    ]

    return {
        "candidate_relationships": len(lineage),
        "reference_player_games": len(
            lineage[reference_keys].drop_duplicates()
        ),
        "unique_source_games": (
            lineage["source_game_id"].nunique()
        ),
        "cross_team_relationships": int(
            (
                lineage["reference_team"]
                != lineage["source_team"]
            ).sum()
        ),
        "verified_relationships": 0,
        "training_authorized": False,
    }
