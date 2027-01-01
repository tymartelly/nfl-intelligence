"""Current-season chronological baseline evaluation."""

import pandas as pd

from nba.features.season_baselines import (
    load_season_history,
    TARGETS,
)

MIN_GAMES = 5

METHODS = (
    "season_average",
    "last_five",
    "current_team_average",
)


def evaluate_baselines(history):

    results = []

    for player_id, games in history.groupby("player_id"):

        games = games.sort_values(
            ["game_date", "game_id"]
        )

        for game in games.itertuples():

            prior = games[
                games["game_date"] < game.game_date
            ]

            if len(prior) < MIN_GAMES:
                continue

            current_team = prior[
                prior["team_id"] == game.team_id
            ]

            samples = {
                "season_average": prior,
                "last_five": prior.tail(5),
                "current_team_average": current_team,
            }

            for method, sample in samples.items():

                if len(sample) < MIN_GAMES:
                    continue

                for target in TARGETS:

                    prediction = float(
                        sample[target].mean()
                    )

                    actual = float(
                        getattr(game, target)
                    )

                    error = prediction - actual

                    results.append({
                        "season": "2026-27",
                        "game_id": game.game_id,
                        "player_id": player_id,
                        "game_date": game.game_date,
                        "target": target,
                        "method": method,
                        "prior_games": len(sample),
                        "latest_history_date":
                            sample["game_date"].max(),
                        "prediction": prediction,
                        "actual": actual,
                        "error": error,
                        "absolute_error": abs(error),
                        "squared_error": error ** 2,
                    })

    return pd.DataFrame(results)


def summarize_benchmarks(results):

    summary = results.groupby(
        ["target", "method"]
    ).agg(
        observations=("actual", "size"),
        actual_mean=("actual", "mean"),
        prediction_mean=("prediction", "mean"),
        mae=("absolute_error", "mean"),
        mse=("squared_error", "mean"),
        bias=("error", "mean"),
    ).reset_index()

    summary["rmse"] = summary["mse"] ** 0.5

    summary["brier_score"] = summary["mse"].where(
        summary["target"].isin(["dd", "td"])
    )

    return summary
