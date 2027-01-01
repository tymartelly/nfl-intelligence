
from pathlib import Path

import duckdb
import pandas as pd


DEFAULT_DB_PATH = Path(
    "data/nfl_intelligence.duckdb"
)

OFFENSIVE_POSITIONS = (
    "QB",
    "RB",
    "WR",
    "TE",
    "FB",
)

POSITION_GROUPS = {
    "QB": "QB",
    "RB": "RB",
    "FB": "RB",
    "WR": "WR",
    "TE": "TE",
}


def normalize_position(position):
    """Map source positions to modeling groups."""

    if position is None or pd.isna(position):
        return None

    return POSITION_GROUPS.get(
        str(position).strip().upper()
    )


def load_player_game_identities(
    database_path=DEFAULT_DB_PATH,
    start_season=2016,
    end_season=2026,
):
    """Load historical game-specific player identities."""

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:
        players = con.execute("""
            SELECT
                p.player_id,
                p.player_name,
                p.player_display_name,
                p.position,
                p.position_group,
                p.season,
                p.week,
                p.season_type,
                p.game_id,
                p.team,
                p.opponent_team,
                s.gameday,
                s.gametime
            FROM player_stats p
            INNER JOIN schedules s
                ON p.game_id = s.game_id
                AND p.season = s.season
            WHERE p.season BETWEEN ? AND ?
                AND p.position IN (
                    'QB', 'RB', 'WR', 'TE', 'FB'
                )
                AND p.player_id IS NOT NULL
                AND TRIM(p.player_id) <> ''
                AND s.home_score IS NOT NULL
                AND s.away_score IS NOT NULL
            ORDER BY
                p.season,
                s.gameday,
                s.gametime,
                p.player_id
        """, [
            start_season,
            end_season,
        ]).df()

    finally:
        con.close()

    keys = [
        "game_id",
        "player_id",
        "team",
    ]

    if players.duplicated(keys).any():
        raise ValueError(
            "Duplicate player game identities"
        )

    players["model_position"] = (
        players["position"].map(normalize_position)
    )

    players["identity_source"] = "player_stats"

    players["identity_valid"] = (
        players["player_id"].notna()
        & players["game_id"].notna()
        & players["model_position"].notna()
        & players["team"].notna()
        & players["team"].astype("string")
            .str.strip().ne("")
    ).fillna(False)

    return players


def load_player_directory(
    database_path=DEFAULT_DB_PATH,
    start_season=2016,
    end_season=2026,
):
    """Build a descriptive historical player directory."""

    games = load_player_game_identities(
        database_path=database_path,
        start_season=start_season,
        end_season=end_season,
    )

    games = games.loc[
        games["identity_valid"]
    ].copy()

    directory = (
        games.groupby(
            "player_id",
            as_index=False,
        )
        .agg(
            first_season=("season", "min"),
            latest_season=("season", "max"),
            games_recorded=("game_id", "nunique"),
            teams_recorded=("team", "nunique"),
            positions_recorded=(
                "position", "nunique"
            ),
        )
    )

    latest = (
        games.sort_values(
            [
                "season",
                "gameday",
                "gametime",
                "game_id",
            ]
        )
        .drop_duplicates(
            "player_id",
            keep="last",
        )
    )

    latest = latest[
        [
            "player_id",
            "player_display_name",
            "position",
            "model_position",
            "team",
            "game_id",
        ]
    ].rename(
        columns={
            "position": "latest_position",
            "model_position": "latest_model_position",
            "team": "latest_recorded_team",
            "game_id": "latest_recorded_game",
        }
    )

    directory = directory.merge(
        latest,
        on="player_id",
        how="left",
        validate="one_to_one",
    )

    return directory.sort_values(
        [
            "latest_model_position",
            "player_display_name",
        ]
    ).reset_index(drop=True)


def load_player_game_history(
    player_id,
    database_path=DEFAULT_DB_PATH,
):
    """Return game-specific identities for one player."""

    games = load_player_game_identities(
        database_path=database_path,
    )

    return games.loc[
        games["player_id"].eq(player_id)
    ].reset_index(drop=True)
