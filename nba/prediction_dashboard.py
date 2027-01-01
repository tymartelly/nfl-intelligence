
import json
import hashlib
import numpy as np
import pandas as pd
import streamlit as st

from pathlib import Path

from nba.config import (
    NBA_DATA_DIR, NBA_SEASON,
    NBA_POSITIONS, NBA_TARGETS,
    resolve_report_paths,
    resolve_portable_path,
)

from nba.models.joint_probability import (
    JointProbabilityEngine,
    COMPONENTS,
    THRESHOLDS,
)

from nba.features.season_baselines import (
    load_season_history,
)

REPORTS = NBA_DATA_DIR / "reports"

LABELS = {'pts': 'Points', 'ast': 'Assists', 'reb': 'Rebounds', 'pra': 'Points + Rebounds + Assists', 'fg3m': 'Three-Pointers Made', 'stl': 'Steals', 'blk': 'Blocks', 'dd': 'Double-Double', 'td': 'Triple-Double'}

POSITIONS = list(NBA_POSITIONS)


def read_report(name):

    return resolve_report_paths(json.loads(
        (REPORTS / name).read_text(encoding="utf-8")
    ))


def fingerprint(path):

    with open(path, "rb") as handle:

        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()


@st.cache_data(show_spinner=False)
def load_dashboard_data(version):

    probability = read_report(
        "nba10_probability_latest.json"
    )

    unified = read_report(
        "nba09_unified_latest.json"
    )

    research = read_report(
        "full_season_research_latest.json"
    )

    assert probability["season"] == NBA_SEASON
    assert probability["status"] == (
        "JOINT_PROBABILITY_ENGINE_EVALUATED"
    )

    probability_root = resolve_portable_path(
        probability["output_directory"]
    )

    research_root = resolve_portable_path(
        research["output_directory"]
    )

    residual_path = (
        probability_root / "residual_library.csv"
    )

    assert fingerprint(residual_path) == (
        probability["residual_library_sha256"]
    )

    residuals = pd.read_csv(
        residual_path,
        dtype={"game_id": str},
    )

    projections = pd.read_csv(
        resolve_portable_path(unified["output_directory"])
        / "unified_holdout_projections.csv",
        dtype={"game_id": str},
    )

    projections = projections[
        projections["prediction_status"]
        == "EXPERIMENTAL_RESEARCH_ONLY"
    ].copy()

    roles = pd.read_csv(
        research_root
        / "historical_role_classifications.csv",
        dtype={"game_id": str},
    )

    keys = ["game_id", "player_id"]

    projections = projections.merge(
        roles[keys + ["estimated_position"]],
        on=keys,
        how="left",
        validate="one_to_one",
    )

    projections["position"] = (
        projections["estimated_position"]
        .fillna("UNRESOLVED")
    )

    from nba.research_dashboard import (
        player_directory, team_directory, query,
    )

    projections = projections.merge(
        player_directory()[["player_id", "player_name"]],
        on="player_id",
        how="left",
        validate="many_to_one",
    )

    features = pd.read_csv(
        research_root / "historical_features.csv",
        dtype={"game_id": str},
    )

    context_columns = [
        "opponent_id",
        "is_home",
        "projected_minutes_baseline",
        "opponent_defensive_rating",
        "opponent_points_allowed",
        "opponent_assists_allowed",
        "opponent_rebounds_allowed",
        "prior_opponent_games",
        "prior_opponent_pts",
        "prior_opponent_ast",
        "prior_opponent_reb",
        "dvp_points_per36",
        "dvp_assists_per36",
        "dvp_rebounds_per36",
    ]

    missing_context = [
        column for column in context_columns
        if column not in projections.columns
    ]

    projections = projections.merge(
        features[keys + missing_context],
        on=keys,
        how="left",
        validate="one_to_one",
    )

    teams = team_directory().set_index(
        "team_id"
    )["abbreviation"]

    projections["team_name"] = (
        projections["team_id"].map(teams)
    )

    projections["opponent_name"] = (
        projections["opponent_id"].map(teams)
    )

    history, metadata = load_season_history()

    venues = query(
        "SELECT game_id, home_team_id FROM nba_schedule "
        "WHERE season = ?", [NBA_SEASON]
    )

    history = history.merge(
        venues, on="game_id", how="left",
        validate="many_to_one",
    )

    history["is_home"] = (
        history["team_id"] == history["home_team_id"]
    ).where(history["home_team_id"].notna())


    projections["game_date"] = pd.to_datetime(
        projections["game_date"]
    ).dt.normalize()

    history["game_date"] = pd.to_datetime(
        history["game_date"]
    ).dt.normalize()

    assert projections["season"].eq(
        NBA_SEASON
    ).all()

    assert not projections.duplicated(keys).any()

    return projections, history, residuals


