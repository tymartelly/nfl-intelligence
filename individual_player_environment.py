import duckdb
import numpy as np
import pandas as pd
import streamlit as st

from individual_player_config import (
    DB_PATH,
    get_position_metrics,
)

from team_identity import normalize_team

VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "team_normalized",
]

ENVIRONMENT_CATEGORIES = {
    "Temperature": "temperature_group",
    "Wind": "wind_group",
    "Precipitation": "precipitation_group",
    "Stadium environment": "stadium_group",
    "Roof condition": "roof_group",
    "Playing surface": "surface_group",
    "Home and away": "location_group",
    "Rest days": "rest_group",
}

WEATHER_COLUMNS = [
    "average_temperature_f",
    "average_wind_mph",
    "total_precipitation_mm",
    "average_humidity_pct",
    "coverage_pct",
]


def numeric_values(values):

    return pd.to_numeric(
        values,
        errors="coerce",
    ).replace(
        [np.inf, -np.inf],
        np.nan,
    )


def categorize_environment(records):

    result = records.copy()

    roof = (
        result["roof"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    result["roof_group"] = roof.map({
        "outdoors": "Outdoors",
        "dome": "Dome",
        "closed": "Retractable closed",
        "open": "Retractable open",
    }).fillna("Unknown")

    result["stadium_group"] = roof.map({
        "outdoors": "Outdoor",
        "open": "Outdoor",
        "dome": "Indoor",
        "closed": "Indoor",
    }).fillna("Unknown")

    surface = (
        result["surface"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    result["surface_group"] = surface.map({
        "grass": "Natural grass",
        "fieldturf": "Artificial turf",
        "matrixturf": "Artificial turf",
        "sportturf": "Artificial turf",
        "astroturf": "Artificial turf",
        "a_turf": "Artificial turf",
    }).fillna("Unknown")

    result["location_group"] = "Unknown"

    result.loc[
        result["env_true_home"].eq(True),
        "location_group",
    ] = "Home"

    result.loc[
        result["env_true_away"].eq(True),
        "location_group",
    ] = "Away"

    result.loc[
        result["env_neutral_site"].eq(True),
        "location_group",
    ] = "Neutral"

    rest = numeric_values(
        result["env_team_rest_days"]
    )

    rest = rest.where(rest.ge(0))

    result["rest_group"] = pd.cut(
        rest,
        bins=[0, 6, 7, 8, 11, np.inf],
        labels=[
            "0-5 days",
            "6 days",
            "7 days",
            "8-10 days",
            "11+ days",
        ],
        right=False,
    ).astype("string").fillna("Unknown")

    outdoor = result[
        "stadium_group"
    ].eq("Outdoor")

    historical = result[
        "weather_data_type"
    ].eq("historical_reanalysis")

    eligible = outdoor & historical

    for column in WEATHER_COLUMNS:

        result[column] = numeric_values(
            result[column]
        )

    temperature = result[
        "average_temperature_f"
    ].where(eligible)

    wind = result[
        "average_wind_mph"
    ].where(eligible)

    wind = wind.where(wind.ge(0))

    precipitation = result[
        "total_precipitation_mm"
    ].where(eligible)

    result["temperature_group"] = pd.cut(
        temperature,
        bins=[
            -np.inf, 32, 50, 70, 85, np.inf
        ],
        labels=[
            "Below 32 F",
            "32-49 F",
            "50-69 F",
            "70-84 F",
            "85 F and above",
        ],
        right=False,
    ).astype("string").fillna("Unknown")

    result["wind_group"] = pd.cut(
        wind,
        bins=[0, 5, 10, 15, 20, np.inf],
        labels=[
            "Below 5 mph",
            "5-9 mph",
            "10-14 mph",
            "15-19 mph",
            "20 mph and above",
        ],
        right=False,
    ).astype("string").fillna("Unknown")

    result["precipitation_group"] = "Unknown"

    result.loc[
        precipitation.eq(0),
        "precipitation_group",
    ] = "Dry"

    result.loc[
        precipitation.gt(0),
        "precipitation_group",
    ] = "Precipitation recorded"

    indoor = result[
        "stadium_group"
    ].eq("Indoor")

    for column in (
        "temperature_group",
        "wind_group",
        "precipitation_group",
    ):

        result.loc[
            indoor,
            column,
        ] = "Indoor - not applicable"

    result["research_only"] = True
    result["publication_time_verified"] = False
    result["prediction_authorized"] = False

    return result


def load_individual_environment(
    logs,
    database_path=DB_PATH,
):

    if logs.duplicated(KEYS).any():

        raise ValueError(
            "Duplicate historical matchup keys"
        )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        schedule = connection.execute("""
            SELECT
                season,
                game_id,
                offense_team AS team_normalized,
                stadium,
                roof,
                surface,
                env_team_rest_days,
                env_opponent_rest_days,
                env_true_home,
                env_true_away,
                env_neutral_site
            FROM environment_actual_schedule
        """).df()

        weather = connection.execute("""
            SELECT
                season,
                game_id,
                average_temperature_f,
                average_wind_mph,
                total_precipitation_mm,
                average_humidity_pct,
                coverage_pct,
                weather_exposure,
                weather_data_type,
                weather_provider,
                window_start_utc,
                window_end_utc
            FROM game_weather_history
        """).df()

    schedule["team_normalized"] = (
        schedule["team_normalized"]
        .map(normalize_team)
    )

    if schedule.duplicated(KEYS).any():

        raise ValueError(
            "Duplicate team environment records"
        )

    game_keys = ["season", "game_id"]

    if weather.duplicated(game_keys).any():

        raise ValueError(
            "Duplicate game weather records"
        )

    result = logs.merge(
        schedule,
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator="schedule_match",
    )

    result = result.merge(
        weather,
        on=game_keys,
        how="left",
        validate="many_to_one",
        indicator="weather_match",
    )

    return categorize_environment(result)


def summarize_environment(
    records,
    category,
    metric,
):

    if category not in ENVIRONMENT_CATEGORIES:

        raise ValueError(
            "Unsupported environmental category"
        )

    column = ENVIRONMENT_CATEGORIES[
        category
    ]

    frame = records.copy()

    frame[metric] = numeric_values(
        frame[metric]
    )

    overall = frame[metric].mean()

    rows = []

    for label, group in frame.groupby(
        column,
        dropna=False,
        observed=True,
    ):

        values = group[metric].dropna()

        mean = (
            float(values.mean())
            if len(values) else None
        )

        rows.append({
            "Condition": label,
            "Recorded games": len(group),
            "Valid observations": len(values),
            "Missing observations":
                len(group) - len(values),
            "Mean": mean,
            "Median":
                float(values.median())
                if len(values) else None,
            "Standard deviation":
                float(values.std(ddof=1))
                if len(values) > 1 else None,
            "Difference from overall mean":
                mean - overall
                if mean is not None
                and pd.notna(overall)
                else None,
        })

    return pd.DataFrame(rows)


def render_individual_environment(
    logs,
    position,
):

    st.subheader(
        "Historical environmental performance"
    )

    st.caption(
        "Descriptive comparisons using "
        "historical schedule and weather records. "
        "Not verified pregame forecasts."
    )

    if logs.empty:

        st.info("No historical game logs.")

        return

    records = load_individual_environment(
        logs
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Recorded games",
        len(records),
    )

    c2.metric(
        "Schedule matches",
        int(
            records["schedule_match"]
            .eq("both").sum()
        ),
    )

    c3.metric(
        "Weather archive matches",
        int(
            records["weather_match"]
            .eq("both").sum()
        ),
    )

    category = st.selectbox(
        "Environmental condition",
        list(ENVIRONMENT_CATEGORIES),
        key="ipa_environment_category",
    )

    metric = st.selectbox(
        "Environmental performance metric",
        get_position_metrics(position),
        key=f"ipa_environment_metric_{position}",
    )

    summary = summarize_environment(
        records,
        category,
        metric,
    )

    st.dataframe(
        summary,
        hide_index=True,
        width="stretch",
    )

    chart = summary.loc[
        summary["Valid observations"].gt(0)
        & ~summary["Condition"].isin([
            "Unknown",
            "Indoor - not applicable",
        ])
    ]

    if not chart.empty:

        st.bar_chart(
            chart,
            x="Condition",
            y="Mean",
        )

    if summary[
        "Valid observations"
    ].lt(5).any():

        st.warning(
            "Some conditions contain fewer "
            "than five valid observations."
        )

    st.caption(
        "Weather values describe archived "
        "reanalysis windows, not necessarily "
        "conditions at every moment of play. "
        "Differences do not establish causation."
    )

    with st.expander(
        "Environmental data coverage"
    ):

        coverage = pd.DataFrame([
            {
                "Metric": column,
                "Observed":
                    int(records[column].notna().sum()),
                "Missing":
                    int(records[column].isna().sum()),
            }
            for column in WEATHER_COLUMNS
        ])

        st.dataframe(
            coverage,
            hide_index=True,
            width="stretch",
        )

    with st.expander(
        "Historical environmental game records"
    ):

        st.dataframe(
            records[[
                "season",
                "game_id",
                "team_normalized",
                "stadium",
                "roof_group",
                "surface_group",
                "location_group",
                "rest_group",
                "temperature_group",
                "wind_group",
                "precipitation_group",
                "average_temperature_f",
                "average_wind_mph",
                "total_precipitation_mm",
                "coverage_pct",
                "weather_data_type",
                metric,
            ]],
            hide_index=True,
            width="stretch",
        )
