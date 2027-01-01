"""Isolated, versioned contextual research datasets (retrospective only).

This is the vectorized, season-by-season counterpart of
``contextual_pregame_features``. Every definition mirrors the per-game
builder: observations come only from the target game's own season, only from
completed games that precede the game's cutoff, and windows never cross a
season boundary. Features and outcomes are written separately, nothing here
trains a model, and no value is authenticated pregame evidence.
"""

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

import contextual_extra_sources as extra
from contextual_pregame_features import (
    CUTOFF_MINUTES,
    OPTIONAL_PBP_COLUMNS,
    PBP_COLUMNS,
    ROOF_CLASSES,
    WINDOWS,
    _season_reset_elo,
)
from player_rolling_features import FEATURE_MAP, build_rolling_features
from research_pbp import load_filtered_plays
from team_identity import normalize_team

VERSION = "contextual-training-features-v2"
POSITIONS = ("QB", "RB", "WR", "TE")
ROLLING_FEATURES = tuple(FEATURE_MAP)
TARGET_COLUMNS = (
    "attempts", "completions", "passing_yards", "passing_tds",
    "passing_interceptions", "carries", "rushing_yards", "rushing_tds",
    "targets", "receptions", "receiving_yards", "receiving_tds",
)
IDENTITY_COLUMNS = (
    "season", "game_id", "player_id", "team", "opponent", "position", "week",
    "game_type", "kickoff_utc", "cutoff_utc", "prior_team_games",
    "prior_player_appearances",
)
POSITION_METRICS = (
    "passing_yards_allowed", "rushing_yards_allowed",
    "receiving_yards_allowed", "targets_allowed",
)
MATCHUP_METRICS = (
    "attempts", "completions", "passing_yards", "carries",
    "rushing_yards", "targets", "receptions", "receiving_yards",
)

# (feature id, group, windowed)
FEATURE_SPECS = (
    ("opponent_yards_allowed_per_play", "opponent_defense", True),
    ("opponent_success_allowed", "opponent_defense", True),
    ("opponent_explosive_rate", "opponent_defense", True),
    *((f"opponent_position_{metric}", "defense_against_positions", True)
      for metric in POSITION_METRICS),
    *((f"player_matchup_{metric}_per_game", "historical_matchup", True)
      for metric in MATCHUP_METRICS),
    ("opponent_epa_allowed_overall", "defensive_epa", True),
    ("opponent_epa_allowed_passing", "defensive_epa", True),
    ("opponent_epa_allowed_rushing", "defensive_epa", True),
    ("team_epa_overall", "offensive_epa", True),
    ("team_epa_passing", "offensive_epa", True),
    ("team_epa_rushing", "offensive_epa", True),
    ("team_pass_rate", "offensive_tendencies", True),
    ("team_run_rate", "offensive_tendencies", True),
    ("opponent_sack_rate", "opponent_pressure", True),
    ("opponent_qb_hit_rate", "opponent_pressure", True),
    ("player_target_share", "target_share", True),
    ("player_red_zone_pass_share", "red_zone_usage", True),
    ("player_red_zone_target_share", "red_zone_usage", True),
    ("player_red_zone_rush_share", "red_zone_usage", True),
    ("prior_offensive_snaps_mean", "expected_snaps", True),
    ("prior_offensive_snap_share_mean", "expected_playing_time", True),
    ("team_rest_days", "rest_days", False),
    ("forecast_temperature_f", "weather", False),
    ("forecast_humidity_pct", "weather", False),
    ("forecast_precipitation_mm", "weather", False),
    ("forecast_wind_mph", "wind", False),
    ("forecast_gust_mph", "wind", False),
    ("season_avg_passing_attempts", "season_average", False),
    ("season_avg_passing_yards", "season_average", False),
    ("season_avg_rushing_attempts", "season_average", False),
    ("season_avg_rushing_yards", "season_average", False),
    ("season_avg_targets", "season_average", False),
    ("season_avg_receptions", "season_average", False),
    ("season_avg_receiving_yards", "season_average", False),
    ("home_indicator", "home_field", False),
    ("away_indicator", "home_field", False),
    ("neutral_indicator", "home_field", False),
    ("team_season_reset_elo", "elo", False),
    ("opponent_season_reset_elo", "elo", False),
    ("current_projected_depth_rank", "starting_role_changes", False),
    ("depth_rank_change_since_prior_game", "starting_role_changes", False),
    ("venue_roof_class", "stadium_and_roof", False),
    *((f"ngs_{stat_type}_{metric}", "next_gen_stats", True)
      for stat_type in extra.NGS_TYPES for metric in extra.NGS_COLUMNS[stat_type]),
)


def column_name(feature_id, windowed, window):
    return f"{feature_id}__{window}" if windowed else feature_id


def feature_columns():
    columns = []
    for feature_id, _, windowed in FEATURE_SPECS:
        if windowed:
            columns.extend(column_name(feature_id, True, name) for name in WINDOWS)
        else:
            columns.append(feature_id)
    return columns + list(ROLLING_FEATURES)


def _finite(series):
    values = pd.to_numeric(series, errors="raise").astype(float)
    return values.where(np.isfinite(values))


def _identity(series):
    text = series.astype("string").str.strip()
    return text.where(text.notna() & text.ne(""))


