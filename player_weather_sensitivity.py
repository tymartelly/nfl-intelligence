
"""Historical player performance and weather research."""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

WEATHER_SENSITIVITY_VERSION = "1.0.0"

SUPPORTED_POSITIONS = (
    "QB",
    "RB",
    "WR",
    "TE",
)

WEATHER_METRICS = (
    "average_temperature_f",
    "minimum_temperature_f",
    "maximum_temperature_f",
    "average_apparent_temperature_f",
    "average_humidity_pct",
    "average_wind_mph",
    "maximum_wind_mph",
    "maximum_gust_mph",
    "total_precipitation_mm",
    "total_rain_mm",
    "total_snowfall_cm",
    "average_surface_pressure_hpa",
)

TEMPERATURE_LABELS = (
    "freezing",
    "cold",
    "moderate",
    "warm",
    "hot",
)

WIND_LABELS = (
    "light",
    "moderate",
    "strong",
    "very_strong",
)

PRECIPITATION_LABELS = (
    "dry",
    "light",
    "moderate",
    "heavy",
)


def classify_weather(frame):

    result = frame.copy()

    temperature = pd.to_numeric(
        result["average_temperature_f"],
        errors="coerce",
    )

    wind = pd.to_numeric(
        result["average_wind_mph"],
        errors="coerce",
    )

    precipitation = pd.to_numeric(
        result["total_precipitation_mm"],
        errors="coerce",
    )

    snowfall = pd.to_numeric(
        result["total_snowfall_cm"],
        errors="coerce",
    )

    temperature = temperature.where(
        np.isfinite(temperature)
    )

    wind = wind.where(
        np.isfinite(wind) & wind.ge(0)
    )

    precipitation = precipitation.where(
        np.isfinite(precipitation)
        & precipitation.ge(0)
    )

    snowfall = snowfall.where(
        np.isfinite(snowfall)
        & snowfall.ge(0)
    )

    result["temperature_category"] = pd.cut(
        temperature,
        bins=[
            -np.inf,
            32,
            45,
            70,
            85,
            np.inf,
        ],
        labels=TEMPERATURE_LABELS,
        right=True,
    ).astype("string")

    result["wind_category"] = pd.cut(
        wind,
        bins=[
            -np.inf,
            5,
            10,
            20,
            np.inf,
        ],
        labels=WIND_LABELS,
        right=True,
    ).astype("string")

    result["precipitation_category"] = pd.cut(
        precipitation,
        bins=[
            -np.inf,
            0,
            2.5,
            10,
            np.inf,
        ],
        labels=PRECIPITATION_LABELS,
        right=True,
    ).astype("string")

    result["snowfall_present"] = (
        snowfall.gt(0)
        .astype("boolean")
        .where(snowfall.notna())
    )

    result["precipitation_present"] = (
        precipitation.gt(0)
        .astype("boolean")
        .where(precipitation.notna())
    )

    result["freezing_conditions"] = (
        temperature.le(32)
        .astype("boolean")
        .where(temperature.notna())
    )

    result["strong_wind_conditions"] = (
        wind.gt(10)
        .astype("boolean")
        .where(wind.notna())
    )

    result["extreme_wind_conditions"] = (
        wind.gt(20)
        .astype("boolean")
        .where(wind.notna())
    )

    result["cold_and_windy"] = (
        result["freezing_conditions"]
        & result["strong_wind_conditions"]
    )

    result["wet_and_windy"] = (
        result["precipitation_present"]
        & result["strong_wind_conditions"]
    )

    required = [
        "temperature_category",
        "wind_category",
        "precipitation_category",
    ]

    result["weather_classification_complete"] = (
        result[required]
        .notna()
        .all(axis=1)
    )

    return result


