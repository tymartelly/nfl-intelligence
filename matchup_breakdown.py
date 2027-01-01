"""Streamlit components for the historical Matchup Breakdown."""

from __future__ import annotations

import json
import math
import textwrap
from collections.abc import Mapping, Sequence
from datetime import date, datetime
from io import BytesIO
from typing import Any

import pandas as pd
import polars as pl
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from matchup_calculations import (
    EFFICIENCY_METRIC_DEFINITIONS,
    MIN_PASSING_CELL_ATTEMPTS,
    MIN_TEAM_SAMPLE,
    METRIC_DEFINITIONS,
    MIN_PLAYER_GAMES,
    build_matchup_export_payload,
    resolve_starting_qb,
)
from matchup_data import (
    MatchupSnapshot,
    NflVerseMatchupProvider,
)
from team_aliases import normalize_team

_TEAM_COLORS = {
    "tough": ("#14532d", "#ffffff"),
    "strong": ("#a3e635", "#111827"),
    "mid": ("#fbbf24", "#111827"),
    "soft": ("#991b1b", "#ffffff"),
    "missing": ("#334155", "#f1f5f9"),
}
_UNAVAILABLE_PERSONNEL = {
    "routes_run_pct": (
        "N/A",
        "Routes run are not present in the approved 2026 source data.",
    ),
    "first_read_share": (
        "N/A",
        "First-read share requires charting data not present in the approved sources.",
    ),
    "end_zone_target_share": (
        "N/A",
        "Exact end-zone target location is not present; inside-10 targets are not substituted.",
    ),
}


def _number(value: object) -> float | None:
    """Return a finite numeric value without inventing a zero."""

    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _sum_value(frame: pd.DataFrame, column: str) -> float | None:
    """Sum a recorded numeric column, preserving all-null as unavailable."""

    if column not in frame.columns:
        return None
    values = pd.to_numeric(frame[column], errors="coerce").dropna()
    return float(values.sum()) if not values.empty else None


def _safe_share(numerator: float | None, denominator: float | None) -> float | None:
    """Calculate a percentage only with a positive recorded denominator."""

    if numerator is None or denominator is None or denominator <= 0:
        return None
    return numerator / denominator * 100


def _display(value: object, unit: str = "", precision: int = 1) -> str:
    """Format a real value or an explicit N/A marker."""

    number = _number(value)
    if number is None:
        return "N/A"
    suffix = f" {unit}" if unit else ""
    return f"{number:,.{precision}f}{suffix}"