def _ratio(numerator, denominator):
    denominator = denominator.astype(float)
    return (numerator / denominator).where(denominator > 0)


@dataclass
class SeasonSources:
    season: int
    schedule: pd.DataFrame
    population: pd.DataFrame
    player_stats: pd.DataFrame
    position_defense: pd.DataFrame
    snaps: pd.DataFrame
    plays: pd.DataFrame
    weather_forecasts: pd.DataFrame
    provenance: dict


def load_season_sources(season, database_path, plays_loader=load_filtered_plays):
    path = Path(database_path)
    with duckdb.connect(str(path), read_only=True) as con:
        tables = {
            row[0] for row in con.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'main'"
            ).fetchall()
        }
        schedule_columns = {
            row[0] for row in con.execute(
                "SELECT column_name FROM information_schema.columns WHERE table_name = 'schedules'"
            ).fetchall()
        }
        roof = "roof" if "roof" in schedule_columns else "NULL AS roof"
        schedule = con.execute(f"""
            SELECT season, game_id, game_type, week, gameday, gametime,
                   home_team, away_team, home_score, away_score, location, {roof}
            FROM schedules WHERE season = ?
        """, [season]).df()
        population = con.execute("""
            SELECT game_id, player_id, team_normalized, model_position
            FROM central_feature_context WHERE season = ?
        """, [season]).df()
        stats = con.execute(f"""
            SELECT game_id, player_id, team, {", ".join(TARGET_COLUMNS)}
            FROM player_stats WHERE season = ?
        """, [season]).df()
        position_defense = con.execute("""
            SELECT game_id, defense_team, model_position, defense_schema_version,
                   passing_yards_allowed, passing_yards_allowed_complete,
                   rushing_yards_allowed, rushing_yards_allowed_complete,
                   receiving_yards_allowed, receiving_yards_allowed_complete,
                   targets_allowed, targets_allowed_complete
            FROM defense_actual_position WHERE season = ?
        """, [season]).df()
        snaps = con.execute("""
            SELECT game_id, player_id, team_normalized, offense_snaps, offense_pct
            FROM participation_availability WHERE season = ?
        """, [season]).df()
        if {"game_weather_forecasts", "weather_forecast_manifest"} <= tables:
            weather_forecasts = con.execute("""
                SELECT
                    f.game_id, f.retrieved_at_utc, f.kickoff_utc, f.weather_data_type,
                    f.average_temperature_f, f.average_humidity_pct,
                    f.total_precipitation_mm, f.average_wind_mph, f.maximum_gust_mph,
                    m.response_sha256
                FROM game_weather_forecasts f
                JOIN weather_forecast_manifest m
                  ON f.game_id = m.game_id AND f.forecast_id = m.forecast_id
                WHERE f.season = ?
            """, [season]).df()
        else:
            weather_forecasts = pd.DataFrame(
                columns=[
                    "game_id", "retrieved_at_utc", "kickoff_utc", "weather_data_type",
                    "average_temperature_f", "average_humidity_pct",
                    "total_precipitation_mm", "average_wind_mph", "maximum_gust_mph",
                    "response_sha256",
                ]
            )
        manifest = con.execute("""
            SELECT source_file_sha256, source_version, retrieved_at_utc
            FROM prediction_pbp_archive_manifest WHERE season = ?
            ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC LIMIT 1
        """, [season]).fetchall()
    if len(manifest) != 1:
        raise ValueError(f"No versioned {season} play-by-play archive")
    archive = plays_loader(season, columns=PBP_COLUMNS, database_path=path)
    digest, source_version, retrieved = manifest[0]
    if (
        archive.source.data_version != str(digest)[:12]
        or archive.source.source_version != str(source_version)
        or archive.source.retrieved_at_utc != str(retrieved)
    ):
        raise ValueError("Play-by-play archive version changed during construction")
    return SeasonSources(
        season=season, schedule=schedule, population=population,
        player_stats=stats, position_defense=position_defense, snaps=snaps,
        plays=archive.plays.copy(), weather_forecasts=weather_forecasts,
        provenance={
            "play_by_play_sha256": str(digest),
            "play_by_play_source_version": str(source_version),
            "play_by_play_retrieved_at_utc": str(retrieved),
            "play_by_play_filter_version": archive.source.filter_version,
            "supplement_data_version": getattr(archive, "supplement_data_version", None),
        },
    )


def _prepare_schedule(schedule, season):
    frame = schedule.copy()
    if frame["game_id"].isna().any() or frame["game_id"].duplicated().any():
        raise ValueError("Missing or duplicate schedule game identifiers")
    if not frame["season"].eq(season).all():
        raise ValueError("Cross-season schedule data")
    frame["kickoff_utc"] = pd.to_datetime(
        frame["gameday"].astype(str) + " " + frame["gametime"].astype(str),
        errors="raise",
    ).dt.tz_localize(
        "America/New_York", ambiguous="raise", nonexistent="raise",
    ).dt.tz_convert("UTC")
    frame["home_id"] = frame["home_team"].map(normalize_team)
    frame["away_id"] = frame["away_team"].map(normalize_team)
    if (
        frame["home_id"].isna().any() or frame["away_id"].isna().any()
        or frame["home_id"].eq(frame["away_id"]).any()
    ):
        raise ValueError("Invalid schedule team identities")
    return frame[frame["home_score"].notna() & frame["away_score"].notna()].copy()


