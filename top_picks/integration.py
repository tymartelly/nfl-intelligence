import json
from pathlib import Path

import duckdb
import pandas as pd

from top_picks.engine import evaluate_pick

NFL_ROUTES = {
    "QB": (
        "passing_yards",
        "passing_attempts",
        "rushing_yards",
    ),
    "RB": (
        "rushing_yards",
        "rushing_attempts",
        "receptions",
    ),
    "WR": ("receiving_yards", "receptions"),
    "TE": ("receiving_yards", "receptions"),
}

NBA_TARGETS = (
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk",
)

NFL_COLUMNS = {
    "passing_attempts": "attempts",
    "rushing_attempts": "carries",
}


def qualify(
    sport, target, projection, history,
    game_id, matchup, player_id,
    player_name, team, start, position
):
    history = history.tail(10).copy()

    if len(history) != 10:
        return None

    if history["game_id"].duplicated().any():
        return None

    result = evaluate_pick(
        sport,
        target,
        projection,
        history["actual"].tolist(),
    )

    if result is None:
        return None

    result.update({
        "game_id": str(game_id),
        "matchup": str(matchup),
        "player_id": str(player_id),
        "player_name": str(player_name),
        "team": str(team),
        "position": str(position),
        "start": pd.Timestamp(start).isoformat(),
        "game_dates": [
            str(x)[:10]
            for x in history["game_date"]
        ],
    })

    return result



from functools import wraps
from copy import deepcopy

def _top_picks_cached(function):
    cache = {}

    @wraps(function)
    def wrapped(*args, **kwargs):
        key = (
            repr(args),
            repr(sorted(kwargs.items())),
        )

        if key not in cache:
            cache[key] = function(*args, **kwargs)

        return deepcopy(cache[key])

    return wrapped

def _enable_top_picks_cache():
    import contextual_model_inference as inference
    import player_runtime_evidence as evidence

    originals = []

    for module, name in (
        (inference, "build_pregame_features"),
        (inference, "build_contextual_research_features"),
        (evidence, "assess_runtime_evidence"),
    ):
        original = getattr(module, name, None)

        if callable(original):
            originals.append((module, name, original))
            setattr(
                module, name,
                _top_picks_cached(original)
            )

    return originals

def _restore_top_picks_cache(originals):
    for module, name, original in originals:
        setattr(module, name, original)


def _load_nfl_picks():
    from database import CURRENT_DB_PATH
    from player_dashboard_games import load_dashboard_games
    from player_dashboard_players import load_dashboard_players
    from player_dashboard_outputs import _contextual_estimate
    from team_identity import normalize_team

    picks = []
    warnings = []
    now = pd.Timestamp.now(tz="UTC")

    games = load_dashboard_games(
        2026, "Upcoming Matchups"
    )

    games = games[
        games["cutoff_utc"].gt(now)
    ]

    with duckdb.connect(
        str(CURRENT_DB_PATH), read_only=True
    ) as conn:

        history = conn.execute("""
            SELECT
                p.player_id,
                p.game_id,
                p.team,
                s.gameday AS game_date,
                s.gametime,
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
        """).df()

    history["team"] = history["team"].map(
        normalize_team
    )

    history["kickoff"] = pd.to_datetime(
        history["game_date"].astype(str)
        + " "
        + history["gametime"].astype(str),
        errors="coerce",
    ).dt.tz_localize(
        "America/New_York",
        ambiguous="NaT",
        nonexistent="NaT",
    ).dt.tz_convert("UTC")

    for game in games.to_dict("records"):
        for position, targets in NFL_ROUTES.items():

            try:
                players = load_dashboard_players(
                    2026, game, position,
                    "Upcoming Matchups",
                )
            except Exception as exc:
                warnings.append(
                    f'NFL {game["game_id"]} '
                    f'{position}: {exc}'
                )
                continue

            for player in players.to_dict("records"):

                if not player.get("selectable", False):
                    continue

                team = player["team_normalized"]

                prior = history[
                    history["player_id"].astype(str).eq(
                        str(player["player_id"])
                    )
                    & history["team"].eq(team)
                    & history["kickoff"].lt(now)
                ].tail(10).copy()

                if len(prior) != 10:
                    continue

                if prior["game_id"].duplicated().any():
                    continue

                for target in targets:

                    column = NFL_COLUMNS.get(
                        target, target
                    )

                    actual = prior.rename(
                        columns={column: "actual"}
                    )

                    if actual["actual"].isna().any():
                        continue

                    from top_picks.engine import INCREMENTS

                    minimum = INCREMENTS["NFL"].get(target)

                    if minimum is None:
                        continue

                    if int(actual["actual"].ge(minimum).sum()) < 9:
                        continue

                    try:
                        result, reason = (
                            _contextual_estimate(
                                position, target,
                                game, player
                            )
                        )

                        if result is None:
                            continue

                        pick = qualify(
                            "NFL", target,
                            result["estimate"],
                            actual,
                            game["game_id"],
                            game["matchup_label"],
                            player["player_id"],
                            player["player_display_name"],
                            team,
                            game["kickoff_utc"],
                            position,
                        )

                        if pick:
                            picks.append(pick)

                    except Exception as exc:
                        warnings.append(
                            f'NFL {player["player_id"]} '
                            f'{target}: {exc}'
                        )

    return picks, warnings