def _normalize_player_teams(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize team aliases in a defensive copy."""

    result = frame.copy()
    if "team" in result.columns:
        result["team"] = result["team"].map(normalize_team)
    return result


def _team_records(
    schedule: pd.DataFrame,
    team: str,
) -> dict[str, int]:
    """Calculate a team's 2026 record before the selected game week."""

    wins = losses = ties = 0
    for game in schedule.to_dict("records"):
        home_team = normalize_team(game.get("home_team"))
        away_team = normalize_team(game.get("away_team"))
        home_score = _number(game.get("home_score"))
        away_score = _number(game.get("away_score"))
        if home_score is None or away_score is None:
            continue
        if team == home_team:
            scored, allowed = home_score, away_score
        elif team == away_team:
            scored, allowed = away_score, home_score
        else:
            continue
        if scored > allowed:
            wins += 1
        elif scored < allowed:
            losses += 1
        else:
            ties += 1
    return {"wins": wins, "losses": losses, "ties": ties}


def _team_identity(
    teams: pd.DataFrame,
    team_abbr: str,
) -> dict[str, Any]:
    """Read the real city, nickname, colors, and logo from the team catalog."""

    team_data = teams.loc[teams["team_abbr"] == team_abbr]
    if len(team_data) != 1:
        raise ValueError(f"Team catalog has no unique record for {team_abbr}.")
    row = team_data.iloc[0].to_dict()
    full_name = str(row.get("team_name") or team_abbr)
    nickname = str(row.get("team_nick") or "")
    city = full_name
    if nickname and full_name.endswith(nickname):
        city = full_name[: -len(nickname)].strip()
    row.update({
        "team_abbr": team_abbr,
        "team_name": full_name,
        "city": city,
        "nickname": nickname,
    })
    return row


def _player_totals(
    player_stats: pd.DataFrame,
    team: str,
) -> list[dict[str, Any]]:
    """Aggregate only recorded 2026 completed-game player rows."""

    if player_stats.empty or not {"player_id", "team"}.issubset(
        player_stats.columns
    ):
        return []
    players = _normalize_player_teams(player_stats)
    players = players.loc[
        (players["team"] == team) & players["player_id"].notna()
    ]
    if players.empty:
        return []

    rows: list[dict[str, Any]] = []
    for player_id, records in players.groupby("player_id", sort=False):
        name_column = (
            "player_display_name"
            if "player_display_name" in records.columns
            else "player_name"
        )
        name_values = (
            records[name_column].dropna()
            if name_column in records.columns
            else pd.Series(dtype=object)
        )
        position_values = (
            records["position"].dropna()
            if "position" in records.columns
            else pd.Series(dtype=object)
        )
        rows.append({
            "player_id": str(player_id),
            "player_name": str(name_values.iloc[0]) if not name_values.empty else "N/A",
            "position": str(position_values.iloc[0]) if not position_values.empty else "N/A",
            "team": team,
            "games": (
                int(records["game_id"].nunique())
                if "game_id" in records.columns
                else 0
            ),
            **{
                field: _sum_value(records, field)
                for field in (
                    "completions",
                    "attempts",
                    "passing_yards",
                    "passing_tds",
                    "passing_interceptions",
                    "passing_air_yards",
                    "sacks_suffered",
                    "carries",
                    "rushing_yards",
                    "rushing_tds",
                    "targets",
                    "receptions",
                    "receiving_yards",
                    "receiving_tds",
                    "receiving_air_yards",
                    "receiving_yards_after_catch",
                    "target_share",
                )
            },
        })
    return rows


def _team_stat_total(
    team_stats: pd.DataFrame,
    team: str,
    column: str,
) -> float | None:
    """Return a team's recorded season total from team-level game rows."""

    if team_stats.empty or not {"team", column}.issubset(team_stats.columns):
        return None
    records = _normalize_player_teams(team_stats)
    return _sum_value(records.loc[records["team"] == team], column)


def _play_rows(
    plays: pl.DataFrame,
    *,
    team: str,
    column: str,
    player_id: str | None = None,
) -> pd.DataFrame:
    """Select one team's or player's already-filtered 2026 plays."""

    if plays.is_empty():
        return pd.DataFrame()
    frame = plays.to_pandas()
    team_column = (
        "posteam"
        if column in {
            "posteam",
            "passer_player_id",
            "receiver_player_id",
            "rusher_player_id",
        }
        else "defteam"
    )
    if team_column in frame.columns:
        frame[team_column] = frame[team_column].map(normalize_team)
        frame = frame.loc[frame[team_column] == team]
    if player_id is not None:
        if column not in frame.columns:
            return pd.DataFrame()
        frame = frame.loc[frame[column].astype("string") == str(player_id)]
    return frame


def _player_play_counts(
    plays: pl.DataFrame,
    team: str,
    player_id: str,
    *,
    kind: str,
) -> dict[str, int | None]:
    """Count recorded red-zone and game-state touches for one player."""

    column = "receiver_player_id" if kind == "receiving" else "rusher_player_id"
    rows = _play_rows(
        plays,
        team=team,
        column=column,
        player_id=player_id,
    )
    if rows.empty or "yardline_100" not in rows.columns:
        return {
            "red_zone": None,
            "inside_10": None,
            "leading": None,
        }

    if kind == "receiving":
        rows = rows.loc[
            rows.get(
                "pass_attempt",
                pd.Series(False, index=rows.index),
            ).fillna(False).astype(bool)
        ]
    else:
        rows = rows.loc[rows["play_type"] == "run"]

    yardline = pd.to_numeric(rows["yardline_100"], errors="coerce")
    red_zone = int((yardline <= 20).sum())
    inside_10 = int((yardline <= 10).sum())
    leading: int | None = None
    if kind == "rushing" and "score_differential" in rows.columns:
        differential = pd.to_numeric(
            rows["score_differential"],
            errors="coerce",
        )
        leading = int((differential > 0).sum())
    return {
        "red_zone": red_zone,
        "inside_10": inside_10,
        "leading": leading,
    }


def _team_play_denominators(
    plays: pl.DataFrame,
    team: str,
    *,
    kind: str,
) -> dict[str, int | None]:
    """Count all eligible team targets/carries for share denominators."""

    if plays.is_empty():
        return {"red_zone": None, "inside_10": None, "leading": None}
    frame = plays.to_pandas()
    if "posteam" not in frame.columns:
        return {"red_zone": None, "inside_10": None, "leading": None}
    frame["posteam"] = frame["posteam"].map(normalize_team)
    frame = frame.loc[frame["posteam"] == team]
    if kind == "receiving":
        if not {"pass_attempt", "receiver_player_id"}.issubset(frame.columns):
            return {"red_zone": None, "inside_10": None, "leading": None}
        frame = frame.loc[
            frame["pass_attempt"].fillna(False).astype(bool)
            & frame["receiver_player_id"].notna()
        ]
    else:
        if "play_type" not in frame.columns:
            return {"red_zone": None, "inside_10": None, "leading": None}
        frame = frame.loc[frame["play_type"] == "run"]
        if "rusher_player_id" in frame.columns:
            frame = frame.loc[frame["rusher_player_id"].notna()]
    if "yardline_100" not in frame.columns:
        return {"red_zone": None, "inside_10": None, "leading": None}
    yardline = pd.to_numeric(frame["yardline_100"], errors="coerce")
    denominators: dict[str, int | None] = {
        "red_zone": int((yardline <= 20).sum()),
        "inside_10": int((yardline <= 10).sum()),
        "leading": None,
    }
    if kind == "rushing" and "score_differential" in frame.columns:
        differential = pd.to_numeric(
            frame["score_differential"],
            errors="coerce",
        )
        denominators["leading"] = int((differential > 0).sum())
    return denominators


def _injuries_for_team(
    injuries: pd.DataFrame,
    team: str,
    week: int,
) -> pd.DataFrame:
    """Return only the selected 2026 report week and actionable statuses."""

    required = {"team", "week", "gsis_id", "full_name", "report_status"}
    if injuries.empty or not required.issubset(injuries.columns):
        return pd.DataFrame()
    frame = injuries.copy()
    frame["team"] = frame["team"].map(normalize_team)
    frame["week"] = pd.to_numeric(frame["week"], errors="coerce")
    frame["report_status"] = frame["report_status"].astype("string")
    frame = frame.loc[
        (frame["team"] == team)
        & (frame["week"] == week)
        & frame["report_status"].str.casefold().isin(
            ["out", "doubtful", "questionable"]
        )
    ]
    return frame.drop_duplicates("gsis_id", keep="first")


def _rank_value(
    rankings: pd.DataFrame,
    team: str,
    metric_key: str,
) -> int | None:
    """Read a single already-computed 32-team defense rank."""

    row = rankings.loc[
        (rankings["team"] == team)
        & (rankings["key"] == metric_key)
    ]
    if row.empty or pd.isna(row.iloc[0]["rank"]):
        return None
    return int(row.iloc[0]["rank"])


def _build_personnel(
    snapshot: MatchupSnapshot,
    team: str,
    opponent: str,
    rankings: pd.DataFrame,
    qb: dict[str, Any],
) -> dict[str, Any]:
    """Build recorded pass-catcher, backfield, injury, and QB summaries."""

    players = _player_totals(snapshot.player_stats, team)
    injuries = _injuries_for_team(
        snapshot.injuries,
        team,
        int(snapshot.game["week"]),
    )
    injury_by_id = {
        str(row["gsis_id"]): str(row["report_status"])
        for row in injuries.to_dict("records")
        if pd.notna(row.get("gsis_id"))
    }

    team_players = [
        player
        for player in players
        if player["position"] in {"WR", "TE"}
    ]
    team_targets = _team_stat_total(
        snapshot.team_stats,
        team,
        "targets",
    )
    pass_catchers: list[dict[str, Any]] = []
    for player in sorted(
        team_players,
        key=lambda item: (
            item["targets"] or 0,
            item["receptions"] or 0,
        ),
        reverse=True,
    ):
        pass_catchers.append({
            "player_id": player["player_id"],
            "name": player["player_name"],
            "position": player["position"],
            "receptions": player["receptions"],
            "yards": player["receiving_yards"],
            "touchdowns": player["receiving_tds"],
            "target_share_pct": _safe_share(
                player["targets"],
                team_targets,
            ),
            "routes_run_pct": None,
            "first_read_share_pct": None,
            "end_zone_target_share_pct": None,
            "inside_10_target_share_pct": None,
            "games": player["games"],
            "sample_flag": (
                f"SMALL SAMPLE (<{MIN_PLAYER_GAMES} games)"
                if player["games"] < MIN_PLAYER_GAMES
                else ""
            ),
            "injury_status": injury_by_id.get(player["player_id"], "N/A"),
        })

    running_backs = [
        player
        for player in players
        if player["position"] in {"RB", "FB"}
    ]
    team_carries = _team_stat_total(
        snapshot.team_stats,
        team,
        "carries",
    )
    team_run_denominators = _team_play_denominators(
        snapshot.plays,
        team,
        kind="rushing",
    )
    backfield: list[dict[str, Any]] = []
    for player in sorted(
        running_backs,
        key=lambda item: (
            item["carries"] or 0,
            item["rushing_yards"] or 0,
        ),
        reverse=True,
    ):
        counts = _player_play_counts(
            snapshot.plays,
            team,
            player["player_id"],
            kind="rushing",
        )
        red_zone_share = _safe_share(
            _number(counts["red_zone"]),
            _number(team_run_denominators["red_zone"]),
        )
        inside_10_share = _safe_share(
            _number(counts["inside_10"]),
            _number(team_run_denominators["inside_10"]),
        )
        leading_share = _safe_share(
            _number(counts["leading"]),
            _number(team_run_denominators["leading"]),
        )
        backfield.append({
            "player_id": player["player_id"],
            "name": player["player_name"],
            "position": player["position"],
            "carries": player["carries"],
            "yards": player["rushing_yards"],
            "touchdowns": player["rushing_tds"],
            "carry_share_pct": _safe_share(
                player["carries"],
                team_carries,
            ),
            "red_zone_carry_share_pct": red_zone_share,
            "inside_10_carry_share_pct": inside_10_share,
            "carries_when_leading_share_pct": leading_share,
            "games": player["games"],
            "sample_flag": (
                f"SMALL SAMPLE (<{MIN_PLAYER_GAMES} games)"
                if player["games"] < MIN_PLAYER_GAMES
                else ""
            ),
            "injury_status": injury_by_id.get(player["player_id"], "N/A"),
        })

    qb_profile = _build_qb_profile(
        snapshot,
        team,
        opponent,
        rankings,
        qb,
    )
    return {
        "pass_catchers": pass_catchers,
        "backfield": backfield,
        "injuries": injuries,
        "qb": qb_profile,
    }


def _build_qb_profile(
    snapshot: MatchupSnapshot,
    team: str,
    opponent: str,
    rankings: pd.DataFrame,
    qb: dict[str, Any],
) -> dict[str, Any]:
    """Build a QB's recorded 2026 rates and one transparent yardage estimate."""

    player_id = qb.get("player_id")
    profile_rows = [
        player
        for player in _player_totals(snapshot.player_stats, team)
        if player["player_id"] == player_id
    ]
    player = profile_rows[0] if profile_rows else None
    games = int(player["games"]) if player else 0
    attempts = _number(player.get("attempts")) if player else None
    passing_yards = _number(player.get("passing_yards")) if player else None
    completions = _number(player.get("completions")) if player else None
    passing_air_yards = (
        _number(player.get("passing_air_yards")) if player else None
    )
    yards_per_attempt = (
        passing_yards / attempts
        if passing_yards is not None and attempts is not None and attempts > 0
        else None
    )
    completion_pct = (
        completions / attempts * 100
        if completions is not None and attempts is not None and attempts > 0
        else None
    )
    adot = (
        passing_air_yards / attempts
        if passing_air_yards is not None and attempts is not None and attempts > 0
        else None
    )

    player_plays = _play_rows(
        snapshot.plays,
        team=team,
        column="passer_player_id",
        player_id=player_id,
    )
    if not player_plays.empty and {
        "pass_attempt",
        "air_yards",
    }.issubset(player_plays.columns):
        attempts_with_air = player_plays.loc[
            player_plays["pass_attempt"].fillna(False).astype(bool)
        ]
        air_yards = pd.to_numeric(
            attempts_with_air["air_yards"],
            errors="coerce",
        ).dropna()
        deep_rate = (
            float((air_yards >= 20).sum() / len(air_yards) * 100)
            if len(air_yards)
            else None
        )
    else:
        deep_rate = None

    if not player_plays.empty and "qb_dropback" in player_plays.columns:
        recorded_dropbacks = player_plays["qb_dropback"].dropna()
        dropbacks = (
            float(recorded_dropbacks.astype(bool).sum() / games)
            if games and not recorded_dropbacks.empty
            else None
        )
    else:
        dropbacks = None

    offense_plays = _play_rows(
        snapshot.plays,
        team=team,
        column="posteam",
    )
    if not offense_plays.empty and {
        "play_type",
        "xpass",
    }.issubset(offense_plays.columns):
        eligible = offense_plays.loc[
            offense_plays["play_type"].isin(["pass", "run"])
        ].copy()
        eligible["xpass"] = pd.to_numeric(eligible["xpass"], errors="coerce")
        eligible = eligible.loc[eligible["xpass"].between(0, 1)]
        proe = (
            (
                float((eligible["play_type"] == "pass").mean())
                - float(eligible["xpass"].mean())
            )
            * 100
            if not eligible.empty
            else None
        )
    else:
        proe = None

    rank_keys = {
        "deep_rate": "deep_rate_allowed",
        "yards_per_attempt": "yards_per_attempt_allowed",
        "completion_percentage": "completion_percentage_allowed",
        "adot": "adot_allowed",
        "proe": "opponent_proe_faced",
        "dropbacks": "yards_per_attempt_allowed",
    }
    rows = []
    values: dict[str, object] = {
        "deep_rate": deep_rate,
        "yards_per_attempt": yards_per_attempt,
        "completion_percentage": completion_pct,
        "adot": adot,
        "proe": proe,
        "dropbacks": dropbacks,
    }
    labels = {
        "deep_rate": ("2026 deep-attempt rate", "%"),
        "yards_per_attempt": ("2026 yards per attempt", "yards/attempt"),
        "completion_percentage": ("2026 completion percentage", "%"),
        "adot": ("2026 ADOT", "air yards/attempt"),
        "proe": ("Team PROE faced", "percentage points"),
        "dropbacks": ("2026 dropbacks per game", "dropbacks/game"),
    }
    for key, value in values.items():
        rank = _rank_value(rankings, opponent, rank_keys[key])
        reason = None
        if value is None:
            if games < MIN_PLAYER_GAMES:
                reason = (
                    f"Fewer than {MIN_PLAYER_GAMES} completed 2026 games "
                    "in the sample."
                )
            elif key == "dropbacks":
                reason = "The selected quarterback has no valid recorded dropbacks."
            else:
                reason = "Required 2026 source fields or a valid denominator are unavailable."
        rows.append({
            "stat": labels[key][0],
            "value": value,
            "unit": labels[key][1],
            "opposing_defense_rank": rank,
            "availability_note": reason,
        })

    return {
        "player_id": player_id,
        "player_name": qb.get("player_name"),
        "depth_rank": qb.get("depth_rank"),
        "fallback": bool(qb.get("fallback")),
        "status": qb.get("status", "N/A"),
        "injury_status": qb.get("injury_status", "N/A"),
        "depth_chart_timestamp": qb.get("depth_chart_timestamp"),
        "games": games,
        "rows": rows,
        "unavailable_reason": qb.get("unavailable_reason"),
    }


def _records_for_report(
    snapshot: MatchupSnapshot,
    rankings: pd.DataFrame,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]], pd.DataFrame]:
    """Assemble matchup header, team research, and exportable rank rows."""

    game = snapshot.game
    week = int(game["week"])
    away = normalize_team(game["away_team"])
    home = normalize_team(game["home_team"])
    if not away or not home or away == home:
        raise ValueError("Selected matchup has invalid team identifiers.")

    game_date = str(game.get("gameday") or "N/A")
    day = str(game.get("weekday") or "N/A")
    kickoff = str(game.get("gametime") or "N/A")
    header = {
        "season": 2026,
        "week": week,
        "day": day,
        "date": game_date,
        "kickoff_et": (
            f"{kickoff} ET" if kickoff != "N/A" else "N/A"
        ),
        "game_id": str(game["game_id"]),
        "away_team": away,
        "home_team": home,
        "spread_line": _number(game.get("spread_line")),
        "over_under": _number(game.get("total_line")),
        "status": (
            "Final"
            if pd.notna(game.get("home_score"))
            and pd.notna(game.get("away_score"))
            else "Scheduled"
        ),
        "latest_included_week": (
            int(snapshot.schedule_history["week"].max())
            if not snapshot.schedule_history.empty
            else None
        ),
    }

    team_reports: dict[str, dict[str, Any]] = {}
    export_rank_rows: list[dict[str, Any]] = []
    for side, team, opponent in (
        ("away", away, home),
        ("home", home, away),
    ):
        identity = _team_identity(snapshot.teams, team)
        record = _team_records(snapshot.schedule_history, team)
        qb = resolve_starting_qb(
            snapshot.depth_chart,
            snapshot.injuries,
            team,
            week,
            _kickoff_timestamp(game_date, kickoff),
        )
        personnel = _build_personnel(
            snapshot,
            team,
            opponent,
            rankings,
            qb,
        )
        team_rows = rankings.loc[rankings["team"] == team].copy()
        team_reports[side] = {
            "identity": identity,
            "record": record,
            "record_text": (
                f"{record['wins']}-{record['losses']}-{record['ties']}"
            ),
            "opponent": opponent,
            "rankings": team_rows,
            "personnel": personnel,
        }
        for row in team_rows.to_dict("records"):
            export_rank_rows.append({
                "game_id": header["game_id"],
                "season": 2026,
                "week": week,
                "team": team,
                "opponent": opponent,
                "side": side,
                **row,
            })

    return header, team_reports, pd.DataFrame(export_rank_rows)


