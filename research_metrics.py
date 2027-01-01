"""Descriptive research metrics computed from filtered local play-by-play.

All functions take plays already filtered by ``research_pbp.load_filtered_plays``
and return plain DataFrames. Rank convention everywhere: **rank 1 is best**
(highest value for offense, lowest value allowed for defense), ties share the
lower rank. These are research displays and never feed the frozen Elo model.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

MIN_QB_DROPBACKS = 100
WEPA_CONFIG_PATH = Path(__file__).resolve().parent / "config" / "wepa_style_weights.json"
POSITION_SHRINKAGE_UNITS = {"QB": 100.0, "RB": 40.0, "WR": 60.0, "TE": 40.0}
POSITION_GROUPS = ("QB", "RB", "WR", "TE")
PROE_MAX_TRAINING_SEASONS = 5
PROE_FEATURES = (
    "down_2", "down_3", "down_4", "ydstogo", "score_differential",
    "fraction_game_remaining",
)


class MetricUnavailable(Exception):
    """Raised when a metric's required source fields are not archived."""


def add_rank(
    frame: pd.DataFrame,
    column: str,
    *,
    higher_is_better: bool,
    rank_column: str | None = None,
) -> pd.DataFrame:
    """Add a rank column where 1 is best; missing values stay unranked."""

    result = frame.copy()
    result[rank_column or f"{column}_rank"] = result[column].rank(
        method="min",
        ascending=not higher_is_better,
    )
    return result


def _ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    return numerator / denominator.where(denominator > 0)


def _dropbacks(plays: pd.DataFrame) -> pd.DataFrame:
    return plays.loc[plays["qb_dropback"] == 1]


# ---------------------------------------------------------------- success rate
def success_rate_by_game(plays: pd.DataFrame) -> pd.DataFrame:
    """Success rate per team, game, and side (offense or defense).

    Denominator: filtered scrimmage plays whose ``success`` flag is 0 or 1.
    """

    valid = plays.loc[plays["success"].isin([0, 1])]
    frames = []
    for side, team_col in (("offense", "posteam"), ("defense", "defteam")):
        grouped = valid.groupby(
            ["season", "week", "game_id", team_col], as_index=False
        ).agg(plays=("success", "size"), successes=("success", "sum"))
        grouped = grouped.rename(columns={team_col: "team"})
        grouped["side"] = side
        frames.append(grouped)
    result = pd.concat(frames, ignore_index=True)
    result["success_rate"] = _ratio(result["successes"], result["plays"])
    return result.sort_values(["side", "team", "week"]).reset_index(drop=True)


def success_rate_by_season(plays: pd.DataFrame) -> pd.DataFrame:
    """Season success rate and 32-team ranks for offense and defense."""

    games = success_rate_by_game(plays)
    totals = games.groupby(["team", "side"], as_index=False)[
        ["plays", "successes"]
    ].sum()
    totals["success_rate"] = _ratio(totals["successes"], totals["plays"])
    offense = totals.loc[totals["side"] == "offense"].drop(columns="side")
    defense = totals.loc[totals["side"] == "defense"].drop(columns="side")
    merged = offense.merge(
        defense, on="team", how="outer", suffixes=("_off", "_def")
    ).rename(columns={
        "plays_off": "off_plays", "successes_off": "off_successes",
        "success_rate_off": "off_success_rate",
        "plays_def": "def_plays", "successes_def": "def_successes",
        "success_rate_def": "def_success_rate",
    })
    merged = add_rank(merged, "off_success_rate", higher_is_better=True)
    merged = add_rank(merged, "def_success_rate", higher_is_better=False)
    return merged.sort_values("team").reset_index(drop=True)


# ------------------------------------------------------------------------ CPOE
def _cpoe_attempts(plays: pd.DataFrame) -> pd.DataFrame:
    return plays.loc[(plays["pass_attempt"] == 1) & plays["cpoe"].notna()]