def render_historical_player_predictions():

    st.title("NBA Player Predictions")

    st.warning(
        "Experimental historical replay. "
        "Probabilities are uncalibrated and conditional "
        "on playing. Live inference is disabled."
    )

    st.caption(
        "Combined 2026-27 Statistical Projection | "
        "124 statistical features | 15 feature groups"
    )

    version = fingerprint(
        REPORTS / "nba10_probability_latest.json"
    )

    projections, history, residuals = (
        load_dashboard_data(version)
    )

    engine = JointProbabilityEngine(residuals)

    position = st.selectbox(
        "Position",
        POSITIONS,
        key="nba_prediction_position",
    )

    scope = st.radio(
        "Position filter",
        ["Selected position", "All players", "Unresolved"],
        horizontal=True,
        key="nba_prediction_position_scope",
    )

    available = projections.copy()

    if scope == "Selected position":

        available = available[
            available["position"] == position
        ]

    elif scope == "Unresolved":

        available = available[
            available["position"] == "UNRESOLVED"
        ]

    if available.empty:

        st.info("No eligible historical records.")
        return

    dates = sorted(
        available["game_date"].unique(),
        reverse=True,
    )

    date = st.selectbox(
        "Historical game date",
        dates,
        format_func=lambda value:
            pd.Timestamp(value).strftime("%Y-%m-%d"),
        key="nba_prediction_date",
    )

    available = available[
        available["game_date"] == date
    ]

    player_ids = sorted(
        available["player_id"].unique()
    )

    player_names = (
        available.drop_duplicates("player_id")
        .set_index("player_id")["player_name"]
        .to_dict()
    )

    player = st.selectbox(
        "NBA Player",
        player_ids,
        format_func=lambda value:
            str(player_names.get(value, value)),
        key="nba_prediction_player",
    )

    selected = available[
        available["player_id"] == player
    ]

    game_id = st.selectbox(
        "Game",
        selected["game_id"].unique(),
        key="nba_prediction_game",
    )

    row = selected[
        selected["game_id"] == game_id
    ].iloc[0]

    target = st.selectbox(
        "Statistical category",
        list(LABELS),
        format_func=lambda value: LABELS[value],
        key="nba_prediction_target",
    )

    if target in ("dd", "td"):

        threshold = 1

    else:

        custom = st.checkbox(
            "Custom threshold",
            key="nba_custom_threshold",
        )

        if custom:

            threshold = st.number_input(
                "Minimum statistic",
                min_value=0.5,
                max_value=200.0,
                value=float(THRESHOLDS[target][0]),
                step=0.5,
                key="nba_custom_line",
            )

        else:

            threshold = st.selectbox(
                "Alternate threshold",
                THRESHOLDS[target],
                key="nba_default_line",
            )

    means = {
        component: float(
            row[component + "_projection"]
        )
        for component in COMPONENTS
    }

    seed = int.from_bytes(
        hashlib.sha256(
            (
                str(row["game_id"])
                + ":"
                + str(row["player_id"])
            ).encode()
        ).digest()[:4],
        "big",
    )

    draws = engine.simulate(
        means, seed=seed
    )

    probability = engine.probability(
        draws, target, threshold
    )

    prior = history[
        (history["player_id"] == player)
        & (history["game_date"] < date)
    ].sort_values("game_date")

    current_team = prior[
        prior["team_id"] == row["team_id"]
    ]

    def hit_rate(frame):

        if frame.empty:
            return "Unavailable"

        return (
            f"{(frame[target] >= threshold).mean():.1%}"
            f" ({len(frame)} games)"
        )

    st.subheader(
        str(row["player_name"])
        + " | " + str(row["team_name"])
        + " vs " + str(row["opponent_name"])
    )

    st.caption(
        "Historical replay | "
        + ("Home" if row["is_home"] else "Away")
    )

    def display_value(value):
        return (
            f"{value:.2f}"
            if pd.notna(value)
            else "Unavailable"
        )

    a, b, c = st.columns(3)

    a.metric(
        "Projected Minutes (Baseline)",
        display_value(row["projected_minutes_baseline"]),
    )

    b.metric(
        "Opponent Defensive Rating",
        display_value(row["opponent_defensive_rating"]),
    )

    c.metric(
        "Injury Availability",
        "Unverified",
    )

    a, b = st.columns(2)

    a.metric(
        "Home Hit Rate",
        hit_rate(prior[prior["is_home"] == True]),
    )

    b.metric(
        "Away Hit Rate",
        hit_rate(prior[prior["is_home"] == False]),
    )

    with st.expander("Opponent matchup research"):

        st.write({
            "Prior opponent games":
                display_value(row["prior_opponent_games"]),
            "Prior opponent points":
                display_value(row["prior_opponent_pts"]),
            "Prior opponent assists":
                display_value(row["prior_opponent_ast"]),
            "Prior opponent rebounds":
                display_value(row["prior_opponent_reb"]),
            "Opponent points allowed":
                display_value(row["opponent_points_allowed"]),
            "Opponent assists allowed":
                display_value(row["opponent_assists_allowed"]),
            "Opponent rebounds allowed":
                display_value(row["opponent_rebounds_allowed"]),
            "Role points allowed per 36":
                display_value(row["dvp_points_per36"]),
            "Role assists allowed per 36":
                display_value(row["dvp_assists_per36"]),
            "Role rebounds allowed per 36":
                display_value(row["dvp_rebounds_per36"]),
        })

    st.subheader(LABELS[target])

    a, b, c = st.columns(3)

    if target in ("dd", "td"):

        a.metric(
            "Simulated event probability",
            f"{probability:.1%}",
        )

    else:

        a.metric(
            "Point projection",
            f"{row[target + '_projection']:.2f}",
        )

    b.metric(
        "Probability Yes",
        f"{probability:.1%}",
    )

    c.metric(
        "Probability No",
        f"{1-probability:.1%}",
    )

    a, b, c = st.columns(3)

    a.metric(
        "Season hit rate",
        hit_rate(prior),
    )

    b.metric(
        "Last 5 hit rate",
        hit_rate(prior.tail(5)),
    )

    c.metric(
        "Last 10 hit rate",
        hit_rate(prior.tail(10)),
    )

    a, b, c = st.columns(3)

    a.metric(
        "Current-team hit rate",
        hit_rate(current_team),
    )

    b.metric(
        "Season average",
        (
            f"{prior[target].mean():.2f}"
            if len(prior) else "Unavailable"
        ),
    )

    c.metric(
        "Prior appearances",
        len(prior),
    )

    if target not in ("dd", "td"):

        lower, upper = np.quantile(
            draws[target], [0.10, 0.90]
        )

        st.metric(
            "Nominal 80% prediction interval",
            f"{lower:.0f} - {upper:.0f}",
        )

        st.caption(
            "Simulated mean: "
            f"{draws[target].mean():.2f}. "
            "May differ from the point projection."
        )

    st.subheader("Alternate thresholds")

    table = engine.summarize(draws)

    table = table[
        table["target"] == target
    ].copy()

    table["historical_hit_rate"] = [
        hit_rate_for_line(
            prior, target, line
        )
        for line in table["threshold"]
    ]

    st.dataframe(
        table[[
            "threshold",
            "probability_yes",
            "probability_no",
            "historical_hit_rate",
        ]],
        hide_index=True,
        width="stretch",
        column_config={
            "probability_yes":
                st.column_config.NumberColumn(
                    "Model Yes", format="percent"
                ),
            "probability_no":
                st.column_config.NumberColumn(
                    "Model No", format="percent"
                ),
            "historical_hit_rate":
                st.column_config.NumberColumn(
                    "Historical hit rate",
                    format="percent",
                ),
        },
    )

    st.subheader("Previous player performances")

    if not prior.empty:

        st.line_chart(
            prior.set_index("game_date")[target]
        )

        st.dataframe(
            prior[[
                "game_date", "team_id",
                "pts", "ast", "reb", "pra",
                "fg3m", "stl", "blk", "dd", "td",
            ]].sort_values(
                "game_date", ascending=False
            ),
            hide_index=True,
            width="stretch",
        )

    st.caption(
        "Position: " + str(row["position"])
        + " | Position classification is experimental."
    )


