from simulation.game_state import GameState


class ClockEngine:
    """Manage regulation and simplified overtime."""

    def __init__(self, state: GameState):
        self.state = state

    def advance_period(
        self,
        away_score: int,
        home_score: int
    ) -> str:

        if self.state.seconds_remaining > 0:
            return "CONTINUE"

        if self.state.quarter < 4:

            self.state.quarter += 1
            self.state.seconds_remaining = 900

            return "NEW_QUARTER"

        if self.state.quarter == 4:

            if away_score == home_score:

                self.state.quarter = 5
                self.state.seconds_remaining = 600

                return "OVERTIME"

        self.state.game_over = True

        return "FINAL"