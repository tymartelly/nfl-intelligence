from simulation.game_state import GameState
from simulation.play_engine import PlayResult


class DriveEngine:
    """Manage possession and field progression."""

    def __init__(self, state: GameState):
        self.state = state

    def reset_downs(self) -> None:
        """Start a new series of downs."""

        self.state.down = 1
        self.state.yards_to_go = min(
            10, self.state.yards_to_endzone
        )

    def change_possession(
        self, field_position: int = 25
    ) -> None:
        """Transfer possession to the opposing team."""

        self.state.possession = self.state.opponent

        self.state.field_position = max(
            1, min(99, field_position)
        )

        self.state.total_drives += 1

        self.reset_downs()

    def apply_play(self, play: PlayResult) -> str:
        """Apply a synthetic play to the game state."""

        if self.state.game_over:
            return "GAME_OVER"

        self.state.total_plays += 1

        self.state.seconds_remaining = max(
            0,
            self.state.seconds_remaining
            - play.seconds_elapsed
        )

        self.state.field_position += play.yards

        if play.turnover:

            new_position = (
                100 - self.state.field_position
            )

            self.change_possession(new_position)

            return "TURNOVER"

        if self.state.field_position >= 100:

            self.change_possession(25)

            return "TOUCHDOWN"

        if self.state.field_position <= 0:

            self.change_possession(25)

            return "SAFETY"

        if play.yards >= self.state.yards_to_go:

            self.reset_downs()

            return "FIRST_DOWN"

        self.state.yards_to_go -= play.yards
        self.state.down += 1

        if self.state.down > 4:

            new_position = (
                100 - self.state.field_position
            )

            self.change_possession(new_position)

            return "TURNOVER_ON_DOWNS"

        return "CONTINUE_DRIVE"