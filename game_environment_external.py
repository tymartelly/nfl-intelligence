"""External game environment research features."""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from game_environment_source import (
    KEYS,
    load_environment_context,
)

from team_identity import normalize_team

DB_PATH = Path("data/nfl_intelligence.duckdb")

VERSION = "1.0.0"


def query(sql, params=None):

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as con:

        return con.execute(
            sql,
            params or [],
        ).fetchdf()


def add_flags(frame, family):

    frame = frame.copy()

    frame["environment_family"] = family
    frame["environment_schema_version"] = VERSION
    frame["research_only"] = True
    frame["publication_time_verified"] = False
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return frame


def load_schedule_environment(season):

    schedules = query("""
        SELECT
            season,
            game_id,
            home_team,
            away_team,
            home_rest,
            away_rest,
            location,
            stadium_id,
            stadium,
            roof,
            surface,
            div_game
        FROM schedules
        WHERE season = ?
          AND home_score IS NOT NULL
          AND away_score IS NOT NULL
    """, [season])

    frames = []

    for side, opponent in (
        ("home", "away"),
        ("away", "home"),
    ):

        frame = schedules[
            [
                "season",
                "game_id",
                "location",
                "stadium_id",
                "stadium",
                "roof",
                "surface",
                "div_game",
            ]
        ].copy()

        frame["offense_team"] = (
            schedules[f"{side}_team"]
            .map(normalize_team)
        )

        frame["env_team_rest_days"] = (
            schedules[f"{side}_rest"]
        )

        frame["env_opponent_rest_days"] = (
            schedules[f"{opponent}_rest"]
        )

        frame["env_designated_home"] = (
            side == "home"
        )

        frames.append(frame)

    result = pd.concat(
        frames,
        ignore_index=True,
    )

    for column in (
        "env_team_rest_days",
        "env_opponent_rest_days",
    ):

        result[column] = pd.to_numeric(
            result[column],
            errors="coerce",
        ).astype("Float64")

        result[column] = result[column].where(
            result[column].gt(0)
        )

    result["env_rest_advantage_days"] = (
        result["env_team_rest_days"]
        - result["env_opponent_rest_days"]
    )

    result["env_short_rest"] = (
        result["env_team_rest_days"].le(6)
    )

    result["env_extended_rest"] = (
        result["env_team_rest_days"].ge(10)
    )

    result["env_bye_length_rest"] = (
        result["env_team_rest_days"].ge(13)
    )

    location = (
        result["location"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    result["env_neutral_site"] = (
        location.eq("neutral")
        .where(
            location.isin(["home", "neutral"])
        )
    )

    result["env_true_home"] = (
        result["env_designated_home"]
        & ~result["env_neutral_site"]
    )

    result["env_true_away"] = (
        ~result["env_designated_home"]
        & ~result["env_neutral_site"]
    )

    context = load_environment_context(
        season
    )

    result = result.merge(
        context[
            KEYS + ["game_order_timestamp"]
        ],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    result = result.sort_values(
        [
            "season",
            "offense_team",
            "game_order_timestamp",
        ]
    )

    grouped = result.groupby(
        ["season", "offense_team"],
        sort=False,
    )

    result["env_previous_game_away"] = (
        grouped["env_true_away"].shift(1)
    )

    result["env_consecutive_away_games"] = (
        result["env_true_away"]
        & result["env_previous_game_away"]
    )

    return add_flags(result, "schedule")


def load_weather_environment(season):

    context = load_environment_context(
        season
    )

    weather = query("""
        SELECT
            season,
            game_id,
            physical_venue_id,
            weather_exposure,
            average_temperature_f,
            average_apparent_temperature_f,
            average_humidity_pct,
            average_wind_mph,
            maximum_wind_mph,
            maximum_gust_mph,
            total_precipitation_mm,
            total_rain_mm,
            total_snowfall_cm,
            coverage_pct,
            weather_data_type,
            weather_provider,
            weather_model
        FROM game_weather_history
        WHERE season = ?
    """, [season])

    weather["env_weather_observed"] = True

    if weather.duplicated(
        ["season", "game_id"]
    ).any():

        raise ValueError(
            "Duplicate historical weather games"
        )

    result = context[KEYS].merge(
        weather,
        on=["season", "game_id"],
        how="left",
        validate="many_to_one",
    )

    result["env_weather_observed"] = (
        result["env_weather_observed"]
        .fillna(False)
        .astype(bool)
    )

    for column in (
        "average_temperature_f",
        "average_wind_mph",
        "total_precipitation_mm",
        "total_snowfall_cm",
    ):

        result[column] = pd.to_numeric(
            result[column],
            errors="coerce",
        ).astype("Float64")

    result["env_freezing_weather"] = (
        result["average_temperature_f"].le(32)
    )

    result["env_cold_weather"] = (
        result["average_temperature_f"].le(45)
    )

    result["env_hot_weather"] = (
        result["average_temperature_f"].gt(85)
    )

    result["env_strong_wind"] = (
        result["average_wind_mph"].gt(10)
    )

    result["env_very_strong_wind"] = (
        result["average_wind_mph"].gt(20)
    )

    result["env_precipitation_present"] = (
        result["total_precipitation_mm"].gt(0)
    )

    result["env_snowfall_present"] = (
        result["total_snowfall_cm"].gt(0)
    )

    return add_flags(result, "weather")


def load_offensive_line_environment(season):

    columns = [
        "ctx_ol_roster_count",
        "ctx_ol_participating_count",
        "ctx_ol_unknown_snap_count",
        "ctx_ol_reported_out_count",
        "ctx_ol_mean_offense_pct",
        "ctx_ol_top_five_count",
        "ctx_ol_top_five_mean_snap_share",
        "ctx_ol_returning_top_five",
        "ctx_ol_top_five_changes",
        "ctx_ol_top_five_continuity",
    ]

    selected = ", ".join(columns)

    source = query(f"""
        SELECT
            season,
            game_id,
            team_normalized AS offense_team,
            {selected}
        FROM participation_advanced_actuals
        WHERE season = ?
    """, [season])

    grouped = source.groupby(
        KEYS,
        sort=False,
    )

    for column in columns:

        conflicts = grouped[column].nunique(
            dropna=True
        )

        if conflicts.gt(1).any():

            raise ValueError(
                f"Inconsistent team OL values: {column}"
            )

    summary = grouped[
        columns
    ].first().reset_index()

    summary["env_ol_context_observed"] = (
        summary[columns].notna().any(axis=1)
    )

    context = load_environment_context(
        season
    )

    result = context[KEYS].merge(
        summary,
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    result["env_ol_context_observed"] = (
        result["env_ol_context_observed"]
        .fillna(False)
        .astype(bool)
    )

    result["env_ol_measurement_type"] = (
        "historical_top_five_snap_proxy"
    )

    return add_flags(result, "offensive_line")


def load_personnel_environment(season):

    reports = query("""
        SELECT
            season,
            game_id,
            player_id,
            team_normalized AS offense_team,
            injury_report_matched,
            injury_reported_out,
            injury_reported_doubtful,
            injury_reported_questionable,
            injury_practice_limited,
            injury_practice_dnp,
            injury_modified_before_cutoff
        FROM participation_injury_reports
        WHERE season = ?
    """, [season])

    if reports.duplicated(
        KEYS + ["player_id"]
    ).any():

        raise ValueError(
            "Duplicate personnel records"
        )

    matched = reports.loc[
        reports["injury_report_matched"].eq(True)
    ].copy()

    result = reports.groupby(
        KEYS
    ).size().rename(
        "env_personnel_player_records"
    ).reset_index()

    counts = matched.groupby(
        KEYS
    ).size().rename(
        "env_matched_injury_reports"
    ).reset_index()

    result = result.merge(
        counts,
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    result["env_matched_injury_reports"] = (
        result["env_matched_injury_reports"]
        .fillna(0)
    )

    for source, metric in (
        ("injury_reported_out", "env_reported_out"),
        ("injury_reported_doubtful", "env_reported_doubtful"),
        ("injury_reported_questionable", "env_reported_questionable"),
        ("injury_practice_limited", "env_practice_limited"),
        ("injury_practice_dnp", "env_practice_dnp"),
        ("injury_modified_before_cutoff", "env_reports_before_cutoff"),
    ):

        summary = matched.groupby(
            KEYS
        )[source].agg(
            ["sum", "count", "size"]
        ).reset_index()

        summary[metric] = summary["sum"].where(
            summary["count"].eq(summary["size"])
        )

        summary = summary.rename(
            columns={
                "count": f"{metric}_sample_count"
            }
        )

        result = result.merge(
            summary[
                KEYS + [
                    metric,
                    f"{metric}_sample_count",
                ]
            ],
            on=KEYS,
            how="left",
            validate="one_to_one",
        )

    result["env_injury_reports_observed"] = (
        result["env_matched_injury_reports"].gt(0)
    )

    result["env_personnel_scope"] = (
        "matched_historical_player_feature_records"
    )

    context = load_environment_context(
        season
    )

    result = context[KEYS].merge(
        result,
        on=KEYS,
        how="left",
        validate="one_to_one",
    )


    result["env_injury_reports_observed"] = (
        result["env_injury_reports_observed"]
        .astype("boolean")
    )

    return add_flags(result, "personnel")


def build_external_environment(season):

    return {
        "schedule": load_schedule_environment(
            season
        ),
        "weather": load_weather_environment(
            season
        ),
        "offensive_line": load_offensive_line_environment(
            season
        ),
        "personnel": load_personnel_environment(
            season
        ),
    }
