import duckdb
import pandas as pd

from individual_player_config import (
    DB_PATH,
    validate_position,
    validate_season,
)


def load_player_directory(
    position=None,
    season=None,
    search=None,
    database_path=DB_PATH,
):

    conditions = [
        "player_id IS NOT NULL",
        "model_position IN ('QB', 'RB', 'WR', 'TE')",
    ]

    parameters = []

    if position is not None:

        validate_position(position)

        conditions.append("model_position = ?")

        parameters.append(position)

    if season is not None:

        validate_season(season)

        conditions.append("season = ?")

        parameters.append(season)

    where = " AND ".join(conditions)

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        directory = connection.execute(f"""
            WITH records AS (
                SELECT
                    player_id,
                    player_display_name,
                    model_position,
                    team_normalized,
                    season,
                    game_id,
                    reference_kickoff_utc,
                    ROW_NUMBER() OVER (
                        PARTITION BY player_id
                        ORDER BY
                            reference_kickoff_utc DESC NULLS LAST,
                            season DESC,
                            game_id DESC,
                            team_normalized
                    ) AS record_rank
                FROM central_feature_context
                WHERE {where}
            ),
            totals AS (
                SELECT
                    player_id,
                    MIN(season) AS first_recorded_season,
                    MAX(season) AS last_recorded_season,
                    COUNT(DISTINCT season) AS recorded_seasons,
                    COUNT(DISTINCT game_id) AS recorded_games,
                    COUNT(DISTINCT team_normalized)
                        AS recorded_teams
                FROM records
                GROUP BY player_id
            )
            SELECT
                r.player_id,
                r.player_display_name,
                r.model_position,
                r.team_normalized AS latest_recorded_team,
                t.first_recorded_season,
                t.last_recorded_season,
                t.recorded_seasons,
                t.recorded_games,
                t.recorded_teams
            FROM records r
            JOIN totals t USING (player_id)
            WHERE r.record_rank = 1
            ORDER BY r.player_display_name, r.player_id
        """, parameters).df()

    if directory["player_id"].duplicated().any():
        raise ValueError(
            "Duplicate player directory identifiers"
        )

    directory["player_display_name"] = (
        directory["player_display_name"]
        .fillna(directory["player_id"])
    )

    if search and search.strip():

        term = search.strip()

        directory = directory.loc[
            directory["player_display_name"]
            .str.contains(
                term,
                case=False,
                regex=False,
            )
            |
            directory["player_id"]
            .astype(str)
            .str.contains(
                term,
                case=False,
                regex=False,
            )
        ].copy()

    directory["player_label"] = (
        directory["player_display_name"].astype(str)
        + " | "
        + directory["model_position"].astype(str)
        + " | "
        + directory["latest_recorded_team"].fillna("N/A")
    )

    directory["current_roster_verified"] = False

    directory["prediction_authorized"] = False

    return directory.reset_index(drop=True)


def select_directory_player(directory, player_id):

    selected = directory.loc[
        directory["player_id"] == player_id
    ]

    if len(selected) != 1:
        raise ValueError(
            "Player selection must resolve to one identity"
        )

    return selected.iloc[0].to_dict()


def load_player_career_profile(
    player_id,
    database_path=DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        history = connection.execute("""
            SELECT
                c.season,
                c.team_normalized,
                c.model_position,
                COUNT(DISTINCT c.game_id)
                    AS recorded_games,
                MIN(c.reference_kickoff_utc)
                    AS first_recorded_kickoff,
                MAX(c.reference_kickoff_utc)
                    AS last_recorded_kickoff
            FROM central_feature_context c
            JOIN schedules s
                ON c.game_id = s.game_id
                AND c.season = s.season
            WHERE c.player_id = ?
              AND s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
            GROUP BY
                c.season,
                c.team_normalized,
                c.model_position
            ORDER BY
                c.season,
                first_recorded_kickoff
        """, [player_id]).df()

        totals = connection.execute("""
            SELECT
                COUNT(DISTINCT c.game_id)
                    AS recorded_games,
                COUNT(DISTINCT c.season)
                    AS recorded_seasons,
                COUNT(DISTINCT c.team_normalized)
                    AS recorded_teams
            FROM central_feature_context c
            JOIN schedules s
                ON c.game_id = s.game_id
                AND c.season = s.season
            WHERE c.player_id = ?
              AND s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
        """, [player_id]).df()

    return {
        "player_id": player_id,
        "history": history,
        "recorded_games": int(
            totals.iloc[0]["recorded_games"]
        ),
        "recorded_seasons": int(
            totals.iloc[0]["recorded_seasons"]
        ),
        "recorded_teams": int(
            totals.iloc[0]["recorded_teams"]
        ),
        "available_seasons": sorted(
            history["season"]
            .dropna()
            .astype(int)
            .unique()
            .tolist(),
            reverse=True,
        ),
        "complete_career_verified": False,
        "current_roster_verified": False,
        "research_only": True,
        "prediction_authorized": False,
    }
