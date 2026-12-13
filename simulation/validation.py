from simulation.models import GameBoxScore, TeamBoxScore


def validate_team(team: TeamBoxScore) -> list[str]:
    """Check a team's box score for inconsistencies."""

    errors = []
    players = team.players

    passing_yards = sum(p.passing_yards for p in players)
    receiving_yards = sum(p.receiving_yards for p in players)

    completions = sum(p.completions for p in players)
    receptions = sum(p.receptions for p in players)

    passing_tds = sum(p.passing_tds for p in players)
    receiving_tds = sum(p.receiving_tds for p in players)
    rushing_tds = sum(p.rushing_tds for p in players)

    if passing_yards != receiving_yards:
        errors.append(
            f"{team.team}: Passing and receiving yards mismatch."
        )

    if completions != receptions:
        errors.append(
            f"{team.team}: Completions and receptions mismatch."
        )

    if passing_tds != receiving_tds:
        errors.append(
            f"{team.team}: Passing and receiving TD mismatch."
        )

    if passing_tds + rushing_tds > team.touchdowns:
        errors.append(
            f"{team.team}: Offensive touchdown mismatch."
        )

    if (
        team.extra_points + team.two_point_conversions
        > team.touchdowns
    ):
        errors.append(
            f"{team.team}: Too many scoring conversions."
        )

    for player in players:

        if player.completions > player.passing_attempts:
            errors.append(
                f"{player.name}: Completions exceed attempts."
            )

        if player.receptions > player.targets:
            errors.append(
                f"{player.name}: Receptions exceed targets."
            )

        if (
            player.completions + player.interceptions
            > player.passing_attempts
        ):
            errors.append(
                f"{player.name}: Invalid passing totals."
            )

        if player.receiving_tds > player.receptions:
            errors.append(
                f"{player.name}: Invalid receiving TD total."
            )

        if player.rushing_tds > player.carries:
            errors.append(
                f"{player.name}: Invalid rushing TD total."
            )

        if player.passing_tds > player.completions:
            errors.append(
                f"{player.name}: Invalid passing TD total."
            )

    return errors


def validate_game(game: GameBoxScore) -> list[str]:
    """Validate both teams in a simulated game."""

    errors = []

    errors.extend(validate_team(game.away))
    errors.extend(validate_team(game.home))

    if game.away.team == game.home.team:
        errors.append("Home and away teams cannot be identical.")

    return errors


def assert_valid_game(game: GameBoxScore) -> None:
    """Reject a game containing inconsistent statistics."""

    errors = validate_game(game)

    if errors:
        raise ValueError(
            "Invalid game box score:\n"
            + "\n".join(errors)
        )