def load_player_weather_dataset(
    *,
    start_season=2016,
    end_season=2026,
    database_path=DEFAULT_DB_PATH,
):

    if start_season > end_season:

        raise ValueError(
            "Invalid season range"
        )

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        frame = con.execute("""
            SELECT
                c.season,
                c.week,
                c.game_id,
                c.player_id,
                c.player_display_name,
                c.model_position,
                c.team_normalized,
                c.opponent_team,
                c.season_type,
                c.game_order_timestamp,

                a.passing_yards,
                a.passing_tds,
                a.passing_interceptions,
                a.rushing_yards,
                a.rushing_tds,
                a.receiving_yards,
                a.receiving_tds,
                a.receptions,
                a.scrimmage_yards,
                a.scrimmage_tds,

                w.archive_id,
                w.physical_venue_id,
                w.stadium,
                w.weather_exposure,
                w.kickoff_utc,
                w.window_start_utc,
                w.window_end_utc,

                w.average_temperature_f,
                w.minimum_temperature_f,
                w.maximum_temperature_f,
                w.average_apparent_temperature_f,
                w.average_humidity_pct,
                w.average_wind_mph,
                w.maximum_wind_mph,
                w.maximum_gust_mph,
                w.total_precipitation_mm,
                w.total_rain_mm,
                w.total_snowfall_cm,
                w.average_surface_pressure_hpa,

                w.expected_hourly_records,
                w.actual_hourly_records,
                w.missing_weather_values,
                w.coverage_pct,
                w.weather_data_type,
                w.weather_provider,
                w.weather_model

            FROM player_feature_context c

            INNER JOIN player_historical_actuals a
                ON c.season = a.season
               AND c.game_id = a.game_id
               AND c.player_id = a.player_id
               AND c.team_normalized =
                   a.team_normalized

            INNER JOIN game_weather_history w
                ON c.game_id = w.game_id
               AND c.season = w.season

            WHERE c.season BETWEEN ? AND ?

              AND c.model_position IN (
                  'QB', 'RB', 'WR', 'TE'
              )

              AND w.weather_data_type =
                  'historical_reanalysis'

              AND w.weather_exposure IN (
                  'exposed', 'modified'
              )

            ORDER BY
                c.season,
                c.game_order_timestamp,
                c.game_id,
                c.player_id

        """, [
            int(start_season),
            int(end_season),
        ]).fetchdf()

    finally:

        con.close()

    keys = [
        "season",
        "game_id",
        "player_id",
        "team_normalized",
    ]

    if frame.duplicated(keys).any():

        raise ValueError(
            "Duplicate player weather records"
        )

    if frame[keys].isna().any().any():

        raise ValueError(
            "Missing player weather identifiers"
        )

    frame = classify_weather(frame)

    frame["weather_sensitivity_version"] = (
        WEATHER_SENSITIVITY_VERSION
    )

    frame["analysis_type"] = (
        "historical_weather_association"
    )

    frame["outcome_scope"] = (
        "full_game_actual"
    )

    frame["research_only"] = True

    frame["pregame_feature_eligible"] = False

    frame["model_training_eligible"] = False

    return frame


def summarize_weather_conditions(frame):

    columns = [
        "temperature_category",
        "wind_category",
        "precipitation_category",
        "snowfall_present",
        "cold_and_windy",
        "wet_and_windy",
    ]

    # Weather occurs at game level.
    # Count each game only once.

    games = frame[
        ["game_id", *columns]
    ].drop_duplicates()

    if games["game_id"].duplicated().any():

        raise ValueError(
            "Conflicting weather classifications"
        )

    summaries = []

    for column in columns:

        counts = games.groupby(
            column,
            dropna=False,
            observed=True,
        ).size()

        for category, count in counts.items():

            summaries.append({
                "weather_dimension": column,
                "condition": (
                    "unknown"
                    if pd.isna(category)
                    else str(category)
                ),
                "games": int(count),
                "percentage": (
                    round(
                        100 * count / len(games),
                        2,
                    )
                    if len(games)
                    else np.nan
                ),
            })

    return pd.DataFrame(summaries)

# Position-specific historical performance analysis.

POSITION_PERFORMANCE_METRICS = {
    "QB": (
        "passing_yards",
        "passing_tds",
        "passing_interceptions",
        "rushing_yards",
        "rushing_tds",
    ),
    "RB": (
        "rushing_yards",
        "rushing_tds",
        "receiving_yards",
        "receiving_tds",
        "receptions",
        "scrimmage_yards",
        "scrimmage_tds",
    ),
    "WR": (
        "receiving_yards",
        "receiving_tds",
        "receptions",
        "rushing_yards",
        "scrimmage_yards",
    ),
    "TE": (
        "receiving_yards",
        "receiving_tds",
        "receptions",
        "scrimmage_yards",
    ),
}