def _team_spine(completed):
    sides = []
    for team, opponent, is_home in (
        ("home_id", "away_id", True), ("away_id", "home_id", False),
    ):
        side = completed[
            ["game_id", "kickoff_utc", "week", "gameday", "location", "game_type"]
        ].copy()
        side["team"] = completed[team].to_numpy()
        side["opponent"] = completed[opponent].to_numpy()
        side["is_home"] = is_home
        sides.append(side)
    spine = pd.concat(sides, ignore_index=True).sort_values(
        ["team", "kickoff_utc", "game_id"]
    ).reset_index(drop=True)
    spine["idx"] = spine.groupby("team").cumcount()
    return spine


def _window_sums(frame, keys, columns):
    """Pre-game sums over each window; NaN when no earlier observation exists."""
    shifted = frame.groupby(keys, sort=False)[columns].shift(1)
    grouper = [frame[key] for key in keys]
    sums = {}
    for name, size in WINDOWS.items():
        grouped = shifted.groupby(grouper, sort=False)
        rolled = (
            grouped.expanding(min_periods=1).sum() if size is None
            else grouped.rolling(size, min_periods=1).sum()
        )
        sums[name] = rolled.reset_index(
            level=list(range(len(keys))), drop=True
        ).reindex(frame.index)
    return sums


def _play_tables(sources, completed):
    plays = sources.plays
    season = sources.season
    missing = set(PBP_COLUMNS) - OPTIONAL_PBP_COLUMNS - set(plays.columns)
    if missing:
        raise ValueError(f"Missing play columns: {sorted(missing)}")
    if plays["season"].isna().any() or not plays["season"].eq(season).all():
        raise ValueError("Cross-season play-by-play data")
    if plays.duplicated(["game_id", "play_id"]).any():
        raise ValueError("Duplicate play identifiers")
    plays = plays.copy()
    for column in OPTIONAL_PBP_COLUMNS:
        if column not in plays:
            plays[column] = pd.NA
    plays = plays.merge(
        completed[["game_id", "home_id", "away_id"]],
        on="game_id", how="inner", validate="many_to_one",
    )
    plays["offense_id"] = plays["posteam"].map(normalize_team)
    plays["defense_id"] = plays["defteam"].map(normalize_team)
    valid = (
        ((plays["offense_id"] == plays["home_id"]) & (plays["defense_id"] == plays["away_id"]))
        | ((plays["offense_id"] == plays["away_id"]) & (plays["defense_id"] == plays["home_id"]))
    )
    if not valid.all():
        raise ValueError("Play and schedule team identities disagree")

    epa = _finite(plays["epa"])
    yards = _finite(plays["yards_gained"])
    success = _finite(plays["success"])
    play_type = plays["play_type"]
    is_pass = play_type.eq("pass")
    is_run = play_type.eq("run")
    dropback = (
        _finite(plays["qb_dropback"]).eq(1)
        | _finite(plays["pass_attempt"]).eq(1)
        | _finite(plays["sack"]).eq(1)
    )
    sack = _finite(plays["sack"]).where(dropback)
    hit = _finite(plays["qb_hit"]).where(dropback)

    def value_and_count(prefix, values):
        return {
            f"{prefix}_v": values.fillna(0.0),
            f"{prefix}_n": values.notna().astype(float),
        }

    offense = pd.DataFrame({
        "game_id": plays["game_id"], "team": plays["offense_id"],
        **value_and_count("off_epa", epa),
        **value_and_count("off_epa_pass", epa.where(is_pass)),
        **value_and_count("off_epa_run", epa.where(is_run)),
        "off_pt_n": play_type.notna().astype(float),
        "off_pass_n": is_pass.astype(float),
        "off_run_n": is_run.astype(float),
    }).groupby(["game_id", "team"]).sum()
    defense = pd.DataFrame({
        "game_id": plays["game_id"], "team": plays["defense_id"],
        **value_and_count("def_yards", yards),
        **value_and_count("def_success", success),
        "def_explosive_v": (yards.ge(20) & yards.notna()).astype(float),
        **value_and_count("def_epa", epa),
        **value_and_count("def_epa_pass", epa.where(is_pass)),
        **value_and_count("def_epa_run", epa.where(is_run)),
        **value_and_count("def_sack", sack),
        **value_and_count("def_hit", hit),
    }).groupby(["game_id", "team"]).sum()

    passes = plays["pass_attempt"].eq(1)
    runs = is_run
    yardline = pd.to_numeric(plays["yardline_100"], errors="raise")
    red_zone = yardline.between(1, 20)
    receiver = _identity(plays["receiver_player_id"])
    passer = _identity(plays["passer_player_id"])
    rusher = _identity(plays["rusher_player_id"])
    kinds = {
        "tgt": (passes, receiver),
        "rzp": (passes & red_zone, passer),
        "rzt": (passes & red_zone, receiver),
        "rzr": (runs & red_zone, rusher),
    }
    denominators = {}
    numerators = {}
    for kind, (mask, identity) in kinds.items():
        known = mask & identity.notna()
        keyed = pd.DataFrame({
            "game_id": plays.loc[known, "game_id"],
            "team": plays.loc[known, "offense_id"],
            "player_id": identity[known].astype(str),
        })
        denominators[f"{kind}_den"] = keyed.groupby(["game_id", "team"]).size()
        numerators[f"{kind}_num"] = keyed.groupby(
            ["game_id", "team", "player_id"]
        ).size()
    return (
        offense, defense,
        pd.DataFrame(denominators).fillna(0.0),
        pd.DataFrame(numerators).fillna(0.0),
    )


