import json

import pytest

from simulation.box_score import (
    box_score_to_json,
    format_box_score,
)
from simulation.clock_engine import ClockEngine
from simulation.drive_engine import DriveEngine
from simulation.engine import SimulationEngine
from simulation.game_state import GameState
from simulation.models import PlayerBoxScore
from simulation.play_engine import PlayEngine, PlayResult
from simulation.statistics import StatisticsAccumulator
from simulation.validation import validate_game


def test_identical_seeds_produce_identical_games():
    first = SimulationEngine(seed=1234).simulate_game()
    second = SimulationEngine(seed=1234).simulate_game()

    assert box_score_to_json(first) == box_score_to_json(second)
    assert first.away.score == second.away.score
    assert first.home.score == second.home.score


def test_different_seeds_can_produce_different_results():
    seed_games = [
        SimulationEngine(seed=seed).simulate_game()
        for seed in (1, 2, 3)
    ]
    scores = {
        (game.away.score, game.home.score)
        for game in seed_games
    }

    assert len(scores) > 1


@pytest.mark.parametrize("seed", [-1, True, 1.5, "42"])
def test_invalid_engine_seeds(seed):
    with pytest.raises((TypeError, ValueError)):
        SimulationEngine(seed=seed)


def test_game_state_rejects_impossible_values():
    with pytest.raises(ValueError):
        GameState(
            away_team="Hawks",
            home_team="Wolves",
            quarter=6,
        )
    with pytest.raises(ValueError):
        GameState(
            away_team="Hawks",
            home_team="Hawks",
        )
    with pytest.raises(ValueError):
        GameState(
            away_team="Hawks",
            home_team="Wolves",
            field_position=100,
        )


def test_clock_quarter_and_overtime_transitions():
    state = GameState("Hawks", "Wolves")
    clock = ClockEngine(state)

    state.seconds_remaining = 0
    assert clock.advance_period(10, 7) == "NEW_QUARTER"
    assert state.quarter == 2
    assert state.seconds_remaining == 900

    state.quarter = 4
    state.seconds_remaining = 0
    assert clock.advance_period(14, 14) == "OVERTIME"
    assert state.quarter == 5
    assert state.seconds_remaining == 600

    state.seconds_remaining = 0
    assert clock.advance_period(14, 14) == "FINAL"
    assert state.game_over


def test_clock_rejects_negative_scores_and_time():
    state = GameState("Hawks", "Wolves")
    clock = ClockEngine(state)

    with pytest.raises(ValueError):
        clock.advance_period(-1, 0)

    state.seconds_remaining = -1
    with pytest.raises(ValueError):
        clock.advance_period(0, 0)


def test_possession_change_resets_downs_and_bounds_position():
    state = GameState("Hawks", "Wolves")
    state.field_position = 75
    state.down = 4
    state.yards_to_go = 3
    drive = DriveEngine(state)

    drive.change_possession(1000)

    assert state.possession == "Wolves"
    assert state.field_position == 99
    assert state.down == 1
    assert state.yards_to_go == 1
    assert state.total_drives == 1


def test_drive_touchdown_and_safety_states():
    state = GameState("Hawks", "Wolves")
    state.field_position = 95
    drive = DriveEngine(state)

    touchdown = drive.apply_play(
        PlayResult(
            play_type="PASS",
            yards=5,
            completed=True,
            seconds_elapsed=10,
        )
    )
    assert touchdown == "TOUCHDOWN"
    assert state.possession == "Wolves"
    assert state.field_position == 25

    state.possession = "Hawks"
    state.field_position = 5
    safety = drive.apply_play(
        PlayResult(
            play_type="RUN",
            yards=-6,
            seconds_elapsed=5,
        )
    )
    assert safety == "SAFETY"
    assert state.possession == "Wolves"
    assert state.field_position == 25


def test_sack_is_dropback_not_official_attempt():
    quarterback = PlayerBoxScore("Test QB", "QB")
    receiver = PlayerBoxScore("Test WR", "WR")
    team = None

    StatisticsAccumulator.record_pass(
        quarterback,
        receiver,
        PlayResult(
            play_type="PASS",
            yards=-7,
            sacked=True,
            seconds_elapsed=3,
        ),
    )

    assert quarterback.passing_attempts == 0
    assert quarterback.dropbacks == 1
    assert quarterback.passing_yards == 0
    assert quarterback.gross_passing_yards == 0
    assert quarterback.sacks_taken == 1
    assert quarterback.sack_yards == -7
    assert receiver.targets == 0


def test_team_aggregates_are_consistent():
    team = __import__(
        "simulation.models",
        fromlist=["TeamBoxScore"],
    ).TeamBoxScore("Test Team")
    quarterback = StatisticsAccumulator.get_player(
        team,
        "Test QB",
        "QB",
    )
    receiver = StatisticsAccumulator.get_player(
        team,
        "Test WR",
        "WR",
    )

    StatisticsAccumulator.record_pass(
        quarterback,
        receiver,
        PlayResult(
            play_type="PASS",
            yards=20,
            completed=True,
            seconds_elapsed=10,
        ),
        touchdown=True,
    )

    totals = StatisticsAccumulator.team_totals(team)

    assert totals["passing_attempts"] == 1
    assert totals["dropbacks"] == 1
    assert totals["completions"] == 1
    assert totals["passing_yards"] == 20
    assert totals["gross_passing_yards"] == 20
    assert totals["net_passing_yards"] == 20
    assert totals["receiving_yards"] == 20
    assert totals["passing_tds"] == 1
    assert totals["receiving_tds"] == 1
    assert totals["total_offensive_yards"] == 20


def test_net_passing_yards_subtract_sack_yards_from_gross():
    team = __import__(
        "simulation.models",
        fromlist=["TeamBoxScore"],
    ).TeamBoxScore("Test Team")
    quarterback = StatisticsAccumulator.get_player(
        team,
        "Test QB",
        "QB",
    )
    receiver = StatisticsAccumulator.get_player(
        team,
        "Test WR",
        "WR",
    )

    StatisticsAccumulator.record_pass(
        quarterback,
        receiver,
        PlayResult(
            play_type="PASS",
            yards=-7,
            sacked=True,
            seconds_elapsed=3,
        ),
    )
    StatisticsAccumulator.record_pass(
        quarterback,
        receiver,
        PlayResult(
            play_type="PASS",
            yards=20,
            completed=True,
            seconds_elapsed=10,
        ),
    )

    totals = StatisticsAccumulator.team_totals(team)

    assert totals["gross_passing_yards"] == 20
    assert totals["sack_yards_lost"] == 7
    assert totals["net_passing_yards"] == 13
    assert totals["passing_attempts"] == 1
    assert totals["dropbacks"] == 2


def test_json_export_contains_exact_scores_and_totals():
    game = SimulationEngine(seed=42).simulate_game()
    payload = json.loads(box_score_to_json(game))

    assert payload["simulation_type"] == "synthetic"
    assert payload["away"]["score"] == game.away.score
    assert payload["home"]["score"] == game.home.score
    assert payload["away"]["totals"]["score"] == game.away.score
    assert payload["home"]["totals"]["score"] == game.home.score
    assert "game_id" in payload
    assert "overtime" in payload
    assert format_box_score(game)
    assert not validate_game(game)
