"""Reproducible calculations for the historical NFL matchup breakdown."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

import pandas as pd
import polars as pl

from efficiency_stats import (
    get_historical_team_statistics,
    get_league_averages,
)
from team_aliases import normalize_team

NFL_TEAM_ABBREVIATIONS: tuple[str, ...] = (
    "ARI", "ATL", "BAL", "BUF", "CAR", "CHI", "CIN", "CLE",
    "DAL", "DEN", "DET", "GB", "HOU", "IND", "JAX", "KC",
    "LA", "LAC", "LV", "MIA", "MIN", "NE", "NO", "NYG",
    "NYJ", "PHI", "PIT", "SEA", "SF", "TB", "TEN", "WAS",
)

MIN_TEAM_SAMPLE = 150
MIN_PLAYER_GAMES = 2
MIN_PASSING_CELL_ATTEMPTS = 10

EFFICIENCY_METRIC_DEFINITIONS: tuple[dict[str, Any], ...] = (
    {
        "key": "total_plays",
        "label": "Total plays",
        "unit": "plays",
        "value_column": "total_plays",
        "numerator_column": None,
        "denominator_column": None,
        "sample_column": "total_plays",
        "definition": (
            "Eligible pass and run plays in completed 2026 regular-season "
            "games before the selected game's week."
        ),
        "rankable": False,
    },
    {
        "key": "passing_plays",
        "label": "Passing plays",
        "unit": "plays",
        "value_column": "passing_plays",
        "numerator_column": None,
        "denominator_column": None,
        "sample_column": "passing_plays",
        "definition": (
            "Eligible plays with play_type=pass; recorded sacks remain "
            "pass plays in the efficiency sample."
        ),
        "rankable": False,
    },
    {
        "key": "rushing_plays",
        "label": "Rushing plays",
        "unit": "plays",
        "value_column": "rushing_plays",
        "numerator_column": None,
        "denominator_column": None,
        "sample_column": "rushing_plays",
        "definition": "Eligible plays with play_type=run.",
        "rankable": False,
    },
    {
        "key": "epa_per_play",
        "label": "EPA per play",
        "unit": "EPA/play",
        "value_column": "epa_per_play",
        "numerator_column": "total_epa",
        "denominator_column": "epa_plays",
        "sample_column": "epa_plays",
        "definition": "Sum of finite EPA divided by plays with finite EPA.",
        "rankable": True,
    },
    {
        "key": "success_rate",
        "label": "Success rate",
        "unit": "%",
        "value_column": "success_rate",
        "numerator_column": "successful_plays",
        "denominator_column": "success_plays",
        "sample_column": "success_plays",
        "definition": (
            "Plays with success=1 divided by plays with success equal "
            "to 0 or 1."
        ),
        "rankable": True,
    },
    {
        "key": "explosive_play_rate",
        "label": "Explosive play rate",
        "unit": "%",
        "value_column": "explosive_play_rate",
        "numerator_column": "explosive_plays",
        "denominator_column": "yards_plays",
        "sample_column": "yards_plays",
        "definition": (
            "Pass plays gaining 20+ yards or runs gaining 10+ yards, "
            "divided by plays with finite yards_gained."
        ),
        "rankable": True,
    },
    {
        "key": "yards_per_play",
        "label": "Yards per play",
        "unit": "yards/play",
        "value_column": "yards_per_play",
        "numerator_column": "total_yards",
        "denominator_column": "yards_plays",
        "sample_column": "yards_plays",
        "definition": (
            "Sum of finite yards_gained divided by plays with finite "
            "yards_gained."
        ),
        "rankable": True,
    },
    {
        "key": "passing_yards",
        "label": "Pass-play yards",
        "unit": "yards",
        "value_column": "passing_yards",
        "numerator_column": "passing_yards",
        "denominator_column": "passing_yards_plays",
        "sample_column": "passing_yards_plays",
        "definition": (
            "Sum of finite yards_gained on pass plays; this play-level "
            "measure retains recorded sack yardage."
        ),
        "rankable": False,
    },
    {
        "key": "rushing_yards",
        "label": "Rushing yards",
        "unit": "yards",
        "value_column": "rushing_yards",
        "numerator_column": "rushing_yards",
        "denominator_column": "rushing_yards_plays",
        "sample_column": "rushing_yards_plays",
        "definition": (
            "Sum of finite yards_gained on run plays divided over the "
            "recorded run-play sample."
        ),
        "rankable": False,
    },
)

PASSING_DEPTH_BINS: tuple[tuple[str, float | None, float | None], ...] = (
    ("short", 0.0, 10.0),
    ("intermediate", 10.0, 20.0),
    ("deep", 20.0, None),
)
PASSING_DIRECTIONS = ("left", "middle", "right")

UNAVAILABLE_ADVANCED_METRICS: tuple[dict[str, str | bool], ...] = (
    {
        "metric": "Man and zone coverage",
        "available": False,
        "source": "No approved 2026 source field",
        "reason": "Coverage classifications require charting data not approved for this dashboard.",
    },
    {
        "metric": "Single-high and two-high coverage",
        "available": False,
        "source": "No approved 2026 source field",
        "reason": "Coverage-shell classifications are not available in the approved 2026 data.",
    },
    {
        "metric": "Gap and zone rushing concepts",
        "available": False,
        "source": "nflverse play-by-play",
        "reason": (
            "run_gap describes a run lane/location (such as end, guard, "
            "or tackle), not a gap-versus-zone blocking concept."
        ),
    },
    {
        "metric": "Pressure rate",
        "available": False,
        "source": "No verified pressure-charting field",
        "reason": "Sacks and QB hits are not substituted for pressure.",
    },
)

_OPTIONAL_MATCHUP_PBP_COLUMNS = {
    "air_yards",
    "epa",
    "pass_attempt",
    "pass_location",
    "passer_player_id",
    "receiver_player_id",
    "rusher_player_id",
    "sack",
    "qb_dropback",
    "score_differential",
    "success",
    "yardline_100",
    "yards_gained",
    "xpass",
}

METRIC_DEFINITIONS: tuple[dict[str, Any], ...] = (
    {
        "key": "yards_per_attempt_allowed",
        "section": "pass",
        "label": "Yards per attempt allowed",
        "unit": "yards/attempt",
        "definition": "Opponent passing yards divided by opponent pass attempts.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "pass_attempts",
    },
    {
        "key": "completion_percentage_allowed",
        "section": "pass",
        "label": "Completion percentage allowed",
        "unit": "%",
        "definition": "Opponent completions divided by opponent pass attempts.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "pass_attempts",
    },
    {
        "key": "deep_rate_allowed",
        "section": "pass",
        "label": "Deep pass rate allowed",
        "unit": "%",
        "definition": "Opponent attempts with 20+ air yards divided by attempts with recorded air yards.",
        "source": "nflverse play-by-play",
        "lower_is_better": True,
        "sample_key": "pass_attempts",
    },
    {
        "key": "opponent_proe_faced",
        "section": "pass",
        "label": "Opponent PROE faced",
        "unit": "percentage points",
        "definition": "Opponent pass-play rate minus mean nflverse expected pass probability (xpass), over eligible pass/run plays.",
        "source": "nflverse play-by-play",
        "lower_is_better": True,
        "sample_key": "offensive_plays",
        "context_only": True,
    },
    {
        "key": "pressure_rate",
        "section": "pass",
        "label": "Pressure rate",
        "unit": "%",
        "definition": "Pressure charting is not present in the approved 2026 play-by-play fields.",
        "source": "Unavailable",
        "lower_is_better": True,
        "sample_key": None,
        "unavailable_reason": "No complete pressure-charting field is available. QB hits and sacks are not substituted for pressure.",
    },
    {
        "key": "def_vs_qb_rating",
        "section": "pass",
        "label": "NFL passer rating allowed",
        "unit": "rating points",
        "definition": "Conventional NFL passer rating calculated from opponent completions, attempts, passing yards, touchdowns, and interceptions.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "pass_attempts",
    },
    {
        "key": "yards_per_carry_allowed",
        "section": "rush",
        "label": "Yards per carry allowed",
        "unit": "yards/carry",
        "definition": "Opponent rushing yards divided by opponent carries.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "carries",
    },
    {
        "key": "explosive_run_rate_allowed",
        "section": "rush",
        "label": "Explosive run rate allowed",
        "unit": "%",
        "definition": "Opponent runs of 10+ yards divided by opponent carries.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "carries",
    },
    {
        "key": "stuff_rate_allowed",
        "section": "rush",
        "label": "Stuff rate allowed",
        "unit": "%",
        "definition": "Opponent run plays gaining zero or fewer yards divided by run plays with recorded yards.",
        "source": "nflverse play-by-play",
        "lower_is_better": True,
        "sample_key": "run_plays",
    },
    {
        "key": "yards_before_contact_per_carry",
        "section": "rush",
        "label": "Yards before contact per carry",
        "unit": "yards/carry",
        "definition": "Requires tracking/charting data not present in the approved 2026 sources.",
        "source": "Unavailable",
        "lower_is_better": True,
        "sample_key": None,
        "unavailable_reason": "Yards before contact is not present in the approved 2026 sources; FTN charting is excluded.",
    },
    {
        "key": "yards_after_contact_per_carry",
        "section": "rush",
        "label": "Yards after contact per carry",
        "unit": "yards/carry",
        "definition": "Requires tracking/charting data not present in the approved 2026 sources.",
        "source": "Unavailable",
        "lower_is_better": True,
        "sample_key": None,
        "unavailable_reason": "Runner yards after contact is not present in the approved 2026 sources; FTN charting is excluded.",
    },
    {
        "key": "def_vs_rb_rating",
        "section": "rush",
        "label": "DEF vs RB rating",
        "unit": "rating",
        "definition": "No source-defined defense-versus-RB rating is available.",
        "source": "Unavailable",
        "lower_is_better": True,
        "sample_key": None,
        "unavailable_reason": "No standardized defense-versus-RB rating is supplied by the approved 2026 datasets.",
    },
    {
        "key": "yards_per_reception_allowed",
        "section": "receiving",
        "label": "Yards per reception allowed",
        "unit": "yards/reception",
        "definition": "Opponent receiving yards divided by opponent receptions.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "receptions",
    },
    {
        "key": "yac_per_reception_allowed",
        "section": "receiving",
        "label": "YAC per reception allowed",
        "unit": "yards/reception",
        "definition": "Opponent recorded yards after catch divided by opponent receptions.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "receptions",
    },
    {
        "key": "targets_allowed_per_game",
        "section": "receiving",
        "label": "Targets allowed per game",
        "unit": "targets/game",
        "definition": "Opponent targets divided by completed games in the sample.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "targets",
    },
    {
        "key": "receptions_allowed_per_game",
        "section": "receiving",
        "label": "Receptions allowed per game",
        "unit": "receptions/game",
        "definition": "Opponent receptions divided by completed games in the sample.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "receptions",
    },
    {
        "key": "adot_allowed",
        "section": "receiving",
        "label": "ADOT allowed",
        "unit": "air yards/target",
        "definition": "Opponent receiving air yards divided by opponent targets.",
        "source": "nflverse team statistics",
        "lower_is_better": True,
        "sample_key": "targets",
    },
    {
        "key": "def_vs_wr_rating",
        "section": "receiving",
        "label": "DEF vs WR rating",
        "unit": "rating",
        "definition": "No source-defined defense-versus-WR rating is available.",
        "source": "Unavailable",
        "lower_is_better": True,
        "sample_key": None,
        "unavailable_reason": "No standardized defense-versus-WR rating is supplied by the approved 2026 datasets.",
    },
)


def _finite_number(value: object) -> float | None:
    """Return a finite float or None for absent and invalid values."""

    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return None
    return numeric if math.isfinite(numeric) else None


def _sum_column(frame: pd.DataFrame, column: str) -> float | None:
    """Sum recorded numeric values without turning all-null data into zero."""

    if column not in frame.columns:
        return None
    values = pd.to_numeric(frame[column], errors="coerce").dropna()
    if values.empty:
        return None
    return float(values.sum())


def _ratio(
    numerator: float | None,
    denominator: float | None,
    multiplier: float = 1.0,
) -> float | None:
    """Divide recorded values only when the denominator is positive."""

    if numerator is None or denominator is None or denominator <= 0:
        return None
    value = numerator / denominator * multiplier
    return value if math.isfinite(value) else None


def _passer_rating(
    completions: float | None,
    attempts: float | None,
    yards: float | None,
    touchdowns: float | None,
    interceptions: float | None,
) -> float | None:
    """Calculate the conventional NFL passer rating from recorded totals."""

    values = (completions, attempts, yards, touchdowns, interceptions)
    if any(value is None for value in values) or attempts is None or attempts <= 0:
        return None

    assert completions is not None
    assert yards is not None
    assert touchdowns is not None
    assert interceptions is not None
    components = (
        (completions / attempts - 0.3) * 5,
        (yards / attempts - 3) * 0.25,
        touchdowns / attempts * 20,
        2.375 - interceptions / attempts * 25,
    )
    bounded = [min(2.375, max(0.0, component)) for component in components]
    return sum(bounded) / 6 * 100


def filter_2026_completed_records(
    data: pl.DataFrame,
    completed_game_ids: Sequence[str] | set[str],
    before_week: int,
) -> pl.DataFrame:
    """Keep only validated 2026 regular-season plays before a target week.

    The caller supplies game IDs verified as completed in the 2026 schedule.
    No other season, game type, incomplete game, or target-week play is retained.
    """

    if isinstance(before_week, bool) or not isinstance(before_week, int):
        raise TypeError("before_week must be an integer.")
    if not 1 <= before_week <= 22:
        raise ValueError("before_week must be between 1 and 22.")

    required = {
        "season",
        "season_type",
        "game_id",
        "play_id",
        "week",
        "posteam",
        "defteam",
        "play_type",
        "qb_kneel",
        "qb_spike",
    }
    missing = required - set(data.columns)
    if missing:
        raise ValueError(
            f"2026 matchup play-by-play is missing columns: {sorted(missing)}"
        )
    if not data.schema["season"].is_numeric():
        raise ValueError("Play-by-play season values must be numeric.")
    if not data.schema["week"].is_numeric():
        raise ValueError("Play-by-play week values must be numeric.")

    selected_columns = sorted(
        required | (_OPTIONAL_MATCHUP_PBP_COLUMNS & set(data.columns))
    )
    season_data = (
        data.select(selected_columns)
        .filter(pl.col("season") == 2026)
        .with_columns(pl.col("game_id").cast(pl.String))
    )
    if season_data.filter(
        pl.col("game_id").is_null()
        | (pl.col("game_id").str.strip_chars() == "")
    ).height:
        raise ValueError("2026 play-by-play contains a missing game ID.")
    if season_data["play_id"].null_count():
        raise ValueError("2026 play-by-play contains a missing play ID.")

    eligible = season_data.filter(
        (pl.col("season_type") == "REG")
        & (pl.col("week") < before_week)
        & pl.col("game_id").is_in(list(completed_game_ids))
        & pl.col("play_type").is_in(["pass", "run"])
        & pl.col("posteam").is_not_null()
        & pl.col("defteam").is_not_null()
        & ~pl.col("qb_kneel").cast(pl.Boolean).fill_null(False)
        & ~pl.col("qb_spike").cast(pl.Boolean).fill_null(False)
    )
    if eligible.select(["game_id", "play_id"]).is_duplicated().sum():
        raise ValueError("Duplicate 2026 matchup play identifiers detected.")

    if "posteam" in eligible.columns and "defteam" in eligible.columns:
        eligible = eligible.with_columns([
            pl.col("posteam").replace({
                "SD": "LAC",
                "OAK": "LV",
                "STL": "LA",
                "LAR": "LA",
                "WSH": "WAS",
            }),
            pl.col("defteam").replace({
                "SD": "LAC",
                "OAK": "LV",
                "STL": "LA",
                "LAR": "LA",
                "WSH": "WAS",
            }),
        ])
    return eligible.select(selected_columns)


def rank_teams(
    teams: Sequence[str],
    values: Mapping[str, object],
    sample_sizes: Mapping[str, int],
    *,
    lower_is_better: bool,
    minimum_sample: int = MIN_TEAM_SAMPLE,
) -> dict[str, int | None]:
    """Rank one metric across all 32 teams, withholding incomplete ranks."""

    team_list = [normalize_team(team) for team in teams]
    if len(team_list) != 32 or len(set(team_list)) != 32:
        raise ValueError("Ranks require exactly 32 unique NFL teams.")
    if set(team_list) != set(NFL_TEAM_ABBREVIATIONS):
        raise ValueError("Ranks require the complete current 32-team NFL set.")
    if minimum_sample < 1:
        raise ValueError("minimum_sample must be positive.")

    normalized_values = {
        normalize_team(team): _finite_number(value)
        for team, value in values.items()
    }
    normalized_samples = {
        normalize_team(team): int(sample)
        for team, sample in sample_sizes.items()
        if sample is not None
    }
    if any(sample < 0 for sample in normalized_samples.values()):
        raise ValueError("Sample sizes cannot be negative.")

    complete = all(
        normalized_values.get(team) is not None
        and normalized_samples.get(team, 0) >= minimum_sample
        for team in team_list
    )
    if not complete:
        return {team: None for team in team_list}

    ordered = sorted(
        team_list,
        key=lambda team: (
            normalized_values[team]
            if lower_is_better
            else -normalized_values[team],  # type: ignore[operator]
            team,
        ),
    )
    return {team: rank for rank, team in enumerate(ordered, start=1)}


def build_team_rankings(
    team_stats: pd.DataFrame,
    plays: pl.DataFrame | None,
    teams: Sequence[str],
    *,
    minimum_sample: int = MIN_TEAM_SAMPLE,
) -> pd.DataFrame:
    """Build 32-team defensive values, sample sizes, and explicit ranks."""

    normalized_teams = [normalize_team(team) for team in teams]
    if len(normalized_teams) != 32 or set(normalized_teams) != set(
        NFL_TEAM_ABBREVIATIONS
    ):
        raise ValueError("A complete 32-team NFL table is required.")

    stats = team_stats.copy()
    for column in ("team", "opponent_team"):
        if column in stats.columns:
            stats[column] = stats[column].map(normalize_team)

    play_columns = [
        column
        for column in (
            "posteam",
            "defteam",
            "play_type",
            "pass_attempt",
            "air_yards",
            "xpass",
            "yards_gained",
        )
        if plays is not None and column in plays.columns
    ]
    play_data = (
        plays.select(play_columns).to_pandas()
        if plays is not None and not plays.is_empty()
        else pd.DataFrame()
    )
    for column in ("posteam", "defteam"):
        if column in play_data.columns:
            play_data[column] = play_data[column].map(normalize_team)

    values_by_metric: dict[str, dict[str, float | None]] = {
        item["key"]: {} for item in METRIC_DEFINITIONS
    }
    samples_by_metric: dict[str, dict[str, int]] = {
        item["key"]: {} for item in METRIC_DEFINITIONS
    }
    games_by_team: dict[str, int] = {}

    for team in normalized_teams:
        faced = (
            stats.loc[stats["opponent_team"] == team]
            if "opponent_team" in stats.columns
            else stats.iloc[0:0]
        )
        games = int(faced["game_id"].nunique()) if "game_id" in faced.columns else 0
        games_by_team[team] = games

        attempts = _sum_column(faced, "attempts")
        completions = _sum_column(faced, "completions")
        pass_yards = _sum_column(faced, "passing_yards")
        passing_tds = _sum_column(faced, "passing_tds")
        interceptions = _sum_column(faced, "passing_interceptions")
        carries = _sum_column(faced, "carries")
        rush_yards = _sum_column(faced, "rushing_yards")
        explosive_runs = _sum_column(faced, "rushing_10")
        receptions = _sum_column(faced, "receptions")
        receiving_yards = _sum_column(faced, "receiving_yards")
        yac = _sum_column(faced, "receiving_yards_after_catch")
        targets = _sum_column(faced, "targets")
        receiving_air_yards = _sum_column(faced, "receiving_air_yards")

        team_values: dict[str, float | None] = {
            "yards_per_attempt_allowed": _ratio(pass_yards, attempts),
            "completion_percentage_allowed": _ratio(
                completions,
                attempts,
                100,
            ),
            "def_vs_qb_rating": _passer_rating(
                completions,
                attempts,
                pass_yards,
                passing_tds,
                interceptions,
            ),
            "yards_per_carry_allowed": _ratio(rush_yards, carries),
            "explosive_run_rate_allowed": _ratio(
                explosive_runs,
                carries,
                100,
            ),
            "yards_per_reception_allowed": _ratio(
                receiving_yards,
                receptions,
            ),
            "yac_per_reception_allowed": _ratio(yac, receptions),
            "targets_allowed_per_game": _ratio(targets, float(games)),
            "receptions_allowed_per_game": _ratio(
                receptions,
                float(games),
            ),
            "adot_allowed": _ratio(receiving_air_yards, targets),
        }
        team_samples: dict[str, int] = {
            "yards_per_attempt_allowed": int(attempts or 0),
            "completion_percentage_allowed": int(attempts or 0),
            "def_vs_qb_rating": int(attempts or 0),
            "yards_per_carry_allowed": int(carries or 0),
            "explosive_run_rate_allowed": int(carries or 0),
            "yards_per_reception_allowed": int(receptions or 0),
            "yac_per_reception_allowed": int(receptions or 0),
            "targets_allowed_per_game": int(targets or 0),
            "receptions_allowed_per_game": int(receptions or 0),
            "adot_allowed": int(targets or 0),
        }

        defense_plays = (
            play_data.loc[play_data["defteam"] == team]
            if "defteam" in play_data.columns
            else play_data.iloc[0:0]
        )
        pass_plays = (
            defense_plays.loc[defense_plays["play_type"] == "pass"]
            if "play_type" in defense_plays.columns
            else defense_plays.iloc[0:0]
        )
        run_plays = (
            defense_plays.loc[defense_plays["play_type"] == "run"]
            if "play_type" in defense_plays.columns
            else defense_plays.iloc[0:0]
        )

        if {"pass_attempt", "air_yards"}.issubset(pass_plays.columns):
            pass_attempts = pass_plays.loc[
                pass_plays["pass_attempt"].fillna(False).astype(bool)
            ]
            valid_air = pd.to_numeric(
                pass_attempts["air_yards"],
                errors="coerce",
            ).dropna()
            deep_rate = (
                float((valid_air >= 20).sum() / len(valid_air) * 100)
                if len(valid_air)
                else None
            )
            deep_sample = len(valid_air)
        else:
            deep_rate = None
            deep_sample = 0
        team_values["deep_rate_allowed"] = deep_rate
        team_samples["deep_rate_allowed"] = deep_sample

        if "xpass" in defense_plays.columns and "play_type" in defense_plays.columns:
            eligible = defense_plays.loc[
                defense_plays["play_type"].isin(["pass", "run"])
            ].copy()
            eligible["xpass"] = pd.to_numeric(
                eligible["xpass"],
                errors="coerce",
            )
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
            proe_sample = len(eligible)
        else:
            proe = None
            proe_sample = 0
        team_values["opponent_proe_faced"] = proe
        team_samples["opponent_proe_faced"] = proe_sample

        if "yards_gained" in run_plays.columns:
            yards = pd.to_numeric(run_plays["yards_gained"], errors="coerce").dropna()
            stuff_rate = (
                float((yards <= 0).sum() / len(yards) * 100)
                if len(yards)
                else None
            )
            run_sample = len(yards)
        else:
            stuff_rate = None
            run_sample = 0
        team_values["stuff_rate_allowed"] = stuff_rate
        team_samples["stuff_rate_allowed"] = run_sample

        for key in values_by_metric:
            values_by_metric[key][team] = team_values.get(key)
            samples_by_metric[key][team] = team_samples.get(key, 0)

    ranks_by_metric: dict[str, dict[str, int | None]] = {}
    for definition in METRIC_DEFINITIONS:
        key = definition["key"]
        if definition.get("unavailable_reason"):
            ranks_by_metric[key] = {team: None for team in normalized_teams}
            values_by_metric[key] = {
                team: None for team in normalized_teams
            }
            samples_by_metric[key] = {
                team: 0 for team in normalized_teams
            }
        else:
            ranks_by_metric[key] = rank_teams(
                normalized_teams,
                values_by_metric[key],
                samples_by_metric[key],
                lower_is_better=bool(definition["lower_is_better"]),
                minimum_sample=minimum_sample,
            )

    rows: list[dict[str, Any]] = []
    for team in normalized_teams:
        for definition in METRIC_DEFINITIONS:
            key = definition["key"]
            value = values_by_metric[key][team]
            sample = samples_by_metric[key][team]
            rank = ranks_by_metric[key][team]
            reason = definition.get("unavailable_reason")
            if value is None and not reason:
                reason = "Required source fields or a valid denominator are unavailable."
            elif rank is None and value is not None and sample < minimum_sample:
                reason = (
                    f"Small sample: {sample:,} valid plays/stat records; "
                    f"rank threshold is {minimum_sample:,}."
                )
            elif rank is None and value is not None:
                reason = (
                    "Rank unavailable until all 32 teams meet the data "
                    "and sample requirements."
                )
            rows.append({
                **definition,
                "team": team,
                "value": value,
                "rank": rank,
                "sample_size": sample,
                "games": games_by_team[team],
                "availability_note": reason or (
                    "Context-only PROE rank; not a defensive-quality grade."
                    if definition.get("context_only")
                    else None
                ),
                "small_sample": (
                    value is not None and sample < minimum_sample
                ),
            })

    return pd.DataFrame(rows)


def _output_number(value: object) -> int | float | None:
    """Return a finite JSON-safe number, keeping whole values as integers."""

    number = _finite_number(value)
    if number is None:
        return None
    return int(number) if number.is_integer() else number


def _efficiency_metric_record(
    row: Mapping[str, Any] | None,
    definition: Mapping[str, Any],
    rank: int | None,
) -> dict[str, Any]:
    """Return one metric with its exact numerator and denominator."""

    if row is None:
        value = numerator = denominator = None
        sample_size = 0
    else:
        value = _output_number(row.get(definition["value_column"]))
        numerator_column = definition.get("numerator_column")
        denominator_column = definition.get("denominator_column")
        numerator = (
            _output_number(row.get(numerator_column))
            if numerator_column
            else None
        )
        denominator = (
            _output_number(row.get(denominator_column))
            if denominator_column
            else None
        )
        sample_size = int(
            _finite_number(row.get(definition["sample_column"])) or 0
        )

    return {
        "value": value,
        "unit": definition["unit"],
        "numerator": numerator,
        "denominator": denominator,
        "sample_size": sample_size,
        "rank": rank,
        "available": value is not None,
        "definition": definition["definition"],
    }


def _unavailable_passing_distribution(reason: str) -> dict[str, Any]:
    """Return an explicit unavailable distribution without zero fallbacks."""

    cells = [
        {
            "depth": depth,
            "direction": direction,
            "attempts": 0,
            "share": None,
            "display_available": False,
        }
        for depth, _, _ in PASSING_DEPTH_BINS
        for direction in PASSING_DIRECTIONS
    ]
    cells.append({
        "depth": "behind",
        "direction": "all",
        "attempts": 0,
        "share": None,
        "display_available": False,
    })
    return {
        "available": False,
        "reason": reason,
        "total_pass_attempts": None,
        "sacks_excluded": None,
        "denominator": None,
        "omitted_count": None,
        "omitted_share": None,
        "omitted_share_warning": False,
        "minimum_cell_attempts": MIN_PASSING_CELL_ATTEMPTS,
        "cells": cells,
    }


def build_passing_distributions(
    plays: pl.DataFrame,
    teams: Sequence[str],
) -> dict[str, dict[str, dict[str, Any]]]:
    """Build matching 3x3 pass-depth/location frequencies for offense/defense.

    Shares are unrounded fractions of all chartable attempts, including the
    single behind-the-line bucket. Sacks are explicitly excluded using the
    recorded `sack` flag. Missing or invalid air yards/location are omitted and
    counted against the non-sack attempt denominator.
    """

    normalized_teams = [normalize_team(team) for team in teams]
    if (
        len(normalized_teams) != 32
        or len(set(normalized_teams)) != 32
        or set(normalized_teams) != set(NFL_TEAM_ABBREVIATIONS)
    ):
        raise ValueError("Passing distributions require all 32 NFL teams.")

    output = {
        team: {
            "offense": _unavailable_passing_distribution(
                "Passing-distribution source fields are unavailable."
            ),
            "defense_allowed": _unavailable_passing_distribution(
                "Passing-distribution source fields are unavailable."
            ),
        }
        for team in normalized_teams
    }
    required = {
        "posteam",
        "defteam",
        "play_type",
        "pass_attempt",
        "air_yards",
        "pass_location",
        "sack",
    }
    missing = required - set(plays.columns)
    if missing:
        reason = (
            "The 2026 play-by-play source is missing required distribution "
            f"fields: {', '.join(sorted(missing))}."
        )
        for team in normalized_teams:
            output[team]["offense"] = _unavailable_passing_distribution(reason)
            output[team]["defense_allowed"] = (
                _unavailable_passing_distribution(reason)
            )
        return output
    if not plays.schema["air_yards"].is_numeric():
        reason = "The 2026 air_yards field is not numeric."
        for team in normalized_teams:
            output[team]["offense"] = _unavailable_passing_distribution(reason)
            output[team]["defense_allowed"] = (
                _unavailable_passing_distribution(reason)
            )
        return output
    for column in ("pass_attempt", "sack"):
        dtype = plays.schema[column]
        if dtype != pl.Boolean and not dtype.is_numeric():
            reason = f"The 2026 {column} field is not boolean or numeric."
            for team in normalized_teams:
                output[team]["offense"] = _unavailable_passing_distribution(
                    reason
                )
                output[team]["defense_allowed"] = (
                    _unavailable_passing_distribution(reason)
                )
            return output

    pass_attempts = plays.filter(
        (pl.col("play_type") == "pass")
        & pl.col("pass_attempt").cast(pl.Boolean).fill_null(False)
    )
    offense = pass_attempts.select([
        pl.col("posteam").alias("team"),
        pl.lit("offense").alias("side"),
        pl.col("air_yards").cast(pl.Float64, strict=False),
        pl.col("pass_location").cast(pl.String).str.to_lowercase().str.strip_chars(),
        pl.col("sack").cast(pl.Boolean, strict=False).alias("sack_flag"),
    ])
    defense = pass_attempts.select([
        pl.col("defteam").alias("team"),
        pl.lit("defense_allowed").alias("side"),
        pl.col("air_yards").cast(pl.Float64, strict=False),
        pl.col("pass_location").cast(pl.String).str.to_lowercase().str.strip_chars(),
        pl.col("sack").cast(pl.Boolean, strict=False).alias("sack_flag"),
    ])
    attempts = pl.concat([offense, defense]).with_columns(
        pl.col("team").replace({
            "SD": "LAC",
            "OAK": "LV",
            "STL": "LA",
            "LAR": "LA",
            "WSH": "WAS",
        })
    )
    totals = {
        (row["team"], row["side"]): row
        for row in attempts.group_by(["team", "side"]).agg([
            pl.len().alias("total_pass_attempts"),
            (pl.col("sack_flag") == True).sum().alias("sacks_excluded"),
        ]).to_dicts()
    }
    chartable = attempts.filter(
        (pl.col("sack_flag") == False)
        & pl.col("air_yards").is_finite().fill_null(False)
        & pl.col("pass_location").is_in(PASSING_DIRECTIONS)
    ).with_columns([
        pl.when(pl.col("air_yards") < 0)
        .then(pl.lit("behind"))
        .when(pl.col("air_yards") < 10)
        .then(pl.lit("short"))
        .when(pl.col("air_yards") < 20)
        .then(pl.lit("intermediate"))
        .otherwise(pl.lit("deep"))
        .alias("depth"),
        pl.when(pl.col("air_yards") < 0)
        .then(pl.lit("all"))
        .otherwise(pl.col("pass_location"))
        .alias("direction"),
    ])
    cell_counts = {
        (
            row["team"],
            row["side"],
            row["depth"],
            row["direction"],
        ): int(row["attempts"])
        for row in chartable.group_by([
            "team",
            "side",
            "depth",
            "direction",
        ]).agg(pl.len().alias("attempts")).to_dicts()
    }

    for team in normalized_teams:
        for side in ("offense", "defense_allowed"):
            total = totals.get((team, side), {})
            total_attempts = int(total.get("total_pass_attempts", 0))
            sacks_excluded = int(total.get("sacks_excluded", 0))
            remaining_attempts = max(0, total_attempts - sacks_excluded)
            cells = []
            for depth, _, _ in PASSING_DEPTH_BINS:
                for direction in PASSING_DIRECTIONS:
                    count = cell_counts.get((team, side, depth, direction), 0)
                    cells.append({
                        "depth": depth,
                        "direction": direction,
                        "attempts": count,
                        "share": None,
                        "display_available": (
                            count >= MIN_PASSING_CELL_ATTEMPTS
                        ),
                    })
            behind_count = cell_counts.get(
                (team, side, "behind", "all"),
                0,
            )
            cells.append({
                "depth": "behind",
                "direction": "all",
                "attempts": behind_count,
                "share": None,
                "display_available": (
                    behind_count >= MIN_PASSING_CELL_ATTEMPTS
                ),
            })
            denominator = sum(cell["attempts"] for cell in cells)
            for cell in cells:
                cell["share"] = (
                    cell["attempts"] / denominator
                    if denominator > 0
                    else None
                )
            omitted_count = max(0, remaining_attempts - denominator)
            omitted_share = (
                omitted_count / remaining_attempts
                if remaining_attempts > 0
                else None
            )
            output[team][side] = {
                "available": True,
                "reason": None,
                "total_pass_attempts": total_attempts,
                "sacks_excluded": sacks_excluded,
                "denominator": denominator,
                "omitted_count": omitted_count,
                "omitted_share": omitted_share,
                "omitted_share_warning": (
                    omitted_share is not None and omitted_share > 0.05
                ),
                "minimum_cell_attempts": MIN_PASSING_CELL_ATTEMPTS,
                "cells": cells,
            }
    return output


def build_matchup_efficiency_data(
    plays: pl.DataFrame,
    teams: Sequence[str],
    away_team: str,
    home_team: str,
    selected_week: int,
) -> dict[str, Any]:
    """Build cached, pre-game comparisons, league ranks, and pass distributions.

    The caller must pass already-validated completed 2026 regular-season
    records strictly before `selected_week`. All rate ranks use the same
    32-team window and require 150 valid observations per team.
    """

    if isinstance(selected_week, bool) or not isinstance(selected_week, int):
        raise TypeError("selected_week must be an integer.")
    if not 1 <= selected_week <= 22:
        raise ValueError("selected_week must be between 1 and 22.")

    normalized_teams = [normalize_team(team) for team in teams]
    if (
        len(normalized_teams) != 32
        or len(set(normalized_teams)) != 32
        or set(normalized_teams) != set(NFL_TEAM_ABBREVIATIONS)
    ):
        raise ValueError("Efficiency ranks require all 32 NFL teams.")
    away = normalize_team(away_team)
    home = normalize_team(home_team)
    if away not in normalized_teams or home not in normalized_teams or away == home:
        raise ValueError("The matchup must contain two distinct NFL teams.")

    required = {
        "season",
        "season_type",
        "game_id",
        "week",
        "posteam",
        "defteam",
        "play_type",
        "yards_gained",
        "epa",
        "success",
    }
    missing = required - set(plays.columns)
    if missing:
        raise ValueError(
            f"Efficiency data is missing required fields: {sorted(missing)}"
        )
    if not plays.schema["season"].is_numeric() or not plays.schema[
        "week"
    ].is_numeric():
        raise ValueError("Efficiency season and week fields must be numeric.")
    if not plays.is_empty():
        if plays.filter(
            (pl.col("season") != 2026)
            | (pl.col("season_type") != "REG")
            | (pl.col("week") >= selected_week)
        ).height:
            raise ValueError(
                "Efficiency comparisons require only 2026 regular-season "
                "plays before the selected week."
            )
        if plays["game_id"].null_count():
            raise ValueError("Efficiency data contains missing game IDs.")

    team_stats = get_historical_team_statistics(plays)
    rows_by_team_side = {
        (normalize_team(row["team"]), row["side"]): row
        for row in team_stats.to_dicts()
    }
    ranks: dict[str, dict[str, dict[str, int | None]]] = {
        side: {} for side in ("Offense", "Defense")
    }
    for side in ("Offense", "Defense"):
        for definition in EFFICIENCY_METRIC_DEFINITIONS:
            if not definition["rankable"]:
                continue
            values = {
                team: rows_by_team_side.get((team, side), {}).get(
                    definition["value_column"]
                )
                for team in normalized_teams
            }
            sample_sizes = {
                team: int(
                    _finite_number(
                        rows_by_team_side.get((team, side), {}).get(
                            definition["sample_column"]
                        )
                    )
                    or 0
                )
                for team in normalized_teams
            }
            ranks[side][definition["key"]] = rank_teams(
                normalized_teams,
                values,
                sample_sizes,
                lower_is_better=(side == "Defense"),
                minimum_sample=MIN_TEAM_SAMPLE,
            )

    comparisons: dict[str, dict[str, Any]] = {}
    for key, offense_team, defense_team in (
        ("away_offense_home_defense", away, home),
        ("home_offense_away_defense", home, away),
    ):
        offense_row = rows_by_team_side.get((offense_team, "Offense"))
        defense_row = rows_by_team_side.get((defense_team, "Defense"))
        offense_metrics = {}
        defense_metrics = {}
        for definition in EFFICIENCY_METRIC_DEFINITIONS:
            metric_key = definition["key"]
            offense_rank = (
                ranks["Offense"].get(metric_key, {}).get(offense_team)
                if definition["rankable"]
                else None
            )
            defense_rank = (
                ranks["Defense"].get(metric_key, {}).get(defense_team)
                if definition["rankable"]
                else None
            )
            offense_metrics[metric_key] = _efficiency_metric_record(
                offense_row,
                definition,
                offense_rank,
            )
            defense_metrics[metric_key] = _efficiency_metric_record(
                defense_row,
                definition,
                defense_rank,
            )
        warnings = []
        for label, row in (
            ("Offense", offense_row),
            ("Defense", defense_row),
        ):
            play_count = int(
                _finite_number(row.get("total_plays")) or 0
            ) if row is not None else 0
            if play_count < MIN_TEAM_SAMPLE:
                warnings.append(
                    f"{label} sample has {play_count:,} plays; "
                    f"fewer than the {MIN_TEAM_SAMPLE:,}-play guideline."
                )
        comparisons[key] = {
            "offense_team": offense_team,
            "defense_team": defense_team,
            "offense": offense_metrics,
            "defense_allowed": defense_metrics,
            "sample_warnings": warnings,
        }

    league_rows = get_league_averages(plays).to_dicts()
    league_averages: dict[str, dict[str, Any]] = {}
    for row in league_rows:
        category = str(row["category"]).lower()
        league_averages[category] = {
            definition["key"]: _efficiency_metric_record(
                row,
                definition,
                None,
            )
            for definition in EFFICIENCY_METRIC_DEFINITIONS
        }

    passing = build_passing_distributions(plays, normalized_teams)
    passing_distributions = {
        "away_offense": passing[away]["offense"],
        "home_defense_allowed": passing[home]["defense_allowed"],
        "home_offense": passing[home]["offense"],
        "away_defense_allowed": passing[away]["defense_allowed"],
    }
    latest_week = (
        int(plays["week"].max())
        if not plays.is_empty() and plays["week"].max() is not None
        else None
    )
    return {
        "scope": {
            "season": 2026,
            "season_type": "REG",
            "selected_week": selected_week,
            "through_week": selected_week - 1,
            "latest_included_week": latest_week,
            "completed_games": (
                int(plays["game_id"].n_unique())
                if not plays.is_empty()
                else 0
            ),
            "selected_game_included": False,
        },
        "comparisons": comparisons,
        "league_averages": league_averages,
        "passing_distributions": passing_distributions,
        "advanced_availability": [
            dict(item) for item in UNAVAILABLE_ADVANCED_METRICS
        ],
        "definitions": [
            {
                "key": item["key"],
                "label": item["label"],
                "unit": item["unit"],
                "definition": item["definition"],
            }
            for item in EFFICIENCY_METRIC_DEFINITIONS
        ],
    }


def build_matchup_export_payload(
    game: Mapping[str, Any],
    efficiency_data: Mapping[str, Any],
    retrieved_at: str | None,
) -> dict[str, Any]:
    """Build the descriptive JSON export without estimates or grades."""

    if game.get("season") != 2026:
        raise ValueError("Matchup exports are limited to the 2026 season.")
    scope = efficiency_data.get("scope")
    if not isinstance(scope, Mapping) or scope.get("selected_game_included") is not False:
        raise ValueError("Exports must use the selected game's pre-game window.")
    return {
        "schema_version": "matchup-efficiency-v1",
        "game": {
            key: game.get(key)
            for key in (
                "game_id",
                "season",
                "week",
                "day",
                "date",
                "kickoff_et",
                "away_team",
                "home_team",
                "status",
            )
        },
        "scope": dict(scope),
        "source": {
            "name": "nflverse play-by-play via nflreadpy",
            "retrieved_at": retrieved_at,
        },
        "comparisons": dict(efficiency_data.get("comparisons", {})),
        "league_averages": dict(efficiency_data.get("league_averages", {})),
        "passing_distributions": dict(
            efficiency_data.get("passing_distributions", {})
        ),
        "advanced_availability": list(
            efficiency_data.get("advanced_availability", [])
        ),
        "definitions": list(efficiency_data.get("definitions", [])),
    }


def grade_for_rank(rank: int | None) -> str:
    """Map a defense rank to a matchup letter grade, or N/A if unranked."""

    if rank is None:
        return "N/A"
    if isinstance(rank, bool) or not isinstance(rank, int) or not 1 <= rank <= 32:
        raise ValueError("Defense rank must be an integer from 1 through 32.")
    if rank >= 29:
        return "A+"
    if rank >= 25:
        return "A"
    if rank >= 21:
        return "A-"
    if rank >= 17:
        return "B+"
    if rank >= 13:
        return "B"
    if rank >= 9:
        return "B-"
    if rank >= 5:
        return "C"
    return "D"


def estimate_research_line(
    per_game_average: object,
    games_played: int,
    defense_rank: int | None,
    *,
    minimum_games: int = MIN_PLAYER_GAMES,
) -> float | None:
    """Estimate a descriptive line from 2026 average and defense rank.

    A rank of 1 (toughest) reduces the average; a rank of 32 (softest)
    increases it. This is a fixed, transparent adjustment, not a betting model.
    """

    if isinstance(games_played, bool) or games_played < minimum_games:
        return None
    average = _finite_number(per_game_average)
    if average is None or defense_rank is None:
        return None
    if (
        isinstance(defense_rank, bool)
        or not isinstance(defense_rank, int)
        or not 1 <= defense_rank <= 32
    ):
        raise ValueError("Defense rank must be an integer from 1 through 32.")
    adjustment = 1 + (defense_rank - 16.5) / 100
    return round(max(0.0, average * adjustment), 1)


def resolve_starting_qb(
    depth_chart: pd.DataFrame,
    injuries: pd.DataFrame,
    team: str,
    game_week: int,
    kickoff: object,
) -> dict[str, Any]:
    """Choose the top 2026 depth-chart QB not listed Out for the game week."""

    if depth_chart.empty:
        return {
            "player_id": None,
            "player_name": None,
            "depth_rank": None,
            "fallback": False,
            "status": "N/A",
            "injury_status": "N/A",
            "depth_chart_timestamp": None,
            "unavailable_reason": "No 2026 depth-chart data is available.",
        }
    required_depth = {
        "dt",
        "team",
        "gsis_id",
        "player_name",
        "pos_abb",
        "pos_rank",
    }
    missing_depth = required_depth - set(depth_chart.columns)
    if missing_depth:
        raise ValueError(
            f"Depth-chart data is missing columns: {sorted(missing_depth)}"
        )
    normalized_team = normalize_team(team)
    kickoff_time = pd.to_datetime(kickoff, utc=True, errors="coerce")
    if pd.isna(kickoff_time):
        raise ValueError("A valid game kickoff timestamp is required.")

    charts = depth_chart.copy()
    charts["team"] = charts["team"].map(normalize_team)
    charts["dt_parsed"] = pd.to_datetime(
        charts["dt"],
        utc=True,
        errors="coerce",
    )
    charts["pos_rank"] = pd.to_numeric(
        charts["pos_rank"],
        errors="coerce",
    )
    charts = charts.loc[
        (charts["team"] == normalized_team)
        & (charts["pos_abb"] == "QB")
        & charts["gsis_id"].notna()
        & charts["dt_parsed"].notna()
        & (charts["dt_parsed"] <= kickoff_time)
        & (charts["dt_parsed"].dt.year >= 2026)
        & charts["pos_rank"].notna()
    ]
    if charts.empty:
        return {
            "player_id": None,
            "player_name": None,
            "depth_rank": None,
            "fallback": False,
            "status": "N/A",
            "injury_status": "N/A",
            "depth_chart_timestamp": None,
            "unavailable_reason": "No 2026 depth-chart QB record was available before kickoff.",
        }

    latest = charts["dt_parsed"].max()
    charts = (
        charts.loc[charts["dt_parsed"] == latest]
        .sort_values(["pos_rank", "gsis_id"], kind="stable")
        .drop_duplicates("gsis_id", keep="first")
    )

    matching_reports = pd.DataFrame()
    if not injuries.empty and {
        "team",
        "week",
        "gsis_id",
        "report_status",
    }.issubset(injuries.columns):
        matching_reports = injuries.loc[
            (injuries["team"].map(normalize_team) == normalized_team)
            & (pd.to_numeric(injuries["week"], errors="coerce") == game_week)
            & injuries["report_status"].notna()
        ]
    injury_status_by_id = {
        str(row["gsis_id"]): str(row["report_status"])
        for row in matching_reports.to_dict("records")
        if pd.notna(row.get("gsis_id"))
    }
    out_ids = {
        player_id
        for player_id, status in injury_status_by_id.items()
        if status.casefold() == "out"
    }

    candidates = charts.sort_values(
        ["pos_rank", "gsis_id"],
        kind="stable",
    )
    available = candidates.loc[
        ~candidates["gsis_id"].astype(str).isin(out_ids)
    ]
    if available.empty:
        return {
            "player_id": None,
            "player_name": None,
            "depth_rank": None,
            "fallback": False,
            "status": "Out",
            "injury_status": "Out",
            "depth_chart_timestamp": latest.isoformat(),
            "unavailable_reason": "All listed 2026 depth-chart quarterbacks are reported Out.",
        }

    starter = available.iloc[0]
    depth_rank = int(starter["pos_rank"])
    player_id = str(starter["gsis_id"])
    return {
        "player_id": player_id,
        "player_name": str(starter["player_name"]),
        "depth_rank": depth_rank,
        "fallback": depth_rank > 1,
        "status": (
            "Backup selected; prior depth-chart QB reported Out"
            if depth_rank > 1
            else "Depth-chart QB1"
        ),
        "injury_status": injury_status_by_id.get(player_id, "N/A"),
        "depth_chart_timestamp": latest.isoformat(),
        "unavailable_reason": None,
    }
