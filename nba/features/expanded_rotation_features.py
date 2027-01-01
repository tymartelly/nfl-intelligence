import numpy as np
import pandas as pd

SEASON = "2026-27"
WINDOWS = (3, 5, 10)
HALF_LIFE_DAYS = 7

STATS = [
    "points",
    "assists",
    "rebounds",
    "three_pointers_made",
    "steals",
    "blocks",
    "field_goals_attempted",
    "three_pointers_attempted",
    "free_throws_attempted",
]

def weighted_mean(values, weights):

    values = np.asarray(values, dtype=float)
    weights = np.asarray(weights, dtype=float)

    valid = np.isfinite(values) & np.isfinite(weights)

    if not valid.any() or weights[valid].sum() <= 0:
        return np.nan

    return np.average(
        values[valid],
        weights=weights[valid],
    )


def build_rotation_features(history, candidates):

    history = history.copy()
    candidates = candidates.copy()

    for frame in [history, candidates]:

        assert frame["season"].eq(SEASON).all()

        assert frame["game_id"].str.startswith(
            "00226"
        ).all()

        assert not frame.duplicated(
            ["game_id", "player_id"]
        ).any()

        frame["game_date"] = pd.to_datetime(
            frame["game_date"]
        ).dt.normalize()

    history = history.sort_values(
        ["game_date", "game_id"]
    )

    groups = {
        key: frame
        for key, frame in history.groupby("player_id")
    }

    results = []

    for candidate in candidates.itertuples(index=False):

        row = {
            "game_id": candidate.game_id,
            "player_id": candidate.player_id,
        }

        player = groups.get(candidate.player_id)

        if player is None:
            results.append(row)
            continue

        prior = player[
            player["game_date"] < candidate.game_date
        ]

        for window in WINDOWS:

            recent = prior.tail(window)
            prefix = f"v2_rotation_l{window}"

            row[f"{prefix}_games"] = len(recent)

            if recent.empty:
                continue

            age = (
                candidate.game_date - recent["game_date"]
            ).dt.days.to_numpy(dtype=float)

            weights = np.exp2(
                -age / HALF_LIFE_DAYS
            )

            minutes = recent["minutes"].to_numpy(
                dtype=float
            )

            row[f"{prefix}_minutes_ewm"] = weighted_mean(
                minutes, weights
            )

            row[f"{prefix}_minutes_std"] = (
                recent["minutes"].std()
            )

            row[f"{prefix}_minutes_min"] = (
                recent["minutes"].min()
            )

            row[f"{prefix}_minutes_max"] = (
                recent["minutes"].max()
            )

            row[f"{prefix}_usage_ewm"] = weighted_mean(
                recent["usage_percentage"],
                weights,
            )

            for stat in STATS:

                values = recent[stat].to_numpy(
                    dtype=float
                )

                valid = (
                    np.isfinite(values)
                    & np.isfinite(minutes)
                    & (minutes > 0)
                )

                denominator = np.sum(
                    minutes[valid] * weights[valid]
                )

                rate = (
                    np.sum(values[valid] * weights[valid])
                    / denominator
                    if denominator > 0
                    else np.nan
                )

                row[f"{prefix}_{stat}_per_min"] = rate

                row[f"{prefix}_{stat}_per36"] = (
                    rate * 36
                )

        if not prior.empty:

            row["v2_rotation_latest_history_date"] = (
                prior["game_date"].max()
            )

        results.append(row)

    output = pd.DataFrame(results)

    assert len(output) == len(candidates)

    return output