def _kickoff_timestamp(game_date: str, kickoff: str) -> str:
    """Build a timezone-aware cutoff from the nflverse Eastern schedule time."""

    try:
        local = datetime.strptime(
            f"{game_date} {kickoff}",
            "%Y-%m-%d %H:%M",
        )
        from zoneinfo import ZoneInfo

        return local.replace(
            tzinfo=ZoneInfo("America/New_York")
        ).astimezone(ZoneInfo("UTC")).isoformat()
    except (TypeError, ValueError):
        raise ValueError(
            "The selected game has no valid date and Eastern kickoff time."
        ) from None


def _metric_table(rankings: pd.DataFrame) -> pd.DataFrame:
    """Format one team's defensive rankings for display."""

    rows = []
    for row in rankings.to_dict("records"):
        rank = row.get("rank")
        value = row.get("value")
        if value is None or pd.isna(value):
            display_value = "N/A"
        else:
            precision = 2 if row["unit"] in {"%", "percentage points"} else 2
            display_value = _display(value, row["unit"], precision)
        sample = (
            f"{int(row['sample_size']):,}"
            if pd.notna(row.get("sample_size"))
            else "N/A"
        )
        note = row.get("availability_note")
        context_only = (
            bool(row["context_only"])
            if pd.notna(row.get("context_only"))
            else False
        )
        if context_only and not note:
            note = "Context-only; this is not a defensive-quality grade."
        rows.append({
            "_rank": int(rank) if pd.notna(rank) else None,
            "_context_only": context_only,
            "Metric": row["label"],
            "Rank": f"#{int(rank)}" if pd.notna(rank) else "N/A",
            "Value": display_value,
            "Sample": sample,
            "Games": row.get("games") if pd.notna(row.get("games")) else "N/A",
            "Data note": note or "",
        })
    frame = pd.DataFrame(rows)

    def rank_colors(row: pd.Series) -> list[str]:
        rank = row["_rank"]
        if row["_context_only"] or rank is None:
            background, foreground = _TEAM_COLORS["missing"]
        elif rank <= 8:
            background, foreground = _TEAM_COLORS["tough"]
        elif rank <= 16:
            background, foreground = _TEAM_COLORS["strong"]
        elif rank <= 24:
            background, foreground = _TEAM_COLORS["mid"]
        else:
            background, foreground = _TEAM_COLORS["soft"]
        return [
            ""
            if column not in {"Rank", "Value"}
            else f"background-color: {background}; color: {foreground};"
            for column in row.index
        ]

    return frame.style.apply(rank_colors, axis=1).hide(
        axis="columns",
        subset=["_rank", "_context_only"],
    )


