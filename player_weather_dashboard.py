
"""Read-only player weather research dashboard."""

import pandas as pd
import streamlit as st

from player_weather_sensitivity import (
    SUPPORTED_POSITIONS,
    SUPPORTED_WEATHER_DIMENSIONS,
    POSITION_PERFORMANCE_METRICS,
    summarize_weather_conditions,
    summarize_position_weather,
    build_weather_player_directory,
    load_individual_weather_history,
    summarize_individual_weather,
)

from player_weather_usage import (
    USAGE_METRICS,
    POSITION_EFFICIENCY,
    load_player_weather_usage,
    summarize_weather_usage,
)

from player_weather_controls import (
    WEATHER_CONTROL_CONFIGURATIONS,
    summarize_controlled_weather,
)


WEATHER_DIMENSION_LABELS = {
    "temperature_category": "Temperature",
    "wind_category": "Wind speed",
    "precipitation_category": "Precipitation",
    "snowfall_present": "Snowfall",
    "cold_and_windy": "Cold and windy",
    "wet_and_windy": "Wet and windy",
}


def metric_label(value):
    return str(value).replace("_", " ").title()


@st.cache_data(ttl=300, show_spinner=False)
def load_dashboard_weather(start_season, end_season):

    return load_player_weather_usage(
        start_season=start_season,
        end_season=end_season,
    )


def display_table(frame, columns):

    if frame.empty:
        st.info("No matching historical records.")
        return

    available = [
        column for column in columns
        if column in frame.columns
    ]

    st.dataframe(
        frame[available].round(2),
        width="stretch",
        hide_index=True,
    )


def select_weather_dimension(key):

    return st.selectbox(
        "Weather condition",
        SUPPORTED_WEATHER_DIMENSIONS,
        format_func=lambda value: (
            WEATHER_DIMENSION_LABELS.get(
                value, metric_label(value)
            )
        ),
        key=key,
    )


def render_weather_overview(frame):

    st.subheader("Historical Weather Overview")

    games = frame.drop_duplicates("game_id")

    columns = st.columns(4)

    columns[0].metric(
        "Historical games",
        f"{len(games):,}",
    )

    columns[1].metric(
        "Player-game records",
        f"{len(frame):,}",
    )

    columns[2].metric(
        "Unique players",
        f"{frame['player_id'].nunique():,}",
    )

    columns[3].metric(
        "Physical venues",
        games["physical_venue_id"].nunique(),
    )

    columns = st.columns(3)

    columns[0].metric(
        "Average temperature",
        f"{games['average_temperature_f'].mean():.1f} F",
    )

    columns[1].metric(
        "Average wind",
        f"{games['average_wind_mph'].mean():.1f} mph",
    )

    columns[2].metric(
        "Games with precipitation",
        int(games["precipitation_present"].sum()),
    )

    st.markdown("#### Weather distributions")

    dimension = select_weather_dimension(
        "weather_overview_dimension"
    )

    counts = (
        games[dimension]
        .dropna()
        .astype(str)
        .value_counts()
        .rename("Games")
    )

    st.bar_chart(counts)

    st.markdown("#### Historical coverage by season")

    coverage = frame.groupby("season").agg(
        player_records=("player_id", "size"),
        unique_players=("player_id", "nunique"),
        unique_games=("game_id", "nunique"),
        venues=("physical_venue_id", "nunique"),
    )

    st.dataframe(
        coverage,
        width="stretch",
    )


def render_position_weather(frame):

    st.subheader("Position Weather Analysis")

    position = st.selectbox(
        "Position",
        SUPPORTED_POSITIONS,
        key="weather_position",
    )

    dimension = select_weather_dimension(
        "weather_position_dimension"
    )

    metric = st.selectbox(
        "Performance metric",
        POSITION_PERFORMANCE_METRICS[position],
        format_func=metric_label,
        key="weather_position_metric",
    )

    summary = summarize_position_weather(
        frame,
        position,
        dimension,
    )

    if summary.empty:
        st.info("No matching historical records.")
        return

    selected = summary.loc[
        summary["metric"].eq(metric)
    ]

    if not selected.empty:

        st.bar_chart(
            selected.set_index("condition")["mean"]
        )

    display_table(selected, [
        "condition",
        "player_records",
        "unique_games",
        "unique_players",
        "mean",
        "median",
        "standard_deviation",
        "reference_mean",
        "absolute_difference",
        "percentage_difference",
        "sample_size",
        "comparison_available",
    ])

    st.caption(
        "Unadjusted historical associations. "
        "Differences may reflect player ability, "
        "opponents, usage or other factors."
    )


