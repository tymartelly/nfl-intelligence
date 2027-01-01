"""Shared read-only player dashboard research adapter."""

import duckdb
import pandas as pd

from player_dashboard_config import DB_PATH
from team_identity import (
    normalize_team,
    normalized_team_sql,
)

VERSION = "1.1.0"

ALLOWED_TABLES = {
    "defense_history_position",
    "defense_history_passing",
    "defense_history_rushing",
    "defense_history_explosive",
    "defense_history_coverage",
    "defense_history_front",
    "defense_history_situational",
    "defense_history_source_coverage",
    "defense_history_adjusted",
    "environment_history_volume",
    "environment_history_pace",
    "environment_history_tendencies",
    "environment_history_script",
    "environment_history_efficiency",
    "environment_history_scoring",
    "environment_history_schedule",
    "environment_history_weather",
    "environment_history_offensive_line",
    "environment_history_personnel",
    "participation_snap_history",
    "participation_lagged_features",
    "participation_depth_roles",
    "participation_injury_reports",
    "participation_play_actuals",
    "participation_advanced_actuals",
    "participation_route_coverage",
    "player_features_rolling",
}

IDENTITY_COLUMNS = {
    "season",
    "week",
    "game_id",
    "player_id",
    "team",
    "team_normalized",
    "defense_team",
    "defteam",
    "offense_team",
    "posteam",
    "position",
    "model_position",
    "opponent",
    "opponent_team",
    "opponent_normalized",
}


def get_matchup_teams(game, player):

    team = normalize_team(
        player["team_normalized"]
    )

    home = normalize_team(game["home_team"])
    away = normalize_team(game["away_team"])

    if home == away:

        raise ValueError(
            "Ambiguous matchup teams"
        )

    if team == home:

        return team, away

    if team == away:

        return team, home

    raise ValueError(
        "Player team does not match selected game"
    )


def unavailable_result(table, reason):

    return {
        "table": table,
        "available": False,
        "reason": reason,
        "records": pd.DataFrame(),
        "reference_game_id": None,
        "reference_kickoff_utc": None,
        "research_only": True,
        "publication_verified": False,
        "pregame_feature_eligible": False,
        "prediction_authorized": False,
    }