def _format_percent(value: object) -> str:
    """Format an optional percentage for personnel tables."""

    return _display(value, "%", 1)


def _pass_catcher_table(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Return visible pass-catcher columns and N/A charting markers."""

    output = []
    for item in records[:8]:
        output.append({
            "Player": item["name"],
            "Pos": item["position"],
            "Rec": _display(item["receptions"], precision=0),
            "Yards": _display(item["yards"], precision=0),
            "TD": _display(item["touchdowns"], precision=0),
            "Target share": _format_percent(item["target_share_pct"]),
            "Routes run %": "N/A",
            "First-read share": "N/A",
            "End-zone target share": "N/A",
            "Games": item["games"],
            "Sample flag": item["sample_flag"],
        })
    return pd.DataFrame(output)


def _backfield_table(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Return recorded rushing volume and source-derived share columns."""

    output = []
    for item in records[:6]:
        output.append({
            "Player": item["name"],
            "Pos": item["position"],
            "Carries": _display(item["carries"], precision=0),
            "Yards": _display(item["yards"], precision=0),
            "TD": _display(item["touchdowns"], precision=0),
            "Carry share": _format_percent(item["carry_share_pct"]),
            "Red-zone carry share": _format_percent(
                item["red_zone_carry_share_pct"]
            ),
            "Inside-10 carry share": _format_percent(
                item["inside_10_carry_share_pct"]
            ),
            "Carries while leading": _format_percent(
                item["carries_when_leading_share_pct"]
            ),
            "Games": item["games"],
            "Sample flag": item["sample_flag"],
        })
    return pd.DataFrame(output)


def _qb_table(qb: dict[str, Any]) -> pd.DataFrame:
    """Format recorded QB profile values and opposing defense ranks."""

    rows = []
    for row in qb["rows"]:
        rows.append({
            "Statistic": row["stat"],
            "2026 value": _display(row["value"], row["unit"], 1),
            "Opposing defense rank": (
                f"#{row['opposing_defense_rank']}"
                if row["opposing_defense_rank"] is not None
                else "N/A"
            ),
            "Data note": row["availability_note"] or "",
        })
    return pd.DataFrame(rows)


def _source_caption(snapshot: MatchupSnapshot) -> str:
    """Summarize actual retrieval times for each source."""

    labels = {
        "schedules": "schedule",
        "team_stats": "team stats",
        "player_stats": "player stats",
        "play_by_play": "play-by-play",
        "injuries": "injuries",
        "depth_charts": "depth chart",
    }
    details = [
        f"{labels.get(source, source)}: {timestamp or 'N/A'}"
        for source, timestamp in snapshot.retrieval_timestamps.items()
    ]
    if not details:
        return "Source retrieval timestamps: N/A."
    return "Last updated (recorded retrieval timestamps) · " + " · ".join(details)


def _efficiency_value(
    record: Mapping[str, Any],
    metric_key: str,
) -> str:
    """Format a recorded metric with its rank and applicable sample size."""

    value = _number(record.get("value"))
    if value is None:
        return "N/A"

    unit = str(record.get("unit") or "")
    precision = 3 if metric_key == "epa_per_play" else 2
    details = []
    rankable = any(
        item["key"] == metric_key and item["rankable"]
        for item in EFFICIENCY_METRIC_DEFINITIONS
    )
    rank = record.get("rank")
    if rank is not None and not pd.isna(rank):
        details.append(f"rank #{int(rank)}")
    elif rankable:
        details.append("rank N/A")

    sample_size = int(record.get("sample_size") or 0)
    denominator = _number(record.get("denominator"))
    numerator = _number(record.get("numerator"))
    if (
        rankable
        and denominator is not None
        and denominator > 0
        and numerator is not None
    ):
        details.append(
            f"{numerator:,.0f}/{denominator:,.0f} valid records"
        )
    else:
        details.append(f"n={sample_size:,}")
    return f"{_display(value, unit, precision)} · " + " · ".join(details)


def _passing_cell_text(cell: Mapping[str, Any]) -> tuple[str, str]:
    """Return a cell's visible percentage and its recorded attempt count."""

    attempts = int(cell.get("attempts") or 0)
    share = _number(cell.get("share"))
    if attempts < MIN_PASSING_CELL_ATTEMPTS or share is None:
        value = "N/A"
        note = (
            f"{attempts:,} attempts · below the "
            f"{MIN_PASSING_CELL_ATTEMPTS}-attempt display minimum"
        )
    else:
        value = f"{share * 100:.1f}%"
        note = f"{attempts:,} attempts"
    return value, note


def _render_passing_distribution(
    title: str,
    distribution: Mapping[str, Any],
) -> None:
    """Render a 3x3 depth/location matrix and its behind-line bucket."""

    with st.container(border=True):
        st.markdown(f"**{title}**")
        if not distribution.get("available"):
            st.info(
                str(
                    distribution.get("reason")
                    or "Passing distribution is unavailable."
                )
            )
            return

        st.caption(
            "Depth rows · pass direction columns · shares use all chartable "
            "attempts, including behind-the-line attempts."
        )
        directions = st.columns(3, gap="small")
        for column, direction in zip(
            directions,
            ("Left", "Middle", "Right"),
        ):
            with column:
                st.markdown(f"**{direction}**")

        cells = distribution.get("cells", [])
        for depth in ("short", "intermediate", "deep"):
            st.caption(depth.title())
            row_cells = st.columns(3, gap="small")
            for column, direction in zip(
                row_cells,
                ("left", "middle", "right"),
            ):
                cell = next(
                    (
                        item
                        for item in cells
                        if item.get("depth") == depth
                        and item.get("direction") == direction
                    ),
                    {},
                )
                value, note = _passing_cell_text(cell)
                with column:
                    with st.container(border=True):
                        st.markdown(f"**{value}**")
                        st.caption(note)

        behind = next(
            (
                item for item in cells
                if item.get("depth") == "behind"
            ),
            {},
        )
        value, note = _passing_cell_text(behind)
        with st.container(border=True):
            st.markdown(f"**Behind the line · {value}**")
            st.caption(f"All directions combined · {note}")

        total_attempts = distribution.get("total_pass_attempts")
        sacks = distribution.get("sacks_excluded")
        omitted = distribution.get("omitted_count")
        omitted_share = _number(distribution.get("omitted_share"))
        remaining = (
            max(0, int(total_attempts) - int(sacks))
            if total_attempts is not None and sacks is not None
            else None
        )
        omitted_percent = (
            f"{omitted_share * 100:.1f}%"
            if omitted_share is not None
            else "N/A"
        )
        st.caption(
            f"Sacks explicitly excluded: {sacks if sacks is not None else 'N/A'} "
            f"of {total_attempts if total_attempts is not None else 'N/A'} "
            "pass-attempt records. "
            f"Omitted for missing/invalid air yards or direction: "
            f"{omitted if omitted is not None else 'N/A'} of "
            f"{remaining if remaining is not None else 'N/A'} non-sack "
            f"attempts ({omitted_percent})."
        )
        if distribution.get("omitted_share_warning"):
            st.warning(
                "More than 5% of non-sack attempts are omitted from this "
                "passing distribution."
            )


def _league_average_table(
    league_averages: Mapping[str, Mapping[str, Any]],
) -> pd.DataFrame:
    """Format pooled league reference rates for the included pre-game window."""

    rows = []
    for category in ("overall", "passing", "rushing"):
        metrics = league_averages.get(category, {})
        for metric_key in (
            "epa_per_play",
            "success_rate",
            "explosive_play_rate",
            "yards_per_play",
        ):
            record = metrics.get(metric_key, {})
            value = _number(record.get("value"))
            rows.append({
                "Play group": category.title(),
                "Statistic": next(
                    item["label"]
                    for item in EFFICIENCY_METRIC_DEFINITIONS
                    if item["key"] == metric_key
                ),
                "League average": (
                    _display(value, record.get("unit", ""), 3)
                    if value is not None
                    else "N/A"
                ),
                "Valid sample": int(record.get("sample_size") or 0),
            })
    return pd.DataFrame(rows)


def _comparison_export_csv(payload: Mapping[str, Any]) -> str:
    """Flatten metric and passing-distribution records into one CSV."""

    rows: list[dict[str, Any]] = []
    for view, comparison in payload.get("comparisons", {}).items():
        for side, team_key in (
            ("offense", "offense_team"),
            ("defense_allowed", "defense_team"),
        ):
            team = comparison.get(team_key)
            for metric, record in comparison.get(side, {}).items():
                rows.append({
                    "record_type": "efficiency",
                    "view": view,
                    "team": team,
                    "side": side,
                    "metric": metric,
                    "value": record.get("value"),
                    "unit": record.get("unit"),
                    "rank": record.get("rank"),
                    "numerator": record.get("numerator"),
                    "denominator": record.get("denominator"),
                    "sample_size": record.get("sample_size"),
                    "depth": None,
                    "direction": None,
                    "attempts": None,
                    "share": None,
                    "omitted_count": None,
                    "omitted_share": None,
                    "sacks_excluded": None,
                })

    distribution_sides = (
        ("away_offense", "away", "offense"),
        ("home_defense_allowed", "home", "defense_allowed"),
        ("home_offense", "home", "offense"),
        ("away_defense_allowed", "away", "defense_allowed"),
    )
    for name, team_side, distribution_side in distribution_sides:
        distribution = payload.get("passing_distributions", {}).get(name, {})
        for cell in distribution.get("cells", []):
            rows.append({
                "record_type": "passing_distribution",
                "view": name,
                "team": payload.get("game", {}).get(
                    f"{team_side}_team"
                ),
                "side": distribution_side,
                "metric": "attempt_share",
                "value": cell.get("share"),
                "unit": "fraction",
                "rank": None,
                "numerator": cell.get("attempts"),
                "denominator": distribution.get("denominator"),
                "sample_size": distribution.get("denominator"),
                "depth": cell.get("depth"),
                "direction": cell.get("direction"),
                "attempts": cell.get("attempts"),
                "share": cell.get("share"),
                "omitted_count": distribution.get("omitted_count"),
                "omitted_share": distribution.get("omitted_share"),
                "sacks_excluded": distribution.get("sacks_excluded"),
            })
    return pd.DataFrame(rows).to_csv(index=False)


def _matchup_png_lines(payload: Mapping[str, Any]) -> list[str]:
    """Create concise, text-only report content for the PNG export."""

    game = payload["game"]
    scope = payload["scope"]
    lines = [
        "MATCHUP BREAKDOWN - RECORDED 2026 EFFICIENCY",
        (
            f"Week {game['week']} | {game['day']} {game['date']} | "
            f"{game['kickoff_et']}"
        ),
        (
            f"{game['away_team']} @ {game['home_team']} | "
            f"Pre-game window through Week "
            f"{scope['latest_included_week'] or 'N/A'}"
        ),
        f"Source: nflverse play-by-play via nflreadpy · Retrieved: "
        f"{payload['source']['retrieved_at'] or 'N/A'}",
        "Sacks are excluded from passing distributions by the recorded sack flag.",
        "",
    ]
    for view, comparison in payload["comparisons"].items():
        lines.append(view.replace("_", " ").upper())
        for side in ("offense", "defense_allowed"):
            for metric, record in comparison[side].items():
                lines.append(
                    f"{side} {metric}: "
                    f"{record['value'] if record['value'] is not None else 'N/A'} "
                    f"{record['unit']} (rank {record['rank'] or 'N/A'}, "
                    f"n={record['sample_size']})"
                )
        lines.append("")
    return lines


def _display_team_header(
    team_report: dict[str, Any],
) -> None:
    """Render a team logo, name, 2026 record, and selected opponent."""

    identity = team_report["identity"]
    logo = identity.get("team_logo_espn")
    if not isinstance(logo, str) or not logo.startswith("https://"):
        logo = identity.get("team_logo_wikipedia")
    if isinstance(logo, str) and logo.startswith("https://"):
        st.image(
            logo,
            width=72,
            alt=f"{identity['team_name']} logo",
        )
    st.markdown(
        f"**{identity['city']} {identity['nickname']}** "
        f"({identity['team_abbr']})"
    )
    st.caption(
        f"2026 record before this matchup: {team_report['record_text']} · "
        f"vs {team_report['opponent']}"
    )


def _render_rankings_page(
    header: dict[str, Any],
    team_reports: dict[str, dict[str, Any]],
) -> None:
    """Render the three side-by-side defense ranking panels."""

    st.caption(
        "Rank #1 is the toughest available defense; #32 is the softest. "
        "Ranks require a complete 32-team sample with at least "
        f"{150:,} valid attempts, targets, receptions, or plays as applicable."
    )
    legend = st.columns(4)
    legend_items = (
        ("#32 weakest · soft", _TEAM_COLORS["soft"]),
        ("#17–24 · mid", _TEAM_COLORS["mid"]),
        ("#9–16 · strong", _TEAM_COLORS["strong"]),
        ("#1 strongest · tough", _TEAM_COLORS["tough"]),
    )
    for column, (label, (background, foreground)) in zip(
        legend,
        legend_items,
    ):
        column.markdown(
            (
                "<div style='padding:0.35rem 0.5rem;border-radius:0.35rem;"
                f"background:{background};color:{foreground};font-weight:600'>"
                f"{label}</div>"
            ),
            unsafe_allow_html=True,
        )

    sections = (
        ("pass", "DEFENSE VS PASS"),
        ("rush", "DEFENSE VS RUSH"),
        ("receiving", "DEFENSE VS RECEIVING"),
    )
    for section, title in sections:
        st.subheader(title)
        away_column, home_column = st.columns(2, gap="medium")
        for column, side in ((away_column, "away"), (home_column, "home")):
            with column:
                report = team_reports[side]
                _display_team_header(report)
                section_rows = report["rankings"].loc[
                    report["rankings"]["section"] == section
                ]
                st.dataframe(
                    _metric_table(section_rows),
                    hide_index=True,
                    width="stretch",
                    height=285,
                    column_config={
                        "Metric": st.column_config.TextColumn(
                            help="Hover a metric name for its definition."
                        ),
                        "Value": st.column_config.TextColumn(
                            help=(
                                "N/A reasons and sample notes appear in "
                                "the Data note column."
                            )
                        ),
                    },
                    alt=f"{title} for {report['identity']['team_name']}",
                )


def _render_efficiency_card(
    snapshot: MatchupSnapshot,
    header: dict[str, Any],
) -> None:
    """Render the pre-game efficiency comparison and passing distributions."""

    data = snapshot.efficiency_data
    if not data:
        message = snapshot.source_errors.get(
            "play_by_play",
            "No completed 2026 regular-season games are available before "
            f"Week {header['week']}.",
        )
        st.warning(f"Recorded efficiency data is unavailable: {message}")
        return

    view_labels = {
        "away_offense_home_defense": "Away offense / home defense",
        "home_offense_away_defense": "Home offense / away defense",
    }
    selected_view = st.segmented_control(
        "Comparison view",
        list(view_labels.values()),
        default=view_labels["away_offense_home_defense"],
        key=f"matchup_efficiency_view_{header['game_id']}",
        label_visibility="collapsed",
    )
    comparison_key = next(
        (
            key for key, label in view_labels.items()
            if label == selected_view
        ),
        "away_offense_home_defense",
    )
    comparison = data["comparisons"][comparison_key]
    offense_team = comparison["offense_team"]
    defense_team = comparison["defense_team"]
    scope = data["scope"]

    st.caption(
        f"2026 regular season · completed games through Week "
        f"{scope['latest_included_week'] or 'N/A'} "
        f"({scope['completed_games']:,} games in the sample) · "
        "selected game excluded."
    )
    st.caption(
        "League ranks use the same pre-game window for all 32 teams. "
        "For offensive rates, #1 is the highest rate; for defensive allowed "
        "rates, #1 is the lowest rate. Rates are ranked only when every team "
        f"has at least {MIN_TEAM_SAMPLE:,} valid observations."
    )

    rows = []
    for definition in EFFICIENCY_METRIC_DEFINITIONS:
        metric_key = definition["key"]
        rows.append({
            "Statistic": f"{definition['label']} ({definition['unit']})",
            f"{offense_team} offense": _efficiency_value(
                comparison["offense"][metric_key],
                metric_key,
            ),
            f"{defense_team} allowed": _efficiency_value(
                comparison["defense_allowed"][metric_key],
                metric_key,
            ),
            "League average": (
                _efficiency_value(
                    data["league_averages"]["overall"][metric_key],
                    metric_key,
                )
                if definition["rankable"]
                and metric_key in data["league_averages"]["overall"]
                else "N/A"
            ),
            "Definition": definition["definition"],
        })
    with st.container(border=True):
        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            width="stretch",
            height=390,
            alt=(
                f"Recorded 2026 efficiency: {offense_team} offense "
                f"compared with {defense_team} defense"
            ),
        )
    for warning in comparison["sample_warnings"]:
        st.warning(warning)

    distribution_keys = (
        ("away_offense", "home_defense_allowed")
        if comparison_key == "away_offense_home_defense"
        else ("home_offense", "away_defense_allowed")
    )
    offense_distribution, defense_distribution = st.columns(2, gap="medium")
    with offense_distribution:
        _render_passing_distribution(
            f"{offense_team} offense · pass distribution",
            data["passing_distributions"][distribution_keys[0]],
        )
    with defense_distribution:
        _render_passing_distribution(
            f"{defense_team} defense · opponent distribution allowed",
            data["passing_distributions"][distribution_keys[1]],
        )

    with st.expander("League-average references"):
        league_table = _league_average_table(data["league_averages"])
        st.dataframe(
            league_table,
            hide_index=True,
            width="stretch",
            alt="Pooled 2026 league efficiency averages for the pre-game window",
        )
        st.caption(
            "League references pool eligible plays in the same 2026 pre-game "
            "window; they are not an average of team ranks."
        )

    with st.expander("Definitions and advanced-statistic availability"):
        st.dataframe(
            pd.DataFrame(data["definitions"]),
            hide_index=True,
            width="stretch",
            alt="Definitions and units for recorded matchup efficiency statistics",
        )
        st.caption(
            "EPA/play uses finite EPA records; success rate uses success values "
            "of 0 or 1; explosive rate uses valid-yard plays as its denominator "
            "(passes >=20 yards or runs >=10 yards); yards/play uses plays with "
            "finite yards_gained. Pass-play yards include recorded sack "
            "yardage. Missing values are unavailable, not zero."
        )
        st.dataframe(
            pd.DataFrame(data["advanced_availability"]),
            hide_index=True,
            width="stretch",
            alt="Advanced charting fields unavailable from approved 2026 sources",
        )
        st.caption(
            "The raw run_gap field identifies a run lane, not a zone/gap "
            "blocking concept. Pressure is not inferred from sacks or QB hits. "
            "FTN charting classifications remain excluded."
        )


