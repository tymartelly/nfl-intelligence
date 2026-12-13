from simulation.models import TeamBoxScore


class ScoringEngine:
    """Manage scoring events in synthetic football games."""

    @staticmethod
    def touchdown(team: TeamBoxScore) -> None:
        team.touchdowns += 1

    @staticmethod
    def extra_point(team: TeamBoxScore) -> None:
        team.extra_points += 1

    @staticmethod
    def two_point_conversion(team: TeamBoxScore) -> None:
        team.two_point_conversions += 1

    @staticmethod
    def field_goal(team: TeamBoxScore) -> None:
        team.field_goals += 1

    @staticmethod
    def safety(team: TeamBoxScore) -> None:
        team.safeties += 1

    @staticmethod
    def punt(team: TeamBoxScore) -> None:
        team.punts += 1

    @staticmethod
    def turnover(team: TeamBoxScore) -> None:
        team.turnovers += 1
        