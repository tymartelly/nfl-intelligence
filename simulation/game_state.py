from dataclasses import dataclass


@dataclass
class GameState:
    """Tracks the current state of a synthetic football game."""

    away_team: str
    home_team: str

    quarter: int = 1
    seconds_remaining: int = 900

    possession: str = ""
    field_position: int = 25

    down: int = 1
    yards_to_go: int = 10

    total_plays: int = 0
    total_drives: int = 0

    game_over: bool = False

    def __post_init__(self) -> None:
        if self.away_team == self.home_team:
            raise ValueError("Teams must be different.")

        if not self.possession:
            self.possession = self.away_team

    @property
    def clock(self) -> str:
        """Return the formatted game clock."""

        minutes, seconds = divmod(
            self.seconds_remaining, 60
        )

        return f"{minutes:02d}:{seconds:02d}"

    @property
    def opponent(self) -> str:
        """Return the team without possession."""

        if self.possession == self.away_team:
            return self.home_team

        return self.away_team

    @property
    def yards_to_endzone(self) -> int:
        return 100 - self.field_position

    def snapshot(self) -> dict:
        """Return the current game state."""

        return {
            "quarter": self.quarter,
            "clock": self.clock,
            "possession": self.possession,
            "field_position": self.field_position,
            "down": self.down,
            "yards_to_go": self.yards_to_go,
            "total_plays": self.total_plays,
            "total_drives": self.total_drives,
            "game_over": self.game_over,
        }