def _render_matchup_exports(
    header: dict[str, Any],
    snapshot: MatchupSnapshot,
) -> None:
    """Offer strict JSON, flattened CSV, and image/PDF exports."""

    payload = _json_safe(build_matchup_export_payload(
        header,
        snapshot.efficiency_data,
        snapshot.retrieval_timestamps.get("play_by_play"),
    ))
    payload_json = json.dumps(payload, indent=2, allow_nan=False)
    comparison_csv = _comparison_export_csv(payload)
    image = _render_image(_matchup_png_lines(payload))
    png_bytes = _image_bytes(image, "PNG")
    pdf_buffer = BytesIO()
    image.save(pdf_buffer, format="PDF", resolution=150)

    st.subheader("Export matchup comparison")
    columns = st.columns(4)
    with columns[0]:
        st.download_button(
            "Comparison CSV",
            data=comparison_csv,
            file_name=f"{header['game_id']}_matchup_efficiency.csv",
            mime="text/csv",
            key=f"matchup_efficiency_csv_{header['game_id']}",
        )
    with columns[1]:
        st.download_button(
            "Research JSON",
            data=payload_json,
            file_name=f"{header['game_id']}_matchup_efficiency.json",
            mime="application/json",
            key=f"matchup_efficiency_json_{header['game_id']}",
        )
    with columns[2]:
        st.download_button(
            "Matchup PNG",
            data=png_bytes,
            file_name=f"{header['game_id']}_matchup_efficiency.png",
            mime="image/png",
            key=f"matchup_efficiency_png_{header['game_id']}",
        )
    with columns[3]:
        st.download_button(
            "Matchup PDF",
            data=pdf_buffer.getvalue(),
            file_name=f"{header['game_id']}_matchup_efficiency.pdf",
            mime="application/pdf",
            key=f"matchup_efficiency_pdf_{header['game_id']}",
        )
    st.caption(
        "Passing-distribution JSON stores raw attempt counts and unrounded "
        "0–1 shares. Cells with fewer than 10 attempts display as N/A in the UI."
    )