def _team_features(spine, offense, defense):
    keyed = spine.set_index(["game_id", "team"])
    table = keyed.join(offense, how="left").join(defense, how="left").fillna({
        column: 0.0 for column in list(offense.columns) + list(defense.columns)
    }).reset_index()
    table = table.sort_values(["team", "kickoff_utc", "game_id"]).reset_index(drop=True)
    columns = list(offense.columns) + list(defense.columns)
    sums = _window_sums(table, ["team"], columns)
    features = {}
    for window, s in sums.items():
        features[window] = pd.DataFrame({
            "game_id": table["game_id"], "team": table["team"],
            "team_epa_overall": _ratio(s["off_epa_v"], s["off_epa_n"]),
            "team_epa_passing": _ratio(s["off_epa_pass_v"], s["off_epa_pass_n"]),
            "team_epa_rushing": _ratio(s["off_epa_run_v"], s["off_epa_run_n"]),
            "team_pass_rate": _ratio(s["off_pass_n"], s["off_pt_n"]),
            "team_run_rate": _ratio(s["off_run_n"], s["off_pt_n"]),
            "opponent_yards_allowed_per_play": _ratio(s["def_yards_v"], s["def_yards_n"]),
            "opponent_success_allowed": _ratio(s["def_success_v"], s["def_success_n"]),
            "opponent_explosive_rate": _ratio(s["def_explosive_v"], s["def_yards_n"]),
            "opponent_epa_allowed_overall": _ratio(s["def_epa_v"], s["def_epa_n"]),
            "opponent_epa_allowed_passing": _ratio(s["def_epa_pass_v"], s["def_epa_pass_n"]),
            "opponent_epa_allowed_rushing": _ratio(s["def_epa_run_v"], s["def_epa_run_n"]),
            "opponent_sack_rate": _ratio(s["def_sack_v"], s["def_sack_n"]),
            "opponent_qb_hit_rate": _ratio(s["def_hit_v"], s["def_hit_n"]),
        })
    return features


def _position_defense_features(spine, sources):
    frame = sources.position_defense.copy()
    frame["team"] = frame["defense_team"].map(normalize_team)
    if frame.duplicated(["game_id", "team", "model_position"]).any():
        raise ValueError("Missing or duplicate position-defense game identifiers")
    results = {}
    for position in POSITIONS:
        rows = frame[frame["model_position"].eq(position)]
        parts = {}
        for metric in POSITION_METRICS:
            values = _finite(rows[metric])
            complete = rows[f"{metric}_complete"].eq(True).fillna(False).astype(bool)
            ok = complete & values.notna()
            parts[f"{metric}_v"] = values.where(ok, 0.0)
            parts[f"{metric}_n"] = ok.astype(float)
        versions = rows.loc[
            pd.concat([parts[f"{m}_n"] for m in POSITION_METRICS], axis=1).gt(0).any(axis=1),
            "defense_schema_version",
        ]
        text = versions.astype("string").str.strip()
        if len(versions) and (text.isna().any() or text.eq("").any() or text.nunique() != 1):
            raise ValueError("Position-defense source version is missing or inconsistent")
        keyed = pd.concat([rows[["game_id", "team"]], pd.DataFrame(parts)], axis=1)
        keyed = keyed.set_index(["game_id", "team"])
        table = spine.set_index(["game_id", "team"]).join(keyed, how="left").fillna(
            {column: 0.0 for column in keyed.columns}
        ).reset_index()
        table = table.sort_values(["team", "kickoff_utc", "game_id"]).reset_index(drop=True)
        sums = _window_sums(table, ["team"], list(keyed.columns))
        results[position] = {
            window: pd.DataFrame({
                "game_id": table["game_id"], "team": table["team"],
                **{
                    f"opponent_position_{metric}": _ratio(s[f"{metric}_v"], s[f"{metric}_n"])
                    for metric in POSITION_METRICS
                },
            })
            for window, s in sums.items()
        }
    return results