def render_individual_weather(frame):

    st.subheader("Individual Player Weather Analysis")

    directory = build_weather_player_directory(frame)

    position = st.selectbox(
        "Position",
        SUPPORTED_POSITIONS,
        key="weather_individual_position",
    )

    directory = directory.loc[
        directory["position"].eq(position)
    ]

    search = st.text_input(
        "Search player name",
        key="weather_player_search",
    ).strip()

    if search:

        directory = directory.loc[
            directory["player_name"]
            .astype("string")
            .str.contains(
                search,
                case=False,
                regex=False,
                na=False,
            )
        ]

    if directory.empty:
        st.info("No matching players.")
        return

    labels = {
        row.player_id: (
            f"{row.player_name} | "
            f"{row.latest_recorded_team} | "
            f"{row.weather_games} games"
        )
        for row in directory.itertuples()
    }

    player_id = st.selectbox(
        "Player",
        list(labels),
        format_func=lambda value: labels[value],
        key="weather_individual_player",
    )

    history = load_individual_weather_history(
        frame,
        player_id,
        position=position,
    )

    if history.empty:
        st.info("No player weather history.")
        return

    columns = st.columns(3)

    columns[0].metric(
        "Historical games",
        len(history),
    )

    columns[1].metric(
        "Seasons",
        history["season"].nunique(),
    )

    columns[2].metric(
        "Venues",
        history["physical_venue_id"].nunique(),
    )

    dimension = select_weather_dimension(
        "weather_individual_dimension"
    )

    metric = st.selectbox(
        "Performance metric",
        POSITION_PERFORMANCE_METRICS[position],
        format_func=metric_label,
        key="weather_individual_metric",
    )

    analysis = summarize_individual_weather(
        frame,
        player_id,
        dimension,
        position=position,
    )

    if not analysis.empty:

        selected = analysis.loc[
            analysis["metric"].eq(metric)
        ]

        if not selected.empty:

            st.bar_chart(
                selected.set_index("condition")["mean"]
            )

        display_table(selected, [
            "condition",
            "unique_games",
            "mean",
            "median",
            "standard_deviation",
            "reference_mean",
            "reference_games",
            "absolute_difference",
            "percentage_difference",
            "sample_size",
            "comparison_available",
        ])

    with st.expander("Historical game log"):

        display_table(
            history.sort_values(
                "game_order_timestamp",
                ascending=False,
            ),
            [
                "season",
                "week",
                "game_id",
                "opponent_team",
                "physical_venue_id",
                "average_temperature_f",
                "average_wind_mph",
                "total_precipitation_mm",
                "temperature_category",
                "wind_category",
                metric,
            ],
        )


def render_weather_usage(frame):

    st.subheader("Weather Usage and Efficiency")

    position = st.selectbox(
        "Position",
        SUPPORTED_POSITIONS,
        key="weather_usage_position",
    )

    scope = st.radio(
        "Analysis scope",
        ["Position", "Individual player"],
        horizontal=True,
        key="weather_usage_scope",
    )

    player_id = None

    if scope == "Individual player":

        directory = build_weather_player_directory(frame)

        directory = directory.loc[
            directory["position"].eq(position)
        ]

        if directory.empty:
            st.info("No matching players.")
            return

        labels = dict(zip(
            directory["player_id"],
            directory["player_name"],
        ))

        player_id = st.selectbox(
            "Player",
            list(labels),
            format_func=lambda value: labels[value],
            key="weather_usage_player",
        )

    dimension = select_weather_dimension(
        "weather_usage_dimension"
    )

    metric = st.selectbox(
        "Usage or efficiency metric",
        USAGE_METRICS[position]
        + POSITION_EFFICIENCY[position],
        format_func=metric_label,
        key="weather_usage_metric",
    )

    analysis = summarize_weather_usage(
        frame,
        position,
        dimension,
        player_id=player_id,
    )

    if analysis.empty:
        st.info("No matching usage records.")
        return

    selected = analysis.loc[
        analysis["metric"].eq(metric)
    ]

    if not selected.empty:

        st.bar_chart(
            selected.set_index("condition")["value"]
        )

    display_table(selected, [
        "condition",
        "metric_type",
        "unique_games",
        "unique_players",
        "value",
        "reference_value",
        "absolute_difference",
        "percentage_difference",
        "total_opportunities",
        "sample_size",
        "aggregation_method",
    ])

    st.caption(
        "Efficiency uses pooled opportunity-weighted "
        "ratios. Usage represents recorded player-game "
        "averages, not verified snap participation."
    )


