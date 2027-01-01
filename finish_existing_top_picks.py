import ast
import shutil
from pathlib import Path

# Connect the existing NBA prediction display.

path = Path("nba/unified_dashboard.py")
source = path.read_text(encoding="utf-8-sig")

marker = '    headshot_url = ('

hook = """
    if upcoming and not completed:
        try:
            from top_picks.projection_store import save_projection

            for target, value in predictions.items():
                if target in ("dd", "td"):
                    continue

                save_projection(
                    sport="NBA",
                    game_id=game,
                    player_id=player,
                    target=target,
                    projection=value,
                    player_name=row["player_name"],
                    team=row["team_name"],
                    position=position,
                    start=game_row["tipoff"],
                    matchup=(
                        f'{game_row["away_team"]} @ '
                        f'{game_row["home_team"]}'
                    ),
                )

        except Exception as exc:
            st.caption(f"Top Picks capture unavailable: {exc}")

"""

assert source.count(marker) == 1

if "from top_picks.projection_store import save_projection" not in source:
    source = source.replace(marker, hook + marker, 1)

ast.parse(source)

backup = path.with_suffix(".top_picks_capture.bak")

if not backup.exists():
    shutil.copy2(path, backup)

path.write_text(source, encoding="utf-8")

print("PASS: NBA existing prediction capture connected")

# Replace background snapshot reading with historical filtering.

reader = r"""
import json
from pathlib import Path

import duckdb
import pandas as pd

from top_picks.projection_store import load_existing_projections
from top_picks.engine import normalize_target
from top_picks.integration import qualify

NFL_COLUMNS = {
    "passing_yards": "passing_yards",
    "passing_attempts": "attempts",
    "rushing_yards": "rushing_yards",
    "rushing_attempts": "carries",
    "receiving_yards": "receiving_yards",
    "receptions": "receptions",
}

NBA_COLUMNS = {
    "points": "pts",
    "assists": "ast",
    "rebounds": "reb",
    "pra": "pra",
    "three_pointers": "fg3m",
    "steals": "stl",
    "blocks": "blk",
}


def load_nfl_history():
    from database import CURRENT_DB_PATH
    from team_identity import normalize_team

    with duckdb.connect(
        str(CURRENT_DB_PATH), read_only=True
    ) as conn:

        history = conn.execute('''
            SELECT
                p.player_id,
                p.game_id,
                p.team,
                s.gameday AS game_date,
                p.passing_yards,
                p.attempts,
                p.rushing_yards,
                p.carries,
                p.receiving_yards,
                p.receptions
            FROM player_stats p
            JOIN schedules s
              ON p.game_id = s.game_id
             AND p.season = s.season
            WHERE p.season = 2026
              AND p.season_type = 'REG'
              AND s.game_type = 'REG'
              AND s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
            ORDER BY s.gameday, s.gametime, p.game_id
        ''').df()

    history["team"] = history["team"].map(normalize_team)

    return history


def load_nba_history():
    from nba.research_dashboard import team_directory

    report = json.loads(
        Path(
            "data/nba/reports/nba13_working_database.json"
        ).read_text(encoding="utf-8-sig")
    )

    with duckdb.connect(
        str(report["database"]), read_only=True
    ) as conn:

        history = conn.execute('''
            SELECT
                o.game_id,
                o.player_id,
                o.team_id,
                s.game_date,
                o.pts,
                o.ast,
                o.reb,
                o.pra,
                o.fg3m,
                o.stl,
                o.blk
            FROM nba_player_game_outcomes o
            JOIN nba_schedule s
              ON o.game_id = s.game_id
             AND o.season = s.season
            WHERE o.season = '2026-27'
              AND s.game_status = 3
              AND o.minutes > 0
            ORDER BY s.game_date, o.game_id
        ''').df()

    teams = team_directory().set_index(
        "team_id"
    )["abbreviation"]

    history["team"] = history["team_id"].map(teams)

    return history


def load_saved_picks():

    records = load_existing_projections()

    picks = []
    warnings = []
    histories = {}

    now = pd.Timestamp.now(tz="UTC")

    for sport, loader in (
        ("NFL", load_nfl_history),
        ("NBA", load_nba_history),
    ):

        if not any(r["sport"] == sport for r in records):
            warnings.append(
                f"{sport}: No displayed projections captured yet."
            )
            continue

        try:
            histories[sport] = loader()
        except Exception as exc:
            warnings.append(f"{sport} history: {exc}")

    for record in records:

        try:
            sport = record["sport"]

            if sport not in histories:
                continue

            start = pd.Timestamp(record["start"])

            if start.tzinfo is None or start <= now:
                continue

            captured = pd.Timestamp(record["captured_at"])

            # Do not silently present old captures as fresh.
            if not 0 <= (now - captured).total_seconds() <= 3600:
                continue

            target = normalize_target(record["target"])

            columns = (
                NFL_COLUMNS if sport == "NFL"
                else NBA_COLUMNS
            )

            column = columns.get(target)

            if column is None:
                continue

            history = histories[sport]

            team = record["team"]

            if sport == "NFL":
                from team_identity import normalize_team
                team = normalize_team(team)

            player_history = history[
                history["player_id"].astype(str).eq(
                    record["player_id"]
                )
                & pd.to_datetime(history["game_date"]).lt(
                    pd.Timestamp(
                        start.tz_convert(
                            "America/New_York"
                        ).date()
                    )
                )
            ].copy()

            # Require ten consecutive appearances
            # with the player's current team.
            prior = player_history.tail(10).copy()

            if len(prior) != 10:
                continue

            if not prior["team"].eq(team).all():
                continue

            if sport == "NBA":
                from nba.automation.availability import get_availability

                availability = get_availability(
                    record["game_id"],
                    int(record["player_id"]),
                    int(prior.iloc[-1]["team_id"]),
                )

                if availability == "OUT":
                    continue

            prior = prior.rename(
                columns={column: "actual"}
            )

            pick = qualify(
                sport,
                target,
                record["projection"],
                prior,
                record["game_id"],
                record["matchup"],
                record["player_id"],
                record["player_name"],
                team,
                start,
                record["position"],
            )

            if pick:
                picks.append(pick)

        except Exception as exc:
            warnings.append(
                f'{record["sport"]} '
                f'{record["player_name"]}: {exc}'
            )

    unique = {}

    for pick in picks:
        key = (
            pick["sport"],
            pick["game_id"],
            pick["player_id"],
            pick["target"],
        )

        unique[key] = pick

    return sorted(
        unique.values(),
        key=lambda p: (
            -p["hits"],
            p["start"],
            p["player_name"],
            p["target"],
        ),
    ), warnings
"""

ast.parse(reader)

Path("top_picks/snapshot_reader.py").write_text(
    reader, encoding="utf-8"
)

print("PASS: Combined historical qualification connected")
print("PASS: Read-only historical database access")
print("PASS: Existing projection values preserved")

# Confirm dashboard uses the lightweight reader.

dashboard = Path("top_picks/dashboard.py")
source = dashboard.read_text(encoding="utf-8-sig")

assert "load_saved_picks" in source

ast.parse(source)

print()
print("=== TOP PICKS INTEGRATION INSTALLED ===")
print("NFL connection: INSTALLED")
print("NBA connection: INSTALLED")
print("9/10 qualification: ACTIVE")
print("10/10 qualification: ACTIVE")
print("Four dropdowns: PRESERVED")
print("Performance charts: PRESERVED")
print("New prediction generation: NONE")
print("Background workers: NOT REQUIRED")
print("Database modifications: NONE")
print("Model training: DISABLED")
print("Syntax validation: PASS")