def _appearances(sources, spine, denominators, numerators):
    stats = sources.player_stats.copy()
    if stats["game_id"].isna().any() or stats["player_id"].isna().any():
        raise ValueError("Missing player-game identifiers")
    if stats.duplicated(["game_id", "player_id"]).any():
        raise ValueError("Missing or duplicate player-game identifiers")
    stats["team"] = stats["team"].map(normalize_team)
    app = stats.merge(
        spine[["game_id", "team", "kickoff_utc", "opponent", "idx"]],
        on=["game_id", "team"], how="inner", validate="many_to_one",
    )
    app = app.merge(
        denominators.reset_index(), on=["game_id", "team"], how="left",
    )
    numerator_wide = numerators.reset_index()
    app = app.merge(
        numerator_wide, on=["game_id", "team", "player_id"], how="left",
    )
    for column in (*denominators.columns, *numerators.columns):
        app[column] = app[column].fillna(0.0)

    snaps = sources.snaps.copy()
    snaps["team"] = snaps["team_normalized"].map(normalize_team)
    if snaps.duplicated(["game_id", "player_id", "team"]).any():
        raise ValueError("Missing or duplicate snap observation identifiers")
    snaps["snap_v"] = _finite(snaps["offense_snaps"])
    snaps["pct_v"] = _finite(snaps["offense_pct"])
    snaps.loc[snaps["snap_v"].lt(0), "snap_v"] = np.nan
    snaps.loc[snaps["pct_v"].lt(0) | snaps["pct_v"].gt(1), "pct_v"] = np.nan
    app = app.merge(
        snaps[["game_id", "player_id", "team", "snap_v", "pct_v"]],
        on=["game_id", "player_id", "team"], how="left",
    )
    app["snap_n"] = app["snap_v"].notna().astype(float)
    app["pct_n"] = app["pct_v"].notna().astype(float)
    app["snap_v"] = app["snap_v"].fillna(0.0)
    app["pct_v"] = app["pct_v"].fillna(0.0)
    for metric in MATCHUP_METRICS:
        values = _finite(app[metric])
        app[f"{metric}_n"] = values.notna().astype(float)
        app[f"{metric}_v"] = values.fillna(0.0)
    app = app.sort_values(
        ["player_id", "team", "kickoff_utc", "game_id"]
    ).reset_index(drop=True)
    app["aidx"] = app.groupby(["player_id", "team"]).cumcount()
    return app


def _player_features(app):
    components = [
        "tgt_num", "tgt_den", "rzp_num", "rzp_den", "rzt_num", "rzt_den",
        "rzr_num", "rzr_den", "snap_v", "snap_n", "pct_v", "pct_n",
    ]
    sums = _window_sums(app, ["player_id", "team"], components)
    features = {}
    for window, s in sums.items():
        features[window] = pd.DataFrame({
            "game_id": app["game_id"], "player_id": app["player_id"], "team": app["team"],
            "player_target_share": _ratio(s["tgt_num"], s["tgt_den"]),
            "player_red_zone_pass_share": _ratio(s["rzp_num"], s["rzp_den"]),
            "player_red_zone_target_share": _ratio(s["rzt_num"], s["rzt_den"]),
            "player_red_zone_rush_share": _ratio(s["rzr_num"], s["rzr_den"]),
            "prior_offensive_snaps_mean": _ratio(s["snap_v"], s["snap_n"]),
            "prior_offensive_snap_share_mean": _ratio(s["pct_v"], s["pct_n"]),
        })
    return features


def _matchup_features(app):
    keep = ["player_id", "team", "game_id", "opponent", "aidx"]
    value_columns = [f"{m}_{kind}" for m in MATCHUP_METRICS for kind in ("v", "n")]
    prior = app[["player_id", "team", "opponent", "aidx", *value_columns]].rename(
        columns={"aidx": "aidx_a", **{c: f"{c}_a" for c in value_columns}}
    )
    pairs = app[keep].merge(prior, on=["player_id", "team", "opponent"])
    pairs = pairs[pairs["aidx_a"] < pairs["aidx"]].copy()
    pairs["lag"] = pairs["aidx"] - pairs["aidx_a"]
    features = {}
    for window, size in WINDOWS.items():
        selected = pairs if size is None else pairs[pairs["lag"] <= size]
        grouped = selected.groupby(["game_id", "player_id", "team"])[
            [f"{c}_a" for c in value_columns]
        ].sum()
        frame = pd.DataFrame(index=grouped.index)
        for metric in MATCHUP_METRICS:
            frame[f"player_matchup_{metric}_per_game"] = _ratio(
                grouped[f"{metric}_v_a"], grouped[f"{metric}_n_a"]
            )
        features[window] = frame.reset_index()
    return features


def _elo_features(completed, spine, season):
    rows = []
    for game in completed.itertuples(index=False):
        game_series = pd.Series(game._asdict())
        cutoff = game.kickoff_utc - pd.Timedelta(minutes=CUTOFF_MINUTES)
        prior = completed[
            completed["game_id"].ne(game.game_id) & completed["kickoff_utc"].lt(cutoff)
        ]
        ratings, _, _ = _season_reset_elo(
            prior, game_series, (game.home_id, game.away_id), season,
        )
        for team in (game.home_id, game.away_id):
            rows.append({
                "game_id": game.game_id, "team": team, "elo": ratings.get(team, np.nan),
            })
    return pd.DataFrame(rows)


