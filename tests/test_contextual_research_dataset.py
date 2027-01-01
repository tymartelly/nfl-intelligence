from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import contextual_pregame_features as contextual
import contextual_research_dataset as dataset
import database
from player_feature_data import build_pregame_features
from synthetic_season import loader_for, write_synthetic_database


@pytest.fixture(scope="module")
def synthetic(tmp_path_factory):
    path = tmp_path_factory.mktemp("synthetic") / "season.duckdb"
    archives = write_synthetic_database(path, [2025], seed=7)
    loader = loader_for(archives)
    extra = archives[2025].extra_sources
    features, targets, diagnostics = dataset.build_season_dataset(2025, path, loader, extra)
    return SimpleNamespace(path=path, loader=loader, features=features, extra=extra,
                           targets=targets, diagnostics=diagnostics)


def _same(batch_value, per_row_value):
    if per_row_value is None:
        return pd.isna(batch_value)
    return not pd.isna(batch_value) and np.isclose(
        float(batch_value), float(per_row_value), rtol=1e-9, atol=1e-12,
    )


def test_batch_matches_per_game_builder_for_every_window(synthetic, monkeypatch):
    monkeypatch.setattr(database, "CURRENT_DB_PATH", synthetic.path)
    monkeypatch.setattr(contextual, "load_filtered_plays", synthetic.loader)
    features = synthetic.features
    sample = features.sample(n=45, random_state=11)
    traded = features[
        features["player_id"].eq("TRADE_WR")
        & features["prior_player_appearances"].between(1, 3)
    ].head(2)
    first_week = features[features["week"].eq(1)].head(2)
    rematch = features[features["week"].ge(7)].sample(n=6, random_state=5)
    chosen = pd.concat([sample, traded, first_week, rematch]).drop_duplicates(
        ["game_id", "player_id"]
    )
    checked = compared_missing = 0
    present = {name: 0 for name, _, _ in dataset.FEATURE_SPECS}
    for _, row in chosen.iterrows():
        for window in contextual.WINDOWS:
            result = contextual.build_contextual_research_features(
                row["game_id"], row["player_id"], row["team"], row["cutoff_utc"],
                position=row["position"], window=window, season=2025,
                extra_sources=synthetic.extra,
            )
            per_row = {item["feature_id"]: item for item in result["features"]}
            for feature_id, group, is_windowed in dataset.FEATURE_SPECS:
                column = dataset.column_name(feature_id, is_windowed, window)
                if feature_id not in per_row:
                    assert feature_id.startswith("ngs_") and pd.isna(row[column])
                    continue
                assert (per_row[feature_id]["window"] is not None) == is_windowed, feature_id
                assert per_row[feature_id]["feature_group"] == group
                expected = per_row[feature_id]["value"]
                assert _same(row[column], expected), (
                    row["game_id"], row["player_id"], window, feature_id,
                    row[column], expected,
                )
                checked += 1
                compared_missing += expected is None
                present[feature_id] += expected is not None
        try:
            expected = build_pregame_features(
                row["game_id"], row["player_id"], row["cutoff_utc"],
                season=2025, database_path=synthetic.path,
            )["features"]
        except ValueError:
            expected = {name: None for name in dataset.ROLLING_FEATURES}
        for name in dataset.ROLLING_FEATURES:
            assert _same(row[name], expected[name]), (row["game_id"], row["player_id"], name)
    assert checked > 5000
    assert 0 < compared_missing < checked
    permitted_all_missing = {
        "forecast_temperature_f",
        "forecast_humidity_pct",
        "forecast_precipitation_mm",
        "forecast_wind_mph",
        "forecast_gust_mph",
    }
    assert all(count > 0 or name in permitted_all_missing for name, count in present.items()), {
        name: count for name, count in present.items() if not count and name not in permitted_all_missing
    }


def test_per_game_builder_emits_no_feature_outside_the_catalog(synthetic, monkeypatch):
    monkeypatch.setattr(database, "CURRENT_DB_PATH", synthetic.path)
    monkeypatch.setattr(contextual, "load_filtered_plays", synthetic.loader)
    row = synthetic.features[synthetic.features["week"].eq(7)].iloc[0]
    result = contextual.build_contextual_research_features(
        row["game_id"], row["player_id"], row["team"], row["cutoff_utc"],
        position=row["position"], window="last_3", season=2025,
        extra_sources=synthetic.extra,
    )
    catalog = {name for name, _, _ in dataset.FEATURE_SPECS}
    placeholders = {
        "expected_offensive_snap_count", "expected_offensive_snap_share",
        "confirmed_starting_role_change",
        "forecast_temperature_f", "forecast_humidity_pct", "forecast_precipitation_mm",
        "forecast_wind_mph", "forecast_gust_mph", "venue_physical_id", "venue_roof_type",
        "venue_elevation_ft", "game_surface", "game_roof_position",
    }
    emitted = {item["feature_id"] for item in result["features"]}
    assert not emitted - catalog - placeholders
    assert all(
        item["value"] is None for item in result["features"]
        if item["feature_id"] in placeholders
    )
    assert all(item["season"] == 2025 for item in result["features"])


