
"""Standardized research-only player weather features."""

import duckdb
import pandas as pd

from player_weather_sensitivity import (
    DEFAULT_DB_PATH,
    WEATHER_METRICS,
    classify_weather,
)

WEATHER_FEATURE_SCHEMA_VERSION = "1.0.0"

PLAYER_KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

WEATHER_CONDITION_FEATURES = (
    "temperature_category",
    "wind_category",
    "precipitation_category",
    "snowfall_present",
    "precipitation_present",
    "freezing_conditions",
    "strong_wind_conditions",
    "extreme_wind_conditions",
    "cold_and_windy",
    "wet_and_windy",
    "weather_classification_complete",
)

WEATHER_CONTEXT_COLUMNS = (
    "physical_venue_id",
    "weather_exposure",
    "weather_provider",
    "weather_model",
    "weather_data_type",
    "coverage_pct",
    "missing_weather_values",
)

WEATHER_FEATURE_COLUMNS = (
    tuple(WEATHER_METRICS)
    + WEATHER_CONDITION_FEATURES
)


def load_game_weather_features(
    *,
    start_season=2016,
    end_season=2026,
    database_path=DEFAULT_DB_PATH,
):

    if start_season > end_season:
        raise ValueError("Invalid season range")

    columns = list(dict.fromkeys(
        ["season", "game_id"]
        + list(WEATHER_METRICS)
        + list(WEATHER_CONTEXT_COLUMNS)
    ))

    sql = f"""
        SELECT {", ".join(columns)}
        FROM game_weather_history
        WHERE season BETWEEN ? AND ?
          AND weather_data_type = 'historical_reanalysis'
          AND weather_exposure IN ('exposed', 'modified')
    """

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        frame = connection.execute(
            sql,
            [start_season, end_season],
        ).fetchdf()

    if frame.duplicated(["season", "game_id"]).any():
        raise ValueError("Duplicate game weather keys")

    frame = classify_weather(frame)

    frame["weather_feature_schema_version"] = (
        WEATHER_FEATURE_SCHEMA_VERSION
    )

    frame["weather_source_available"] = True

    frame["weather_availability_status"] = (
        "historical_research_only"
    )

    frame["weather_pregame_feature_eligible"] = False
    frame["weather_model_training_eligible"] = False

    frame["weather_source_lineage_verified"] = False

    return frame


def load_player_weather_features(
    *,
    start_season=2016,
    end_season=2026,
    database_path=DEFAULT_DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        players = connection.execute(
            """
            SELECT
                season,
                game_id,
                player_id,
                team_normalized,
                model_position
            FROM player_feature_context
            WHERE season BETWEEN ? AND ?
            """,
            [start_season, end_season],
        ).fetchdf()

    if players.duplicated(PLAYER_KEYS).any():
        raise ValueError("Duplicate player keys")

    weather = load_game_weather_features(
        start_season=start_season,
        end_season=end_season,
        database_path=database_path,
    )

    merged = players.merge(
        weather,
        on=["season", "game_id"],
        how="left",
        validate="many_to_one",
        indicator="weather_merge_status",
    )

    merged["weather_source_available"] = (
        merged["weather_merge_status"].eq("both")
    )

    merged["weather_availability_status"] = (
        merged["weather_availability_status"]
        .fillna("historical_weather_unavailable")
    )

    merged["weather_feature_schema_version"] = (
        WEATHER_FEATURE_SCHEMA_VERSION
    )

    merged["weather_pregame_feature_eligible"] = False
    merged["weather_model_training_eligible"] = False
    merged["weather_source_lineage_verified"] = False

    merged = merged.drop(
        columns="weather_merge_status"
    )

    if len(merged) != len(players):
        raise ValueError("Player record count changed")

    return merged


def build_weather_feature_catalog():

    records = []

    for feature in WEATHER_FEATURE_COLUMNS:

        records.append({
            "feature_name": feature,
            "feature_family": "game_weather",
            "source": "game_weather_history",
            "source_type": "historical_reanalysis",
            "schema_version":
                WEATHER_FEATURE_SCHEMA_VERSION,
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
            "approval_status":
                "pending_point_in_time_validation",
        })

    return pd.DataFrame(records)


def get_approved_weather_features():

    catalog = build_weather_feature_catalog()

    return catalog.loc[
        catalog["pregame_feature_eligible"]
        & catalog["model_training_eligible"],
        "feature_name",
    ].tolist()


def summarize_weather_feature_coverage(frame):

    return (
        frame.groupby(
            ["season", "model_position"],
            as_index=False,
        )
        .agg(
            player_records=("player_id", "size"),
            weather_available=(
                "weather_source_available", "sum"
            ),
            pregame_eligible=(
                "weather_pregame_feature_eligible", "sum"
            ),
            training_eligible=(
                "weather_model_training_eligible", "sum"
            ),
        )
        .assign(
            weather_unavailable=lambda x: (
                x["player_records"]
                - x["weather_available"]
            ),
            weather_coverage_pct=lambda x: (
                100 * x["weather_available"]
                / x["player_records"]
            ),
        )
    )

