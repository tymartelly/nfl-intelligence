import numpy as np
import pandas as pd
import streamlit as st
import altair as alt

from individual_player_config import (
    get_position_metrics,
)

from individual_player_directory import (
    load_player_directory,
)

from individual_player_performance import (
    load_individual_game_logs,
)

from individual_player_consistency import (
    summarize_consistency,
)

from individual_player_usage import (
    load_individual_usage,
    summarize_usage_family,
)

from individual_player_environment import (
    ENVIRONMENT_CATEGORIES,
    load_individual_environment,
    summarize_environment,
)

VERSION = "1.0.0"

COMPARISON_WINDOWS = {
    "All selected records": None,
    "Last 3 recorded games": 3,
    "Last 5 recorded games": 5,
    "Last 8 recorded games": 8,
}


def select_comparison_window(
    logs,
    position,
    window=None,
):

    if window not in (None, 3, 5, 8):

        raise ValueError(
            "Unsupported comparison window"
        )

    records = logs.loc[
        logs["model_position"].eq(position)
    ].copy()

    if records.duplicated([
        "season",
        "game_id",
        "player_id",
        "team_normalized",
    ]).any():

        raise ValueError(
            "Duplicate comparison records"
        )

    if window is not None:

        records = records.dropna(
            subset=["reference_kickoff_utc"]
        )

    records = records.sort_values(
        [
            "reference_kickoff_utc",
            "game_id",
        ],
        na_position="first",
    )

    if window is not None:

        records = records.tail(window)

    return records.reset_index(drop=True)


def load_comparison_records(
    player_ids,
    position,
    season=None,
    window=None,
):

    player_ids = list(
        dict.fromkeys(
            map(str, player_ids)
        )
    )

    if not 2 <= len(player_ids) <= 4:

        raise ValueError(
            "Select two to four distinct players"
        )

    directory = load_player_directory(
        position=position,
        season=season,
    )

    directory["player_id"] = (
        directory["player_id"].astype(str)
    )

    indexed = directory.set_index(
        "player_id"
    )

    result = {}

    for player_id in player_ids:

        if player_id not in indexed.index:

            raise ValueError(
                "Player outside selected directory"
            )

        logs = load_individual_game_logs(
            player_id,
            position,
            season,
        )

        records = select_comparison_window(
            logs,
            position,
            window,
        )

        result[player_id] = {
            "label": indexed.loc[
                player_id,
                "player_label",
            ],
            "records": records,
        }

    return result


def summarize_player_comparison(
    players,
    position,
):

    rows = []

    for player_id, player in players.items():

        records = player["records"]

        for metric in get_position_metrics(
            position
        ):

            summary = summarize_consistency(
                records,
                metric,
            )

            values = pd.to_numeric(
                records[metric],
                errors="coerce",
            ).replace(
                [np.inf, -np.inf],
                np.nan,
            ).dropna()

            rows.append({
                "Player": player["label"],
                "Player ID": player_id,
                "Metric": metric,
                "Recorded games": len(records),
                "Valid observations":
                    summary["valid_observations"],
                "Missing observations":
                    summary["missing_observations"],
                "Total":
                    float(values.sum())
                    if len(values) else None,
                "Mean": summary["mean"],
                "Median": summary["median"],
                "Standard deviation":
                    summary["standard_deviation"],
                "Coefficient of variation":
                    summary["coefficient_of_variation"],
                "P10":
                    summary["percentiles"]["P10"],
                "P25":
                    summary["percentiles"]["P25"],
                "P75":
                    summary["percentiles"]["P75"],
                "P90":
                    summary["percentiles"]["P90"],
                "Research only": True,
                "Prediction authorized": False,
            })

    return pd.DataFrame(rows)


def build_comparison_distribution(
    players,
    metric,
):

    frames = []

    for player_id, player in players.items():

        records = player["records"]

        values = pd.to_numeric(
            records[metric],
            errors="coerce",
        ).replace(
            [np.inf, -np.inf],
            np.nan,
        ).dropna()

        frames.append(pd.DataFrame({
            "Player": (
                str(player["label"])
                + " [" + player_id + "]"
            ),
            "Historical value": values.to_numpy(),
        }))

    return pd.concat(
        frames,
        ignore_index=True,
    )


def summarize_comparison_usage(
    players,
    position,
    window=3,
):

    frames = []

    for player_id, player in players.items():

        records = player["records"]

        if records.empty:

            continue

        families = load_individual_usage(
            records,
            position,
            window,
        )

        for family, payload in families.items():

            summary = summarize_usage_family(
                payload["records"],
                payload["columns"],
            )

            summary.insert(
                0,
                "Player",
                player["label"],
            )

            summary.insert(
                1,
                "Player ID",
                player_id,
            )

            summary.insert(
                2,
                "Category",
                family,
            )

            summary["Source"] = (
                payload["source"]
            )

            frames.append(summary)

    return (
        pd.concat(
            frames,
            ignore_index=True,
        )
        if frames else pd.DataFrame()
    )


