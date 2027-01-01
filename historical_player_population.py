"""Historical player population research."""

from pathlib import Path

import duckdb
import pandas as pd

VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]


def build_historical_player_population(
    season,
    database_path=DB_PATH,
):

    if type(season) is not int or not 2016 <= season <= 2024:
        raise ValueError(
            "Development and validation seasons only"
        )

    connection = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        roster = connection.execute("""
            SELECT DISTINCT
                season,
                game_id,
                player_id,
                team_normalized
            FROM participation_availability
            WHERE season = ?
        """, [season]).fetchdf()

        statistics = connection.execute("""
            SELECT DISTINCT
                season,
                game_id,
                player_id,
                team_normalized,
                model_position
            FROM central_feature_context
            WHERE season = ?
        """, [season]).fetchdf()

    finally:

        connection.close()

    roster = roster.dropna(
        subset=KEYS
    ).copy()

    statistics = statistics.dropna(
        subset=KEYS
    ).copy()

    if statistics.duplicated(KEYS).any():
        raise ValueError(
            "Conflicting statistical player identities"
        )

    roster["roster_record_present"] = True

    statistics[
        "statistics_record_present"
    ] = True

    population = roster.merge(
        statistics,
        on=KEYS,
        how="outer",
        validate="one_to_one",
    )

    for column in (
        "roster_record_present",
        "statistics_record_present",
    ):

        population[column] = (
            population[column]
            .eq(True)
            .fillna(False)
            .astype(bool)
        )

    population["population_classification"] = (
        "unclassified"
    )

    roster_present = population[
        "roster_record_present"
    ]

    stats_present = population[
        "statistics_record_present"
    ]

    population.loc[
        roster_present & stats_present,
        "population_classification",
    ] = "roster_and_statistics"

    population.loc[
        roster_present & ~stats_present,
        "population_classification",
    ] = "roster_only"

    population.loc[
        ~roster_present & stats_present,
        "population_classification",
    ] = "statistics_only"

    population["pregame_population_verified"] = False

    population["game_day_active_status_verified"] = False

    population["roster_publication_verified"] = False

    population["model_training_eligible"] = False

    population["research_only"] = True

    population["population_version"] = VERSION

    return population


def summarize_historical_population(population):

    counts = population[
        "population_classification"
    ].value_counts()

    roster_count = int(
        population["roster_record_present"].sum()
    )

    stats_count = int(
        population["statistics_record_present"].sum()
    )

    matched = int(
        counts.get("roster_and_statistics", 0)
    )

    return {
        "population_records": len(population),
        "roster_records": roster_count,
        "statistics_records": stats_count,
        "matched_records": matched,
        "roster_only_records": int(
            counts.get("roster_only", 0)
        ),
        "statistics_only_records": int(
            counts.get("statistics_only", 0)
        ),
        "statistics_roster_match_pct": (
            100 * matched / stats_count
            if stats_count else None
        ),
        "verified_pregame_records": 0,
        "training_authorized": False,
    }
