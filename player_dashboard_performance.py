"""Read-only historical player performance research."""

import duckdb
import pandas as pd
import streamlit as st

from player_dashboard_config import (
    DB_PATH,
    TARGET_LABELS,
    TARGET_SOURCE_COLUMNS,
    get_position_targets,
)

VERSION = "1.0.0"

OUTCOME_COLUMNS = (
    "passing_yards",
    "passing_tds",
    "passing_interceptions",
    "rushing_yards",
    "rushing_tds",
    "receiving_yards",
    "receiving_tds",
    "receptions",
)

OPPORTUNITY_COLUMNS = (
    "attempts",
    "completions",
    "carries",
    "targets",
    "receptions",
)

WINDOWS = (3, 5, 8)


def load_player_performance_history(
    season,
    game,
    player,
    database_path=DB_PATH,
):

    if int(game["season"]) != int(season):

        raise ValueError("Game season mismatch")

    cutoff = pd.Timestamp(
        game["cutoff_utc"]
    )

    if pd.isna(cutoff) or cutoff.tzinfo is None:

        raise ValueError(
            "Valid timezone-aware cutoff required"
        )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        available_columns = {
            row[0]
            for row in connection.execute(
                "DESCRIBE player_stats"
            ).fetchall()
        }

        requested_columns = tuple(
            dict.fromkeys(
                OUTCOME_COLUMNS + OPPORTUNITY_COLUMNS
            )
        )

        selected_columns = [
            column
            for column in requested_columns
            if column in available_columns
        ]

        if not selected_columns:

            raise ValueError(
                "No supported player statistics available"
            )

        statistics_sql = ", ".join(
            f'p."{column}"'
            for column in selected_columns
        )

        history = connection.execute(
            f"""
            SELECT
                c.season,
                c.game_id,
                c.week,
                c.player_id,
                c.team_normalized,
                c.model_position,
                c.reference_kickoff_utc,
                {statistics_sql}
            FROM central_feature_context AS c
            INNER JOIN player_stats AS p
                ON c.season = p.season
               AND c.game_id = p.game_id
               AND c.player_id = p.player_id
            INNER JOIN schedules AS s
                ON c.game_id = s.game_id
               AND c.season = s.season
            WHERE c.season = ?
              AND c.player_id = ?
              AND c.game_id <> ?
              AND c.reference_kickoff_utc < ?
              AND s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
            ORDER BY
                c.reference_kickoff_utc,
                c.game_id
            """,
            [
                int(season),
                player["player_id"],
                game["game_id"],
                cutoff,
            ],
        ).df()

    if history["game_id"].duplicated().any():

        raise ValueError(
            "Duplicate historical player-game records"
        )

    for column in requested_columns:

        if column not in history.columns:

            history[column] = float("nan")

        history[column] = pd.to_numeric(
            history[column],
            errors="coerce",
        )

        history[column] = history[column].where(
            history[column].abs() != float("inf")
        )

    for target_name, source_column in TARGET_SOURCE_COLUMNS.items():

        history[target_name] = history[source_column]

    history["research_only"] = True

    history["source_publication_verified"] = False

    history["source_completion_verified"] = False

    history["pregame_feature_eligible"] = False

    history["prediction_authorized"] = False

    return history.reset_index(drop=True)


def summarize_player_performance(
    history,
    position,
    target,
):

    if target not in get_position_targets(position):

        raise ValueError(
            "Unsupported position-target pair"
        )

    values = pd.to_numeric(
        history[target],
        errors="coerce",
    )

    valid = values.dropna()

    def optional_number(value):

        return (
            None
            if pd.isna(value)
            else float(value)
        )

    summary = {
        "target_name": target,
        "recorded_games": len(history),
        "valid_observations": len(valid),
        "missing_observations": int(
            values.isna().sum()
        ),
        "season_average": optional_number(
            valid.mean()
        ),
        "median": optional_number(
            valid.median()
        ),
        "standard_deviation": optional_number(
            valid.std(ddof=1)
        ),
        "minimum": optional_number(
            valid.min()
        ),
        "maximum": optional_number(
            valid.max()
        ),
        "research_only": True,
        "prediction_authorized": False,
    }

    for window in WINDOWS:

        recent = values.tail(window)

        summary[f"last_{window}_average"] = (
            optional_number(recent.mean())
        )

        summary[f"last_{window}_games"] = len(
            recent
        )

        summary[f"last_{window}_observations"] = int(
            recent.notna().sum()
        )

    return summary