def test_features_exclude_outcomes_and_other_seasons(synthetic, tmp_path):
    assert set(dataset.TARGET_COLUMNS).isdisjoint(synthetic.features.columns)
    assert set(dataset.TARGET_COLUMNS) <= set(synthetic.targets.columns)
    assert synthetic.features["season"].eq(2025).all()
    path = tmp_path / "noise.duckdb"
    archives = write_synthetic_database(path, [2025], seed=7, noise_season=2024)
    noisy, _, _ = dataset.build_season_dataset(
        2025, path, loader_for(archives), archives[2025].extra_sources)
    pd.testing.assert_frame_equal(noisy, synthetic.features)


def test_player_windows_never_cross_season_or_team_boundaries(synthetic):
    features = synthetic.features
    first_game = features.sort_values("kickoff_utc").groupby("player_id").head(1)
    for name in dataset.ROLLING_FEATURES:
        assert first_game[name].isna().all()
    assert first_game["player_target_share__season_to_date"].isna().all()
    assert first_game["prior_offensive_snaps_mean__last_3"].isna().all()
    traded = features[features["player_id"].eq("TRADE_WR")].sort_values("kickoff_utc")
    new_team = traded[traded["team"].eq("BBB")].iloc[0]
    assert new_team["prior_player_appearances"] == 0
    assert pd.isna(new_team["player_target_share__season_to_date"])
    assert pd.notna(new_team["last_3_targets_mean"])


def test_a_second_season_does_not_leak_into_the_first(tmp_path):
    path = tmp_path / "two.duckdb"
    archives = write_synthetic_database(path, [2024, 2025], seed=7)
    later, _, _ = dataset.build_season_dataset(2025, path, loader_for(archives), archives[2025].extra_sources)
    alone_path = tmp_path / "one.duckdb"
    alone_archives = write_synthetic_database(alone_path, [2025], seed=7)
    alone, _, _ = dataset.build_season_dataset(
        2025, alone_path, loader_for(alone_archives), alone_archives[2025].extra_sources)
    pd.testing.assert_frame_equal(later, alone)
    assert later[later["week"].eq(1)]["team_season_reset_elo"].isna().all()


def test_rows_use_only_games_before_their_cutoff(synthetic):
    features = synthetic.features
    assert (features["cutoff_utc"] < features["kickoff_utc"]).all()
    week_one = features[features["week"].eq(1)]
    assert week_one["team_epa_overall__season_to_date"].isna().all()
    assert week_one["season_avg_targets"].isna().all()
    assert week_one["team_season_reset_elo"].isna().all()
    assert week_one["team_rest_days"].isna().all()
    later = features[features["week"].ge(3)]
    assert later["team_epa_overall__season_to_date"].notna().mean() > .9
    assert later["season_avg_targets"].notna().mean() > .9


def test_dataset_is_written_isolated_and_never_trains(synthetic, tmp_path):
    from contextual_research_dataset import _sha256

    before = _sha256(synthetic.path)
    directory, report = dataset.write_research_dataset(
        tmp_path / "datasets", synthetic.path, [2025], synthetic.loader,
        extra_sources_for=lambda season: synthetic.extra,
    )
    assert _sha256(synthetic.path) == before
    assert report["source_database_sha256_before"] == report["source_database_sha256_after"]
    assert report["research_only"] is True
    assert report["model_training_performed"] is False
    assert report["chronological_training_approved"] is False
    assert report["authenticated_pregame_evidence"] is False
    for position in dataset.POSITIONS:
        written = pd.read_parquet(directory / f"features_{position.lower()}.parquet")
        outcomes = pd.read_parquet(directory / f"targets_{position.lower()}.parquet")
        assert set(dataset.TARGET_COLUMNS).isdisjoint(written.columns)
        assert len(written) == len(outcomes)
        assert written[["game_id", "player_id"]].equals(outcomes[["game_id", "player_id"]])
        assert written["position"].eq(position).all()
    assert report["rows"] == len(synthetic.features)
    assert report["feature_columns"] == len(dataset.feature_columns())