def _render_injuries(
    snapshot: MatchupSnapshot,
    report: dict[str, Any],
) -> None:
    """Render selected-week injury designations with source provenance."""

    injuries = report["personnel"]["injuries"]
    if "injuries" in snapshot.source_errors:
        st.warning(
            f"Injury report unavailable: {snapshot.source_errors['injuries']}"
        )
        return
    if injuries.empty:
        st.info(
            "No Out, Doubtful, or Questionable report rows were returned for "
            f"this 2026 Week {snapshot.game['week']} source report."
        )
        return

    columns = [
        column
        for column in (
            "full_name",
            "position",
            "report_status",
            "report_primary_injury",
            "report_secondary_injury",
            "practice_status",
        )
        if column in injuries.columns
    ]
    displayed = injuries[columns].rename(columns={
        "full_name": "Player",
        "position": "Pos",
        "report_status": "Report status",
        "report_primary_injury": "Primary injury",
        "report_secondary_injury": "Secondary injury",
        "practice_status": "Practice status",
    })
    st.dataframe(
        displayed,
        hide_index=True,
        width="stretch",
        alt=f"2026 Week {snapshot.game['week']} injury report",
    )
    st.caption(
        "Source: NFL injury reports via nflreadpy · "
        f"Retrieved: {snapshot.retrieval_timestamps.get('injuries') or 'N/A'} "
        "UTC. The provider does not expose a publication timestamp."
    )


def _render_team_personnel(
    snapshot: MatchupSnapshot,
    report: dict[str, Any],
) -> None:
    """Render one team's personnel panel and opponent QB comparison."""

    with st.container(border=True):
        _display_team_header(report)
        st.markdown("#### Pass catchers")
        pass_catchers = _pass_catcher_table(
            report["personnel"]["pass_catchers"]
        )
        if pass_catchers.empty:
            st.info("No completed 2026 pass-catcher records are available.")
        else:
            st.dataframe(
                pass_catchers,
                hide_index=True,
                width="stretch",
                column_config={
                    "Routes run %": st.column_config.TextColumn(
                        help=_UNAVAILABLE_PERSONNEL["routes_run_pct"][1]
                    ),
                    "First-read share": st.column_config.TextColumn(
                        help=_UNAVAILABLE_PERSONNEL["first_read_share"][1]
                    ),
                    "End-zone target share": st.column_config.TextColumn(
                        help=_UNAVAILABLE_PERSONNEL[
                            "end_zone_target_share"
                        ][1]
                    ),
                },
                alt=f"2026 pass catchers for {report['identity']['team_name']}",
            )
            st.caption(
                "Routes run %, first-read share, and exact end-zone target "
                "share are N/A because no approved 2026 source provides them. "
                "Target share is player targets divided by team targets."
            )

        st.markdown("#### Backfield")
        backfield = _backfield_table(report["personnel"]["backfield"])
        if backfield.empty:
            st.info("No completed 2026 RB/FB records are available.")
        else:
            st.dataframe(
                backfield,
                hide_index=True,
                width="stretch",
                alt=f"2026 backfield for {report['identity']['team_name']}",
            )
            st.caption(
                "Red zone is yardline_100 <= 20; inside-10 is "
                "yardline_100 <= 10. Carries while leading use the recorded "
                "offense score differential."
            )

        st.markdown("#### Injuries")
        _render_injuries(snapshot, report)

        st.markdown(
            f"#### QB vs {report['opponent']} defense"
        )
        qb = report["personnel"]["qb"]
        if not qb.get("player_id"):
            st.warning(
                qb.get("unavailable_reason")
                or "A 2026 starting quarterback is unavailable."
            )
        else:
            depth_note = (
                f"Depth-chart QB{qb['depth_rank']} · {qb['status']}"
            )
            st.caption(
                f"{qb['player_name']} · {depth_note} · "
                f"Injury status: {qb['injury_status']} · "
                f"2026 games in sample: {qb['games']} · "
                f"Depth chart snapshot (UTC): "
                f"{qb['depth_chart_timestamp'] or 'N/A'}"
            )
            st.dataframe(
                _qb_table(qb),
                hide_index=True,
                width="stretch",
                alt=(
                    f"2026 {qb['player_name']} profile versus "
                    f"{report['opponent']}"
                ),
            )
            if qb.get("fallback"):
                st.info(
                    "The listed QB1 was reported Out for this game week; "
                    "the next available 2026 depth-chart quarterback is shown."
                )
            if qb["games"] < MIN_PLAYER_GAMES:
                st.warning(
                    f"Small sample: fewer than {MIN_PLAYER_GAMES} completed "
                    "2026 games for this quarterback."
                )
            st.caption(
                "All displayed quarterback values are recorded 2026 pregame "
                "statistics. Opposing defense ranks use the same pregame "
                "sample window."
            )