def cpoe_by_team(plays: pd.DataFrame) -> pd.DataFrame:
    """Mean CPOE (percentage points) by offense and by defense (allowed).

    Denominator: pass attempts with a recorded non-null ``cpoe``.
    """

    attempts = _cpoe_attempts(plays)
    offense = attempts.groupby("posteam").agg(
        off_attempts=("cpoe", "size"), off_cpoe=("cpoe", "mean")
    )
    defense = attempts.groupby("defteam").agg(
        def_attempts=("cpoe", "size"), def_cpoe=("cpoe", "mean")
    )
    merged = offense.join(defense, how="outer").rename_axis("team").reset_index()
    merged = add_rank(merged, "off_cpoe", higher_is_better=True)
    merged = add_rank(merged, "def_cpoe", higher_is_better=False)
    return merged


def cpoe_by_qb(
    plays: pd.DataFrame,
    *,
    min_dropbacks: int = MIN_QB_DROPBACKS,
) -> pd.DataFrame:
    """Mean CPOE per passer with at least ``min_dropbacks`` season dropbacks.

    Dropbacks count every QB dropback (attempts, sacks, scrambles); the CPOE
    average uses attempts with a non-null ``cpoe`` only.
    """

    dropbacks = _dropbacks(plays).groupby("passer_player_id").size().rename("dropbacks")
    attempts = _cpoe_attempts(plays).groupby("passer_player_id").agg(
        cpoe_attempts=("cpoe", "size"), cpoe=("cpoe", "mean")
    )
    result = attempts.join(dropbacks, how="left").reset_index()
    result = result.loc[result["dropbacks"] >= min_dropbacks]
    return add_rank(
        result.rename(columns={"passer_player_id": "player_id"}),
        "cpoe",
        higher_is_better=True,
    ).sort_values("cpoe", ascending=False).reset_index(drop=True)


# ------------------------------------------------------------------------ aDOT
def _adot_attempts(plays: pd.DataFrame) -> pd.DataFrame:
    return plays.loc[(plays["pass_attempt"] == 1) & plays["air_yards"].notna()]


def adot_by_team(plays: pd.DataFrame) -> pd.DataFrame:
    """Average depth of target: mean ``air_yards`` per pass attempt.

    Denominator: pass attempts with a recorded ``air_yards`` value.
    """

    attempts = _adot_attempts(plays)
    offense = attempts.groupby("posteam").agg(
        off_attempts=("air_yards", "size"), off_adot=("air_yards", "mean")
    )
    defense = attempts.groupby("defteam").agg(
        def_attempts=("air_yards", "size"), def_adot=("air_yards", "mean")
    )
    merged = offense.join(defense, how="outer").rename_axis("team").reset_index()
    return add_rank(merged, "off_adot", higher_is_better=True)


def adot_by_qb(
    plays: pd.DataFrame,
    *,
    min_dropbacks: int = MIN_QB_DROPBACKS,
) -> pd.DataFrame:
    """aDOT per passer with at least ``min_dropbacks`` season dropbacks."""

    dropbacks = _dropbacks(plays).groupby("passer_player_id").size().rename("dropbacks")
    attempts = _adot_attempts(plays).groupby("passer_player_id").agg(
        attempts=("air_yards", "size"), adot=("air_yards", "mean")
    )
    result = attempts.join(dropbacks, how="left").reset_index()
    result = result.loc[result["dropbacks"] >= min_dropbacks]
    return result.rename(columns={"passer_player_id": "player_id"}).sort_values(
        "adot", ascending=False
    ).reset_index(drop=True)


# ------------------------------------------------------------- WEPA-style EPA
def load_wepa_weights(path: Path = WEPA_CONFIG_PATH) -> dict:
    """Load the WEPA-style weights from the config file."""

    with path.open(encoding="utf-8") as config_file:
        config = json.load(config_file)
    for key in ("pass", "rush", "sack", "interception", "fumble_lost"):
        if key not in config["play_weights"]:
            raise ValueError(f"WEPA-style config is missing weight {key!r}.")
    return config


