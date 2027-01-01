import hashlib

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



def load_combined_projections():
    import json
    import pandas as pd
    from pathlib import Path
    from top_picks.engine import normalize_target

    records = {}
    now = pd.Timestamp.now(tz="UTC")

    def add(record):
        start = pd.Timestamp(record["start"])
        captured = pd.Timestamp(record["captured_at"])

        if start.tzinfo is None or start <= now:
            return

        if captured.tzinfo is None or captured > now:
            return

        key = (
            record["sport"],
            str(record["game_id"]),
            str(record["player_id"]),
            normalize_target(record["target"])
        )

        previous = records.get(key)

        if previous is None or captured >= pd.Timestamp(
            previous["captured_at"]
        ):
            records[key] = record

    snapshot_path = Path("data/top_picks/shared/nba.json")

    if snapshot_path.exists():
        snapshot = json.loads(
            snapshot_path.read_text(encoding="utf-8-sig")
        )

        published = pd.Timestamp(snapshot["published_at"])

        revision_paths = [
            Path("data/nba/reports/nba13_working_database.json"),
            Path("data/nba/reports/nba13_preview_latest.json")
        ]

        current_revision = hashlib.sha256(
            b"".join(p.read_bytes() for p in revision_paths)
        ).hexdigest()

        if published <= now and snapshot["revision"] == current_revision:
            for item in snapshot.get("records", []):
                record = dict(item)
                record.setdefault(
                    "captured_at",
                    snapshot["published_at"]
                )
                add(record)
        else:
            print("NBA source revision changed; snapshot not reused.")

    # Read saved NFL snapshot
    nfl_path = Path("data/top_picks/shared/nfl.json")

    if nfl_path.exists():
        from top_picks.projection_store import revision

        nfl_snapshot = json.loads(
            nfl_path.read_text(encoding="utf-8-sig")
        )

        if nfl_snapshot.get("revision") == revision("NFL"):
            for item in nfl_snapshot.get("records", []):
                record = dict(item)
                record.setdefault(
                    "captured_at",
                    nfl_snapshot["published_at"]
                )
                add(record)

    for record in load_existing_projections():
        add(record)

    return list(records.values())


def load_saved_picks():

    records = load_combined_projections()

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
            if captured > now:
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