def load_research_reference(
    table,
    season,
    game,
    team=None,
    player_id=None,
    position=None,
    prior_only=False,
    database_path=DB_PATH,
):

    if table not in ALLOWED_TABLES:

        raise ValueError(
            "Unsupported research table"
        )

    if int(game["season"]) != int(season):

        raise ValueError("Game season mismatch")

    cutoff = pd.Timestamp(game["cutoff_utc"])

    if pd.isna(cutoff) or cutoff.tzinfo is None:

        return unavailable_result(
            table,
            "Valid reference cutoff unavailable",
        )

    use_selected_game = (
        bool(game["completed"])
        and not prior_only
    )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        tables = {
            row[0]
            for row in connection.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        if table not in tables:

            return unavailable_result(
                table,
                "Source table unavailable",
            )

        columns = {
            row[0]
            for row in connection.execute(
                f'DESCRIBE "{table}"'
            ).fetchall()
        }

        if not {"season", "game_id"} <= columns:

            return unavailable_result(
                table,
                "Required game identity unavailable",
            )

        if table.startswith("defense_history_"):

            identity_priority = (
                "defense_team",
                "defteam",
            )

        elif table.startswith("environment_history_"):

            identity_priority = (
                "offense_team",
                "team_normalized",
                "posteam",
                "team",
            )

        else:

            identity_priority = (
                "team_normalized",
                "team",
            )

        identity_column = next(
            (
                name for name in identity_priority
                if name in columns
            ),
            None,
        )

        team_candidates = (
            [identity_column]
            if identity_column is not None
            else []
        )

        conditions = ["season = ?"]

        parameters = [int(season)]

        if team is not None:

            team = normalize_team(team)

            if team is None:

                return unavailable_result(
                    table,
                    "Invalid requested team identity",
                )

            if identity_column is None:

                return unavailable_result(
                    table,
                    "Verified source team identity unavailable",
                )

            conditions.append(
                normalized_team_sql(
                    f'"{identity_column}"'
                ) + " = ?"
            )

            parameters.append(team)

        if player_id is not None:

            if "player_id" not in columns:

                return unavailable_result(
                    table,
                    "Player identity unavailable",
                )

            conditions.append("player_id = ?")

            parameters.append(player_id)

        if position is not None:

            if position not in ("QB", "RB", "WR", "TE"):

                raise ValueError(
                    "Unsupported model position"
                )

            position_column = next(
                (
                    name for name in (
                        "model_position",
                        "offensive_position",
                        "position_group",
                        "position",
                    )
                    if name in columns
                ),
                None,
            )

            if position_column is None:

                return unavailable_result(
                    table,
                    "Position-specific source identity unavailable",
                )

            conditions.append(
                f'"{position_column}" = ?'
            )

            parameters.append(position)

        if use_selected_game:

            conditions.append("game_id = ?")

            parameters.append(
                game["game_id"]
            )

        where_sql = " AND ".join(conditions)

        records = connection.execute(
            f"""
            SELECT *
            FROM "{table}"
            WHERE {where_sql}
            """,
            parameters,
        ).df()

        if records.empty:

            return unavailable_result(
                table,
                "No matching research records",
            )

        schedules = connection.execute(
            """
            SELECT
                game_id,
                gameday,
                gametime,
                home_team,
                away_team,
                home_score,
                away_score
            FROM schedules
            WHERE season = ?
            """,
            [int(season)],
        ).df()

    if schedules["game_id"].duplicated().any():

        raise ValueError(
            "Duplicate schedule identifiers"
        )

    dates = pd.to_datetime(
        schedules["gameday"],
        errors="coerce",
    ).dt.strftime("%Y-%m-%d")

    local_times = pd.to_datetime(
        dates + " " + schedules["gametime"].astype(str),
        errors="coerce",
    )

    schedules["_reference_kickoff"] = (
        local_times.dt.tz_localize(
            "America/New_York",
            ambiguous="NaT",
            nonexistent="NaT",
        ).dt.tz_convert("UTC")
    )

    schedules["_completed"] = (
        schedules["home_score"].notna()
        & schedules["away_score"].notna()
    )

    if team is not None:

        schedules = schedules.loc[
            schedules["home_team"].map(
                normalize_team
            ).eq(team)
            | schedules["away_team"].map(
                normalize_team
            ).eq(team)
        ]

    if use_selected_game:

        schedules = schedules.loc[
            schedules["game_id"]
            == game["game_id"]
        ]

    else:

        schedules = schedules.loc[
            schedules["_completed"]
            & schedules["_reference_kickoff"].notna()
            & (
                schedules["_reference_kickoff"]
                < min(
                    cutoff,
                    pd.Timestamp.now(tz="UTC"),
                )
            )
            & (
                schedules["game_id"]
                != game["game_id"]
            )
        ]

    matched = records.merge(
        schedules[
            ["game_id", "_reference_kickoff"]
        ],
        on="game_id",
        how="inner",
        validate="many_to_one",
    )

    if matched.empty:

        return unavailable_result(
            table,
            "No eligible archived reference record",
        )

    references = matched[
        ["game_id", "_reference_kickoff"]
    ].drop_duplicates()

    references = references.sort_values(
        ["_reference_kickoff", "game_id"],
        ascending=False,
    )

    reference = references.iloc[0]

    matched = matched.loc[
        matched["game_id"]
        == reference["game_id"]
    ].copy()

    if team is not None:

        for name in team_candidates:

            if not matched[name].map(
                normalize_team
            ).eq(team).all():

                return unavailable_result(
                    table,
                    "Team identity alignment failed",
                )

    return {
        "table": table,
        "available": True,
        "reason": None,
        "records": matched.reset_index(drop=True),
        "reference_game_id": reference["game_id"],
        "reference_kickoff_utc": reference[
            "_reference_kickoff"
        ],
        "reference_type": (
            "Selected historical reference"
            if use_selected_game
            else "Earlier archived reference"
        ),
        "research_only": True,
        "publication_verified": False,
        "pregame_feature_eligible": False,
        "prediction_authorized": False,
    }


def build_metric_table(
    result,
    prefixes=(),
    explicit_columns=(),
):

    if not result["available"]:

        return pd.DataFrame(
            columns=["Metric", "Value"]
        )

    records = result["records"]

    selected = [
        column
        for column in records.columns
        if column not in IDENTITY_COLUMNS
        and (
            column in explicit_columns
            or any(
                column.startswith(prefix)
                for prefix in prefixes
            )
        )
    ]

    rows = []

    for index, record in records.iterrows():

        for column in selected:

            value = record[column]

            rows.append({
                "Source row": index + 1,
                "Metric": column,
                "Value": (
                    "N/A"
                    if pd.isna(value)
                    else str(value)
                ),
            })

    return pd.DataFrame(
        rows,
        columns=[
            "Source row",
            "Metric",
            "Value",
        ],
    )