WEATHER_REFERENCE_CONDITIONS = {
    "temperature_category": "moderate",
    "wind_category": "light",
    "precipitation_category": "dry",
    "snowfall_present": False,
    "cold_and_windy": False,
    "wet_and_windy": False,
}

SUPPORTED_WEATHER_DIMENSIONS = tuple(
    WEATHER_REFERENCE_CONDITIONS
)


def classify_sample_size(
    player_records,
    unique_games,
    unique_players,
):

    if (
        player_records >= 500
        and unique_games >= 100
        and unique_players >= 50
    ):
        return "large_sample"

    if (
        player_records >= 150
        and unique_games >= 30
        and unique_players >= 20
    ):
        return "moderate_sample"

    if (
        player_records >= 30
        and unique_games >= 10
        and unique_players >= 5
    ):
        return "limited_sample"

    return "insufficient_sample"


def summarize_position_weather(
    frame,
    position,
    weather_dimension,
):

    position = str(position).upper()

    if position not in POSITION_PERFORMANCE_METRICS:

        raise ValueError(
            f"Unsupported position: {position}"
        )

    if weather_dimension not in (
        SUPPORTED_WEATHER_DIMENSIONS
    ):

        raise ValueError(
            "Unsupported weather dimension"
        )

    selected = frame.loc[
        frame["model_position"].eq(position)
    ].copy()

    selected = selected.loc[
        selected[weather_dimension].notna()
    ]

    reference_condition = (
        WEATHER_REFERENCE_CONDITIONS[
            weather_dimension
        ]
    )

    reference = selected.loc[
        selected[weather_dimension].eq(
            reference_condition
        )
    ]

    records = []

    for condition, group in selected.groupby(
        weather_dimension,
        observed=True,
        dropna=True,
    ):

        for metric in (
            POSITION_PERFORMANCE_METRICS[position]
        ):

            values = pd.to_numeric(
                group[metric],
                errors="coerce",
            )

            valid = values.notna() & np.isfinite(
                values
            )

            valid_group = group.loc[valid]

            values = values.loc[valid]

            reference_values = pd.to_numeric(
                reference[metric],
                errors="coerce",
            )

            reference_valid = (
                reference_values.notna()
                & np.isfinite(reference_values)
            )

            reference_group = reference.loc[
                reference_valid
            ]

            reference_values = reference_values.loc[
                reference_valid
            ]

            count = len(values)

            unique_games = (
                valid_group["game_id"].nunique()
            )

            unique_players = (
                valid_group["player_id"].nunique()
            )

            mean = (
                float(values.mean())
                if count
                else np.nan
            )

            reference_mean = (
                float(reference_values.mean())
                if len(reference_values)
                else np.nan
            )

            sample_size = classify_sample_size(
                count,
                unique_games,
                unique_players,
            )

            reference_sample_size = (
                classify_sample_size(
                    len(reference_values),
                    reference_group[
                        "game_id"
                    ].nunique(),
                    reference_group[
                        "player_id"
                    ].nunique(),
                )
            )

            comparable = (
                sample_size != "insufficient_sample"
                and reference_sample_size
                != "insufficient_sample"
            )

            difference = (
                mean - reference_mean
                if comparable
                else np.nan
            )

            percentage_difference = (
                100 * difference / reference_mean
                if (
                    comparable
                    and pd.notna(reference_mean)
                    and reference_mean > 0
                )
                else np.nan
            )

            records.append({
                "position": position,
                "weather_dimension": weather_dimension,
                "condition": str(condition),
                "metric": metric,

                "player_records": count,
                "unique_games": unique_games,
                "unique_players": unique_players,

                "missing_metric_values": (
                    len(group) - count
                ),

                "mean": mean,

                "median": (
                    float(values.median())
                    if count
                    else np.nan
                ),

                "standard_deviation": (
                    float(values.std(ddof=1))
                    if count >= 2
                    else np.nan
                ),

                "minimum": (
                    float(values.min())
                    if count
                    else np.nan
                ),

                "maximum": (
                    float(values.max())
                    if count
                    else np.nan
                ),

                "p25": (
                    float(values.quantile(0.25))
                    if count >= 4
                    else np.nan
                ),

                "p75": (
                    float(values.quantile(0.75))
                    if count >= 4
                    else np.nan
                ),

                "reference_condition": str(
                    reference_condition
                ),

                "reference_mean": reference_mean,

                "reference_records": len(
                    reference_values
                ),

                "reference_games": reference_group[
                    "game_id"
                ].nunique(),

                "reference_players": reference_group[
                    "player_id"
                ].nunique(),

                "absolute_difference": difference,

                "percentage_difference": (
                    percentage_difference
                ),

                "sample_size": sample_size,

                "reference_sample_size": (
                    reference_sample_size
                ),

                "comparison_available": comparable,

                "analysis_type": (
                    "unadjusted_historical_association"
                ),

                "research_only": True,

                "pregame_feature_eligible": False,

                "model_training_eligible": False,
            })

    return pd.DataFrame(records)


