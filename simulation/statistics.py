from simulation.models import PlayerBoxScore, TeamBoxScore
from simulation.play_engine import PlayResult


class StatisticsAccumulator:
    """Record statistics from synthetic football plays."""

    @staticmethod
    def get_player(
        team: TeamBoxScore,
        name: str,
        position: str
    ) -> PlayerBoxScore:

        for player in team.players:
            if player.name == name and player.position == position:
                return player

        player = PlayerBoxScore(
            name=name,
            position=position
        )

        team.players.append(player)

        return player

    @staticmethod
    def record_pass(
        quarterback: PlayerBoxScore,
        receiver: PlayerBoxScore,
        play: PlayResult,
        touchdown: bool = False
    ) -> None:

        if play.sacked:
            quarterback.dropbacks += 1
            quarterback.sacks_taken += 1
            quarterback.sack_yards += play.yards
            return

        quarterback.passing_attempts += 1
        quarterback.dropbacks += 1
        receiver.targets += 1

        if play.intercepted:
            quarterback.interceptions += 1
            return

        if play.completed:

            quarterback.completions += 1
            quarterback.passing_yards += play.yards
            quarterback.gross_passing_yards += play.yards

            receiver.receptions += 1
            receiver.receiving_yards += play.yards

            if touchdown:
                quarterback.passing_tds += 1
                receiver.receiving_tds += 1

    @staticmethod
    def record_run(
        runner: PlayerBoxScore,
        play: PlayResult,
        touchdown: bool = False
    ) -> None:

        runner.carries += 1
        runner.rushing_yards += play.yards

        if touchdown:
            runner.rushing_tds += 1

    @staticmethod
    def team_totals(team: TeamBoxScore) -> dict:
        """Calculate team totals from player statistics."""

        players = team.players

        fields = [
            "passing_attempts",
            "dropbacks",
            "completions",
            "passing_yards",
            "gross_passing_yards",
            "passing_tds",
            "interceptions",
            "carries",
            "rushing_yards",
            "rushing_tds",
            "targets",
            "receptions",
            "receiving_yards",
            "receiving_tds",
        ]

        totals = {
            field: sum(
                getattr(player, field)
                for player in players
            )
            for field in fields
        }

        totals["net_passing_yards"] = (
            totals["gross_passing_yards"]
            + sum(
                player.sack_yards
                for player in players
            )
        )
        totals["sack_yards_lost"] = sum(
            -player.sack_yards
            for player in players
        )
        totals["total_offensive_yards"] = (
            totals["net_passing_yards"]
            + totals["rushing_yards"]
        )

        totals["score"] = team.score
        totals["turnovers"] = team.turnovers
        totals["punts"] = team.punts
        totals["sacks_taken"] = sum(
            player.sacks_taken for player in players
        )
        totals["sack_yards"] = sum(
            player.sack_yards for player in players
        )

        return totals