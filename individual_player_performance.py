import duckdb
import numpy as np
import pandas as pd

from team_identity import normalized_team_sql

from individual_player_config import (
    DB_PATH,
    ROLLING_WINDOWS,
    get_position_metrics,
    validate_season,
)


def load_individual_game_logs(
    player_id,
    position,
    season=None,
    database_path=DB_PATH,
):

    metrics = get_position_metrics(position)

    if season is not None:
        validate_season(season)

    parameters = [player_id, position]

    season_condition = ""

    if season is not None:

        season_condition = "AND c.season = ?"

        parameters.append(season)

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        columns = {
            row[0]
            for row in connection.execute(
                "DESCRIBE player_stats"
            ).fetchall()
        }

        available_metrics = [
            metric for metric in metrics
            if metric in columns
        ]

        metric_sql = "".join(
            f', p."{metric}"'
            for metric in available_metrics
        )

        logs = connection.execute(f"""
            SELECT
                c.season,
                c.week,
                c.game_id,
                c.player_id,
                c.player_display_name,
                c.model_position,
                c.team_normalized,
                c.opponent_team,
                c.offense_home,
                c.reference_kickoff_utc,
                c.season_type
                {metric_sql}
            FROM central_feature_context c
            JOIN player_stats p
                ON c.season = p.season
                AND c.game_id = p.game_id
                AND c.player_id = p.player_id
                AND {normalized_team_sql("p.team")}
                    = {normalized_team_sql("c.team_normalized")}
            JOIN schedules s
                ON c.game_id = s.game_id
                AND c.season = s.season
            WHERE c.player_id = ?
              AND c.model_position = ?
              AND s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
              {season_condition}
            ORDER BY
                c.reference_kickoff_utc NULLS LAST,
                c.game_id
        """, parameters).df()

    if logs["game_id"].duplicated().any():
        raise ValueError(
            "Ambiguous player-game records"
        )

    for metric in metrics:

        if metric not in logs.columns:

            logs[metric] = np.nan

        logs[metric] = (
            pd.to_numeric(
                logs[metric],
                errors="coerce",
            )
            .replace(
                [np.inf, -np.inf],
                np.nan,
            )
        )

    logs["home_away"] = (
        logs["offense_home"]
        .map({
            True: "Home",
            False: "Away",
        })
        .fillna("N/A")
    )

    logs["research_only"] = True

    logs["publication_time_verified"] = False

    logs["prediction_authorized"] = False

    return logs.reset_index(drop=True)


def summarize_individual_performance(
    logs,
    position,
):

    rows = []

    for metric in get_position_metrics(position):

        values = logs[metric].dropna()

        count = len(values)

        rows.append({
            "Metric": metric,
            "Recorded games": len(logs),
            "Valid observations": count,
            "Missing observations":
                len(logs) - count,
            "Total":
                float(values.sum())
                if count else None,
            "Mean":
                float(values.mean())
                if count else None,
            "Median":
                float(values.median())
                if count else None,
            "Standard deviation":
                float(values.std(ddof=1))
                if count > 1 else None,
            "Minimum":
                float(values.min())
                if count else None,
            "Maximum":
                float(values.max())
                if count else None,
        })

    return pd.DataFrame(rows)


def summarize_season_performance(
    logs,
    position,
):

    rows = []

    for season, group in logs.groupby(
        "season",
        sort=True,
    ):

        summary = summarize_individual_performance(
            group,
            position,
        )

        summary.insert(
            0,
            "Season",
            int(season),
        )

        rows.append(summary)

    if not rows:

        return pd.DataFrame()

    return pd.concat(
        rows,
        ignore_index=True,
    )


def build_rolling_performance(
    logs,
    position,
    metric,
):

    if metric not in get_position_metrics(position):
        raise ValueError(
            f"Unsupported metric: {metric}"
        )

    result = logs.loc[
        logs["reference_kickoff_utc"].notna(),
        [
            "season",
            "week",
            "game_id",
            "reference_kickoff_utc",
            metric,
        ],
    ].copy()

    result = result.sort_values(
        [
            "reference_kickoff_utc",
            "game_id",
        ]
    ).reset_index(drop=True)

    grouped = result.groupby(
        "season",
        sort=False,
    )[metric]

    for window in ROLLING_WINDOWS:

        result[f"last_{window}_mean"] = (
            grouped.transform(
                lambda values: values.rolling(
                    window,
                    min_periods=1,
                ).mean()
            )
        )

        result[f"last_{window}_valid_count"] = (
            grouped.transform(
                lambda values: values.rolling(
                    window,
                    min_periods=1,
                ).count()
            )
        )

    result["research_only"] = True

    result["includes_current_record"] = True

    result["pregame_feature_eligible"] = False

    result["prediction_authorized"] = False

    return result