def load_nba_picks():
    from nba.upcoming_dashboard import load_preview
    from nba.calibration.dashboard_adapter import (
        calculate_projection, fingerprint
    )
    from nba.prediction_dashboard import COMPONENTS
    from nba.automation.depth_chart_positions import (
        apply_positions
    )
    from nba.research_dashboard import team_directory

    picks = []
    warnings = []

    now = pd.Timestamp.now(tz="UTC")
    reports = Path("data/nba/reports")

    snapshot = json.loads(
        (reports / "nba13_working_database.json")
        .read_text(encoding="utf-8-sig")
    )

    report, players, probabilities, features = (
        load_preview()
    )

    if (
        snapshot["database_sha256"].lower()
        != report["database_sha256"].lower()
    ):
        raise ValueError(
            "NBA prediction and database snapshots differ."
        )

    if fingerprint(snapshot["database"]).lower() != (
        snapshot["database_sha256"].lower()
    ):
        raise ValueError(
            "NBA database fingerprint mismatch."
        )

    as_of = pd.Timestamp(report["as_of"])
    age = (now - as_of).total_seconds() / 60

    if not 0 <= age <= 15:
        return [], [
            f"NBA snapshot is not fresh: {age:.1f} minutes."
        ]

    keys = ["game_id", "player_id"]

    players = players[
        players["scheduled_tipoff_utc"].gt(now)
    ].merge(
        probabilities[keys].drop_duplicates(),
        on=keys,
        validate="one_to_one",
    )

    players["display_position"] = (
        players["estimated_position"]
        .fillna("UNRESOLVED")
    )

    teams = team_directory().set_index(
        "team_id"
    )["abbreviation"]

    players["team_name"] = (
        players["team_id"].map(teams)
    )

    players = apply_positions(
        players, snapshot["database_sha256"]
    )

    players = players.loc[
        ~players["_team_conflict"]
        & ~players["_identity_unverified"]
    ].copy()

    projection_path = (
        Path(report["directory"])
        / "projections.csv"
    )

    if fingerprint(projection_path) != (
        report["file_sha256"]["projections"]
    ):
        raise ValueError(
            "NBA projection fingerprint mismatch."
        )

    point_data = pd.read_csv(
        projection_path,
        dtype={"game_id": str},
    )

    players = players.merge(
        point_data[
            keys + [
                c + "_projection"
                for c in COMPONENTS
            ]
        ],
        on=keys,
        validate="one_to_one",
    )

    players = players.merge(
        features[
            keys + ["projected_minutes_baseline"]
        ],
        on=keys,
        validate="one_to_one",
    )

    with duckdb.connect(
        str(snapshot["database"]),
        read_only=True,
    ) as conn:

        history = conn.execute("""
            SELECT
                o.game_id,
                o.player_id,
                o.team_id,
                s.game_date,
                o.pts, o.ast, o.reb,
                o.pra, o.fg3m,
                o.stl, o.blk
            FROM nba_player_game_outcomes o
            JOIN nba_schedule s
              ON o.game_id = s.game_id
             AND o.season = s.season
            WHERE o.season = '2026-27'
              AND s.game_status = 3
              AND o.minutes > 0
            ORDER BY s.game_date, o.game_id
        """, ).df()

        schedule = conn.execute("""
            SELECT
                game_id, game_date,
                home_team_id, away_team_id
            FROM nba_schedule
            WHERE season = '2026-27'
              AND game_status = 1
        """).df()

    schedule["game_id"] = (
        schedule["game_id"].astype(str)
    )

    schedule = schedule.set_index("game_id")

    for row in players.to_dict("records"):

        game = str(row["game_id"])
        player = row["player_id"]

        if game not in schedule.index:
            continue

        scheduled = schedule.loc[game]

        if isinstance(scheduled, pd.DataFrame):
            continue

        if row["team_id"] not in (
            scheduled["home_team_id"],
            scheduled["away_team_id"],
        ):
            continue

        # Exclude explicit unavailable designations
        # when supplied by the existing candidate data.
        statuses = [
            str(row.get(field, "")).strip().upper()
            for field in (
                "injury_status",
                "availability",
                "report_status",
                "status",
            )
        ]

        if any(
            status in {
                "OUT", "INACTIVE", "RULED OUT"
            }
            for status in statuses
        ):
            continue

        prior = history[
            history["player_id"].eq(player)
            & history["team_id"].eq(row["team_id"])
            & pd.to_datetime(
                history["game_date"]
            ).lt(
                pd.Timestamp(scheduled["game_date"])
            )
        ].tail(10).copy()

        if len(prior) != 10:
            continue

        if prior["game_id"].duplicated().any():
            continue

        away = teams.get(
            scheduled["away_team_id"],
            scheduled["away_team_id"],
        )

        home = teams.get(
            scheduled["home_team_id"],
            scheduled["home_team_id"],
        )

        matchup = (
            f"{away} @ {home} | "
            f'{str(scheduled["game_date"])[:10]}'
        )

        means = {
            c: float(row[c + "_projection"])
            for c in COMPONENTS
        }

        for target in NBA_TARGETS:

            if prior[target].isna().any():
                continue

            try:
                result = calculate_projection(
                    game,
                    player,
                    target,
                    means,
                    row["projected_minutes_baseline"],
                    "Provisional calibrated",
                    80,
                )

                pick = qualify(
                    "NBA", target,
                    result["projection"],
                    prior.rename(
                        columns={target: "actual"}
                    ),
                    game,
                    matchup,
                    player,
                    row["player_name"],
                    row["team_name"],
                    row["scheduled_tipoff_utc"],
                    row["display_position"],
                )

                if pick:
                    picks.append(pick)

            except Exception as exc:
                warnings.append(
                    f"NBA {player} {target}: {exc}"
                )

    return picks, warnings


def load_top_picks():
    picks = []
    warnings = []

    for sport, loader in (
        ("NFL", load_nfl_picks),
        ("NBA", load_nba_picks),
    ):
        try:
            rows, messages = loader()
            picks.extend(rows)
            warnings.extend(messages)

        except Exception as exc:
            warnings.append(
                f"{sport} integration: {exc}"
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
        )
    ), warnings


def load_nfl_picks():
    originals = _enable_top_picks_cache()

    try:
        return _load_nfl_picks()
    finally:
        _restore_top_picks_cache(originals)
