
import json
import hashlib
import joblib
import numpy as np
import pandas as pd

from pathlib import Path

from nba.config import NBA_DATA_DIR, NBA_SEASON

from nba.features.feature_registry import (
    RESEARCH_CANDIDATE_FEATURES,
    STRICT_APPROVED_FEATURES,
    TRAINING_APPROVED,
)

COMPONENTS = (
    "pts", "ast", "reb", "fg3m", "stl", "blk",
)

TARGETS = (
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td",
)

METHODS = {
    "pts": "random_forest",
    "ast": "current_team_average",
    "reb": "hist_gradient_boosting",
    "fg3m": "season_average",
    "stl": "random_forest",
    "blk": "season_average",
}

MIN_PRIOR_GAMES = 5


def fingerprint(path):

    with open(path, "rb") as handle:

        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()


class UnifiedProjectionEngine:

    def __init__(self):

        reports = NBA_DATA_DIR / "reports"

        pointer = json.loads(
            (reports / "nba09_registry_latest.json")
            .read_text(encoding="utf-8")
        )

        path = Path(pointer["registry_path"])

        if fingerprint(path) != pointer["registry_sha256"]:
            raise RuntimeError("Registry fingerprint mismatch")

        self.registry = json.loads(
            path.read_text(encoding="utf-8")
        )

        if self.registry["season"] != NBA_SEASON:
            raise ValueError("Registry season mismatch")

        if NBA_SEASON != "2026-27":
            raise ValueError("Unsupported season")

        if STRICT_APPROVED_FEATURES or TRAINING_APPROVED:
            raise RuntimeError("Unexpected strict gate state")

        self.features = list(
            RESEARCH_CANDIDATE_FEATURES
        )

        if self.features != self.registry["feature_columns"]:
            raise ValueError("Feature schema mismatch")

        self.models = {}

        for target, method in METHODS.items():

            if method.endswith("_average"):
                continue

            key = target + ":" + method

            artifact = self.registry[
                "model_artifacts"
            ][key]

            path = Path(artifact["path"])

            if fingerprint(path) != artifact["sha256"]:
                raise RuntimeError(
                    "Model fingerprint mismatch: " + key
                )

            model = joblib.load(path)

            if list(model.feature_names_in_) != self.features:
                raise ValueError(
                    "Model feature mismatch: " + key
                )

            self.models[target] = model

    def project_research(self, candidates, history):

        candidates = candidates.copy()
        history = history.copy()

        keys = ["game_id", "player_id"]

        required = set(self.features) | {
            "season", "game_id", "player_id",
            "team_id", "game_date",
        }

        if required - set(candidates.columns):
            raise ValueError("Missing candidate columns")

        if candidates.empty:
            raise ValueError("Empty candidate dataset")

        if candidates.duplicated(keys).any():
            raise ValueError("Duplicate candidate keys")

        if history.duplicated(keys).any():
            raise ValueError("Duplicate historical outcomes")

        for frame in [candidates, history]:

            if not frame["season"].eq(NBA_SEASON).all():
                raise ValueError("Cross-season input")

            if not frame["game_id"].astype(str).str.startswith(
                "00226"
            ).all():
                raise ValueError("Invalid game identifier")

            frame["game_date"] = pd.to_datetime(
                frame["game_date"]
            ).dt.normalize()

        X = candidates[self.features].apply(
            pd.to_numeric, errors="raise"
        )

        if np.isinf(X.to_numpy(dtype=float)).any():
            raise ValueError("Infinite feature value")

        output = candidates[
            keys + ["season", "team_id", "game_date"]
        ].copy()

        output["prior_player_games"] = candidates[
            "prior_player_games"
        ].fillna(0)

        eligible = (
            output["prior_player_games"] >= MIN_PRIOR_GAMES
        )

        for target in COMPONENTS:

            method = METHODS[target]

            if target in self.models:

                values = self.models[target].predict(X)

            elif method == "season_average":

                values = candidates[
                    f"season_{target}_mean"
                ].to_numpy(dtype=float)

            else:

                values = np.full(
                    len(candidates), np.nan
                )

                for i, row in enumerate(
                    candidates.itertuples(index=False)
                ):

                    prior = history[
                        (history["player_id"] == row.player_id)
                        & (
                            history["game_date"]
                            < row.game_date
                        )
                    ]

                    current_team = prior[
                        prior["team_id"] == row.team_id
                    ]

                    if len(current_team) >= MIN_PRIOR_GAMES:

                        values[i] = current_team[target].mean()

                    elif len(prior):

                        values[i] = prior[target].mean()

            values = np.maximum(
                np.asarray(values, dtype=float), 0
            )

            values[~eligible.to_numpy()] = np.nan

            output[target + "_projection"] = values

            output[target + "_method"] = method

        output["pra_projection"] = (
            output["pts_projection"]
            + output["ast_projection"]
            + output["reb_projection"]
        )

        output["pra_method"] = "COMPONENT_SUM"

        output["dd_probability"] = np.nan
        output["td_probability"] = np.nan

        output["dd_method"] = "JOINT_DISTRIBUTION_PENDING"
        output["td_method"] = "JOINT_DISTRIBUTION_PENDING"

        output["prediction_status"] = np.where(
            eligible,
            "EXPERIMENTAL_RESEARCH_ONLY",
            "INSUFFICIENT_HISTORY",
        )

        output["availability_status"] = "UNVERIFIED"

        output["conditional_on_playing"] = True

        output["live_inference_enabled"] = False

        output["strict_validated"] = False

        output["model_version"] = self.registry[
            "model_version"
        ]

        return output
