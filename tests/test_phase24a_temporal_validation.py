import pandas as pd

from central_feature_registry import (
    build_central_registry,
)
from central_temporal_validation import (
    build_temporal_feature_catalog,
)
from player_rolling_features import (
    calculate_rolling_features,
    get_rolling_metrics,
)
from player_season_features import (
    calculate_season_features,
)


def test_player_historical_registry_marks_current_game_excluded():
    registry = build_central_registry()

    player_historical = registry[
        registry["source_engine"].eq("player")
        & registry["feature_family"].isin([
            "rolling_performance",
            "season_performance",
            "season_production",
            "weighted_efficiency",
            "historical_variability",
            "historical_role_trend",
            "historical_coverage",
        ])
        & registry["candidate_feature"].eq(True)
    ]

    assert not player_historical.empty
    assert player_historical[
        "current_game_excluded"
    ].eq(True).all()


def test_rebuilt_temporal_catalog_moves_player_historical_features_to_lineage_review():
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

    assert not player_historical.empty
    strict_blocked = player_historical[
        "temporal_validation_status"
    ].isin([
        "requires_observation_lineage",
        "chronological_research_approved",
    ]).all()
    assert strict_blocked
    assert not player_historical[
        "model_training_eligible"
    ].any()


def test_rolling_features_exclude_target_game():
    frame = pd.DataFrame([
        {
            "player_id": "P1",
            "season": 2026,
            "game_id": "G1",
            "gameday": "2026-09-10",
            "gametime": "20:15",
            **{
                metric: value
                for metric, value in (
                    (metric, 10.0)
                    for metric in get_rolling_metrics()
                )
            },
        },
        {
            "player_id": "P1",
            "season": 2026,
            "game_id": "G2",
            "gameday": "2026-09-17",
            "gametime": "20:15",
            **{
                metric: value
                for metric, value in (
                    (metric, 30.0)
                    for metric in get_rolling_metrics()
                )
            },
        },
    ])

    result = calculate_rolling_features(frame)

    first = result.loc[
        result["game_id"].eq("G1")
    ].iloc[0]
    second = result.loc[
        result["game_id"].eq("G2")
    ].iloc[0]

    assert pd.isna(first["last_3_attempts_mean"])
    assert second["last_3_attempts_mean"] == 10.0


def test_season_features_exclude_target_game():
    frame = pd.DataFrame([
        {
            "player_id": "P1",
            "season": 2026,
            "game_id": "G1",
            "game_order_timestamp": pd.Timestamp(
                "2026-09-10T20:15:00Z"
            ),
            "attempts": 20,
            "completions": 12,
            "passing_yards": 200,
            "passing_tds": 1,
            "passing_interceptions": 0,
            "sacks_suffered": 1,
            "passing_attempts_plus_sacks": 21,
            "passing_air_yards": 240,
            "carries": 2,
            "rushing_yards": 10,
            "rushing_tds": 0,
            "targets": 5,
            "receptions": 4,
            "receiving_yards": 50,
            "receiving_tds": 1,
            "receiving_air_yards": 60,
            "receiving_yards_after_catch": 20,
            "total_touches": 6,
            "total_opportunities": 7,
            "scrimmage_yards": 60,
            "scrimmage_tds": 1,
            "team_pass_attempts": 30,
            "team_attempts_plus_sacks": 32,
            "team_carries": 25,
            "team_targets": 40,
            "team_receptions": 25,
            "team_receiving_air_yards": 500,
            "team_touches": 50,
            "team_opportunities": 65,
        },
        {
            "player_id": "P1",
            "season": 2026,
            "game_id": "G2",
            "game_order_timestamp": pd.Timestamp(
                "2026-09-17T20:15:00Z"
            ),
            "attempts": 40,
            "completions": 24,
            "passing_yards": 400,
            "passing_tds": 2,
            "passing_interceptions": 1,
            "sacks_suffered": 2,
            "passing_attempts_plus_sacks": 42,
            "passing_air_yards": 480,
            "carries": 4,
            "rushing_yards": 20,
            "rushing_tds": 0,
            "targets": 10,
            "receptions": 8,
            "receiving_yards": 100,
            "receiving_tds": 2,
            "receiving_air_yards": 120,
            "receiving_yards_after_catch": 40,
            "total_touches": 12,
            "total_opportunities": 14,
            "scrimmage_yards": 120,
            "scrimmage_tds": 2,
            "team_pass_attempts": 60,
            "team_attempts_plus_sacks": 64,
            "team_carries": 50,
            "team_targets": 80,
            "team_receptions": 50,
            "team_receiving_air_yards": 1000,
            "team_touches": 100,
            "team_opportunities": 130,
        },
    ])

    for metric in get_rolling_metrics():
        if metric not in frame.columns:
            frame[metric] = 0.0

    result = calculate_season_features(frame)

    first = result.loc[
        result["game_id"].eq("G1")
    ].iloc[0]
    second = result.loc[
        result["game_id"].eq("G2")
    ].iloc[0]

    assert pd.isna(first["std_attempts_mean"])
    assert second["std_attempts_mean"] == 20.0
