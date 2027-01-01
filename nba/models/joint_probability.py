
import numpy as np
import pandas as pd

COMPONENTS = (
    "pts", "ast", "reb", "fg3m", "stl", "blk",
)

THRESHOLDS = {
    "pts": tuple(range(5, 51, 5)),
    "ast": tuple(range(1, 16)),
    "reb": tuple(range(1, 21)),
    "pra": tuple(range(10, 61, 5)),
    "fg3m": tuple(range(1, 11)),
    "stl": tuple(range(1, 7)),
    "blk": tuple(range(1, 7)),
    "dd": (1,),
    "td": (1,),
}

METHODS = {
    "pts": "random_forest",
    "ast": "current_team_average",
    "reb": "hist_gradient_boosting",
    "fg3m": "season_average",
    "stl": "random_forest",
    "blk": "season_average",
}

SIMULATIONS = 10000


def build_residual_library(selection):

    selection = selection.copy()

    keys = ["game_id", "player_id"]

    if not selection["game_id"].astype(str).str.startswith(
        "00226"
    ).all():
        raise ValueError("Cross-season calibration data")

    frames = []

    for target in COMPONENTS:

        rows = selection[
            (selection["target"] == target)
            & (selection["method"] == METHODS[target])
        ].copy()

        if rows.duplicated(keys).any():
            raise ValueError("Duplicate calibration records")

        rows[target] = (
            rows["actual"] - rows["prediction"]
        )

        frames.append(rows[keys + [target]])

    library = frames[0]

    for frame in frames[1:]:

        library = library.merge(
            frame,
            on=keys,
            validate="one_to_one",
        )

    values = library[list(COMPONENTS)].to_numpy(
        dtype=float
    )

    if len(values) < 500:
        raise ValueError("Insufficient calibration history")

    if not np.isfinite(values).all():
        raise ValueError("Invalid residuals")

    return library


class JointProbabilityEngine:

    def __init__(self, residual_library):

        self.residuals = residual_library[
            list(COMPONENTS)
        ].to_numpy(dtype=float)

        if len(self.residuals) < 500:
            raise ValueError("Insufficient residuals")

        if not np.isfinite(self.residuals).all():
            raise ValueError("Invalid residuals")

    def simulate(self, projections, seed=42):

        means = np.array(
            [projections[t] for t in COMPONENTS],
            dtype=float,
        )

        if not np.isfinite(means).all():
            raise ValueError("Invalid projections")

        if (means < 0).any():
            raise ValueError("Negative projections")

        rng = np.random.default_rng(seed)

        indexes = rng.integers(
            0,
            len(self.residuals),
            size=SIMULATIONS,
        )

        draws = np.maximum(
            np.rint(
                means + self.residuals[indexes]
            ),
            0,
        ).astype(np.int64)

        result = {
            target: draws[:, i]
            for i, target in enumerate(COMPONENTS)
        }

        # Three made threes require at least nine points.
        result["fg3m"] = np.minimum(
            result["fg3m"],
            result["pts"] // 3,
        )

        result["pra"] = (
            result["pts"]
            + result["ast"]
            + result["reb"]
        )

        qualifying = sum(
            (result[target] >= 10).astype(int)
            for target in (
                "pts", "ast", "reb", "stl", "blk"
            )
        )

        result["dd"] = (qualifying >= 2).astype(int)
        result["td"] = (qualifying >= 3).astype(int)

        return result

    def probability(self, draws, target, threshold):

        if target not in THRESHOLDS:
            raise ValueError("Unsupported target")

        threshold = float(threshold)

        if not np.isfinite(threshold) or threshold <= 0:
            raise ValueError("Invalid threshold")

        if target in ("dd", "td") and threshold != 1:
            raise ValueError("Binary threshold must be one")

        return float(
            np.mean(draws[target] >= threshold)
        )

    def summarize(self, draws):

        rows = []

        for target, thresholds in THRESHOLDS.items():

            values = draws[target]

            for threshold in thresholds:

                probability = self.probability(
                    draws, target, threshold
                )

                rows.append({
                    "target": target,
                    "threshold": threshold,
                    "probability_yes": probability,
                    "probability_no": 1 - probability,
                    "simulation_mean": float(
                        np.mean(values)
                    ),
                    "interval_80_lower": float(
                        np.quantile(values, 0.10)
                    ),
                    "interval_80_upper": float(
                        np.quantile(values, 0.90)
                    ),
                    "simulations": len(values),
                    "validation_status":
                        "EXPERIMENTAL_UNCALIBRATED",
                })

        return pd.DataFrame(rows)
