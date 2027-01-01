from dataclasses import replace

from simulation.models import GameBoxScore, TeamBoxScore
from simulation.game_state import GameState
from simulation.play_engine import PlayEngine
from simulation.drive_engine import DriveEngine
from simulation.clock_engine import ClockEngine
from simulation.scoring import ScoringEngine
from simulation.statistics import StatisticsAccumulator
from simulation.validation import assert_valid_game


class SimulationEngine:
    """Run a complete synthetic football game."""

    def __init__(self, seed: int = 42):
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("seed must be an integer.")
        if seed < 0:
            raise ValueError("seed cannot be negative.")
        self.seed = seed

    def simulate_game(self) -> GameBoxScore:

        away = TeamBoxScore("Hawks")
        home = TeamBoxScore("Wolves")

        state = GameState(away.team, home.team)

        plays = PlayEngine(self.seed)
        drives = DriveEngine(state)
        clock = ClockEngine(state)
        scoring = ScoringEngine()
        stats = StatisticsAccumulator()

        teams = {
            away.team: away,
            home.team: home,
        }

        for team in teams.values():
            stats.get_player(team, "Test QB", "QB")
            stats.get_player(team, "Test RB", "RB")
            stats.get_player(team, "Test WR1", "WR")
            stats.get_player(team, "Test WR2", "WR")
            stats.get_player(team, "Test TE", "TE")

        while not state.game_over:

            offense = teams[state.possession]
            defense = teams[state.opponent]

            if state.down == 4:

                if state.field_position >= 65:

                    if plays.rng.random() < 0.75:
                        scoring.field_goal(offense)

                    drives.change_possession(25)

                else:
                    scoring.punt(offense)

                    next_position = max(
                        20,
                        100 - state.field_position - 40
                    )

                    drives.change_possession(next_position)

                state.seconds_remaining = max(
                    0, state.seconds_remaining - 8
                )

                state.total_plays += 1

            else:

                play = plays.simulate_play()

                # Prevent yardage beyond either goal line.
                play = replace(
                    play,
                    yards=max(
                        -state.field_position,
                        min(
                            play.yards,
                            state.yards_to_endzone
                        )
                    )
                )

                event = drives.apply_play(play)

                touchdown = event == "TOUCHDOWN"

                if play.play_type == "PASS":

                    qb = stats.get_player(
                        offense, "Test QB", "QB"
                    )

                    receiver = plays.rng.choice([
                        p for p in offense.players
                        if p.position in {"WR", "TE", "RB"}
                    ])

                    stats.record_pass(
                        qb, receiver, play, touchdown
                    )

                elif play.play_type == "RUN":

                    runner = stats.get_player(
                        offense, "Test RB", "RB"
                    )

                    stats.record_run(
                        runner, play, touchdown
                    )

                if event == "TOUCHDOWN":
                    scoring.touchdown(offense)
                    scoring.extra_point(offense)

                elif event == "SAFETY":
                    scoring.safety(defense)

                elif event == "TURNOVER":
                    scoring.turnover(offense)

            clock.advance_period(
                away.score,
                home.score
            )

        game = GameBoxScore(
            game_id="SYNTHETIC001",
            week=1,
            date="Synthetic Test Game",
            away=away,
            home=home,
            overtime=state.quarter > 4,
            seed=self.seed,
        )

        assert_valid_game(game)

        return game