def summarize_player_opportunities(history):

    rows = []

    for column in OPPORTUNITY_COLUMNS:

        values = history[column].dropna()

        rows.append({
            "Metric": column.replace(
                "_", " "
            ).title(),
            "Valid observations": len(values),
            "Missing observations": (
                len(history) - len(values)
            ),
            "Historical average": (
                float(values.mean())
                if not values.empty
                else None
            ),
        })

    return pd.DataFrame(rows)


def render_player_performance(
    season,
    game,
    player,
    position,
    target,
):

    st.subheader(
        "Historical Player Performance"
    )

    st.warning(
        "Retrospective descriptive research only. "
        "Historical publication times, game completion "
        "times and pregame availability are unverified."
    )

    try:

        history = load_player_performance_history(
            season,
            game,
            player,
        )

        summary = summarize_player_performance(
            history,
            position,
            target,
        )

    except Exception as exc:

        st.error(
            f"Player history unavailable: {exc}"
        )

        return

    if history.empty:

        st.info(
            "No earlier recorded games are available "
            "within the selected season."
        )

        return

    def display(value):

        return (
            "N/A"
            if value is None
            else f"{value:.2f}"
        )

    st.caption(
        f'{TARGET_LABELS[target]} | '
        f'{summary["valid_observations"]} valid '
        f'observations across '
        f'{summary["recorded_games"]} recorded games'
    )

    columns = st.columns(4)

    for column, label, key in zip(
        columns,
        (
            "Season Average",
            "Last 3 Games",
            "Last 5 Games",
            "Last 8 Games",
        ),
        (
            "season_average",
            "last_3_average",
            "last_5_average",
            "last_8_average",
        ),
    ):

        column.metric(
            label,
            display(summary[key]),
        )

    columns = st.columns(4)

    for column, label, key in zip(
        columns,
        (
            "Median",
            "Standard Deviation",
            "Minimum",
            "Maximum",
        ),
        (
            "median",
            "standard_deviation",
            "minimum",
            "maximum",
        ),
    ):

        column.metric(
            label,
            display(summary[key]),
        )

    coverage = pd.DataFrame([
        {
            "Window": f"Last {window}",
            "Recorded games": summary[
                f"last_{window}_games"
            ],
            "Valid observations": summary[
                f"last_{window}_observations"
            ],
        }
        for window in WINDOWS
    ])

    st.dataframe(
        coverage,
        hide_index=True,
        width="stretch",
    )

    st.subheader(
        "Game-by-Game Performance"
    )

    chart_data = history[
        ["game_id", target]
    ].copy()

    if chart_data[target].notna().any():

        st.bar_chart(
            chart_data.set_index("game_id")[target]
        )

    else:

        st.info(
            "No valid observations for this target."
        )

    st.subheader(
        "Historical Opportunities"
    )

    st.dataframe(
        summarize_player_opportunities(history),
        hide_index=True,
        width="stretch",
    )

    st.subheader(
        "Historical Game Log"
    )

    columns = list(dict.fromkeys([
        "week",
        "game_id",
        "team_normalized",
        target,
        *OPPORTUNITY_COLUMNS,
    ]))

    st.dataframe(
        history[columns].iloc[::-1],
        hide_index=True,
        width="stretch",
    )

    st.caption(
        "The selected game is excluded. "
        "Missing statistics remain missing. "
        "Earlier scheduled kickoff does not establish "
        "authenticated historical availability."
    )