def build_position_weather_analysis(
    *,
    start_season=2016,
    end_season=2026,
    database_path=DEFAULT_DB_PATH,
):

    frame = load_player_weather_dataset(
        start_season=start_season,
        end_season=end_season,
        database_path=database_path,
    )

    summaries = []

    for position in SUPPORTED_POSITIONS:

        for dimension in (
            SUPPORTED_WEATHER_DIMENSIONS
        ):

            summary = summarize_position_weather(
                frame,
                position,
                dimension,
            )

            if not summary.empty:

                summaries.append(summary)

    if not summaries:

        return pd.DataFrame()

    return pd.concat(
        summaries,
        ignore_index=True,
    )

# Individual player weather sensitivity analysis.

PLAYER_WEATHER_SCHEMA_VERSION = "1.0.0"


def build_weather_player_directory(frame):

    ordered = frame.sort_values(
        "game_order_timestamp"
    )

    directory = ordered.groupby(
        "player_id",
        as_index=False,
    ).agg(
        player_name=(
            "player_display_name", "last"
        ),
        position=(
            "model_position", "last"
        ),
        latest_recorded_team=(
            "team_normalized", "last"
        ),
        weather_records=(
            "game_id", "size"
        ),
        weather_games=(
            "game_id", "nunique"
        ),
        first_season=(
            "season", "min"
        ),
        last_season=(
            "season", "max"
        ),
    )

    return directory.sort_values(
        ["weather_games", "player_name"],
        ascending=[False, True],
    ).reset_index(drop=True)


def search_weather_players(frame, query):

    directory = build_weather_player_directory(
        frame
    )

    query = str(query).strip()

    if not query:
        return directory

    matches = (
        directory["player_name"]
        .astype("string")
        .str.contains(
            query,
            case=False,
            regex=False,
            na=False,
        )
        | directory["player_id"].eq(query)
    )

    return directory.loc[
        matches
    ].reset_index(drop=True)


def classify_player_weather_sample(
    unique_games,
):

    if unique_games >= 20:
        return "large_sample"

    if unique_games >= 10:
        return "moderate_sample"

    if unique_games >= 5:
        return "limited_sample"

    return "insufficient_sample"


def load_individual_weather_history(
    frame,
    player_id,
    *,
    position=None,
    start_season=None,
    end_season=None,
):

    selected = frame.loc[
        frame["player_id"].eq(player_id)
    ].copy()

    if position is not None:

        position = str(position).upper()

        if position not in SUPPORTED_POSITIONS:
            raise ValueError(
                "Unsupported position"
            )

        selected = selected.loc[
            selected["model_position"].eq(
                position
            )
        ]

    if start_season is not None:

        selected = selected.loc[
            selected["season"].ge(
                start_season
            )
        ]

    if end_season is not None:

        selected = selected.loc[
            selected["season"].le(
                end_season
            )
        ]

    if selected["game_id"].duplicated().any():

        raise ValueError(
            "Multiple player records for one game"
        )

    return selected.sort_values(
        "game_order_timestamp"
    ).reset_index(drop=True)


