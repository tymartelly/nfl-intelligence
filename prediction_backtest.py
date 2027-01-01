"""Leakage-aware walk-forward model evaluation for offline research."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MODEL_VERSION = "nfl-team-logistic-v1"
LOGISTIC_C_GRID = (0.1, 1.0, 10.0)


@dataclass(frozen=True)
class EloConfig:
    """Explicit Elo parameters; tune only on development seasons."""

    k_factor: float
    home_advantage: float
    season_reversion: float
    base_rating: float = 1500.0
    scale: float = 400.0

    def __post_init__(self) -> None:
        if self.k_factor <= 0 or self.scale <= 0:
            raise ValueError("Elo K-factor and scale must be positive.")
        if self.season_reversion < 0 or self.season_reversion > 1:
            raise ValueError("Elo season_reversion must be between zero and one.")


ELO_MODEL_VERSION = "nfl-team-elo-v1"
FROZEN_ELO_CONFIG = EloConfig(
    k_factor=24.0,
    home_advantage=0.0,
    season_reversion=0.5,
)


@dataclass(frozen=True)
class BacktestResult:
    """Model metrics, feature ablations, and season coverage."""

    status: str
    seasons: tuple[int, ...]
    training_seasons: tuple[int, ...]
    tuning_seasons: tuple[int, ...]
    final_season: int | None
    selected_feature_groups: tuple[str, ...]
    ablations: tuple[Mapping[str, Any], ...]
    final_metrics: Mapping[str, Any]
    final_predictions: tuple[Mapping[str, Any], ...]
    notes: tuple[str, ...]


def _validate_games(
    games: pd.DataFrame,
    feature_groups: Mapping[str, Sequence[str]],
) -> pd.DataFrame:
    """Validate labels, keys, timestamps, and numeric feature columns."""

    required = {
        "game_id",
        "season",
        "kickoff_utc",
        "home_team",
        "away_team",
        "target_home_win",
        "feature_cutoff_utc",
        "feature_available_at",
    }
    missing = required - set(games.columns)
    if missing:
        raise ValueError(f"Backtest input is missing columns: {sorted(missing)}")
    if games["game_id"].isna().any() or games["game_id"].duplicated().any():
        raise ValueError("Backtest input requires unique, non-missing game IDs.")
    if not bool(games["target_home_win"].dropna().isin([0, 1]).all()):
        raise ValueError("Targets must be binary home-win labels or null.")

    output = games.copy()
    output["season"] = pd.to_numeric(output["season"], errors="raise").astype(int)
    if "pbp_filter_version" in output:
        versions = output["pbp_filter_version"].dropna().astype(str).unique()
        if len(versions) > 1:
            raise ValueError("PBP feature-filter versions must match.")
    for column in ("kickoff_utc", "feature_cutoff_utc"):
        parsed = pd.to_datetime(output[column], utc=True, errors="coerce")
        if parsed.isna().any():
            raise ValueError(f"{column} must contain valid timezone-aware times.")
        output[column] = parsed
    if not (
        output["feature_cutoff_utc"]
        == output["kickoff_utc"] - pd.Timedelta(minutes=60)
    ).all():
        raise ValueError("Feature cutoffs must be exactly 60 minutes pre-kickoff.")
    feature_columns = {
        feature
        for columns in feature_groups.values()
        for feature in columns
    }
    feature_columns.update({"home_field"})
    absent_features = feature_columns - set(output.columns)
    if absent_features:
        raise ValueError(
            f"Backtest input is missing feature columns: {sorted(absent_features)}"
        )
    for column in feature_columns:
        output[column] = pd.to_numeric(output[column], errors="coerce")
    for row in output.to_dict("records"):
        timestamps = row["feature_available_at"]
        if not isinstance(timestamps, Mapping):
            raise ValueError("feature_available_at must be a mapping per game.")
        cutoff = row["feature_cutoff_utc"]
        for name, value in timestamps.items():
            if value is None:
                continue
            available_at = pd.to_datetime(value, utc=True, errors="coerce")
            if pd.isna(available_at) or available_at > cutoff:
                raise ValueError(
                    f"Feature {name!r} is available after its cutoff."
                )
        for name in feature_columns:
            if pd.notna(row[name]) and name not in timestamps:
                raise ValueError(
                    f"Feature {name!r} has a value without availability metadata."
                )
    return output


def calibration_table(
    actual: Sequence[int],
    probabilities: Sequence[float],
    bins: int = 5,
    minimum_bin_size: int = 1,
) -> list[dict[str, Any]]:
    """Return fixed-width calibration bins, merging sparse neighbors."""

    if bins < 2 or minimum_bin_size < 1:
        raise ValueError("At least two calibration bins are required.")
    labels = np.asarray(actual, dtype=int)
    probs = np.asarray(probabilities, dtype=float)
    if len(labels) != len(probs) or len(labels) == 0:
        raise ValueError("Calibration requires paired, non-empty predictions.")
    if not np.isfinite(probs).all() or ((probs < 0) | (probs > 1)).any():
        raise ValueError("Calibration probabilities must be finite in [0, 1].")
    edges = np.linspace(0.0, 1.0, bins + 1)
    assignments = np.minimum(
        np.digitize(probs, edges[1:-1], right=False),
        bins - 1,
    )
    if minimum_bin_size == 1:
        return [
            {
                "bin": f"{edges[index]:.1f}-{edges[index + 1]:.1f}",
                "count": int((assignments == index).sum()),
                "mean_probability": (
                    float(probs[assignments == index].mean())
                    if np.any(assignments == index)
                    else None
                ),
                "observed_home_win_rate": (
                    float(labels[assignments == index].mean())
                    if np.any(assignments == index)
                    else None
                ),
            }
            for index in range(bins)
        ]
    groups: list[list[int]] = [[index] for index in range(bins)]
    counts = [int((assignments == index).sum()) for index in range(bins)]
    while len(groups) > 1 and min(
        sum(counts[index] for index in group) for group in groups
    ) < minimum_bin_size:
        sparse_index = min(
            range(len(groups)),
            key=lambda index: (
                sum(counts[item] for item in groups[index]),
                index,
            ),
        )
        if sparse_index == 0:
            neighbor = 1
        elif sparse_index == len(groups) - 1:
            neighbor = sparse_index - 1
        else:
            left_count = sum(counts[item] for item in groups[sparse_index - 1])
            right_count = sum(counts[item] for item in groups[sparse_index + 1])
            neighbor = (
                sparse_index - 1
                if left_count <= right_count
                else sparse_index + 1
            )
        low, high = sorted((sparse_index, neighbor))
        groups[low] = groups[low] + groups[high]
        del groups[high]

    output: list[dict[str, Any]] = []
    for group in groups:
        selected = np.isin(assignments, group)
        first = min(group)
        last = max(group)
        output.append({
            "bin": f"{edges[first]:.1f}-{edges[last + 1]:.1f}",
            "count": int(selected.sum()),
            "mean_probability": float(probs[selected].mean()),
            "observed_home_win_rate": float(labels[selected].mean()),
        })
    return output


def probability_metrics(
    actual: Sequence[int],
    probabilities: Sequence[float],
    *,
    minimum_calibration_bin_size: int = 1,
) -> dict[str, Any]:
    """Calculate Brier score, log loss, and five-bin calibration."""

    labels = np.asarray(actual, dtype=int)
    probs = np.clip(np.asarray(probabilities, dtype=float), 1e-12, 1 - 1e-12)
    if len(labels) == 0 or len(labels) != len(probs):
        raise ValueError("Metrics require paired, non-empty predictions.")
    if not set(np.unique(labels)).issubset({0, 1}):
        raise ValueError("Metrics only support binary home-win labels.")
    return {
        "games": int(len(labels)),
        "brier": float(brier_score_loss(labels, probs)),
        "log_loss": float(log_loss(labels, probs, labels=[0, 1])),
        "calibration": calibration_table(
            labels,
            probs,
            bins=5,
            minimum_bin_size=minimum_calibration_bin_size,
        ),
    }


def _new_logistic(c_value: float = 1.0) -> Any:
    """Create the deterministic, fold-local median-impute logistic baseline."""

    if c_value <= 0 or not math_is_finite(c_value):
        raise ValueError("Logistic C must be finite and positive.")
    return make_pipeline(
        SimpleImputer(strategy="median", add_indicator=True),
        StandardScaler(),
        LogisticRegression(
            C=c_value,
            solver="lbfgs",
            max_iter=1000,
            random_state=0,
        ),
    )


def _fold_predictions(
    data: pd.DataFrame,
    train_seasons: Sequence[int],
    test_season: int,
    columns: Sequence[str],
    *,
    c_value: float = 1.0,
) -> tuple[np.ndarray, np.ndarray, list[dict[str, Any]]]:
    """Fit one expanding-season fold, imputing only from the training rows."""

    train = data.loc[
        data["season"].isin(train_seasons)
        & data["target_home_win"].notna()
    ]
    test = data.loc[
        (data["season"] == test_season)
        & data["target_home_win"].notna()
    ]
    if train.empty or test.empty:
        raise ValueError("Walk-forward fold has no train or test games.")
    if train["target_home_win"].nunique() != 2:
        raise ValueError("Training fold must contain both home-win outcomes.")
    estimator = _new_logistic(c_value)
    estimator.fit(
        train[list(columns)],
        train["target_home_win"].astype(int),
    )
    probabilities = estimator.predict_proba(test[list(columns)])[:, 1]
    actual = test["target_home_win"].astype(int).to_numpy()
    predictions = [
        {
            "game_id": str(row.game_id),
            "season": int(row.season),
            "week": int(row.week) if hasattr(row, "week") else None,
            "target_home_win": int(row.target_home_win),
            "p_home_win": float(probability),
        }
        for row, probability in zip(test.itertuples(), probabilities)
    ]
    return actual, probabilities, predictions


def _development_score(
    data: pd.DataFrame,
    tuning_seasons: Sequence[int],
    columns: Sequence[str],
    *,
    c_value: float = 1.0,
) -> float:
    """Average OOS log loss across development folds only."""

    losses = []
    seasons = sorted(data["season"].unique().tolist())
    for test_season in tuning_seasons:
        prior = [season for season in seasons if season < test_season]
        actual, probabilities, _ = _fold_predictions(
            data,
            prior,
            test_season,
            columns,
            c_value=c_value,
        )
        losses.append(float(log_loss(actual, probabilities, labels=[0, 1])))
    if not losses:
        raise ValueError("No development folds are available for tuning.")
    return float(np.mean(losses))


def _development_losses(
    data: pd.DataFrame,
    tuning_seasons: Sequence[int],
    columns: Sequence[str],
    *,
    c_value: float,
) -> tuple[dict[int, float], list[dict[str, Any]]]:
    """Return OOS log loss and predictions for development seasons only."""

    seasons = sorted(data["season"].unique().tolist())
    losses: dict[int, float] = {}
    predictions: list[dict[str, Any]] = []
    for test_season in tuning_seasons:
        prior = [season for season in seasons if season < test_season]
        actual, probabilities, fold_predictions = _fold_predictions(
            data,
            prior,
            test_season,
            columns,
            c_value=c_value,
        )
        losses[int(test_season)] = float(
            log_loss(actual, probabilities, labels=[0, 1])
        )
        predictions.extend(fold_predictions)
    if not losses:
        raise ValueError("No development folds are available for tuning.")
    return losses, predictions


def _one_standard_error_choice(
    candidates: Sequence[Mapping[str, Any]],
    *,
    complexity_key: Any,
) -> Mapping[str, Any]:
    """Choose the simplest candidate within one SE of the best mean loss."""

    if not candidates:
        raise ValueError("At least one tuning candidate is required.")
    best = min(candidates, key=lambda item: float(item["mean_log_loss"]))
    losses = np.asarray(list(best["season_losses"].values()), dtype=float)
    standard_error = (
        float(losses.std(ddof=1) / np.sqrt(len(losses)))
        if len(losses) > 1
        else 0.0
    )
    threshold = float(best["mean_log_loss"]) + standard_error
    eligible = [
        item
        for item in candidates
        if float(item["mean_log_loss"]) <= threshold
    ]
    return min(
        eligible,
        key=lambda item: (
            complexity_key(item),
            float(item["mean_log_loss"]),
        ),
    )


def expected_calibration_error(
    actual: Sequence[int],
    probabilities: Sequence[float],
    *,
    minimum_bin_size: int = 20,
) -> float:
    """Compute count-weighted ECE from fixed-width, merged bins."""

    labels = np.asarray(actual, dtype=int)
    probs = np.asarray(probabilities, dtype=float)
    bins = calibration_table(
        labels,
        probs,
        bins=5,
        minimum_bin_size=minimum_bin_size,
    )
    count = len(labels)
    return float(sum(
        row["count"]
        / count
        * abs(row["observed_home_win_rate"] - row["mean_probability"])
        for row in bins
    ))


def calibration_error_upper_bound(
    predictions: Sequence[Mapping[str, Any]],
    *,
    bootstrap_samples: int = 1000,
    seed: int = 0,
    model_version: str = MODEL_VERSION,
) -> dict[str, Any]:
    """Estimate a reproducible 95% ECE upper bound from dev-only OOS rows."""

    if bootstrap_samples < 100:
        raise ValueError("At least 100 bootstrap samples are required.")
    rows = list(predictions)
    if not rows:
        raise ValueError("Calibration bound requires development predictions.")
    actual = np.asarray(
        [int(row["target_home_win"]) for row in rows],
        dtype=int,
    )
    probabilities = np.asarray(
        [float(row["p_home_win"]) for row in rows],
        dtype=float,
    )
    if not np.isfinite(probabilities).all():
        raise ValueError("Calibration probabilities must be finite.")
    point_estimate = expected_calibration_error(actual, probabilities)

    groups: dict[tuple[int, int], list[int]] = {}
    for index, row in enumerate(rows):
        groups.setdefault(
            (int(row["season"]), int(row.get("week") or 0)),
            [],
        ).append(index)
    residuals = actual - probabilities
    residual_groups = [
        np.asarray(indices, dtype=int)
        for indices in groups.values()
        if len(indices) > 1
    ]
    intraclass_correlation = 0.0
    if len(residual_groups) >= 3:
        values = [residuals[index] for index in residual_groups]
        sizes = np.asarray([len(group) for group in residual_groups], dtype=float)
        group_means = np.asarray([value.mean() for value in values])
        total = sum(len(value) for value in values)
        cluster_count = len(values)
        grand_mean = float(np.concatenate(values).mean())
        between = float(
            np.sum(sizes * (group_means - grand_mean) ** 2)
            / max(cluster_count - 1, 1)
        )
        within_sum = sum(
            float(np.sum((value - group_mean) ** 2))
            for value, group_mean in zip(values, group_means)
        )
        within = within_sum / max(total - cluster_count, 1)
        size_factor = (
            total
            - float(np.sum(sizes**2)) / total
        ) / max(cluster_count - 1, 1)
        denominator = between + (size_factor - 1.0) * within
        if denominator > 0:
            intraclass_correlation = float(
                (between - within) / denominator
            )
    use_week_blocks = intraclass_correlation > 0 and len(groups) >= 3
    rng = np.random.default_rng(seed)
    bootstrap_values = np.empty(bootstrap_samples, dtype=float)
    if use_week_blocks:
        group_indices = list(groups.values())
        for draw in range(bootstrap_samples):
            selected_groups = rng.integers(
                0,
                len(group_indices),
                size=len(group_indices),
            )
            sample_indices = np.concatenate([
                np.asarray(group_indices[index], dtype=int)
                for index in selected_groups
            ])
            bootstrap_values[draw] = expected_calibration_error(
                actual[sample_indices],
                probabilities[sample_indices],
            )
        method = "season-week block bootstrap"
    else:
        for draw in range(bootstrap_samples):
            sample_indices = rng.integers(0, len(rows), size=len(rows))
            bootstrap_values[draw] = expected_calibration_error(
                actual[sample_indices],
                probabilities[sample_indices],
            )
        method = "game-level bootstrap"
    raw_upper = float(np.quantile(bootstrap_values, 0.95))
    return {
        "games": len(rows),
        "point_estimate_ece": point_estimate,
        "raw_95th_percentile": raw_upper,
        "floor": 0.03,
        "effective_bound": max(0.03, raw_upper),
        "bootstrap_samples": bootstrap_samples,
        "seed": seed,
        "model_version": model_version,
        "bootstrap_method": method,
        "within_week_residual_icc": intraclass_correlation,
        "season_week_clusters": len(groups),
    }


def elo_game_probabilities(
    games: pd.DataFrame,
    config: EloConfig,
) -> list[dict[str, Any]]:
    """Return pre-week Elo probabilities for completed and future games."""

    required = {
        "game_id",
        "season",
        "kickoff_utc",
        "home_team",
        "away_team",
        "home_field",
        "target_home_win",
    }
    missing = required - set(games.columns)
    if missing:
        raise ValueError(f"Elo input is missing columns: {sorted(missing)}")
    if games["game_id"].isna().any() or games["game_id"].duplicated().any():
        raise ValueError("Elo input requires unique, non-missing game IDs.")
    ordered = games.copy()
    ordered["kickoff_utc"] = pd.to_datetime(
        ordered["kickoff_utc"],
        utc=True,
        errors="raise",
    )
    ordered["season"] = pd.to_numeric(
        ordered["season"],
        errors="raise",
    ).astype(int)
    if "week" not in ordered.columns:
        ordered["week"] = (
            ordered["kickoff_utc"].dt.isocalendar().week.astype(int)
        )
    ordered["week"] = pd.to_numeric(
        ordered["week"],
        errors="raise",
    ).astype(int)
    if (ordered["week"] < 1).any():
        raise ValueError("Elo weeks must be positive integers.")
    if (
        ordered["home_team"].isna()
        | ordered["away_team"].isna()
        | ordered["home_team"].eq(ordered["away_team"])
    ).any():
        raise ValueError("Elo games require distinct home and away teams.")
    target_values = pd.to_numeric(
        ordered["target_home_win"],
        errors="coerce",
    )
    if not bool(target_values.dropna().isin([0, 1]).all()):
        raise ValueError("Elo labels must be binary or missing.")
    ordered["target_home_win"] = target_values
    ordered = ordered.sort_values(
        ["season", "week", "kickoff_utc", "game_id"],
        kind="stable",
    )
    ratings: dict[str, float] = {}
    previous_season: int | None = None
    predictions: list[dict[str, Any]] = []
    for (season_value, week_value), week_games in ordered.groupby(
        ["season", "week"],
        sort=True,
    ):
        season = int(season_value)
        if previous_season is not None and season != previous_season:
            ratings = {
                team: config.base_rating
                + (rating - config.base_rating)
                * (1 - config.season_reversion)
                for team, rating in ratings.items()
            }
        previous_season = season
        week_predictions: list[tuple[Any, float, float, float]] = []
        week_updates: dict[str, float] = {}
        for row in week_games.itertuples(index=False):
            home = str(row.home_team)
            away = str(row.away_team)
            home_rating = ratings.get(home, config.base_rating)
            away_rating = ratings.get(away, config.base_rating)
            home_field = float(row.home_field)
            if not math_is_finite(home_field) or home_field not in (0.0, 1.0):
                raise ValueError("Elo home_field must be zero or one.")
            exponent = (
                away_rating - home_rating - config.home_advantage * home_field
            ) / config.scale
            probability = 1 / (1 + 10 ** exponent)
            label = (
                None
                if pd.isna(row.target_home_win)
                else int(row.target_home_win)
            )
            week_predictions.append({
                "game_id": str(row.game_id),
                "season": season,
                "week": int(week_value),
                "target_home_win": label,
                "p_home_win": float(probability),
                "home_rating": float(home_rating),
                "away_rating": float(away_rating),
            })
            if label is not None:
                actual = label
                week_updates[home] = week_updates.get(home, 0.0) + (
                    config.k_factor * (actual - probability)
                )
                week_updates[away] = week_updates.get(away, 0.0) + (
                    config.k_factor * ((1 - actual) - (1 - probability))
                )
        predictions.extend(week_predictions)
        for team, update in week_updates.items():
            ratings[team] = ratings.get(team, config.base_rating) + update
    return predictions


def elo_walk_forward_predictions(
    games: pd.DataFrame,
    final_season: int | None,
    config: EloConfig,
    *,
    seasons_to_score: Sequence[int] | None = None,
) -> list[dict[str, Any]]:
    """Score completed games after predicting all games in each week."""

    score_seasons = (
        set(int(season) for season in seasons_to_score)
        if seasons_to_score is not None
        else ({int(final_season)} if final_season is not None else set())
    )
    return [
        {
            "game_id": row["game_id"],
            "season": row["season"],
            "week": row["week"],
            "target_home_win": row["target_home_win"],
            "p_home_win": row["p_home_win"],
        }
        for row in elo_game_probabilities(games, config)
        if row["season"] in score_seasons
        and row["target_home_win"] is not None
    ]


def math_is_finite(value: float) -> bool:
    """Check finite feature values without accepting NaN or infinity."""

    return bool(np.isfinite(value))


def run_walk_forward_backtest(
    games: pd.DataFrame,
    feature_groups: Mapping[str, Sequence[str]],
    elo_config: EloConfig,
    *,
    minimum_training_seasons: int = 3,
    include_gradient_boosting: bool = False,
) -> BacktestResult:
    """Tune feature groups on earlier seasons and evaluate the latest once.

    The latest season is held out from feature selection. Fewer than three
    prior training seasons is reported as preliminary; no forecast is stored.
    """

    if minimum_training_seasons < 3:
        raise ValueError("At least three training seasons are required.")
    data = _validate_games(games, feature_groups)
    data = data.loc[data["target_home_win"].notna()].copy()
    data["target_home_win"] = data["target_home_win"].astype(int)
    seasons = tuple(sorted(data["season"].unique().tolist()))
    if len(seasons) < minimum_training_seasons + 1:
        return BacktestResult(
            status="preliminary_insufficient_seasons",
            seasons=seasons,
            training_seasons=seasons[:-1],
            tuning_seasons=(),
            final_season=seasons[-1] if seasons else None,
            selected_feature_groups=(),
            ablations=(),
            final_metrics={},
            final_predictions=(),
            notes=(
                "At least three seasons before a held-out final season are "
                "required for a non-preliminary result.",
            ),
        )

    final_season = seasons[-1]
    earlier = seasons[:-1]
    tuning_seasons = earlier[minimum_training_seasons:]
    if not tuning_seasons:
        # With exactly three training seasons there is no separate season
        # available for feature selection, so report metrics as preliminary.
        selected_groups = tuple(feature_groups)
        selected_columns = tuple(dict.fromkeys(
            ["home_field"]
            + [
                feature
                for group in selected_groups
                for feature in feature_groups[group]
            ]
        ))
        actual, probabilities, predictions = _fold_predictions(
            data,
            earlier,
            final_season,
            selected_columns,
        )
        metrics = probability_metrics(actual, probabilities)
        return BacktestResult(
            status="preliminary_no_tuning_season",
            seasons=seasons,
            training_seasons=earlier,
            tuning_seasons=(),
            final_season=final_season,
            selected_feature_groups=selected_groups,
            ablations=(),
            final_metrics={"logistic": metrics},
            final_predictions=tuple(predictions),
            notes=(
                "The final season is held out, but feature selection could "
                "not be performed without a separate tuning season.",
            ),
        )

    selected_groups: list[str] = []
    selected_columns: list[str] = ["home_field"]
    ablations: list[Mapping[str, Any]] = []
    baseline_score = _development_score(
        data,
        tuning_seasons,
        selected_columns,
    )
    ablations.append({
        "group": "home_field_baseline",
        "development_log_loss": baseline_score,
        "improved": True,
        "retained": True,
    })
    for group, group_columns in feature_groups.items():
        candidate_columns = list(dict.fromkeys(
            selected_columns + list(group_columns)
        ))
        candidate_score = _development_score(
            data,
            tuning_seasons,
            candidate_columns,
        )
        improved = candidate_score < baseline_score
        ablations.append({
            "group": group,
            "development_log_loss": candidate_score,
            "log_loss_change": candidate_score - baseline_score,
            "improved": improved,
            "retained": improved,
        })
        if improved:
            selected_groups.append(group)
            selected_columns = candidate_columns
            baseline_score = candidate_score

    actual, probabilities, predictions = _fold_predictions(
        data,
        earlier,
        final_season,
        selected_columns,
    )
    final_metrics: dict[str, Any] = {
        "logistic_regression": probability_metrics(actual, probabilities),
    }
    elo_predictions = elo_walk_forward_predictions(
        data,
        final_season,
        elo_config,
    )
    if elo_predictions:
        final_metrics["elo"] = probability_metrics(
            [row["target_home_win"] for row in elo_predictions],
            [row["p_home_win"] for row in elo_predictions],
        )
    if "p_market_home" in data.columns and "market_source" in data.columns:
        final_market = data.loc[
            (data["season"] == final_season)
            & data["market_source"].eq("kalshi")
            & data["p_market_home"].notna()
        ]
        if not final_market.empty:
            model_by_game = {
                row["game_id"]: row["p_home_win"]
                for row in predictions
            }
            comparable = final_market.loc[
                final_market["game_id"].astype(str).isin(model_by_game)
            ]
            market_metrics = probability_metrics(
                comparable["target_home_win"].astype(int),
                comparable["p_market_home"].astype(float),
            )
            model_brier = brier_score_loss(
                comparable["target_home_win"].astype(int),
                comparable["game_id"].astype(str).map(model_by_game).astype(float),
            )
            final_metrics["kalshi_market"] = market_metrics
            final_metrics["kalshi_brier_skill"] = (
                1 - model_brier / market_metrics["brier"]
                if market_metrics["brier"] > 0
                else None
            )

    if include_gradient_boosting:
        train = data.loc[data["season"].isin(earlier)]
        test = data.loc[data["season"] == final_season]
        estimator = make_pipeline(
            SimpleImputer(strategy="median", add_indicator=True),
            HistGradientBoostingClassifier(
                random_state=0,
                max_iter=100,
                l2_regularization=1.0,
            ),
        )
        estimator.fit(
            train[selected_columns],
            train["target_home_win"],
        )
        boosted = estimator.predict_proba(test[selected_columns])[:, 1]
        final_metrics["gradient_boosting"] = probability_metrics(
            test["target_home_win"].astype(int),
            boosted,
        )

    return BacktestResult(
        status="evaluated_latest_season_once",
        seasons=seasons,
        training_seasons=earlier,
        tuning_seasons=tuple(tuning_seasons),
        final_season=final_season,
        selected_feature_groups=tuple(selected_groups),
        ablations=tuple(ablations),
        final_metrics=final_metrics,
        final_predictions=tuple(predictions),
        notes=(
            "Feature selection uses only development seasons; the latest "
            "season is used once for final metrics.",
            "Market metrics are N/A unless all included market prices are "
            "Kalshi probabilities.",
        ),
    )

def run_archived_team_backtest(
    connection: Any,
    *,
    start_season: int = 2016,
    final_season: int = 2025,
    config_grid: Sequence[Any] | None = None,
    elo_config_grid: Sequence[EloConfig] | None = None,
) -> dict[str, Any]:
    """Tune on earlier seasons and evaluate the final season exactly once.

    All PBP-derived features use the same archived-source filter. The caller
    receives a preliminary report because current source files are not
    historical point-in-time vintages.
    """

    from prediction_features import (
        TeamFeatureConfig,
        build_historical_feature_rows_from_data,
        build_team_game_table,
        default_team_feature_config_grid,
        default_team_feature_groups,
    )

    if final_season <= start_season:
        raise ValueError("The final season must follow the training start.")
    if config_grid is None:
        config_grid = default_team_feature_config_grid()
    if not config_grid:
        raise ValueError("At least one team-feature configuration is required.")
    if any(not isinstance(item, TeamFeatureConfig) for item in config_grid):
        raise TypeError("config_grid values must be TeamFeatureConfig instances.")

    team_games, diagnostics = build_team_game_table(
        connection,
        start_season=start_season,
        end_season=final_season,
    )
    schedules = connection.execute(
        """
        SELECT
            game_id, season, week, game_type, gameday, gametime,
            home_team, away_team, home_score, away_score,
            home_rest, away_rest, location
        FROM schedules
        WHERE season BETWEEN ? AND ?
          AND game_type = 'REG'
          AND home_score IS NOT NULL
          AND away_score IS NOT NULL
        ORDER BY season, week, game_id
        """,
        [start_season, final_season],
    ).df()
    if schedules.empty or schedules["season"].nunique() < 4:
        raise ValueError(
            "At least four completed regular seasons are required for "
            "development tuning and a held-out final season."
        )
    schedules["season"] = pd.to_numeric(
        schedules["season"],
        errors="raise",
    ).astype(int)
    schedules["week"] = pd.to_numeric(
        schedules["week"],
        errors="raise",
    ).astype(int)
    seasons = tuple(sorted(schedules["season"].unique().tolist()))
    if seasons[-1] != final_season:
        raise ValueError(
            f"Requested final season {final_season} is not the latest "
            "completed season in the selected schedule range."
        )
    training_seasons = seasons[:-1]
    minimum_training_seasons = 3
    tuning_seasons = training_seasons[minimum_training_seasons:]
    if not tuning_seasons:
        raise ValueError("No development seasons are available after warm-up.")
    development_schedules = schedules.loc[
        schedules["season"] < final_season
    ].copy()
    feature_groups = default_team_feature_groups()
    team_columns = list(feature_groups["team_efficiency"])
    team_candidates: list[dict[str, Any]] = []
    feature_tuning_variants = 0

    for config in config_grid:
        development_rows, _ = build_historical_feature_rows_from_data(
            team_games,
            development_schedules.copy(),
            diagnostics,
            config,
        )
        for c_value in LOGISTIC_C_GRID:
            losses, _ = _development_losses(
                development_rows,
                tuning_seasons,
                ["home_field"] + team_columns,
                c_value=c_value,
            )
            feature_tuning_variants += 1
            values = np.asarray(list(losses.values()), dtype=float)
            team_candidates.append({
                "config": config,
                "c_value": c_value,
                "season_losses": losses,
                "mean_log_loss": float(values.mean()),
            })

    def team_complexity(candidate: Mapping[str, Any]) -> tuple[Any, ...]:
        config = candidate["config"]
        return (
            int(config.offense_half_life_weeks is not None)
            + int(config.defense_half_life_weeks is not None),
            int(
                config.offense_half_life_weeks
                != config.defense_half_life_weeks
            ),
            -float(config.shrinkage_team_games),
            float(candidate["c_value"]),
        )

    selected_tuning = _one_standard_error_choice(
        team_candidates,
        complexity_key=team_complexity,
    )
    selected_config = selected_tuning["config"]
    all_rows, _ = build_historical_feature_rows_from_data(
        team_games,
        schedules.copy(),
        diagnostics,
        selected_config,
    )
    all_rows = _validate_games(all_rows, feature_groups)
    all_rows = all_rows.loc[all_rows["target_home_win"].notna()].copy()
    all_rows["target_home_win"] = all_rows["target_home_win"].astype(int)
    if tuple(sorted(all_rows["season"].unique().tolist())) != seasons:
        raise ValueError("Feature rows and completed schedule seasons disagree.")

    selected_groups: list[str] = []
    selected_columns = ["home_field"]
    selected_c = float(LOGISTIC_C_GRID[0])
    baseline_candidates = []
    for c_value in LOGISTIC_C_GRID:
        losses, _ = _development_losses(
            all_rows,
            tuning_seasons,
            selected_columns,
            c_value=c_value,
        )
        baseline_candidates.append({
            "c_value": c_value,
            "season_losses": losses,
            "mean_log_loss": float(np.mean(list(losses.values()))),
        })
        feature_tuning_variants += 1
    baseline = _one_standard_error_choice(
        baseline_candidates,
        complexity_key=lambda item: (float(item["c_value"]),),
    )
    selected_c = float(baseline["c_value"])
    current_loss = float(baseline["mean_log_loss"])
    ablations: list[dict[str, Any]] = [{
        "group": "home_field_baseline",
        "development_log_loss": current_loss,
        "log_loss_change": 0.0,
        "improved": True,
        "retained": True,
    }]
    for group in ("team_efficiency", "turnovers", "rest_days"):
        candidate_columns = list(dict.fromkeys(
            selected_columns + list(feature_groups[group])
        ))
        group_candidates = []
        for c_value in LOGISTIC_C_GRID:
            losses, _ = _development_losses(
                all_rows,
                tuning_seasons,
                candidate_columns,
                c_value=c_value,
            )
            feature_tuning_variants += 1
            group_candidates.append({
                "c_value": c_value,
                "season_losses": losses,
                "mean_log_loss": float(np.mean(list(losses.values()))),
            })
        best_group = _one_standard_error_choice(
            group_candidates,
            complexity_key=lambda item: (float(item["c_value"]),),
        )
        group_loss = float(best_group["mean_log_loss"])
        improved = group_loss < current_loss
        ablations.append({
            "group": group,
            "development_log_loss": group_loss,
            "log_loss_change": group_loss - current_loss,
            "improved": improved,
            "retained": improved,
        })
        if improved:
            selected_groups.append(group)
            selected_columns = candidate_columns
            selected_c = float(best_group["c_value"])
            current_loss = group_loss

    for group, reason in (
        (
            "quarterback_and_starter_features",
            "No archived pre-kickoff depth-chart/starter snapshots.",
        ),
        (
            "player_production_and_defense_vs_position",
            "Historical rows lack verified as-of player-position/source vintages.",
        ),
        (
            "injuries_and_inactives",
            "No timestamped historical injury/inactive snapshots.",
        ),
        (
            "head_to_head",
            "Confirmed positional/H2H shrinkage grid was not available in "
            "the resumed context; this separable group was left out.",
        ),
    ):
        ablations.append({
            "group": group,
            "status": "unavailable",
            "retained": False,
            "reason": reason,
        })

    if elo_config_grid is None:
        elo_config_grid = tuple(
            EloConfig(k_factor, home_advantage, season_reversion)
            for k_factor in (16.0, 24.0, 32.0, 40.0)
            for home_advantage in (0.0, 40.0, 60.0, 80.0)
            for season_reversion in (0.25, 0.5)
        )
    development_data = all_rows.loc[
        all_rows["season"] <= max(tuning_seasons)
    ].copy()
    elo_candidates: list[dict[str, Any]] = []
    for config in elo_config_grid:
        predictions = elo_walk_forward_predictions(
            development_data,
            None,
            config,
            seasons_to_score=tuning_seasons,
        )
        losses: dict[int, float] = {}
        for season in tuning_seasons:
            rows = [
                row for row in predictions if row["season"] == season
            ]
            if not rows:
                raise ValueError(f"Elo produced no predictions for {season}.")
            losses[int(season)] = float(log_loss(
                [row["target_home_win"] for row in rows],
                [row["p_home_win"] for row in rows],
                labels=[0, 1],
            ))
        elo_candidates.append({
            "config": config,
            "season_losses": losses,
            "mean_log_loss": float(np.mean(list(losses.values()))),
        })

    selected_elo = _one_standard_error_choice(
        elo_candidates,
        complexity_key=lambda item: (
            float(item["config"].k_factor),
            float(item["config"].home_advantage),
            -float(item["config"].season_reversion),
        ),
    )["config"]
    elo_tuning_variants = len(elo_config_grid)
    final_test, final_probabilities, final_predictions = _fold_predictions(
        all_rows,
        training_seasons,
        final_season,
        selected_columns,
        c_value=selected_c,
    )
    logistic_metrics = probability_metrics(
        final_test,
        final_probabilities,
        minimum_calibration_bin_size=20,
    )
    dev_losses, dev_predictions = _development_losses(
        all_rows,
        tuning_seasons,
        selected_columns,
        c_value=selected_c,
    )
    calibration_bound = calibration_error_upper_bound(
        dev_predictions,
        model_version=MODEL_VERSION,
    )
    final_elo_predictions = elo_walk_forward_predictions(
        all_rows,
        final_season,
        selected_elo,
    )
    elo_metrics = probability_metrics(
        [row["target_home_win"] for row in final_elo_predictions],
        [row["p_home_win"] for row in final_elo_predictions],
        minimum_calibration_bin_size=20,
    )
    final_metrics = {
        "logistic_regression": logistic_metrics,
        "elo": elo_metrics,
        "market_brier_skill": None,
        "market_reason": "No verified pre-kickoff market quote snapshots exist.",
        "calibration_error_upper_bound": calibration_bound,
    }

    return {
        "status": "preliminary_source_vintage_unverified",
        "model_version": MODEL_VERSION,
        "seasons": list(seasons),
        "training_seasons": list(training_seasons),
        "tuning_seasons": list(tuning_seasons),
        "final_season": final_season,
        "selected_feature_groups": selected_groups,
        "selected_features": selected_columns,
        "selected_team_feature_config": {
            "offense_half_life_weeks": (
                selected_config.offense_half_life_weeks
            ),
            "defense_half_life_weeks": (
                selected_config.defense_half_life_weeks
            ),
            "shrinkage_team_games": selected_config.shrinkage_team_games,
            "prior_season_carryover": 0.0,
        },
        "selected_logistic_c": selected_c,
        "selected_elo_config": {
            "k_factor": selected_elo.k_factor,
            "home_advantage": selected_elo.home_advantage,
            "season_reversion": selected_elo.season_reversion,
        },
        "tuning": {
            "team_feature_config_variants": len(config_grid),
            "logistic_variants_tried": feature_tuning_variants,
            "elo_variants_tried": elo_tuning_variants,
            "selected_team_development_log_loss": (
                selected_tuning["mean_log_loss"]
            ),
            "selected_team_season_log_losses": (
                selected_tuning["season_losses"]
            ),
            "selected_group_development_log_loss": current_loss,
            "selected_group_season_log_losses": dev_losses,
        },
        "feature_group_ablations": ablations,
        "final_metrics": final_metrics,
        "final_predictions": final_predictions,
        "source": {
            "dataset": "archived nflverse regular-season play-by-play",
            "feature_filter_version": all_rows[
                "pbp_filter_version"
            ].iloc[0],
            "source_hashes": diagnostics.source_hashes,
            "source_retrieved_at_utc": (
                diagnostics.source_retrieved_at_utc
            ),
            "null_wp_plays_retained": diagnostics.null_wp_plays,
            "garbage_time_plays_excluded": (
                diagnostics.garbage_time_plays_excluded
            ),
            "valid_penalty_marked_plays_retained": (
                diagnostics.penalty_marked_plays
            ),
            "invalid_game_rows": diagnostics.invalid_game_rows,
            "invalid_team_rows": diagnostics.invalid_team_rows,
            "invalid_location_rows": diagnostics.invalid_location_rows,
            "source_vintage_verified": False,
        },
        "notes": [
            "Only completed regular-season games are targets; ties are "
            "excluded from training and scoring.",
            "Features use completed games from strictly earlier NFL weeks; "
            "all games in a target week are predicted before any same-week "
            "Elo updates.",
            "PBP features exclude kneels, spikes, two-point attempts, deleted "
            "plays, invalid plays, and Q3-Q4 plays with pre-play non-Vegas "
            "wp outside [0.10, 0.90]. Null wp is retained and counted.",
            "A ridge penalty of K times recency-weighted average valid plays "
            "per team-game converts the agreed K team-games shrinkage grid "
            "to play-level loss units; team effects are penalized but the "
            "intercept and home-context term are not.",
            "The 2016 season has no earlier-season league prior and its "
            "opponent-adjusted team-rate features remain unavailable.",
            "Historical nflverse source files were retrieved after many "
            "kickoffs. The backtest is preliminary and does not establish "
            "historical source-vintage availability.",
            "No forecasts were stored or published. No schedule betting "
            "lines, Kalshi quotes, or FanDuel quotes were used.",
        ],
    }


def _main() -> None:
    """Run the local archived-PBP backtest and print its aggregate report."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-season", type=int, default=2016)
    parser.add_argument("--final-season", type=int, default=2025)
    arguments = parser.parse_args()

    import database

    with database.get_connection() as connection:
        report = run_archived_team_backtest(
            connection,
            start_season=arguments.start_season,
            final_season=arguments.final_season,
        )
    report.pop("final_predictions", None)
    print(json.dumps(report, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    _main()