def _wepa_weight(plays: pd.DataFrame, weights: dict) -> pd.Series:
    table = weights["play_weights"]
    category = np.where(
        plays["fumble_lost"] == 1, "fumble_lost",
        np.where(
            plays["interception"] == 1, "interception",
            np.where(
                plays["sack"] == 1, "sack",
                np.where(plays["play_type"] == "pass", "pass", "rush"),
            ),
        ),
    )
    return pd.Series(category, index=plays.index).map(table).astype(float)


def wepa_style_by_team(
    plays: pd.DataFrame,
    weights: dict | None = None,
) -> pd.DataFrame:
    """WEPA-style EPA per play: ``sum(w * epa) / sum(w)`` by team and side.

    This is NOT the published WEPA; weights come from a config file.
    """

    config = weights or load_wepa_weights()
    valid = plays.loc[plays["epa"].notna() & np.isfinite(plays["epa"])].copy()
    valid["weight"] = _wepa_weight(valid, config)
    valid["weighted_epa"] = valid["weight"] * valid["epa"]
    frames = []
    for side, team_col in (("off", "posteam"), ("def", "defteam")):
        grouped = valid.groupby(team_col).agg(
            plays=("epa", "size"),
            weight_sum=("weight", "sum"),
            weighted_epa_sum=("weighted_epa", "sum"),
            epa_per_play=("epa", "mean"),
        )
        grouped[f"{side}_wepa_style"] = _ratio(
            grouped["weighted_epa_sum"], grouped["weight_sum"]
        )
        grouped = grouped.rename(columns={
            "plays": f"{side}_plays", "epa_per_play": f"{side}_epa_per_play",
        })[[f"{side}_plays", f"{side}_epa_per_play", f"{side}_wepa_style"]]
        frames.append(grouped)
    merged = frames[0].join(frames[1], how="outer").rename_axis("team").reset_index()
    merged = add_rank(merged, "off_wepa_style", higher_is_better=True)
    return add_rank(merged, "def_wepa_style", higher_is_better=False)


# ---------------------------------------------------- sack rate / pressure proxy
def pressure_proxy_by_team(plays: pd.DataFrame) -> pd.DataFrame:
    """Sack rate (sacks per QB dropback) for offense and defense.

    ``qb_hit`` is not in the current archive, so the QB-hit part of the
    "sacks + QB hits" proxy is unavailable (reported as NaN, never zero).
    """

    dropbacks = _dropbacks(plays)
    have_hits = "qb_hit" in plays.columns
    if have_hits:
        # Union of sack or QB hit, so a sack that is also flagged as a hit
        # is counted once.
        dropbacks = dropbacks.assign(
            pressure_proxy=((dropbacks["sack"] == 1) | (dropbacks["qb_hit"] == 1))
            .astype(float)
        )
    results = []
    for side, team_col in (("off", "posteam"), ("def", "defteam")):
        grouped = dropbacks.groupby(team_col).agg(
            dropbacks=("sack", "size"), sacks=("sack", "sum"),
            **({"qb_hits": ("qb_hit", "sum"),
                "proxy_events": ("pressure_proxy", "sum")} if have_hits else {}),
        )
        grouped[f"{side}_sack_rate"] = _ratio(grouped["sacks"], grouped["dropbacks"])
        if have_hits:
            grouped[f"{side}_qb_hit_rate"] = _ratio(
                grouped["qb_hits"], grouped["dropbacks"]
            )
            grouped[f"{side}_pressure_proxy_rate"] = _ratio(
                grouped["proxy_events"], grouped["dropbacks"]
            )
        else:
            grouped[f"{side}_qb_hit_rate"] = np.nan
            grouped[f"{side}_pressure_proxy_rate"] = np.nan
        grouped = grouped.rename(columns={"dropbacks": f"{side}_dropbacks"})
        results.append(grouped[[
            f"{side}_dropbacks", f"{side}_sack_rate", f"{side}_qb_hit_rate",
            f"{side}_pressure_proxy_rate",
        ]])
    merged = results[0].join(results[1], how="outer").rename_axis("team").reset_index()
    merged = add_rank(merged, "off_sack_rate", higher_is_better=False)
    return add_rank(merged, "def_sack_rate", higher_is_better=True)


