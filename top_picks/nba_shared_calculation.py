import numpy as np
from nba.prediction_dashboard import COMPONENTS
from nba.calibration.dashboard_adapter import calculate_projection

def calculate_all(game, player, lines, minutes, point_data, targets):
    predictions, hit_probabilities, hit_thresholds = {}, {}, {}
    warning = None
    method = "Provisional calibrated"

    try:

        point_rows = point_data[
            point_data["game_id"].eq(game)
            & point_data["player_id"].eq(player)
        ]

        assert len(point_rows) == 1

        point_row = point_rows.iloc[0]

        means = {
            component: float(
                point_row[component + "_projection"]
            )
            for component in COMPONENTS
        }

        for target in targets:

            result = calculate_projection(
                game,
                player,
                target,
                means,
                minutes,
                method,
                80,
            )

            predictions[target] = float(
                result["projection"]
            )

            hit_probabilities[target] = float(
                result["hit_probability"]
            )

            hit_thresholds[target] = int(
                result["hit_threshold"]
            )

    except Exception as exc:

        warning = str(exc)

        method = "Original V1 fallback"

        # Keep all nine targets on the same engine.
        predictions = {}
        hit_probabilities = {}
        hit_thresholds = {}

        for target in targets:

            target_lines = lines[
                lines["target"].eq(target)
            ]

            predictions[target] = (
                float(
                    target_lines.iloc[0]["simulation_mean"]
                )
                if not target_lines.empty
                else np.nan
            )

    return dict(predictions=predictions, hit_probabilities=hit_probabilities, hit_thresholds=hit_thresholds, method=method, warning=warning)