def summarize_individual_weather(
    frame,
    player_id,
    weather_dimension,
    *,
    position=None,
    start_season=None,
    end_season=None,
):

    if weather_dimension not in (
        SUPPORTED_WEATHER_DIMENSIONS
    ):

        raise ValueError(
            "Unsupported weather dimension"
        )

    history = load_individual_weather_history(
        frame,
        player_id,
        position=position,
        start_season=start_season,
        end_season=end_season,
    )

    if history.empty:
        return pd.DataFrame()

    positions = history[
        "model_position"
    ].unique()

    if len(positions) != 1:

        raise ValueError(
            "Select one player position"
        )

    position = positions[0]

    reference_condition = (
        WEATHER_REFERENCE_CONDITIONS[
            weather_dimension
        ]
    )

    reference = history.loc[
        history[weather_dimension].eq(
            reference_condition
        )
    ]

    records = []

    for condition, group in history.groupby(
        weather_dimension,
        observed=True,
        dropna=True,
    ):

        for metric in (
            POSITION_PERFORMANCE_METRICS[position]
        ):

            values = pd.to_numeric(
                group[metric],
                errors="coerce",
            )

            valid = (
                values.notna()
                & np.isfinite(values)
            )

            valid_group = group.loc[valid]
            values = values.loc[valid]

            reference_values = pd.to_numeric(
                reference[metric],
                errors="coerce",
            )

            reference_valid = (
                reference_values.notna()
                & np.isfinite(reference_values)
            )

            reference_group = reference.loc[
                reference_valid
            ]

            reference_values = (
                reference_values.loc[
                    reference_valid
                ]
            )

            count = len(values)

            games = valid_group[
                "game_id"
            ].nunique()

            reference_games = reference_group[
                "game_id"
            ].nunique()

            mean = (
                float(values.mean())
                if count
                else np.nan
            )

            reference_mean = (
                float(reference_values.mean())
                if len(reference_values)
                else np.nan
            )

            sample_size = (
                classify_player_weather_sample(
                    games
                )
            )

            reference_sample_size = (
                classify_player_weather_sample(
                    reference_games
                )
            )

            comparable = (
                games >= 5
                and reference_games >= 5
            )

            difference = (
                mean - reference_mean
                if comparable
                else np.nan
            )

            percentage_difference = (
                100 * difference / reference_mean
                if (
                    comparable
                    and reference_mean > 0
                )
                else np.nan
            )

            records.append({

                "player_id": player_id,

                "player_name": history[
                    "player_display_name"
                ].iloc[-1],

                "position": position,

                "weather_dimension": (
                    weather_dimension
                ),

                "condition": str(condition),

                "metric": metric,

                "player_records": count,

                "unique_games": games,

                "missing_metric_values": (
                    len(group) - count
                ),

                "mean": mean,

                "median": (
                    float(values.median())
                    if count
                    else np.nan
                ),

                "standard_deviation": (
                    float(values.std(ddof=1))
                    if count >= 2
                    else np.nan
                ),

                "minimum": (
                    float(values.min())
                    if count
                    else np.nan
                ),

                "maximum": (
                    float(values.max())
                    if count
                    else np.nan
                ),

                "p25": (
                    float(values.quantile(0.25))
                    if count >= 4
                    else np.nan
                ),

                "p75": (
                    float(values.quantile(0.75))
                    if count >= 4
                    else np.nan
                ),

                "reference_condition": str(
                    reference_condition
                ),

                "reference_mean": reference_mean,

                "reference_games": reference_games,

                "absolute_difference": difference,

                "percentage_difference": (
                    percentage_difference
                ),

                "sample_size": sample_size,

                "reference_sample_size": (
                    reference_sample_size
                ),

                "comparison_available": comparable,

                "first_season": int(
                    history["season"].min()
                ),

                "last_season": int(
                    history["season"].max()
                ),

                "analysis_type": (
                    "individual_unadjusted_"
                    "historical_association"
                ),

                "schema_version": (
                    PLAYER_WEATHER_SCHEMA_VERSION
                ),

                "research_only": True,

                "pregame_feature_eligible": False,

                "model_training_eligible": False,
            })

    return pd.DataFrame(records)


def build_individual_weather_analysis(
    frame,
    player_id,
    *,
    position=None,
    start_season=None,
    end_season=None,
):

    summaries = []

    for dimension in (
        SUPPORTED_WEATHER_DIMENSIONS
    ):

        summary = summarize_individual_weather(
            frame,
            player_id,
            dimension,
            position=position,
            start_season=start_season,
            end_season=end_season,
        )

        if not summary.empty:
            summaries.append(summary)

    if not summaries:
        return pd.DataFrame()

    return pd.concat(
        summaries,
        ignore_index=True,
    )