def summarize_comparison_environment(
    players,
    category,
    metric,
):

    frames = []

    for player_id, player in players.items():

        records = player["records"]

        if records.empty:

            continue

        environment = load_individual_environment(
            records
        )

        summary = summarize_environment(
            environment,
            category,
            metric,
        )

        summary.insert(
            0,
            "Player",
            player["label"],
        )

        summary.insert(
            1,
            "Player ID",
            player_id,
        )

        frames.append(summary)

    return (
        pd.concat(
            frames,
            ignore_index=True,
        )
        if frames else pd.DataFrame()
    )


def render_individual_comparisons(
    logs,
    position,
):

    st.subheader(
        "Same-position player comparisons"
    )

    st.caption(
        "Historical research only. "
        "Players are compared using common "
        "metric definitions, not necessarily "
        "identical opponents or schedules."
    )

    if logs.empty:

        st.info("No selected player records.")

        return

    player_id = str(
        logs["player_id"].iloc[0]
    )

    season_options = [
        "All archived seasons",
        *sorted(
            logs["season"].astype(int).unique(),
            reverse=True,
        ),
    ]

    season_selection = st.selectbox(
        "Comparison season",
        season_options,
        key=f"ipa_compare_season_{player_id}",
    )

    season = (
        None
        if season_selection == "All archived seasons"
        else int(season_selection)
    )

    directory = load_player_directory(
        position=position,
        season=season,
    )

    directory["player_id"] = (
        directory["player_id"].astype(str)
    )

    labels = directory.set_index(
        "player_id"
    )["player_label"].to_dict()

    options = [
        identifier
        for identifier in labels
        if identifier != player_id
    ]

    peers = st.multiselect(
        "Select up to three comparison players",
        options,
        format_func=lambda value: labels[value],
        max_selections=3,
        key=f"ipa_compare_players_{position}_{player_id}_{season}",
    )

    window_label = st.selectbox(
        "Comparison observation window",
        list(COMPARISON_WINDOWS),
        key="ipa_compare_window",
    )

    if not peers:

        st.info(
            "Select at least one comparison player."
        )

        return

    players = load_comparison_records(
        [player_id, *peers],
        position,
        season,
        COMPARISON_WINDOWS[window_label],
    )

    metric = st.selectbox(
        "Comparison performance metric",
        get_position_metrics(position),
        key=f"ipa_compare_metric_{position}",
    )

    summary = summarize_player_comparison(
        players,
        position,
    )

    selected = summary.loc[
        summary["Metric"].eq(metric)
    ]

    st.dataframe(
        selected,
        hide_index=True,
        width="stretch",
    )

    if selected[
        "Valid observations"
    ].lt(5).any():

        st.warning(
            "At least one player has fewer "
            "than five valid observations."
        )

    st.subheader(
        "Historical mean comparison"
    )

    chart_data = selected.dropna(
        subset=["Mean"]
    )

    if not chart_data.empty:

        st.bar_chart(
            chart_data,
            x="Player",
            y="Mean",
        )

    st.subheader(
        "Historical outcome distributions"
    )

    distribution = (
        build_comparison_distribution(
            players,
            metric,
        )
    )

    if not distribution.empty:

        chart = alt.Chart(
            distribution
        ).mark_boxplot(
            extent=1.5,
            size=35,
        ).encode(
            x=alt.X(
                "Historical value:Q",
                title=metric,
            ),
            y=alt.Y(
                "Player:N",
                title=None,
            ),
            color=alt.Color(
                "Player:N",
                legend=None,
            ),
        ).properties(
            height=240
        )

        st.altair_chart(
            chart,
            width="stretch",
        )

    st.caption(
        "Box plots show the median, "
        "interquartile range and 1.5-IQR "
        "whisker convention. Historical "
        "distributions are not forecast intervals."
    )

    with st.expander(
        "All position-specific metrics"
    ):

        st.dataframe(
            summary,
            hide_index=True,
            width="stretch",
        )

    comparison_type = st.selectbox(
        "Advanced comparison category",
        (
            "Usage and efficiency",
            "Environmental performance",
        ),
        key="ipa_advanced_comparison",
    )

    if comparison_type == "Usage and efficiency":

        usage_window = st.selectbox(
            "Archived usage reference window",
            (3, 5, 8),
            key="ipa_compare_usage_window",
        )

        usage = summarize_comparison_usage(
            players,
            position,
            usage_window,
        )

        st.caption(
            "Averages of archived lagged values. "
            "These are not independent game-level "
            "usage observations."
        )

        st.dataframe(
            usage,
            hide_index=True,
            width="stretch",
        )

    else:

        category = st.selectbox(
            "Comparable environmental condition",
            list(ENVIRONMENT_CATEGORIES),
            key="ipa_compare_environment",
        )

        environment = (
            summarize_comparison_environment(
                players,
                category,
                metric,
            )
        )

        st.caption(
            "Descriptive condition groups. "
            "Differences may reflect opponents, "
            "roles, seasons and other confounders."
        )

        st.dataframe(
            environment,
            hide_index=True,
            width="stretch",
        )
