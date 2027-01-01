"""Synthetic multi-season fixture shared by the contextual dataset and model tests."""

from datetime import date, timedelta
from types import SimpleNamespace

import duckdb
import numpy as np
import pandas as pd

TEAMS = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]
POSITIONS = ("QB", "RB", "WR", "TE")
ROSTER = (
    [("QB1", "QB")] + [("RB1", "RB"), ("RB2", "RB")]
    + [("WR1", "WR"), ("WR2", "WR"), ("WR3", "WR")] + [("TE1", "TE")]
)


def _rounds(teams):
    arr, rounds = list(teams), []
    for _ in range(len(teams) - 1):
        rounds.append([(arr[i], arr[len(arr) - 1 - i]) for i in range(len(arr) // 2)])
        arr = [arr[0]] + [arr[-1]] + arr[1:-1]
    return rounds


def _season_rows(season, seed, weeks):
    """Gaps, rematches, a trade, a tie, a neutral site and invalid values."""
    rng = np.random.RandomState(seed + season)
    rounds = _rounds(TEAMS)
    schedule, stats, snaps, defense, context, plays = [], [], [], [], [], []
    start = date(season, 9, 7)
    for week in range(1, weeks + 1):
        pairs = rounds[(week - 1) % len(rounds)]
        for slot, (first, second) in enumerate(pairs):
            home, away = (first, second) if week <= 5 else (second, first)
            sunday = start + timedelta(days=7 * (week - 1))
            gameday, gametime = sunday, ["13:00", "16:25", "20:15"][slot]
            if slot == 2:
                gameday = sunday + timedelta(days=1)
            if week == 3 and slot == 0:
                gameday, gametime = sunday - timedelta(days=3), "20:15"
            game_id = f"{season}_{week:02d}_{away}_{home}"
            home_score, away_score = int(rng.randint(0, 40)), int(rng.randint(0, 40))
            if week == 4 and slot == 1:
                away_score = home_score
            location = "Neutral" if week == 8 and slot == 2 else "Home"
            roof = [ "dome", "outdoors", "closed", "open", None][(week + slot) % 5]
            schedule.append((
                season, game_id, "REG", week, gameday.isoformat(), gametime,
                home, away, home_score, away_score, location, roof,
            ))
            participants = {}
            for team in (home, away):
                rows = []
                for suffix, role in ROSTER:
                    if role != "QB" and rng.rand() < .12:
                        continue
                    rows.append((f"{team}_{suffix}", role))
                if team == "AAA" and week <= 4:
                    rows.append(("TRADE_WR", "WR"))
                if team == "BBB" and week > 4:
                    rows.append(("TRADE_WR", "WR"))
                participants[team] = rows
                for player, role in rows:
                    metrics = {
                        "attempts": rng.randint(20, 46) if role == "QB" else 0,
                        "carries": rng.randint(5, 25) if role == "RB" else rng.randint(0, 4),
                        "targets": {"WR": rng.randint(2, 12), "TE": rng.randint(1, 8),
                                    "RB": rng.randint(0, 6), "QB": 0}[role],
                    }
                    row = {
                        "season": season, "game_id": game_id, "player_id": player, "team": team,
                        "attempts": metrics["attempts"],
                        "completions": int(metrics["attempts"] * .6),
                        "passing_yards": float(metrics["attempts"] * 7),
                        "passing_tds": int(rng.randint(0, 3)) if role == "QB" else 0,
                        "passing_interceptions": int(rng.randint(0, 2)) if role == "QB" else 0,
                        "carries": metrics["carries"],
                        "rushing_yards": float(metrics["carries"] * 4 + rng.randint(-3, 9)),
                        "rushing_tds": int(rng.randint(0, 2)) if role == "RB" else 0,
                        "targets": metrics["targets"],
                        "receptions": int(metrics["targets"] * .65),
                        "receiving_yards": float(metrics["targets"] * 9 + rng.randint(-5, 15)),
                        "receiving_tds": int(rng.randint(0, 2)) if role in ("WR", "TE") else 0,
                    }
                    if rng.rand() < .03:
                        row["receiving_yards"] = np.nan
                    stats.append(row)
                    context.append((season, game_id, player, team, role))
                    if rng.rand() < .85:
                        snap, pct = float(rng.randint(0, 80)), float(rng.rand())
                        draw = rng.rand()
                        if draw < .04:
                            snap = np.nan
                        elif draw < .08:
                            snap = -3.0
                        if rng.rand() < .04:
                            pct = 1.4
                        snaps.append((season, game_id, player, team, snap, pct))
            for defending in (home, away):
                for position in POSITIONS:
                    complete = [bool(rng.rand() < .9) for _ in range(4)]
                    defense.append((
                        season, game_id, defending, position, "v1",
                        float(rng.randint(100, 300)), complete[0],
                        float(rng.randint(30, 150)), complete[1],
                        float(rng.randint(40, 200)), complete[2],
                        float(rng.randint(3, 20)), complete[3],
                    ))
            if week == 5 and slot == 0:
                continue
            play_id = 1
            for offense, defending in ((home, away), (away, home)):
                roster = participants[offense]
                eligible = [p for p, role in roster if role in ("WR", "TE", "RB")]
                backs = [p for p, role in roster if role in ("RB", "QB")]
                for _ in range(24):
                    kind = rng.choice(["pass", "run", "none"], p=[.5, .42, .08])
                    is_pass = kind == "pass"
                    plays.append({
                        "season": season, "game_id": game_id, "play_id": float(play_id),
                        "posteam": offense, "defteam": defending,
                        "play_type": None if kind == "none" else kind,
                        "epa": np.nan if rng.rand() < .05 else float(rng.normal(0, 1)),
                        "success": np.nan if rng.rand() < .03 else float(rng.randint(0, 2)),
                        "yards_gained": np.nan if rng.rand() < .03 else float(rng.randint(-5, 41)),
                        "qb_dropback": 1.0 if is_pass else 0.0,
                        "pass_attempt": 1.0 if is_pass else 0.0,
                        "sack": float(rng.randint(0, 2)) if is_pass and rng.rand() < .15 else 0.0,
                        "passer_player_id": f"{offense}_QB1" if is_pass and rng.rand() > .05 else None,
                        "receiver_player_id": (
                            str(rng.choice(eligible)) if is_pass and eligible and rng.rand() > .1 else None
                        ),
                        "rusher_player_id": (
                            str(rng.choice(backs)) if kind == "run" and rng.rand() > .05 else None
                        ),
                        "qb_hit": np.nan if rng.rand() < .2 else float(rng.randint(0, 2)),
                        "yardline_100": np.nan if rng.rand() < .05 else float(rng.randint(1, 100)),
                    })
                    play_id += 1
    return {
        "schedule": schedule, "stats": stats, "snaps": snaps, "defense": defense,
        "context": context, "plays": pd.DataFrame(plays),
        "extra": _extra_sources(season, rng, schedule, stats),
    }


NGS_METRICS = {
    "passing": ("avg_time_to_throw", "aggressiveness"),
    "receiving": ("avg_separation", "catch_percentage"),
    "rushing": ("efficiency", "avg_rush_yards"),
}


def _extra_sources(season, rng, schedule, stats):
    """Depth-chart snapshots and weekly NGS rows for the synthetic players."""
    import contextual_extra_sources as extra

    weeks = {row[1]: (row[3], row[4]) for row in schedule}
    players = {}
    for row in stats:
        players.setdefault((row["player_id"], row["team"]), set()).add(weeks[row["game_id"]][0])
    roles = {"QB": "QB", "RB": "RB", "WR": "WR", "TE": "TE"}
    depth, ngs = [], {t: [] for t in extra.NGS_COLUMNS}
    for week in sorted({w for w, _ in weeks.values()}):
        stamp = pd.Timestamp(f"{season}-09-01", tz="UTC") + pd.Timedelta(days=7 * (week - 1) + 1)
        for team in TEAMS:
            for position in POSITIONS:
                members = [p for (p, t) in players if t == team and (
                    p.split("_")[1][:2] if "_" in p else "WR") == roles[position][:2]]
                order = list(rng.permutation(members))
                for rank, player in enumerate(order, start=1):
                    if rng.rand() < .9:
                        depth.append((stamp, team, player, position, float(rank)))
    for (player, team), played in players.items():
        position = "WR" if player == "TRADE_WR" else player.split("_")[1][:2]
        for week in sorted(played):
            if rng.rand() < .7:
                for stat_type in extra.NGS_TYPES_BY_POSITION.get(position, ()):
                    row = {"player_gsis_id": player, "week": week, "season": season,
                           "season_type": "REG", "team_abbr": team}
                    for metric in extra.NGS_COLUMNS[stat_type]:
                        row[metric] = np.nan if rng.rand() < .1 else float(rng.normal(5, 2))
                    ngs[stat_type].append(row)
    depth_frame = pd.DataFrame(depth, columns=["dt", "team", "gsis_id", "pos_abb", "pos_rank"])
    depth_frame["gsis_id"] = depth_frame["gsis_id"].astype("string")
    ngs_frames = {
        stat_type: pd.DataFrame(rows, columns=["player_gsis_id", "week", "season", "season_type", "team_abbr",
                                              *extra.NGS_COLUMNS[stat_type]]).sort_values(
            ["player_gsis_id", "week"]).reset_index(drop=True)
        for stat_type, rows in ngs.items()
    }
    return {
        "depth": (depth_frame, {"sha256": "d" * 64, "retrieved_at_utc": f"{season}-12-30T00:00:00+00:00"}),
        "ngs": (ngs_frames, {"sha256": {t: "e" * 64 for t in ngs_frames},
                             "retrieved_at_utc": f"{season}-12-30T00:00:00+00:00"}),
    }


def write_synthetic_database(path, seasons, seed=7, weeks=9, noise_season=None):
    """Write one DuckDB covering ``seasons``; returns {season: archive} for loaders."""
    parts = {season: _season_rows(season, seed, weeks) for season in seasons}
    schedule = [row for part in parts.values() for row in part["schedule"]]
    stats = pd.DataFrame([row for part in parts.values() for row in part["stats"]])
    if noise_season is not None:
        schedule.append((noise_season, "NOISE", "REG", 1, f"{noise_season}-09-08", "13:00",
                         "AAA", "BBB", 99, 0, "Home", "dome"))
        stats = pd.concat([stats, pd.DataFrame([{
            **stats.iloc[0].to_dict(), "season": noise_season, "game_id": "NOISE",
            "attempts": 9999, "passing_yards": 99999.0,
        }])], ignore_index=True)
    with duckdb.connect(str(path)) as con:
        con.execute("""
            CREATE TABLE schedules (
                season INTEGER, game_id VARCHAR, game_type VARCHAR, week INTEGER,
                gameday VARCHAR, gametime VARCHAR, home_team VARCHAR, away_team VARCHAR,
                home_score INTEGER, away_score INTEGER, location VARCHAR, roof VARCHAR
            )
        """)
        con.executemany("INSERT INTO schedules VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", schedule)
        con.register("stats_frame", stats)
        con.execute("CREATE TABLE player_stats AS SELECT * FROM stats_frame")
        con.execute("""
            CREATE TABLE participation_availability (
                season INTEGER, game_id VARCHAR, player_id VARCHAR,
                team_normalized VARCHAR, offense_snaps DOUBLE, offense_pct DOUBLE
            )
        """)
        con.executemany("INSERT INTO participation_availability VALUES (?,?,?,?,?,?)",
                        [row for part in parts.values() for row in part["snaps"]])
        con.execute("""
            CREATE TABLE defense_actual_position (
                season INTEGER, game_id VARCHAR, defense_team VARCHAR,
                model_position VARCHAR, defense_schema_version VARCHAR,
                passing_yards_allowed DOUBLE, passing_yards_allowed_complete BOOLEAN,
                rushing_yards_allowed DOUBLE, rushing_yards_allowed_complete BOOLEAN,
                receiving_yards_allowed DOUBLE, receiving_yards_allowed_complete BOOLEAN,
                targets_allowed DOUBLE, targets_allowed_complete BOOLEAN
            )
        """)
        con.executemany("INSERT INTO defense_actual_position VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        [row for part in parts.values() for row in part["defense"]])
        con.execute("""
            CREATE TABLE central_feature_context (
                season INTEGER, game_id VARCHAR, player_id VARCHAR,
                team_normalized VARCHAR, model_position VARCHAR
            )
        """)
        con.executemany("INSERT INTO central_feature_context VALUES (?,?,?,?,?)",
                        [row for part in parts.values() for row in part["context"]])
        con.execute("""
            CREATE TABLE prediction_pbp_archive_manifest (
                season INTEGER, source_file_sha256 VARCHAR, source_version VARCHAR,
                retrieved_at_utc VARCHAR
            )
        """)
        for season in seasons:
            con.execute("INSERT INTO prediction_pbp_archive_manifest VALUES (?, ?, ?, ?)",
                        [season, "a" * 64, "fixture", f"{season}-09-01T00:00:00Z"])
        con.execute("CREATE TABLE prediction_pbp_archive (qb_hit DOUBLE, yardline_100 DOUBLE)")
    return {
        season: SimpleNamespace(
            plays=part["plays"],
            source=SimpleNamespace(
                data_version="a" * 12, source_version="fixture",
                retrieved_at_utc=f"{season}-09-01T00:00:00Z", filter_version="test-filter",
            ),
            supplement_data_version=None,
            extra_sources=part["extra"],
        )
        for season, part in parts.items()
    }


def loader_for(archives):
    def loader(season, columns=None, database_path=None):
        return archives[season]
    return loader