def _json_safe(value: Any) -> Any:
    """Convert pandas/numpy values to strict JSON without NaN fallbacks."""

    if isinstance(value, Mapping):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if value is None:
        return None
    if isinstance(value, (datetime, date, pd.Timestamp)):
        return value.isoformat()
    if hasattr(value, "item"):
        try:
            return _json_safe(value.item())
        except (ValueError, TypeError):
            pass
    if pd.isna(value):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def _export_personnel_rows(
    team_reports: dict[str, dict[str, Any]],
) -> pd.DataFrame:
    """Flatten player research records for CSV, excluding unverified injuries."""

    rows: list[dict[str, Any]] = []
    for side in ("away", "home"):
        report = team_reports[side]
        team = report["identity"]["team_abbr"]
        for record_type in ("pass_catchers", "backfield"):
            for item in report["personnel"][record_type]:
                rows.append({
                    "team": team,
                    "opponent": report["opponent"],
                    "side": side,
                    "record_type": record_type,
                    **item,
                    "source": "nflverse via nflreadpy; 2026 completed games",
                })
        for item in report["personnel"]["qb"]["rows"]:
            rows.append({
                "team": team,
                "opponent": report["opponent"],
                "side": side,
                "record_type": "quarterback",
                "player": report["personnel"]["qb"]["player_name"],
                **item,
                "source": "nflverse via nflreadpy; 2026 completed games",
            })
    return pd.DataFrame(rows)


def _report_payload(
    header: dict[str, Any],
    team_reports: dict[str, dict[str, Any]],
    rank_export: pd.DataFrame,
    snapshot: MatchupSnapshot,
) -> dict[str, Any]:
    """Build the downloadable schema while respecting unverified injury terms."""

    teams: dict[str, Any] = {}
    for side, report in team_reports.items():
        rankings = report["rankings"]
        team_rows = []
        for item in rankings.to_dict("records"):
            team_rows.append({
                key: value
                for key, value in item.items()
                if key not in {"source", "lower_is_better"}
            })
        qb = report["personnel"]["qb"]
        teams[side] = {
            "team": report["identity"]["team_abbr"],
            "city": report["identity"]["city"],
            "nickname": report["identity"]["nickname"],
            "record": report["record"],
            "opponent": report["opponent"],
            "rankings": team_rows,
            "pass_catchers": report["personnel"]["pass_catchers"],
            "backfield": report["personnel"]["backfield"],
            "starting_qb": qb,
            "injury_data": {
                "source": "NFL injury reports via nflreadpy",
                "retrieved_at": snapshot.retrieval_timestamps.get("injuries"),
                "player_rows_exported": False,
                "note": (
                    "Injury report rows are displayed in the application but "
                    "omitted from downloads until dataset-specific "
                    "redistribution terms are verified."
                ),
            },
        }
    return _json_safe({
        "schema_version": "matchup-breakdown-v1",
        "game": header,
        "stats_scope": {
            "season": 2026,
            "game_type": "REG",
            "completed_games_only": True,
            "records_before_selected_week": True,
            "latest_included_week": header["latest_included_week"],
        },
        "source": "nflverse via nflreadpy and local DuckDB",
        "retrieval_timestamps": snapshot.retrieval_timestamps,
        "teams": teams,
        "rankings_export_rows": rank_export.to_dict("records"),
        "data_limitations": {
            "ftn_charting": "Excluded by default policy.",
            "unavailable_fields": [
                "pressure rate",
                "yards before/after contact",
                "routes run percentage",
                "first-read share",
                "exact end-zone target share",
                "standardized DEF vs RB/WR rating",
            ],
        },
    })


def _report_lines(
    header: dict[str, Any],
    team_reports: dict[str, dict[str, Any]],
) -> tuple[list[str], list[str]]:
    """Create concise, export-ready text for the two report pages."""

    first = [
        "MATCHUP BREAKDOWN - TEAM RANKINGS",
        (
            f"2026 Week {header['week']} | {header['day']} "
            f"{header['date']} | {header['kickoff_et']}"
        ),
        (
            f"{header['away_team']} @ {header['home_team']} | "
            f"Schedule spread field: {_display(header['spread_line'])} | "
            f"Total: {_display(header['over_under'])}"
        ),
        (
            f"Stats use completed 2026 regular-season games before Week "
            f"{header['week']}; latest included week: "
            f"{header['latest_included_week'] or 'N/A'}."
        ),
        "",
    ]
    for section, title in (
        ("pass", "DEFENSE VS PASS"),
        ("rush", "DEFENSE VS RUSH"),
        ("receiving", "DEFENSE VS RECEIVING"),
    ):
        first.append(title)
        for _, row in team_reports["away"]["rankings"].loc[
            team_reports["away"]["rankings"]["section"] == section
        ].iterrows():
            other = team_reports["home"]["rankings"].loc[
                team_reports["home"]["rankings"]["key"] == row["key"]
            ]
            home_row = other.iloc[0] if not other.empty else None
            away_rank = f"#{int(row['rank'])}" if pd.notna(row["rank"]) else "N/A"
            home_rank = (
                f"#{int(home_row['rank'])}"
                if home_row is not None and pd.notna(home_row["rank"])
                else "N/A"
            )
            first.append(
                f"{row['label']}: {header['away_team']} {away_rank} "
                f"{_display(row['value'], row['unit'], 2)} | "
                f"{header['home_team']} {home_rank} "
                f"{_display(home_row['value'], home_row['unit'], 2) if home_row is not None else 'N/A'}"
            )
        first.append("")

    second = [
        "MATCHUP BREAKDOWN - KEY PERSONNEL",
        (
            f"2026 Week {header['week']} | {header['day']} "
            f"{header['date']} | {header['kickoff_et']}"
        ),
        f"{header['away_team']} @ {header['home_team']}",
        "",
    ]
    for side in ("away", "home"):
        report = team_reports[side]
        identity = report["identity"]
        second.append(
            f"{identity['city']} {identity['nickname']} "
            f"({identity['team_abbr']}) · Record {report['record_text']}"
        )
        qb = report["personnel"]["qb"]
        second.append(
            f"QB: {qb['player_name'] or 'N/A'} · {qb['status']} · "
            f"depth chart {qb['depth_rank'] or 'N/A'}"
        )
        for record_type, title in (
            ("pass_catchers", "Pass catchers"),
            ("backfield", "Backfield"),
        ):
            second.append(title + ":")
            records = report["personnel"][record_type][:8]
            if not records:
                second.append("  N/A - no completed 2026 records.")
            for item in records:
                if record_type == "pass_catchers":
                    second.append(
                        f"  {item['name']} {item['position']}: "
                        f"{_display(item['receptions'], precision=0)} REC, "
                        f"{_display(item['yards'], precision=0)} YDS."
                    )
                else:
                    second.append(
                        f"  {item['name']} {item['position']}: "
                        f"{_display(item['carries'], precision=0)} CAR, "
                        f"{_display(item['yards'], precision=0)} YDS."
                    )
        second.append("")
    second.extend([
        "Injury player rows are omitted from this download pending source-term verification.",
        "Routes run, first-read share, and exact end-zone target share are N/A.",
    ])
    return first, second


