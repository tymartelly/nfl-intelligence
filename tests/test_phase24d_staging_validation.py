from pathlib import Path

import duckdb
import pandas as pd


FEATURES = [
    "last_3_attempts_mean",
    "last_3_completions_mean",
    "last_3_passing_yards_mean",
    "last_3_carries_mean",
    "last_3_rushing_yards_mean",
    "last_3_targets_mean",
    "last_3_receptions_mean",
    "last_3_receiving_yards_mean",
]


def staging_database_path():
    base = (
        Path(__file__).resolve().parents[1]
        / "research_models"
        / "phase24d_staging"
    )
    paths = sorted(base.glob(
        "*/nfl_intelligence_phase24d_staging.duckdb"
    ))
    assert paths
    return paths[-1]


def test_staging_registry_repaired_for_all_eight_features():
    with duckdb.connect(
        str(staging_database_path()),
        read_only=True,
    ) as con:
        rows = con.execute("""
            SELECT central_feature_id,
                   candidate_feature,
                   current_game_excluded,
                   integration_status,
                   physical_column_resolved,
                   missing_source_join_keys
            FROM central_feature_registry
            WHERE central_feature_id IN (
                'player__rolling_performance__last_3_attempts_mean',
                'player__rolling_performance__last_3_completions_mean',
                'player__rolling_performance__last_3_passing_yards_mean',
                'player__rolling_performance__last_3_carries_mean',
                'player__rolling_performance__last_3_rushing_yards_mean',
                'player__rolling_performance__last_3_targets_mean',
                'player__rolling_performance__last_3_receptions_mean',
                'player__rolling_performance__last_3_receiving_yards_mean'
            )
        """).fetchdf()

    assert len(rows) == 8
    assert rows["candidate_feature"].eq(True).all()
    assert rows["current_game_excluded"].eq(True).all()
    assert rows["physical_column_resolved"].eq(True).all()
    assert rows["missing_source_join_keys"].fillna("").eq("").all()
    assert rows["integration_status"].eq(
        "research_candidate"
    ).all()


def test_staging_temporal_catalog_requires_observation_lineage_only():
    with duckdb.connect(
        str(staging_database_path()),
        read_only=True,
    ) as con:
        rows = con.execute("""
            SELECT central_feature_id,
                   lagged_source_indicated,
                   lineage_verified,
                   source_completion_verified,
                   source_publication_verified,
                   pregame_feature_eligible,
                   model_training_eligible,
                   temporal_validation_status
            FROM central_temporal_catalog
            WHERE central_feature_id LIKE
                  'player__rolling_performance__last_3_%'
        """).fetchdf()

    ids = set(rows["central_feature_id"])
    assert len(ids) >= 8
    assert rows[
        rows["central_feature_id"].str.endswith(tuple(FEATURES))
    ]["lagged_source_indicated"].eq(True).all()
    assert not rows[
        "model_training_eligible"
    ].any()
    assert not rows[
        "pregame_feature_eligible"
    ].any()


def test_staging_observation_lineage_covers_all_eight_features():
    with duckdb.connect(
        str(staging_database_path()),
        read_only=True,
    ) as con:
        rows = con.execute("""
            SELECT feature_name,
                   count(*) AS records,
                   sum(current_game_excluded) AS target_excluded,
                   sum(future_game_excluded) AS future_excluded,
                   sum(exact_feature_lineage_verified) AS exact_lineage,
                   sum(source_completion_verified) AS completion,
                   sum(source_publication_verified) AS publication,
                   sum(schedule_publication_verified) AS schedule,
                   sum(historical_source_version_verified) AS version
            FROM phase24d_observation_lineage
            GROUP BY feature_name
        """).fetchdf()

    assert set(rows["feature_name"]) == set(FEATURES)
    assert len(rows) == 8
    assert rows["exact_lineage"].eq(rows["records"]).all()
    assert rows["target_excluded"].eq(rows["records"]).all()
    assert rows["future_excluded"].eq(rows["records"]).all()
    assert rows["completion"].eq(0).all()
    assert rows["publication"].eq(0).all()
    assert rows["schedule"].eq(0).all()
    assert rows["version"].eq(0).all()


def test_all_eight_individual_invariance_results_pass():
    base = (
        Path(__file__).resolve().parents[1]
        / "research_models"
        / "phase24d_staging"
    )
    files = sorted(base.glob(
        "*/phase24d_individual_invariance_results.csv"
    ))
    assert files
    frame = pd.read_csv(files[-1])

    assert set(frame["feature_name"]) == set(FEATURES)
    assert frame[
        "individual_invariance_pass"
    ].eq(True).all()
    for column in (
        "target_game_modification_pass",
        "future_game_modification_pass",
        "future_record_injection_pass",
        "historical_truncation_pass",
        "season_boundary_pass",
        "missing_value_handling_pass",
    ):
        assert frame[column].eq(True).all()
