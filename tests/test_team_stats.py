
from team_stats import get_team_statistics
from defense_stats import get_defensive_statistics
from advanced_stats import (
    get_advanced_statistics,
    get_yards_allowed
)

SEASON = 2026


def test_team_count():
    stats = get_team_statistics(SEASON)

    assert len(stats) == 32


def test_team_records():
    stats = get_team_statistics(SEASON)

    assert (
        stats["wins"]
        + stats["losses"]
        + stats["ties"]
        == stats["games"]
    ).all()


def test_league_wins_and_losses():
    stats = get_team_statistics(SEASON)

    assert stats["wins"].sum() == (
        stats["losses"].sum()
    )


def test_league_scoring_balance():
    stats = get_team_statistics(SEASON)

    assert stats["total_points_for"].sum() == (
        stats["total_points_against"].sum()
    )


def test_point_differential():
    stats = get_team_statistics(SEASON)

    assert (
        stats["total_points_for"]
        - stats["total_points_against"]
        == stats["point_differential"]
    ).all()


def test_defensive_rankings():
    defense = get_defensive_statistics(SEASON)

    assert len(defense) == 32

    assert defense[
        "points_allowed_per_game"
    ].is_monotonic_increasing


def test_advanced_statistics():
    stats = get_advanced_statistics(SEASON)

    assert len(stats) == 32


def test_completion_percentage():
    stats = get_advanced_statistics(SEASON)

    assert stats[
        "completion_percentage"
    ].between(0, 100).all()


def test_yards_allowed():
    stats = get_yards_allowed(SEASON)

    assert len(stats) == 32


def test_league_yardage_balance():
    offense = get_advanced_statistics(SEASON)
    defense = get_yards_allowed(SEASON)

    assert offense["passing_yards"].sum() == (
        defense["passing_yards_allowed"].sum()
    )

    assert offense["rushing_yards"].sum() == (
        defense["rushing_yards_allowed"].sum()
    )