def _render_image(lines: Sequence[str]) -> Image.Image:
    """Draw a high-contrast, printable PNG page with Pillow."""

    wrapped = [
        part
        for line in lines
        for part in textwrap.wrap(line, width=145) or [""]
    ]
    try:
        font = ImageFont.load_default(size=20)
    except TypeError:
        font = ImageFont.load_default()
    title_height = 54
    line_height = 30
    image = Image.new(
        "RGB",
        (1800, title_height + line_height * (len(wrapped) + 2)),
        "#0b1120",
    )
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1800, title_height), fill="#172033")
    y = 18
    for index, line in enumerate(wrapped):
        color = "#93c5fd" if index == 0 else "#f1f5f9"
        draw.text((40, y), line, fill=color, font=font)
        y += line_height
    return image


def _image_bytes(image: Image.Image, format_name: str) -> bytes:
    """Encode an image in a browser-downloadable format."""

    output = BytesIO()
    image.save(output, format=format_name)
    return output.getvalue()


def _export_controls(
    header: dict[str, Any],
    team_reports: dict[str, dict[str, Any]],
    rank_export: pd.DataFrame,
    snapshot: MatchupSnapshot,
) -> None:
    """Render CSV, JSON, PNG, and two-page PDF exports."""

    payload = _report_payload(
        header,
        team_reports,
        rank_export,
        snapshot,
    )
    payload_json = json.dumps(payload, indent=2, allow_nan=False)
    personnel_export = _export_personnel_rows(team_reports)
    ranking_csv = rank_export.to_csv(index=False)
    personnel_csv = personnel_export.to_csv(index=False)
    page_lines = _report_lines(header, team_reports)
    page_images = [_render_image(lines) for lines in page_lines]
    png_buffers = [
        _image_bytes(image, "PNG")
        for image in page_images
    ]
    pdf_buffer = BytesIO()
    page_images[0].save(
        pdf_buffer,
        format="PDF",
        save_all=True,
        append_images=page_images[1:],
        resolution=150,
    )

    st.subheader("Export matchup research")
    columns = st.columns(5)
    with columns[0]:
        st.download_button(
            "Rankings CSV",
            data=ranking_csv,
            file_name=f"{header['game_id']}_matchup_rankings.csv",
            mime="text/csv",
            key=f"matchup_rank_csv_{header['game_id']}",
        )
    with columns[1]:
        st.download_button(
            "Personnel CSV",
            data=personnel_csv,
            file_name=f"{header['game_id']}_matchup_personnel.csv",
            mime="text/csv",
            key=f"matchup_personnel_csv_{header['game_id']}",
        )
    with columns[2]:
        st.download_button(
            "Research JSON",
            data=payload_json,
            file_name=f"{header['game_id']}_matchup_breakdown.json",
            mime="application/json",
            key=f"matchup_json_{header['game_id']}",
        )
    with columns[3]:
        st.download_button(
            "Team Rankings PNG",
            data=png_buffers[0],
            file_name=f"{header['game_id']}_team_rankings.png",
            mime="image/png",
            key=f"matchup_rank_png_{header['game_id']}",
        )
    with columns[4]:
        st.download_button(
            "Two-page PDF",
            data=pdf_buffer.getvalue(),
            file_name=f"{header['game_id']}_matchup_breakdown.pdf",
            mime="application/pdf",
            key=f"matchup_pdf_{header['game_id']}",
        )
    st.download_button(
        "Key Personnel PNG",
        data=png_buffers[1],
        file_name=f"{header['game_id']}_key_personnel.png",
        mime="image/png",
        key=f"matchup_personnel_png_{header['game_id']}",
    )
    st.caption(
        "The two-page PDF and PNGs contain 2026 historical research. "
        "Injury player rows are shown in the app but omitted from downloads "
        "until source-specific redistribution terms are verified."
    )


def _render_print_styles() -> None:
    """Keep the page legible when printed from the browser."""

    st.markdown(
        """
        <style>
        @media print {
            [data-testid="stSidebar"], header,
            [data-testid="stDownloadButton"], button {
                display: none !important;
            }
            .stApp, [data-testid="stAppViewContainer"] {
                background: #ffffff !important;
                color: #111827 !important;
            }
            [data-testid="stDataFrame"] {
                break-inside: avoid;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_matchup_breakdown(
    game_id: str,
    season: int = 2026,
) -> None:
    """Render the recorded 2026 matchup comparison in Games."""

    if season != 2026:
        st.info(
            "Matchup Breakdown is scoped to the 2026 NFL season. "
            "Select 2026 to view this research."
        )
        return
    _render_print_styles()
    try:
        with st.spinner("Loading verified 2026 matchup data..."):
            snapshot: MatchupSnapshot = (
                NflVerseMatchupProvider().load_matchup(game_id)
            )
            rankings = snapshot.rankings
            header, team_reports, _ = _records_for_report(
                snapshot,
                rankings,
            )
    except Exception as error:
        if "completed games only" in str(error):
            st.info(str(error))
            return
        st.error(f"Matchup breakdown is unavailable: {error}")
        return

    st.markdown("## MATCHUP BREAKDOWN")
    st.markdown(
        f"**2026 · Week {header['week']} · {header['day']} · "
        f"{header['date']} · Kickoff {header['kickoff_et']}**"
    )
    st.caption(
        f"{header['away_team']} @ {header['home_team']} · "
        f"Status: {header['status']} · "
        f"Pregame records: {team_reports['away']['record_text']} "
        f"({header['away_team']}) / "
        f"{team_reports['home']['record_text']} ({header['home_team']})"
    )
    st.caption(
        f"Statistics use completed 2026 regular-season games strictly before "
        f"Week {header['week']} · Latest included week: "
        f"{header['latest_included_week'] or 'N/A'}."
    )
    st.caption(_source_caption(snapshot))
    header_away, header_home = st.columns(2, gap="medium")
    with header_away:
        _display_team_header(team_reports["away"])
    with header_home:
        _display_team_header(team_reports["home"])
    for source, error in snapshot.source_errors.items():
        st.warning(f"{source.replace('_', ' ').title()} unavailable: {error}")

    efficiency_tab, defense_tab, personnel_tab = st.tabs(
        ["Recorded efficiency", "Defense profile", "Key personnel"],
        on_change="rerun",
    )
    if efficiency_tab.open:
        with efficiency_tab:
            _render_efficiency_card(snapshot, header)

    if defense_tab.open:
        with defense_tab:
            _render_rankings_page(header, team_reports)
            with st.expander("Defensive metric definitions and rank rules"):
                st.dataframe(
                    pd.DataFrame([
                        {
                            "Statistic": item["label"],
                            "Definition": item["definition"],
                            "Source": item["source"],
                            "Rank direction": (
                                "Lower allowed value ranks tougher."
                                if item["lower_is_better"]
                                else "Higher value ranks tougher."
                            ),
                        }
                        for item in METRIC_DEFINITIONS
                    ]),
                    hide_index=True,
                    width="stretch",
                    alt="Definitions and sources for available defensive statistics",
                )
                st.caption(
                    "Ranks require a complete 32-team pre-game sample and at "
                    f"least {MIN_TEAM_SAMPLE:,} valid observations for each "
                    "team. Opponent PROE is context only, not a defensive "
                    "quality grade."
                )

    if personnel_tab.open:
        with personnel_tab:
            st.caption(
                "Personnel statistics use completed 2026 games before this "
                "matchup. Player estimates and matchup grades are not shown."
            )
            away_column, home_column = st.columns(2, gap="medium")
            with away_column:
                _render_team_personnel(snapshot, team_reports["away"])
            with home_column:
                _render_team_personnel(snapshot, team_reports["home"])

    if snapshot.efficiency_data:
        _render_matchup_exports(header, snapshot)
