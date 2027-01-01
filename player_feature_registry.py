
import pandas as pd

from player_rolling_features import (
    get_rolling_metrics,
    ROLLING_WINDOWS,
)

from player_season_features import (
    CUMULATIVE_METRICS,
    WEIGHTED_METRICS,
)

from player_variability import (
    VARIABILITY_METRICS,
    VARIABILITY_WINDOWS,
    CV_METRICS,
)

from player_role_trends import ROLE_METRICS


FEATURE_REGISTRY_VERSION = "1.0.0"


IDENTITY_COLUMNS = {
    "player_id",
    "player_name",
    "player_display_name",
    "position",
    "position_group",
    "model_position",
    "season",
    "week",
    "season_type",
    "game_id",
    "team",
    "team_normalized",
    "opponent_team",
    "gameday",
    "gametime",
    "game_order_timestamp",
}


OUTCOME_COLUMNS = {
    "passing_yards",
    "passing_tds",
    "passing_interceptions",
    "rushing_yards",
    "rushing_tds",
    "receiving_yards",
    "receiving_tds",
    "receptions",
    "scrimmage_yards",
    "scrimmage_tds",
}


def build_candidate_allowlist():
    """Explicitly enumerate historical research features."""

    features = {}

    def register(name, family):
        features[name] = family

    register(
        "prior_games_recorded",
        "historical_coverage",
    )

    # Rolling historical features.
    for window in ROLLING_WINDOWS:

        prefix = f"last_{window}"

        register(
            f"{prefix}_games_available",
            "historical_coverage",
        )

        for metric in get_rolling_metrics():

            register(
                f"{prefix}_{metric}_mean",
                "rolling_performance",
            )

            register(
                f"{prefix}_{metric}_sample_count",
                "historical_coverage",
            )

    # Season-to-date historical features.
    register(
        "std_games_recorded",
        "historical_coverage",
    )

    season_metrics = list(dict.fromkeys(
        get_rolling_metrics()
        + CUMULATIVE_METRICS
    ))

    for metric in season_metrics:

        register(
            f"std_{metric}_mean",
            "season_performance",
        )

        register(
            f"std_{metric}_sample_count",
            "historical_coverage",
        )

    for metric in CUMULATIVE_METRICS:

        register(
            f"std_{metric}_observed_total",
            "season_production",
        )

        register(
            f"std_{metric}_complete",
            "historical_coverage",
        )

    for metric in WEIGHTED_METRICS:

        register(
            f"std_weighted_{metric}",
            "weighted_efficiency",
        )

        register(
            f"std_weighted_{metric}_sample_count",
            "historical_coverage",
        )

    register(
        "std_weighted_wopr",
        "weighted_efficiency",
    )

    # Historical variability.
    scopes = [
        (f"last_{window}", window)
        for window in VARIABILITY_WINDOWS
    ]

    scopes.append(("std", None))

    for prefix, window in scopes:

        for metric in VARIABILITY_METRICS:

            statistics = [
                "standard_deviation",
                "median",
                "minimum",
                "maximum",
            ]

            # Exclude structurally unavailable
            # percentile features.
            if window is None or window >= 4:
                statistics.extend([
                    "p25",
                    "p75",
                    "iqr",
                ])

            if window is None or window >= 8:
                statistics.extend([
                    "p10",
                    "p90",
                ])

            if metric in CV_METRICS:
                statistics.append(
                    "coefficient_of_variation"
                )

            for statistic in statistics:

                register(
                    f"{prefix}_{metric}_{statistic}",
                    "historical_variability",
                )

            register(
                f"{prefix}_{metric}_variability_sample_count",
                "historical_coverage",
            )

    # Non-overlapping historical role comparisons.
    for metric in ROLE_METRICS:

        prefix = f"role_{metric}"

        for suffix in [
            "recent_mean",
            "baseline_mean",
            "absolute_change",
            "relative_change",
        ]:

            register(
                f"{prefix}_{suffix}",
                "historical_role_trend",
            )

        for suffix in [
            "recent_sample_count",
            "baseline_sample_count",
            "comparable",
        ]:

            register(
                f"{prefix}_{suffix}",
                "historical_coverage",
            )

    return features


def build_feature_registry(columns):
    """Classify columns without approving model use."""

    columns = list(columns)

    if len(columns) != len(set(columns)):
        raise ValueError("Duplicate source columns")

    allowlist = build_candidate_allowlist()

    missing = sorted(
        set(allowlist) - set(columns)
    )

    if missing:
        raise ValueError(
            f"Missing registered features: {missing}"
        )

    records = []

    for column in columns:

        if column in OUTCOME_COLUMNS:

            category = "historical_outcome"
            family = "actual_result"

        elif column in IDENTITY_COLUMNS:

            category = "identity_context"
            family = "identity"

        elif column in allowlist:

            category = "candidate_feature"
            family = allowlist[column]

        else:

            category = "excluded"
            family = "unapproved_or_metadata"

        records.append({
            "column_name": column,
            "category": category,
            "feature_family": family,
            "candidate_feature": (
                category == "candidate_feature"
            ),
            "requires_point_in_time_validation": (
                category == "candidate_feature"
            ),
            "approved_for_pregame": False,
            "approved_for_model_training": False,
            "registry_version": (
                FEATURE_REGISTRY_VERSION
            ),
        })

    return pd.DataFrame(records)


def get_candidate_feature_columns(registry):
    """Return research candidates, not approved inputs."""

    return registry.loc[
        registry["candidate_feature"],
        "column_name",
    ].tolist()


def get_approved_pregame_columns(registry):
    """Return only explicitly approved columns."""

    return registry.loc[
        registry["candidate_feature"]
        & registry["approved_for_pregame"],
        "column_name",
    ].tolist()
