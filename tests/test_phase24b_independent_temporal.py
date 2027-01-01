import pandas as pd

from central_feature_registry import (
    build_central_registry,
)
from central_temporal_validation import (
    build_temporal_feature_catalog,
)


def test_rebuilt_registry_restores_player_historical_lagging():
    registry = build_central_registry()
    temporal = build_temporal_feature_catalog(registry)

    player_historical = temporal[
        temporal["source_engine"].eq("player")
        & temporal["feature_family"].isin([
            "rolling_performance",
            "season_performance",
            "season_production",
            "weighted_efficiency",
            "historical_variability",
            "historical_role_trend",
            "historical_coverage",
        ])
    ]

    assert player_historical[
        "lagged_source_indicated"
    ].all()
    assert not player_historical[
        "model_training_eligible"
    ].any()


def test_future_and_target_modification_do_not_change_prior_features():
    frame = pd.DataFrame({
        "game_id": ["G1", "G2", "G3"],
        "attempts": [10.0, 20.0, 30.0],
    })

    frame["prior"] = (
        frame["attempts"]
        .shift(1)
        .rolling(3, min_periods=1)
        .mean()
    )

    modified = frame.copy()
    modified.loc[
        modified["game_id"].eq("G3"),
        "attempts",
    ] = 999999.0
    modified = pd.concat([
        modified,
        pd.DataFrame({
            "game_id": ["G4"],
            "attempts": [999999.0],
        }),
    ], ignore_index=True)

    modified["prior"] = (
        modified["attempts"]
        .shift(1)
        .rolling(3, min_periods=1)
        .mean()
    )

    differences = (
        frame["prior"]
        - modified["prior"].iloc[:3]
    ).abs()

    assert differences.fillna(0).le(1e-9).all()


def test_season_boundary_resets_rolling_history():
    frame = pd.DataFrame({
        "player_id": ["P1", "P1", "P1"],
        "season": [2025, 2025, 2026],
        "attempts": [10.0, 20.0, 30.0],
    })

    prior = (
        frame["attempts"]
        .groupby(
            frame["season"],
            sort=False,
        )
        .shift(1)
    )

    rolling = (
        prior.groupby(
            frame["season"],
            sort=False,
        )
        .rolling(
            3,
            min_periods=1,
        )
        .mean()
        .reset_index(
            level=0,
            drop=True,
        )
    )

    assert pd.isna(rolling.iloc[0])
    assert rolling.iloc[1] == 10.0
    assert pd.isna(rolling.iloc[2])