def hit_rate_for_line(history, target, threshold):

    if history.empty:
        return np.nan

    return float(
        (history[target] >= threshold).mean()
    )


def render_historical_performance():

    st.title("NBA Prediction Performance")

    st.warning(
        "Experimental retrospective evaluation. "
        "Unified probabilities have not been "
        "independently validated."
    )

    probability = read_report(
        "nba10_probability_latest.json"
    )

    unified = read_report(
        "nba09_unified_latest.json"
    )

    holdout = read_report(
        "nba08_holdout_latest.json"
    )

    root = Path(
        probability["output_directory"]
    )

    a, b, c = st.columns(3)

    a.metric(
        "Prediction categories",
        probability["registered_categories"],
    )

    b.metric(
        "Probability records",
        f"{probability['probability_records']:,}",
    )

    c.metric(
        "Simulations",
        f"{probability['total_simulated_outcomes']:,}",
    )

    st.subheader("Original model holdout")

    st.dataframe(
        pd.read_csv(
            resolve_portable_path(holdout["output_directory"])
            / "holdout_comparison.csv"
        ),
        hide_index=True,
        width="stretch",
    )

    st.subheader("Unified numerical engine")

    st.dataframe(
        pd.read_csv(
            resolve_portable_path(unified["output_directory"])
            / "unified_holdout_metrics.csv"
        ),
        hide_index=True,
        width="stretch",
    )

    st.subheader("Probability performance")

    st.dataframe(
        pd.read_csv(
            root / "category_metrics.csv"
        ),
        hide_index=True,
        width="stretch",
    )

    target = st.selectbox(
        "Evaluate category",
        list(LABELS),
        format_func=lambda value: LABELS[value],
        key="nba_performance_target",
    )

    thresholds = pd.read_csv(
        root / "threshold_metrics.csv"
    )

    selected = thresholds[
        thresholds["target"] == target
    ]

    st.dataframe(
        selected,
        hide_index=True,
        width="stretch",
    )

    st.line_chart(
        selected.set_index("threshold")[[
            "observed_rate",
            "predicted_rate",
        ]]
    )

    st.subheader("Probability reliability")

    reliability = pd.read_csv(
        root / "probability_reliability.csv"
    )

    st.dataframe(
        reliability[
            reliability["target"] == target
        ],
        hide_index=True,
        width="stretch",
    )