def _ngs_window_features(base, frames):
    """Mean of the last k earlier NGS rows (all windows), per type and metric."""
    values = {}
    keys = base[["player_id", "week", "position"]].copy()
    keys["_order"] = np.arange(len(keys))
    keys["earlier_week"] = keys["week"] - 1
    for stat_type in extra.NGS_TYPES:
        rows = frames[stat_type].sort_values(["player_gsis_id", "week"]).reset_index(drop=True)
        applicable = keys["position"].map(
            lambda position: stat_type in extra.NGS_TYPES_BY_POSITION[position]
        ).to_numpy()
        for metric in extra.NGS_COLUMNS[stat_type]:
            for window, size in WINDOWS.items():
                grouped = rows.groupby("player_gsis_id", sort=False)[metric]
                rolled = (
                    grouped.expanding(min_periods=1).mean() if size is None
                    else grouped.rolling(size, min_periods=1).mean()
                ).reset_index(level=0, drop=True).reindex(rows.index)
                table = pd.DataFrame({
                    "player_gsis_id": rows["player_gsis_id"].astype(str),
                    "week": rows["week"].astype(np.int64), "value": rolled.to_numpy(),
                })
                left = keys[["player_id", "earlier_week", "_order"]].rename(
                    columns={"player_id": "player_gsis_id"}).copy()
                left["player_gsis_id"] = left["player_gsis_id"].astype(str)
                left["earlier_week"] = left["earlier_week"].astype(np.int64)
                merged = pd.merge_asof(
                    left.sort_values("earlier_week"), table.sort_values("week"),
                    left_on="earlier_week", right_on="week", by="player_gsis_id",
                    direction="backward",
                ).sort_values("_order")
                column = dataset_column(f"ngs_{stat_type}_{metric}", window)
                result = merged["value"].to_numpy(dtype=float).copy()
                result[~applicable] = np.nan
                values[column] = result
    return values


def dataset_column(feature_id, window):
    return column_name(feature_id, True, window)