def render_weather_controls(frame):

    st.subheader("Controlled Weather Associations")

    position = st.selectbox(
        "Position",
        SUPPORTED_POSITIONS,
        key="weather_controls_position",
    )

    dimension = select_weather_dimension(
        "weather_controls_dimension"
    )

    metrics = tuple(dict.fromkeys(
        POSITION_PERFORMANCE_METRICS[position]
        + USAGE_METRICS[position]
    ))

    metric = st.selectbox(
        "Metric",
        metrics,
        format_func=metric_label,
        key="weather_controls_metric",
    )

    configuration = st.selectbox(
        "Statistical control",
        list(WEATHER_CONTROL_CONFIGURATIONS),
        format_func=metric_label,
        key="weather_controls_configuration",
    )

    controls = WEATHER_CONTROL_CONFIGURATIONS[
        configuration
    ]

    analysis = summarize_controlled_weather(
        frame,
        position,
        dimension,
        metric,
        additional_controls=controls,
    )

    if analysis.empty:
        st.info("No matching comparison conditions.")
        return

    available = analysis.loc[
        analysis["comparison_available"]
    ]

    columns = st.columns(2)

    columns[0].metric(
        "Available comparisons",
        len(available),
    )

    columns[1].metric(
        "Insufficient comparisons",
        len(analysis) - len(available),
    )

    if not available.empty:

        st.bar_chart(
            available.set_index(
                "condition"
            )["adjusted_difference"]
        )

    display_table(analysis, [
        "condition",
        "reference_condition",
        "matched_groups",
        "condition_games",
        "reference_games",
        "unadjusted_difference",
        "adjusted_difference",
        "clustered_standard_error",
        "confidence_interval_lower",
        "confidence_interval_upper",
        "sample_reliability",
        "comparison_available",
    ])

    st.caption(
        "Exploratory exact-matched associations. "
        "Confidence intervals are game-clustered, "
        "not corrected for multiple comparisons, "
        "and do not establish causation."
    )


def render_weather_quality(frame):

    st.subheader("Weather Data Quality and Provenance")

    games = frame.drop_duplicates("game_id")

    quality = pd.DataFrame([
        {
            "check": "Player-game records",
            "value": len(frame),
        },
        {
            "check": "Unique historical games",
            "value": len(games),
        },
        {
            "check": "Duplicate player-game keys",
            "value": int(frame.duplicated([
                "season",
                "game_id",
                "player_id",
                "team_normalized",
            ]).sum()),
        },
        {
            "check": "Unmatched usage records",
            "value": int(
                (~frame["usage_matched"]).sum()
            ),
        },
        {
            "check": "Missing temperature games",
            "value": int(
                games["average_temperature_f"]
                .isna().sum()
            ),
        },
        {
            "check": "Missing wind games",
            "value": int(
                games["average_wind_mph"]
                .isna().sum()
            ),
        },
        {
            "check": "Missing precipitation games",
            "value": int(
                games["total_precipitation_mm"]
                .isna().sum()
            ),
        },
        {
            "check": "Missing gust games",
            "value": int(
                games["maximum_gust_mph"]
                .isna().sum()
            ),
        },
        {
            "check": "Pregame-eligible records",
            "value": int(
                frame["pregame_feature_eligible"].sum()
            ),
        },
        {
            "check": "Model-training-eligible records",
            "value": int(
                frame["model_training_eligible"].sum()
            ),
        },
    ])

    st.dataframe(
        quality,
        width="stretch",
        hide_index=True,
    )

    st.markdown("#### Weather source coverage")

    display_table(
        games.groupby(
            [
                "weather_provider",
                "weather_model",
                "weather_data_type",
            ],
            dropna=False,
        ).size().reset_index(name="games"),
        [
            "weather_provider",
            "weather_model",
            "weather_data_type",
            "games",
        ],
    )

    st.markdown("#### Venue coverage")

    venue_coverage = (
        games.groupby("physical_venue_id")
        .agg(
            historical_games=("game_id", "nunique"),
            first_season=("season", "min"),
            last_season=("season", "max"),
        )
        .reset_index()
        .sort_values(
            "historical_games",
            ascending=False,
        )
    )

    st.dataframe(
        venue_coverage,
        width="stretch",
        hide_index=True,
    )

    st.warning(
        "Historical reanalysis describes observed "
        "weather conditions and is not a verified "
        "pregame forecast. Stadium verification, "
        "forecast publication timing and production "
        "eligibility remain restricted."
    )


def render_player_weather(season):

    st.header("Weather Intelligence")

    st.caption(
        "Historical player performance, usage, "
        "efficiency and weather sensitivity."
    )

    st.info(
        "Research only. No production predictions "
        "or automatic weather adjustments."
    )

    selected_season = max(
        2016,
        min(int(season), 2026),
    )

    columns = st.columns(2)

    start_season = columns[0].selectbox(
        "Start season",
        list(range(2016, selected_season + 1)),
        index=0,
        key="weather_start_season",
    )

    end_seasons = list(
        range(start_season, selected_season + 1)
    )

    end_season = columns[1].selectbox(
        "End season",
        end_seasons,
        index=len(end_seasons) - 1,
        key="weather_end_season",
    )

    with st.spinner("Loading historical weather data..."):

        frame = load_dashboard_weather(
            start_season,
            end_season,
        )

    if frame.empty:

        st.info(
            "No historical weather data for this period."
        )

        return

    section = st.radio(
        "Weather research section",
        [
            "Overview",
            "Position Analysis",
            "Individual Player",
            "Usage & Efficiency",
            "Statistical Controls",
            "Data Quality",
        ],
        horizontal=True,
        key="weather_research_section",
    )

    renderers = {
        "Overview": render_weather_overview,
        "Position Analysis": render_position_weather,
        "Individual Player": render_individual_weather,
        "Usage & Efficiency": render_weather_usage,
        "Statistical Controls": render_weather_controls,
        "Data Quality": render_weather_quality,
    }

    renderers[section](frame)
