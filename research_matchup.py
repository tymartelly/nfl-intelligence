"""Phase 2 research views: matchup sheet and consistency (hit-rate) sheet.

Pure functions over the shared filtered plays from ``research_pbp``. Lines are
typed by the user; no betting data is read or fetched.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import research_metrics as rm

STATS: dict[str, tuple[str, str, str]] = {
    # label: (player id column, yards column, filter on play)
    "Passing yards": ("passer_player_id", "passing_yards", "pass_attempt"),
    "Rushing yards": ("rusher_player_id", "rushing_yards", "rush_attempt"),
    "Receiving yards": ("receiver_player_id", "receiving_yards", "pass_attempt"),
}
DEPTH_BUCKETS = (
    ("Behind LOS (<0)", -np.inf, 0),
    ("Short (0-9)", 0, 10),
    ("Deep (10+)", 10, np.inf),
)
LOCATIONS = ("left", "middle", "right")


def team_profile(plays: pd.DataFrame) -> pd.DataFrame:
    """One row per team with Phase 1 metrics and 32-team ranks (1 = best)."""

    table = rm.success_rate_by_season(plays)
    for part in (
        rm.wepa_style_by_team(plays),
        rm.cpoe_by_team(plays),
        rm.adot_by_team(plays),
        rm.pressure_proxy_by_team(plays),
    ):
        table = table.merge(part, on="team", how="left", suffixes=("", "_dup"))
    table = table[[c for c in table.columns if not c.endswith("_dup")]]
        # Rank EPA per play using the existing matchup data.
    table["off_epa_per_play_rank"] = (
        table["off_epa_per_play"]
        .rank(method="min", ascending=False)
        .astype("Int64")
    )

    table["def_epa_per_play_rank"] = (
        table["def_epa_per_play"]
        .rank(method="min", ascending=True)
        .astype("Int64")
    )
        # Rank defensive average depth of target allowed.
    table["def_adot_rank"] = (
        table["def_adot"]
        .rank(method="min", ascending=True)
        .astype("Int64")
    )
    dropbacks = plays.loc[plays["qb_dropback"] == 1]
    rushes = plays.loc[plays["rush_attempt"] == 1]
    for side, col in (("off", "posteam"), ("def", "defteam")):
        db = dropbacks.groupby(col).size()
        ru = rushes.groupby(col).size().reindex(db.index, fill_value=0)
        run_share = (ru / (ru + db)).rename(f"{side}_run_share")
        table = table.merge(
            run_share.rename_axis("team").reset_index(), on="team", how="left"
        )
    return table


def zone_table(plays: pd.DataFrame, team: str, side: str) -> pd.DataFrame:
    """Pass-attempt shares by ``pass_location`` x air-yard depth for one team.

    ``side`` is ``"offense"`` (team's attempts) or ``"defense"`` (attempts
    faced). Denominator: attempts with a recorded location and air yards.
    Rows are depth buckets; ``n`` and ``share`` are per cell.
    """

    column = "posteam" if side == "offense" else "defteam"
    attempts = plays.loc[
        (plays[column] == team)
        & (plays["pass_attempt"] == 1)
        & plays["pass_location"].isin(LOCATIONS)
        & plays["air_yards"].notna()
    ]
    total = len(attempts)
    rows = []
    for label, low, high in DEPTH_BUCKETS:
        in_bucket = attempts.loc[
            (attempts["air_yards"] >= low) & (attempts["air_yards"] < high)
        ]
        row = {"depth": label}
        for location in LOCATIONS:
            n = int((in_bucket["pass_location"] == location).sum())
            row[f"{location}_n"] = n
            row[f"{location}_share"] = n / total if total else np.nan
        rows.append(row)
    result = pd.DataFrame(rows)
    result.attrs["attempts"] = total
    return result


def player_game_values(
    plays: pd.DataFrame, player_id: str, stat: str
) -> pd.DataFrame:
    """Per-game yards for one player and stat, with the opponent.

    Games are those where the player appears in at least one filtered play
    for the stat. Garbage-time plays are excluded by the shared filter, so
    totals can be lower than official box-score totals.
    """

    id_col, yards_col, flag_col = STATS[stat]
    own = plays.loc[(plays[id_col] == player_id) & (plays[flag_col] == 1)]
    if own.empty:
        return pd.DataFrame(columns=["week", "game_id", "opponent", "value"])
    own = own.assign(value=own[yards_col].fillna(0.0))
    games = own.groupby(["week", "game_id"], as_index=False).agg(
        opponent=("defteam", "first"), value=("value", "sum")
    )
    return games.sort_values("week").reset_index(drop=True)


def hit_rate(
    plays: pd.DataFrame,
    player_id: str,
    stat: str,
    line: float,
    last_n: int,
) -> tuple[pd.DataFrame, dict[str, float | int]]:
    """Games over a user-entered ``line`` across the player's last ``last_n``.

    A game clears the line when its value is strictly greater than ``line``
    (a push is not a clear). Returns the game table and a summary with the
    cleared count, games counted, and rate (NaN with no games).
    """

    if last_n < 1:
        raise ValueError("last_n must be at least 1.")
    games = player_game_values(plays, player_id, stat).tail(last_n).copy()
    games["cleared"] = games["value"] > line
    n = len(games)
    cleared = int(games["cleared"].sum())
    return games, {
        "games": n,
        "cleared": cleared,
        "rate": cleared / n if n else float("nan"),
    }


def player_options(plays: pd.DataFrame, stat: str, min_games: int = 1) -> list[str]:
    """Player ids with at least ``min_games`` games for ``stat``, most volume first."""

    id_col, yards_col, flag_col = STATS[stat]
    rows = plays.loc[(plays[flag_col] == 1) & plays[id_col].notna()]
    grouped = rows.groupby(id_col).agg(
        games=("game_id", "nunique"), volume=(yards_col, "sum")
    )
    grouped = grouped.loc[grouped["games"] >= min_games]
    return list(grouped.sort_values("volume", ascending=False).index)
