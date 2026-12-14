from simulation.models import GameBoxScore, TeamBoxScore


def validate_team(team: TeamBoxScore) -> list[str]:
    """Check a team's box score for inconsistencies."""

    errors = []

    for name in (
        "touchdowns",
        "field_goals",
        "extra_points",
        "two_point_conversions",
        "safeties",
        "punts",
        "turnovers",
    ):
        value = getattr(team, name)
        if not isinstance(value, int) or value < 0:
            errors.append(
                f"{team.team}: {name} must be a non-negative integer."
            )

    if not team.team or not isinstance(team.team, str):
        errors.append("Team name must be a non-empty string.")
    if team.score < 0:
        errors.append(f"{team.team}: Team score cannot be negative.")
    players = team.players

    gross_passing_yards = sum(
        p.gross_passing_yards if p.gross_passing_yards
        else p.passing_yards
        for p in players
    )
    passing_yards = sum(p.passing_yards for p in players)
    sack_yards = sum(p.sack_yards for p in players)
    receiving_yards = sum(p.receiving_yards for p in players)

    completions = sum(p.completions for p in players)
    receptions = sum(p.receptions for p in players)

    passing_tds = sum(p.passing_tds for p in players)
    receiving_tds = sum(p.receiving_tds for p in players)
    rushing_tds = sum(p.rushing_tds for p in players)
    if gross_passing_yards != receiving_yards:
        errors.append(
            f"{team.team}: Passing and receiving yards mismatch."
        )
    if passing_yards != gross_passing_yards:
        errors.append(
            f"{team.team}: Gross passing yards mismatch."
        )
    if sack_yards > 0:
        errors.append(
            f"{team.team}: Sack yards must be recorded as losses."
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
        for name in (
            "passing_attempts",
            "dropbacks",
            "completions",
            "passing_tds",
            "interceptions",
            "carries",
            "rushing_tds",
            "targets",
            "receptions",
            "receiving_tds",
            "sacks_taken",
        ):
            value = getattr(player, name)
            if not isinstance(value, int) or value < 0:
                errors.append(
                    f"{player.name}: {name} must be a valid integer."
                )

        if not isinstance(player.passing_yards, int):
            errors.append(
                f"{player.name}: passing_yards must be an integer."
            )
        if not isinstance(player.rushing_yards, int):
            errors.append(
                f"{player.name}: rushing_yards must be an integer."
            )
        if not isinstance(player.receiving_yards, int):
            errors.append(
                f"{player.name}: receiving_yards must be an integer."
            )
        if not isinstance(player.sack_yards, int) or player.sack_yards > 0:
            errors.append(
                f"{player.name}: sack_yards must be zero or negative."
            )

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
            + player.sacks_taken
            > player.dropbacks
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
    if game.week < 1:
        errors.append("Game week must be positive.")
    if game.away.score < 0 or game.home.score < 0:
        errors.append("Game scores cannot be negative.")

    return errors


def assert_valid_game(game: GameBoxScore) -> None:
    """Reject a game containing inconsistent statistics."""

    errors = validate_game(game)

    if errors:
        raise ValueError(
            "Invalid game box score:\n"
            + "\n".join(errors)
        )