def build_season_dataset(season, database_path, plays_loader=load_filtered_plays, extra_sources=None):
    """Return (features, targets, diagnostics) for completed games of ``season``."""
    if type(season) is not int or season < 2016:
        raise ValueError("Valid season required")
    if extra_sources is None:
        extra_sources = {}
        if season == 2026:
            extra_sources["ngs"] = extra.load_ngs(season)
            extra_sources["depth"] = extra.load_depth_history(season)
    sources = load_season_sources(season, database_path, plays_loader)
    completed = _prepare_schedule(sources.schedule, season)
    spine = _team_spine(completed)
    offense, defense, denominators, numerators = _play_tables(sources, completed)
    team_windows = _team_features(spine, offense, defense)
    position_windows = _position_defense_features(spine, sources)
    app = _appearances(sources, spine, denominators, numerators)
    player_windows = _player_features(app)
    matchup_windows = _matchup_features(app)
    elo = _elo_features(completed, spine, season)

    population = sources.population.copy()
    if population.duplicated(["game_id", "player_id"]).any():
        raise ValueError("Duplicate population records")
    if not population["model_position"].isin(POSITIONS).all():
        raise ValueError("Unsupported population position")
    population["team"] = population["team_normalized"].map(normalize_team)
    population_rows = len(population)
    population = population.merge(
        spine[["game_id", "team", "kickoff_utc", "opponent", "idx", "week",
               "game_type", "gameday", "location", "is_home"]],
        on=["game_id", "team"], how="inner", validate="many_to_one",
    )
    rows_outside_completed_games = population_rows - len(population)
    population = population.merge(
        app[["game_id", "player_id", "team", "aidx"]],
        on=["game_id", "player_id", "team"], how="inner", validate="one_to_one",
    )
    rows_without_appearance = population_rows - rows_outside_completed_games - len(population)
    base = population.rename(columns={
        "model_position": "position", "idx": "prior_team_games",
        "aidx": "prior_player_appearances",
    })
    base["season"] = season
    base["cutoff_utc"] = base["kickoff_utc"] - pd.Timedelta(minutes=CUTOFF_MINUTES)
    base = base.sort_values(["game_id", "team", "player_id"]).reset_index(drop=True)

    out = {name: base[name] for name in IDENTITY_COLUMNS}
    keys = base[["game_id", "player_id", "team", "opponent", "position"]]

    def pick(frame, left_keys, right_keys, column):
        right = frame[right_keys + [column]]
        merged = keys.merge(
            right, how="left", left_on=left_keys, right_on=right_keys,
        )
        if len(merged) != len(keys):
            raise ValueError("Feature join changed the row count")
        return merged[column].to_numpy()

    for window in WINDOWS:
        team_frame = team_windows[window]
        for column in (
            "team_epa_overall", "team_epa_passing", "team_epa_rushing",
            "team_pass_rate", "team_run_rate",
        ):
            out[f"{column}__{window}"] = pick(
                team_frame, ["game_id", "team"], ["game_id", "team"], column)
        for column in (
            "opponent_yards_allowed_per_play", "opponent_success_allowed",
            "opponent_explosive_rate", "opponent_epa_allowed_overall",
            "opponent_epa_allowed_passing", "opponent_epa_allowed_rushing",
            "opponent_sack_rate", "opponent_qb_hit_rate",
        ):
            out[f"{column}__{window}"] = pick(
                team_frame, ["game_id", "opponent"], ["game_id", "team"], column)
        for metric in POSITION_METRICS:
            column = f"opponent_position_{metric}"
            values = np.full(len(base), np.nan)
            for position in POSITIONS:
                mask = base["position"].eq(position).to_numpy()
                if mask.any():
                    frame = position_windows[position][window]
                    merged = keys[mask].merge(
                        frame[["game_id", "team", column]], how="left",
                        left_on=["game_id", "opponent"], right_on=["game_id", "team"],
                        suffixes=("", "_defense"),
                    )
                    values[mask] = merged[column].to_numpy()
            out[f"{column}__{window}"] = values
        player_frame = player_windows[window]
        for column in (
            "player_target_share", "player_red_zone_pass_share",
            "player_red_zone_target_share", "player_red_zone_rush_share",
            "prior_offensive_snaps_mean", "prior_offensive_snap_share_mean",
        ):
            out[f"{column}__{window}"] = pick(
                player_frame, ["game_id", "player_id", "team"],
                ["game_id", "player_id", "team"], column)
        matchup_frame = matchup_windows[window]
        for metric in MATCHUP_METRICS:
            column = f"player_matchup_{metric}_per_game"
            merged = keys.merge(
                matchup_frame[["game_id", "player_id", "team", column]], how="left",
                on=["game_id", "player_id", "team"],
            )
            out[f"{column}__{window}"] = merged[column].to_numpy()

    gameday = pd.to_datetime(spine["gameday"])
    spine_rest = spine.assign(rest=(gameday - gameday.groupby(spine["team"]).shift(1)).dt.days)
    out["team_rest_days"] = pick(
        spine_rest, ["game_id", "team"], ["game_id", "team"], "rest")
    forecast_values = pd.DataFrame(
        index=base["game_id"].drop_duplicates().sort_values().to_list()
    )
    forecast_values.index.name = "game_id"
    for column in (
        "average_temperature_f",
        "average_humidity_pct",
        "total_precipitation_mm",
        "average_wind_mph",
        "maximum_gust_mph",
    ):
        forecast_values[column] = np.nan
    weather = sources.weather_forecasts.copy()
    if not weather.empty:
        weather["retrieved_at_utc"] = pd.to_datetime(weather["retrieved_at_utc"], utc=True, errors="coerce")
        weather["kickoff_utc"] = pd.to_datetime(weather["kickoff_utc"], utc=True, errors="coerce")
        expected_kickoff = completed.set_index("game_id")["kickoff_utc"]
        expected_cutoff = expected_kickoff - pd.Timedelta(minutes=CUTOFF_MINUTES)
        weather = weather[
            weather["weather_data_type"].eq("live_forecast")
            & weather["retrieved_at_utc"].notna()
            & weather["kickoff_utc"].notna()
            & weather["game_id"].isin(expected_kickoff.index)
        ].copy()
        weather["expected_kickoff_utc"] = weather["game_id"].map(expected_kickoff)
        weather["expected_cutoff_utc"] = weather["game_id"].map(expected_cutoff)
        weather = weather[
            weather["kickoff_utc"].eq(weather["expected_kickoff_utc"])
            & weather["retrieved_at_utc"].le(weather["expected_cutoff_utc"])
        ].copy()
        if not weather.empty:
            weather = weather.sort_values(["game_id", "retrieved_at_utc"])
            forecast_values = weather.groupby("game_id", as_index=True).tail(1).set_index("game_id")
    out["forecast_temperature_f"] = pd.to_numeric(
        base["game_id"].map(forecast_values["average_temperature_f"]), errors="coerce",
    ).to_numpy(dtype=float)
    humidity = pd.to_numeric(
        base["game_id"].map(forecast_values["average_humidity_pct"]), errors="coerce",
    )
    humidity = humidity.where(humidity.ge(0) & humidity.le(100))
    out["forecast_humidity_pct"] = humidity.to_numpy(dtype=float)
    for source_column, output_column in (
        ("total_precipitation_mm", "forecast_precipitation_mm"),
        ("average_wind_mph", "forecast_wind_mph"),
        ("maximum_gust_mph", "forecast_gust_mph"),
    ):
        values = pd.to_numeric(base["game_id"].map(forecast_values[source_column]), errors="coerce")
        out[output_column] = values.where(values.ge(0)).to_numpy(dtype=float)
    season_average_source = (
        sources.player_stats.merge(
            completed[["game_id", "kickoff_utc"]],
            on="game_id", how="inner", validate="many_to_one",
        )
        .sort_values(["player_id", "kickoff_utc", "game_id"])
        .reset_index(drop=True)
    )
    season_average_map = (
        ("attempts", "season_avg_passing_attempts"),
        ("passing_yards", "season_avg_passing_yards"),
        ("carries", "season_avg_rushing_attempts"),
        ("rushing_yards", "season_avg_rushing_yards"),
        ("targets", "season_avg_targets"),
        ("receptions", "season_avg_receptions"),
        ("receiving_yards", "season_avg_receiving_yards"),
    )
    for metric, feature_column in season_average_map:
        season_average_source[metric] = pd.to_numeric(
            season_average_source[metric], errors="coerce"
        ).astype(float)
        season_average_source[feature_column] = season_average_source.groupby("player_id")[
            metric
        ].transform(lambda column: column.shift(1).expanding(min_periods=1).mean())
        out[feature_column] = keys.merge(
            season_average_source[["game_id", "player_id", feature_column]],
            how="left", on=["game_id", "player_id"],
        )[feature_column].to_numpy(dtype=float)
    location = base["location"]
    known = location.isin(["Home", "Neutral"])
    home = (location.eq("Home") & base["is_home"]).where(known)
    away = (location.eq("Home") & ~base["is_home"]).where(known)
    neutral = location.eq("Neutral").where(known)
    out["home_indicator"] = home.astype(float)
    out["away_indicator"] = away.astype(float)
    out["neutral_indicator"] = neutral.astype(float)
    out["team_season_reset_elo"] = pick(
        elo, ["game_id", "team"], ["game_id", "team"], "elo")
    out["opponent_season_reset_elo"] = pick(
        elo, ["game_id", "opponent"], ["game_id", "team"], "elo")

    rank = np.full(len(base), np.nan)
    if "depth" in extra_sources:
        rank = extra.depth_rank_batch(base, extra_sources["depth"][0]).astype(float)
    ordered = pd.DataFrame({
        "player_id": base["player_id"], "team": base["team"],
        "kickoff_utc": base["kickoff_utc"], "game_id": base["game_id"], "rank": rank,
    }).sort_values(["player_id", "team", "kickoff_utc", "game_id"])
    previous = ordered.groupby(["player_id", "team"])["rank"].shift(1).reindex(base.index)
    out["current_projected_depth_rank"] = rank
    out["depth_rank_change_since_prior_game"] = rank - previous.to_numpy()
    roof = completed.set_index("game_id")["roof"]
    out["venue_roof_class"] = base["game_id"].map(roof).map(
        lambda value: ROOF_CLASSES.get(str(value).strip().lower(), np.nan)
        if pd.notna(value) else np.nan
    ).to_numpy(dtype=float)
    if "ngs" in extra_sources:
        out.update(_ngs_window_features(base, extra_sources["ngs"][0]))
    else:
        for stat_type in extra.NGS_TYPES:
            for metric in extra.NGS_COLUMNS[stat_type]:
                for window in WINDOWS:
                    out[dataset_column(f"ngs_{stat_type}_{metric}", window)] = np.full(len(base), np.nan)

    rolling_source = sources.player_stats.merge(
        completed[["game_id", "kickoff_utc"]], on="game_id", how="inner",
        validate="many_to_one",
    ).assign(season=season).rename(columns={"kickoff_utc": "reference_kickoff_utc"})
    rolling = build_rolling_features(rolling_source)[
        ["game_id", "player_id", *ROLLING_FEATURES]
    ]
    merged = keys.merge(rolling, how="left", on=["game_id", "player_id"])
    for column in ROLLING_FEATURES:
        out[column] = merged[column].to_numpy()

    features = pd.DataFrame(out)
    features = features[list(IDENTITY_COLUMNS) + [
        c for c in feature_columns()
    ]]
    targets = base[["season", "game_id", "player_id", "team", "position"]].merge(
        sources.player_stats.assign(team=sources.player_stats["team"].map(normalize_team))[
            ["game_id", "player_id", "team", *TARGET_COLUMNS]
        ],
        how="left", on=["game_id", "player_id", "team"], validate="one_to_one",
    )
    diagnostics = {
        "season": season,
        "rows": int(len(features)),
        "games": int(features["game_id"].nunique()),
        "population_rows": int(population_rows),
        "rows_outside_completed_games": int(rows_outside_completed_games),
        "rows_without_team_appearance": int(rows_without_appearance),
        "provenance": {
            **sources.provenance,
            "extra_sources": {name: value[1] for name, value in extra_sources.items()},
        },
    }
    return features, targets, diagnostics