def render_prediction_performance():

    from nba.storage.prediction_tracking import (
        read_performance,
    )

    mode = st.radio(
        "Evaluation mode",
        [
            "Prospective predictions",
            "Historical research",
        ],
        horizontal=True,
        key="nba_performance_mode",
    )

    if mode == "Historical research":

        st.warning(
            "Historical replay and reused holdout "
            "diagnostics are not independently "
            "validated prospective predictions."
        )

        render_historical_performance()
        return

    st.title("Prospective Prediction Performance")

    performance = read_performance()

    a, b, c = st.columns(3)

    a.metric(
        "Recorded Predictions",
        performance["predictions"],
    )

    b.metric(
        "Reconciled Outcomes",
        performance["outcomes"],
    )

    c.metric(
        "Pending Outcomes",
        performance["predictions"]
        - performance["outcomes"],
    )

    st.caption(
        "Only predictions genuinely recorded before "
        "scheduled tipoff are included. "
        "Historical replay is excluded."
    )

    if performance["predictions"] == 0:

        st.info(
            "No prospective predictions have been "
            "recorded. Experimental activation "
            "requires NBA-13 safeguards."
        )

        return

    st.subheader("Participation outcomes")

    st.dataframe(
        performance["participation"],
        hide_index=True,
        width="stretch",
    )

    st.subheader("Weekly point prediction performance")

    st.dataframe(
        performance["weekly_points"],
        hide_index=True,
        width="stretch",
    )

    st.subheader("Weekly probability performance")

    frame = performance["weekly_thresholds"]

    if not frame.empty:

        target = st.selectbox(
            "Statistical category",
            sorted(frame["target"].unique()),
            key="nba_prospective_performance_target",
        )

        frame = frame[
            frame["target"] == target
        ]

    st.dataframe(
        frame,
        hide_index=True,
        width="stretch",
    )

    st.caption(
        "DNP and unresolved participation are "
        "excluded from statistical accuracy metrics. "
        "Probabilities remain experimental."
    )



def render_player_predictions():

    from nba.unified_dashboard import (
        render_unified_predictions,
    )

    render_unified_predictions()
