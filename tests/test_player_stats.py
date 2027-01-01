
from database import get_read_connection as get_connection

from player_stats import (
    get_positions,
    get_players,
    get_player_game_logs,
    get_player_season_stats
)

SEASON = 2026


def test_player_positions():
    positions = get_positions(SEASON)

    assert "QB" in positions
    assert "RB" in positions
    assert "WR" in positions
    assert "TE" in positions


def test_player_directory():
    players = get_players(SEASON, "QB")

    assert not players.empty

    assert players["player_id"].notna().all()


def test_player_game_logs():
    players = get_players(SEASON, "QB")

    player_id = players.iloc[0]["player_id"]

    logs = get_player_game_logs(
        player_id,
        SEASON
    )

    assert not logs.empty

    assert logs["week"].is_monotonic_increasing


def test_player_season_totals():
    players = get_players(SEASON, "QB")

    player_id = players.iloc[0]["player_id"]

    logs = get_player_game_logs(
        player_id,
        SEASON
    )

    summary = get_player_season_stats(
        player_id,
        SEASON
    )

    assert logs["passing_yards"].sum() == (
        summary.iloc[0]["passing_yards"]
    )


def test_missing_player_identifiers():
    with get_connection() as conn:

        count = conn.execute("""
            SELECT COUNT(*)
            FROM player_stats
            WHERE player_id IS NULL
               OR game_id IS NULL
               OR team IS NULL
        """).fetchone()[0]

        assert count == 0


def test_duplicate_player_records():
    with get_connection() as conn:

        duplicates = conn.execute("""
            SELECT game_id, team, player_id
            FROM player_stats
            GROUP BY game_id, team, player_id
            HAVING COUNT(*) > 1
        """).df()

        assert duplicates.empty
