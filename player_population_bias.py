"""Historical player population and selection bias assessment."""

import duckdb
import pandas as pd

from central_feature_registry import DB_PATH

from player_dataset_config import (
    DATASET_KEYS,
    get_season_partition,
)

VERSION = "1.0.0"

KEYS = list(DATASET_KEYS)


def validate_population_keys(frame, label):

    if not set(KEYS).issubset(frame.columns):

        raise ValueError(
            f"{label}: missing identity columns"
        )

    if frame[KEYS].isna().any().any():

        raise ValueError(
            f"{label}: missing identity values"
        )

    if frame.duplicated(KEYS).any():

        raise ValueError(
            f"{label}: duplicate identities"
        )


def load_historical_population(
    season,
    database_path=DB_PATH,
):

    if get_season_partition(season) != "development":

        raise PermissionError(
            "Population development analysis is "
            "restricted to development seasons."
        )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as con:

        population = con.execute("""
            SELECT
                season,
                game_id,
                player_id,
                team_normalized,
                model_position
            FROM player_feature_context
            WHERE season = ?
        """, [season]).fetchdf()

    validate_population_keys(
        population,
        "Historical statistical population",
    )

    return population


def load_participation_population(
    season,
    database_path=DB_PATH,
):

    if get_season_partition(season) != "development":

        raise PermissionError(
            "Participation development analysis "
            "requires a development season."
        )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as con:

        participation = con.execute("""
            SELECT
                season,
                game_id,
                player_id,
                team_normalized
            FROM participation_snap_history
            WHERE season = ?
        """, [season]).fetchdf()

    validate_population_keys(
        participation,
        "Snap-count source population",
    )

    return participation


def build_population_assessment(
    season,
    database_path=DB_PATH,
):

    historical = load_historical_population(
        season,
        database_path,
    )

    participation = load_participation_population(
        season,
        database_path,
    )

    historical["statistical_record_present"] = True

    participation[
        "snap_source_record_present"
    ] = True

    population = historical.merge(
        participation,
        on=KEYS,
        how="outer",
        validate="one_to_one",
    )

    for column in (
        "statistical_record_present",
        "snap_source_record_present",
    ):

        population[column] = (
            population[column].eq(True)
        )

    stats = population[
        "statistical_record_present"
    ]

    snaps = population[
        "snap_source_record_present"
    ]

    population["population_classification"] = (
        "unclassified"
    )

    population.loc[
        stats & snaps,
        "population_classification",
    ] = "statistics_and_snap_record"

    population.loc[
        stats & ~snaps,
        "population_classification",
    ] = "statistics_without_snap_record"

    population.loc[
        ~stats & snaps,
        "population_classification",
    ] = "snap_record_without_statistics"

    population[
        "historical_statistical_selection"
    ] = stats

    population[
        "pregame_availability_verified"
    ] = False

    population[
        "pregame_population_verified"
    ] = False

    population[
        "missing_statistics_equal_zero"
    ] = False

    population["research_only"] = True
    population["model_training_eligible"] = False
    population["prediction_authorized"] = False
    population["population_version"] = VERSION

    validate_population_keys(
        population,
        "Combined population",
    )

    if population[
        "population_classification"
    ].eq("unclassified").any():

        raise ValueError(
            "Unclassified population records"
        )

    return population


def summarize_population(population):

    return (
        population.groupby(
            "population_classification",
            dropna=False,
        )
        .agg(
            records=("game_id", "size"),
            unique_players=("player_id", "nunique"),
            unique_games=("game_id", "nunique"),
        )
        .reset_index()
    )


def summarize_position_coverage(population):

    selected = population.loc[
        population[
            "statistical_record_present"
        ]
    ].copy()

    summary = (
        selected.groupby(
            "model_position",
            dropna=False,
        )
        .agg(
            statistical_records=("game_id", "size"),
            snap_source_matches=(
                "snap_source_record_present",
                "sum",
            ),
        )
        .reset_index()
    )

    summary["missing_snap_source_records"] = (
        summary["statistical_records"]
        - summary["snap_source_matches"]
    )

    summary["snap_source_coverage_pct"] = (
        100
        * summary["snap_source_matches"]
        / summary["statistical_records"]
    )

    return summary


def build_selection_bias_report(population):

    stats = population[
        "statistical_record_present"
    ]

    snaps = population[
        "snap_source_record_present"
    ]

    return {
        "combined_population_records": len(
            population
        ),
        "statistical_records": int(stats.sum()),
        "snap_source_records": int(snaps.sum()),
        "matched_records": int(
            (stats & snaps).sum()
        ),
        "statistics_without_snap_record": int(
            (stats & ~snaps).sum()
        ),
        "snap_records_without_statistics": int(
            (~stats & snaps).sum()
        ),
        "retrospective_selection_present": True,
        "pregame_population_verified": False,
        "selection_bias_resolved": False,
        "missing_outcomes_imputed": False,
        "training_authorized": False,
        "prediction_authorized": False,
        "research_only": True,
        "population_version": VERSION,
    }
