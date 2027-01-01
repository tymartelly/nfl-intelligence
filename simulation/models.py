from dataclasses import dataclass, field


@dataclass
class PlayerBoxScore:
    """Statistics accumulated during a simulated game."""

    name: str
    position: str

    passing_attempts: int = 0
    dropbacks: int = 0
    completions: int = 0
    passing_yards: int = 0
    gross_passing_yards: int = 0
    passing_tds: int = 0
    interceptions: int = 0

    carries: int = 0
    rushing_yards: int = 0
    rushing_tds: int = 0

    targets: int = 0
    receptions: int = 0
    receiving_yards: int = 0
    receiving_tds: int = 0

    sacks_taken: int = 0
    sack_yards: int = 0


@dataclass
class TeamBoxScore:
    """Team scoring and player statistics."""

    team: str
    players: list[PlayerBoxScore] = field(
        default_factory=list
    )

    touchdowns: int = 0
    field_goals: int = 0
    extra_points: int = 0
    two_point_conversions: int = 0
    safeties: int = 0
    punts: int = 0
    turnovers: int = 0

    @property
    def score(self) -> int:
        return (
            self.touchdowns * 6
            + self.field_goals * 3
            + self.extra_points
            + self.two_point_conversions * 2
            + self.safeties * 2
        )


@dataclass
class GameBoxScore:
    """Complete game result."""

    game_id: str
    week: int
    date: str

    away: TeamBoxScore
    home: TeamBoxScore

    overtime: bool = False
    seed: int | None = None