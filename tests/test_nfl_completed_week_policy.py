import duckdb

from nfl_automation.statistical_checkpoint import latest_fully_completed_week


def _schedule(rows):
    connection = duckdb.connect(":memory:")
    connection.execute(
        "CREATE TABLE schedules (season INT, game_type VARCHAR, week INT, "
        "home_score INT, away_score INT)"
    )
    connection.executemany(
        "INSERT INTO schedules VALUES (2026, 'REG', ?, ?, ?)",
        rows,
    )
    return connection


def test_partially_completed_week_does_not_advance_cutoff():
    connection = _schedule([
        (16, 20, 17), (16, 3, 7),
        (17, 24, 21), (17, None, None), (17, None, None),
    ])

    assert latest_fully_completed_week(connection) == 16


def test_cutoff_advances_only_when_entire_week_is_scored():
    connection = _schedule([
        (16, 20, 17),
        (17, 24, 21), (17, 10, 3),
    ])

    assert latest_fully_completed_week(connection) == 17


def test_cutoff_stops_at_first_incomplete_week():
    connection = _schedule([
        (1, 1, 2), (2, None, None), (3, 5, 6),
    ])

    assert latest_fully_completed_week(connection) == 1