# ------------------------------------------------------ defense vs position
def defense_vs_position(
    plays: pd.DataFrame,
    positions: pd.DataFrame,
    *,
    shrinkage_units: dict[str, float] | None = None,
) -> tuple[pd.DataFrame, int]:
    """Opponent-adjusted yards and EPA allowed per target by position group.

    ``positions`` maps ``player_id`` to ``position_group``. Units: RB/WR/TE =
    pass targets (attempts with a receiver); QB = QB dropbacks. Each unit's
    value is measured against the opposing offense's own season mean for the
    same group, then the defense's mean excess is shrunk toward zero (league
    average) by ``n / (n + k)``. Rank 1 = fewest adjusted EPA allowed (best
    defense). Returns the table and the count of unmapped targets.
    """

    k_by_group = shrinkage_units or POSITION_SHRINKAGE_UNITS
    group_map = positions.set_index("player_id")["position_group"]
    passes = plays.loc[plays["play_type"] == "pass"]

    targets = passes.loc[
        (passes["pass_attempt"] == 1) & passes["receiver_player_id"].notna()
    ].copy()
    targets["group"] = targets["receiver_player_id"].map(group_map)
    unmapped = int(targets["group"].isna().sum())
    targets = targets.loc[targets["group"].isin(("RB", "WR", "TE"))]
    targets["yards"] = targets["receiving_yards"].fillna(0.0)

    qb_units = passes.loc[passes["qb_dropback"] == 1].copy()
    qb_units["group"] = "QB"
    qb_units["yards"] = qb_units["passing_yards"].fillna(0.0)

    columns = ["defteam", "posteam", "group", "yards", "epa"]
    units = pd.concat([targets[columns], qb_units[columns]], ignore_index=True)
    units = units.loc[units["epa"].notna() & np.isfinite(units["epa"])]
    if units.empty:
        return pd.DataFrame(), unmapped

    baseline = units.groupby(["posteam", "group"])[["yards", "epa"]].transform("mean")
    units["yards_excess"] = units["yards"] - baseline["yards"]
    units["epa_excess"] = units["epa"] - baseline["epa"]
    league = units.groupby("group")[["yards", "epa"]].mean()

    grouped = units.groupby(["defteam", "group"]).agg(
        n=("epa", "size"),
        raw_yards=("yards", "mean"), raw_epa=("epa", "mean"),
        yards_excess=("yards_excess", "mean"), epa_excess=("epa_excess", "mean"),
    ).reset_index()
    shrink = grouped["n"] / (grouped["n"] + grouped["group"].map(k_by_group))
    grouped["adj_yards_allowed"] = (
        grouped["group"].map(league["yards"]) + shrink * grouped["yards_excess"]
    )
    grouped["adj_epa_allowed"] = (
        grouped["group"].map(league["epa"]) + shrink * grouped["epa_excess"]
    )
    grouped["league_yards"] = grouped["group"].map(league["yards"])
    grouped["league_epa"] = grouped["group"].map(league["epa"])
    ranked = [
        add_rank(part, "adj_epa_allowed", higher_is_better=False, rank_column="rank")
        for _, part in grouped.groupby("group")
    ]
    result = pd.concat(ranked, ignore_index=True)
    result["group"] = pd.Categorical(result["group"], POSITION_GROUPS, ordered=True)
    return (
        result.sort_values(["group", "rank"]).reset_index(drop=True),
        unmapped,
    )