def _sha256(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_research_dataset(
    output_root, database_path, seasons, plays_loader=load_filtered_plays,
    extra_sources_for=None,
):
    """Write an isolated, versioned dataset; never modifies the source database."""
    database_path = Path(database_path)
    before = _sha256(database_path)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    directory = Path(output_root) / f"{VERSION}_{stamp}"
    directory.mkdir(parents=True, exist_ok=False)
    features, targets, diagnostics = [], [], []
    for season in seasons:
        season_features, season_targets, season_diagnostics = build_season_dataset(
            int(season), database_path, plays_loader,
            extra_sources_for(int(season)) if extra_sources_for else None,
        )
        features.append(season_features)
        targets.append(season_targets)
        diagnostics.append(season_diagnostics)
    features = pd.concat(features, ignore_index=True)
    targets = pd.concat(targets, ignore_index=True)
    files = {}
    for position in POSITIONS:
        for kind, frame in (("features", features), ("targets", targets)):
            subset = frame[frame["position"].eq(position)].reset_index(drop=True)
            path = directory / f"{kind}_{position.lower()}.parquet"
            subset.to_parquet(path, index=False)
            files[path.name] = {"rows": int(len(subset)), "sha256": _sha256(path)}
    report = {
        "dataset_version": VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seasons": [int(s) for s in seasons],
        "rows": int(len(features)),
        "feature_columns": len(feature_columns()),
        "files": files,
        "season_diagnostics": diagnostics,
        "source_database": str(database_path),
        "source_database_sha256_before": before,
        "source_database_sha256_after": _sha256(database_path),
        "research_only": True,
        "authenticated_pregame_evidence": False,
        "chronological_training_approved": False,
        "model_training_performed": False,
    }
    if report["source_database_sha256_before"] != report["source_database_sha256_after"]:
        raise RuntimeError("Source database changed during dataset construction")
    (directory / "dataset_report.json").write_text(
        json.dumps(report, indent=2, default=str), encoding="utf-8",
    )
    return directory, report
