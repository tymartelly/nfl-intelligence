from dataclasses import asdict
import json
import pandas as pd

from simulation.models import GameBoxScore, TeamBoxScore
from simulation.statistics import StatisticsAccumulator
from simulation.validation import assert_valid_game
from version import VERSION


def format_team(team: TeamBoxScore) -> list[str]:
    """Format individual team statistics."""

    lines = [
        f"{team.team} — {team.score} POINTS",
        "=" * 45,
        "",
        "PASSING",
        f"{'PLAYER':<20}{'C/ATT':>8}{'YDS':>6}{'TD':>5}{'INT':>5}",
        "-" * 45,
    ]

    for p in team.players:
        if p.passing_attempts > 0:
            attempts = f"{p.completions}/{p.passing_attempts}"

            lines.append(
                f"{p.name[:20]:<20}"
                f"{attempts:>8}"
                f"{p.passing_yards:>6}"
                f"{p.passing_tds:>5}"
                f"{p.interceptions:>5}"
            )

    lines.extend([
        "",
        "RUSHING",
        f"{'PLAYER':<20}{'CAR':>8}{'YDS':>6}{'TD':>5}",
        "-" * 45,
    ])

    for p in team.players:
        if p.carries > 0:
            lines.append(
                f"{p.name[:20]:<20}"
                f"{p.carries:>8}"
                f"{p.rushing_yards:>6}"
                f"{p.rushing_tds:>5}"
            )

    lines.extend([
        "",
        "RECEIVING",
        f"{'PLAYER':<20}{'REC/TGT':>8}{'YDS':>6}{'TD':>5}",
        "-" * 45,
    ])

    for p in team.players:
        if p.targets > 0:
            targets = f"{p.receptions}/{p.targets}"

            lines.append(
                f"{p.name[:20]:<20}"
                f"{targets:>8}"
                f"{p.receiving_yards:>6}"
                f"{p.receiving_tds:>5}"
            )

    totals = StatisticsAccumulator.team_totals(team)

    lines.extend([
        "",
        "TEAM TOTALS",
        "-" * 45,
        f"Gross passing yards: {totals['gross_passing_yards']}",
        f"Sack yards lost: {totals['sack_yards_lost']}",
        f"Net passing yards: {totals['net_passing_yards']}",
        f"Rushing yards: {totals['rushing_yards']}",
        f"Total yards:   {totals['total_offensive_yards']}",
        f"Touchdowns:    {team.touchdowns}",
        f"Field goals:   {team.field_goals}",
        f"Turnovers:     {team.turnovers}",
        f"Punts:         {team.punts}",
        f"Final score:   {team.score}",
    ])

    return lines


def format_box_score(game: GameBoxScore) -> str:
    """Generate a side-by-side text box score."""

    assert_valid_game(game)

    away = format_team(game.away)
    home = format_team(game.home)

    width = max(
        48,
        max(map(len, away)),
        max(map(len, home))
    )

    header = [
        "=" * (width * 2 + 5),
        f"{game.away.team} @ {game.home.team}",
        f"Week {game.week} | {game.date}",
        "SYNTHETIC GAME RESULT",
        f"FINAL: {game.away.score} - {game.home.score}",
        f"Overtime: {'Yes' if game.overtime else 'No'}",
        "=" * (width * 2 + 5),
        "",
    ]

    for i in range(max(len(away), len(home))):
        left = away[i] if i < len(away) else ""
        right = home[i] if i < len(home) else ""

        header.append(
            f"{left:<{width}}  |  {right}"
        )

    return "\n".join(header)


def box_score_to_json(game: GameBoxScore) -> str:
    """Export a validated box score as JSON."""

    assert_valid_game(game)

    data = asdict(game)

    data["away"]["score"] = game.away.score
    data["home"]["score"] = game.home.score

    data["away"]["totals"] = (
        StatisticsAccumulator.team_totals(game.away)
    )

    data["home"]["totals"] = (
        StatisticsAccumulator.team_totals(game.home)
    )

    data["simulation_type"] = "synthetic"
    data["simulation_metadata"] = {
        "simulation_type": "synthetic",
        "random_seed": game.seed,
        "model_version": "football-simulation-v1",
        "software_version": VERSION,
        "inputs": "Fictional teams and synthetic player statistics only.",
        "precision_note": (
            "The deterministic seed supports reproducibility; it does not "
            "measure real-world predictive accuracy."
        ),
    }

    return json.dumps(data, indent=4)


def box_score_to_csv(game: GameBoxScore) -> str:
    """Export synthetic player and team totals with run metadata."""

    assert_valid_game(game)
    rows = []
    for team in (game.away, game.home):
        metadata = {
            "simulation_type": "synthetic",
            "random_seed": game.seed,
            "model_version": "football-simulation-v1",
            "software_version": VERSION,
            "team": team.team,
        }
        rows.append({
            **metadata,
            "record_type": "team",
            "player": None,
            "position": None,
            **StatisticsAccumulator.team_totals(team),
        })
        for player in team.players:
            player_values = asdict(player)
            rows.append({
                **metadata,
                "record_type": "player",
                "player": player.name,
                "position": player.position,
                **player_values,
            })
    return pd.DataFrame(rows).to_csv(index=False)
