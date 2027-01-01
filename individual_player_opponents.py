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

DEFENSIVE_METRICS = {
    "QB": (
        "passing_yards_allowed",
        "passing_tds_allowed",
        "passing_attempts_allowed",
        "interceptions_recorded",
        "sacks_recorded",
        "rushing_yards_allowed",
    ),
    "RB": (
        "rushing_yards_allowed",
        "rushing_tds_allowed",
        "carries_allowed",
        "receiving_yards_allowed",
        "receptions_allowed",
        "targets_allowed",
    ),
    "WR": (
        "receiving_yards_allowed",
        "receiving_tds_allowed",
        "receptions_allowed",
        "targets_allowed",
    ),
    "TE": (
        "receiving_yards_allowed",
        "receiving_tds_allowed",
        "receptions_allowed",
        "targets_allowed",
    ),
}


def summarize_opponent_performance(
    logs,
    metric,
):

    frame = logs.copy()

    frame["opponent_normalized"] = (
        frame["opponent_team"]
        .map(normalize_team)
    )

    frame[metric] = pd.to_numeric(
        frame[metric],
        errors="coerce",
    ).replace(
        [np.inf, -np.inf],
        np.nan,
    )

    overall = frame[metric].mean()

    rows = []

    for opponent, group in frame.groupby(
        "opponent_normalized",
        dropna=False,
    ):

        values = group[metric].dropna()

        mean = (
            float(values.mean())
            if len(values) else None
        )

        rows.append({
            "Opponent":
                opponent
                if pd.notna(opponent)
                else "Unknown",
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


def load_opponent_defensive_context(
    logs,
    position,
    window=5,
    database_path=DB_PATH,
):

    if position not in DEFENSIVE_METRICS:

        raise ValueError(
            "Unsupported position"
        )

    if window not in (3, 5, 8):

        raise ValueError(
            "Unsupported defensive window"
        )

    base = logs[[
        "season",
        "game_id",
        "player_id",
        "team_normalized",
        "opponent_team",
        "model_position",
        "reference_kickoff_utc",
    ]].copy()

    base["defense_team"] = (
        base["opponent_team"]
        .map(normalize_team)
    )

    base = base.loc[
        base["model_position"].eq(position)
        & base["defense_team"].notna()
    ].copy()

    keys = [
        "season",
        "game_id",
        "defense_team",
        "model_position",
    ]

    if base.duplicated(keys).any():

        raise ValueError(
            "Ambiguous matchup identity"
        )

    columns = [
        f"def_last_{window}_{metric}_mean"
        for metric in DEFENSIVE_METRICS[position]
    ]

    if base.empty:

        for column in columns:

            base[column] = np.nan

        base["source_match"] = "left_only"

        return base

    seasons = sorted(
        base["season"].astype(int).unique()
    )

    placeholders = ", ".join(
        "?" for _ in seasons
    )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        available = {
            row[0]
            for row in connection.execute(
                "DESCRIBE defense_history_position"
            ).fetchall()
        }

        selected = [
            column
            for column in columns
            if column in available
        ]

        quoted = ", ".join(
            f'"{column}"'
            for column in keys + selected
        )

        source = connection.execute(
            f"""
            SELECT {quoted}
            FROM defense_history_position
            WHERE model_position = ?
              AND season IN ({placeholders})
            """,
            [position, *map(int, seasons)],
        ).df()

    source["defense_team"] = (
        source["defense_team"]
        .map(normalize_team)
    )

    if source.duplicated(keys).any():

        raise ValueError(
            "Duplicate defensive matchup keys"
        )

    result = base.merge(
        source,
        on=keys,
        how="left",
        validate="one_to_one",
        indicator="source_match",
    )

    for column in columns:

        if column not in result:

            result[column] = np.nan

    result["research_only"] = True

    result["publication_time_verified"] = False

    result["prediction_authorized"] = False

    return result


def render_individual_opponents(
    logs,
    position,
):

    st.subheader(
        "Opponent-specific historical performance"
    )

    st.caption(
        "Historical comparisons are descriptive. "
        "Differences do not establish a causal "
        "defensive effect."
    )

    if logs.empty:

        st.info("No historical game logs.")

        return

    metric = st.selectbox(
        "Opponent performance metric",
        get_position_metrics(position),
        key=f"ipa_opponent_metric_{position}",
    )

    summary = summarize_opponent_performance(
        logs,
        metric,
    )

    st.dataframe(
        summary,
        hide_index=True,
        width="stretch",
    )

    opponents = sorted(
        logs["opponent_team"]
        .map(normalize_team)
        .dropna()
        .unique()
        .tolist()
    )

    if not opponents:

        st.info(
            "No resolved opponent identities."
        )

        return

    opponent = st.selectbox(
        "Historical opponent",
        opponents,
        key="ipa_selected_opponent",
    )

    selected = logs.loc[
        logs["opponent_team"]
        .map(normalize_team)
        .eq(opponent)
    ].copy()

    st.metric(
        "Recorded matchup games",
        len(selected),
    )

    if selected[metric].notna().sum() < 5:

        st.warning(
            "Fewer than five valid matchup "
            "observations. Interpret cautiously."
        )

    st.dataframe(
        selected[[
            "season",
            "week",
            "game_id",
            "team_normalized",
            "opponent_team",
            "home_away",
            metric,
        ]].iloc[::-1],
        hide_index=True,
        width="stretch",
    )

    st.subheader(
        "Archived defensive context"
    )

    window = st.selectbox(
        "Defensive reference window",
        (3, 5, 8),
        index=1,
        key="ipa_defense_window",
    )

    context = load_opponent_defensive_context(
        selected,
        position,
        window,
    )

    matched = int(
        context["source_match"]
        .eq("both")
        .sum()
    )

    st.metric(
        "Matched defensive records",
        matched,
    )

    st.caption(
        "Matched by season, game, opponent "
        "franchise and recorded position. "
        "Archived lagged defensive features "
        "are not verified pregame inputs."
    )

    st.dataframe(
        context,
        hide_index=True,
        width="stretch",
    )
