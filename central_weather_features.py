"""Isolated weather research sources for the central engine."""

import duckdb
import pandas as pd

from central_feature_registry import DB_PATH

from central_player_features import (
    quote,
    select_spine,
)

from central_matchup_spine import (
    KEYS,
    validate_keys,
)

VERSION = "1.0.0"

WEATHER_SOURCES = {
    "observed_history": {
        "table": "game_weather_history",
        "classification":
            "observed_reference_game_research",
        "restriction":
            "Reference-game observed weather is not a pregame forecast",
    },
    "historical_forecast": {
        "table": "game_weather_historical_forecasts",
        "classification":
            "archived_forecast_temporal_review",
        "restriction":
            "Historical forecast publication timing is unverified",
    },
    "live_forecast": {
        "table": "game_weather_forecasts",
        "classification":
            "upcoming_forecast_research",
        "restriction":
            "Requires dynamic forecast eligibility review",
    },
}


def load_weather_source_catalog():

    records = []

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        for source, config in (
            WEATHER_SOURCES.items()
        ):

            table = config["table"]

            schema = connection.execute(
                f"DESCRIBE {quote(table)}"
            ).fetchdf()

            count = connection.execute(
                f"SELECT COUNT(*) FROM {quote(table)}"
            ).fetchall()[0][0]

            columns = schema[
                "column_name"
            ].tolist()

            if "game_id" not in columns:

                raise ValueError(
                    f"Missing game identifier: {table}"
                )

            games = connection.execute(f"""
                SELECT COUNT(DISTINCT game_id)
                FROM {quote(table)}
            """).fetchall()[0][0]

            records.append({
                "weather_source": source,
                "source_table": table,
                "classification":
                    config["classification"],
                "restriction":
                    config["restriction"],
                "records": count,
                "unique_games": games,
                "source_columns": len(columns),
                "research_only": True,
                "central_pregame_eligible": False,
                "central_training_eligible": False,
                "central_matrix_included": False,
                "adapter_version": VERSION,
            })

    return pd.DataFrame(records)


def load_weather_research_records(
    source,
    *,
    game_ids=None,
):

    if source not in WEATHER_SOURCES:

        raise ValueError(
            f"Unknown weather source: {source}"
        )

    config = WEATHER_SOURCES[source]

    table = config["table"]

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        if game_ids is None:

            frame = connection.execute(
                f"SELECT * FROM {quote(table)}"
            ).fetchdf()

        else:

            requested = pd.DataFrame({
                "game_id": list(
                    dict.fromkeys(game_ids)
                ),
            })

            if requested.empty:

                frame = connection.execute(
                    f"SELECT * FROM {quote(table)} LIMIT 0"
                ).fetchdf()

            else:

                connection.register(
                    "central_weather_requested",
                    requested,
                )

                try:

                    frame = connection.execute(f"""
                        SELECT w.*
                        FROM {quote(table)} w
                        INNER JOIN central_weather_requested k
                            ON w.game_id = k.game_id
                    """).fetchdf()

                finally:

                    connection.unregister(
                        "central_weather_requested"
                    )

    frame["central_weather_source"] = source

    frame["central_weather_classification"] = (
        config["classification"]
    )

    frame["central_weather_restriction"] = (
        config["restriction"]
    )

    frame["central_research_only"] = True

    frame["central_pregame_eligible"] = False

    frame["central_training_eligible"] = False

    frame["central_matrix_included"] = False

    return frame


def build_player_weather_context(
    season,
    *,
    positions=None,
    player_ids=None,
    game_ids=None,
):

    spine = select_spine(
        season,
        positions=positions,
        player_ids=player_ids,
        game_ids=game_ids,
    )

    context = spine[
        KEYS + [
            "model_position",
            "reference_cutoff_utc",
        ]
    ].copy()

    requested_games = (
        context["game_id"]
        .drop_duplicates()
        .tolist()
    )

    archives = {}

    for source in WEATHER_SOURCES:

        frame = load_weather_research_records(
            source,
            game_ids=requested_games,
        )

        archives[source] = frame

        counts = (
            frame.groupby("game_id")
            .size()
        )

        count_column = (
            f"weather_{source}_records"
        )

        context[count_column] = (
            context["game_id"]
            .map(counts)
            .fillna(0)
            .astype("int64")
        )

        context[
            f"weather_{source}_available"
        ] = context[count_column].gt(0)

    context["research_only"] = True

    context["pregame_feature_eligible"] = False

    context["model_training_eligible"] = False

    context["weather_matrix_included"] = False

    validate_keys(
        context,
        KEYS,
        "player weather research context",
    )

    if len(context) != len(spine):

        raise ValueError(
            "Weather context changed player row count"
        )

    return {
        "context": context,
        "archives": archives,
        "catalog": load_weather_source_catalog(),
    }