# ------------------------------------------------------------------------ PROE
def _proe_design(plays: pd.DataFrame) -> pd.DataFrame:
    down = plays["down"]
    return pd.DataFrame({
        "down_2": (down == 2).astype(float),
        "down_3": (down == 3).astype(float),
        "down_4": (down == 4).astype(float),
        "ydstogo": plays["ydstogo"].clip(0, 20).astype(float),
        "score_differential": plays["score_differential"].clip(-21, 21).astype(float),
        "fraction_game_remaining": (
            plays["game_seconds_remaining"].clip(0, 3600) / 3600.0
        ),
    }, index=plays.index)[list(PROE_FEATURES)]


def _proe_usable(plays: pd.DataFrame) -> pd.DataFrame:
    needed = ["down", "ydstogo", "score_differential", "game_seconds_remaining"]
    missing = [c for c in needed + ["qb_dropback"] if c not in plays.columns]
    if missing:
        raise MetricUnavailable(
            f"PROE needs archived columns that are missing: {missing}."
        )
    return plays.dropna(subset=needed + ["qb_dropback"])


def fit_expected_pass_model(train_plays: pd.DataFrame):
    """Fit logistic regression for P(pass) on down, distance, score, time."""

    from sklearn.linear_model import LogisticRegression

    usable = _proe_usable(train_plays)
    target = (usable["qb_dropback"] == 1).astype(int)
    if usable.empty or target.nunique() < 2:
        raise MetricUnavailable("Training plays need both passes and runs.")
    model = LogisticRegression(max_iter=1000)
    model.fit(_proe_design(usable), target)
    return model


def proe_by_team(
    plays: pd.DataFrame,
    model,
    *,
    last_games: int = 5,
) -> pd.DataFrame:
    """PROE (percentage points) per team: season and last ``last_games`` games.

    PROE = actual pass rate - mean expected pass probability over the same
    plays. Pass = QB dropback (includes sacks and scrambles).
    """

    usable = _proe_usable(plays).copy()
    usable["expected_pass"] = model.predict_proba(_proe_design(usable))[:, 1]
    usable["is_pass"] = (usable["qb_dropback"] == 1).astype(float)
    per_game = usable.groupby(["posteam", "week", "game_id"], as_index=False).agg(
        plays=("is_pass", "size"),
        passes=("is_pass", "sum"),
        expected_passes=("expected_pass", "sum"),
    )

    def summarize(frame: pd.DataFrame) -> pd.Series:
        plays_n = frame["plays"].sum()
        return pd.Series({
            "plays": plays_n,
            "pass_rate": frame["passes"].sum() / plays_n,
            "expected_pass_rate": frame["expected_passes"].sum() / plays_n,
        })

    season = per_game.groupby("posteam").apply(summarize, include_groups=False)
    recent = per_game.sort_values("week").groupby("posteam").tail(last_games)
    last = recent.groupby("posteam").apply(summarize, include_groups=False)
    season["season_proe"] = 100 * (season["pass_rate"] - season["expected_pass_rate"])
    last["last_proe"] = 100 * (last["pass_rate"] - last["expected_pass_rate"])
    result = season[["plays", "season_proe"]].join(
        last[["plays", "last_proe"]].rename(columns={"plays": "last_plays"})
    ).rename_axis("team").reset_index()
    return add_rank(result, "season_proe", higher_is_better=True)


def proe_training_seasons(season: int, first_season: int = 2016) -> list[int]:
    """Earlier seasons only, most recent ``PROE_MAX_TRAINING_SEASONS``."""

    earlier = list(range(first_season, season))
    return earlier[-PROE_MAX_TRAINING_SEASONS:]


def build_proe(
    season: int,
    plays: pd.DataFrame,
    load_training_plays: Callable[[int], pd.DataFrame],
) -> tuple[pd.DataFrame, list[int]]:
    """Train on earlier seasons only, then score ``season``'s plays."""

    seasons = proe_training_seasons(season)
    if not seasons:
        raise MetricUnavailable("No earlier archived season exists to train on.")
    training = pd.concat(
        [load_training_plays(year) for year in seasons], ignore_index=True
    )
    if (training["season"] >= season).any():
        raise ValueError("PROE training data must come from earlier seasons.")
    return proe_by_team(plays, fit_expected_pass_model(training)), seasons
