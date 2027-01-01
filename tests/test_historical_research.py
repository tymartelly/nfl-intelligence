import json

import pandas as pd
import polars as pl
import pytest

import database
from data_freshness import record_dataset_freshness
import historical_game_center
import historical_player_data
from dataset_registry import (
    _classify_availability,
    record_dataset_observation,
    refresh_dataset_registry,
)
from historical_game_center import (
    get_completed_game_plays,
    get_quarter_scores,
    historical_game_json,
    play_by_play_table,
)
from historical_player_data import get_player_snap_counts
from player_stats import (
    DEFENSIVE_METRICS,
    KICKING_METRICS,
    PUNTING_METRICS,
    RETURNING_METRICS,
    get_position_stat_columns,
    get_player_season_stats,
    summarize_player_game_logs,
)
from simulation.experiment import (
    run_statistical_experiment,
    statistical_experiment_csv,
    statistical_experiment_json,
)


def test_player_position_metrics_and_missing_statistics():
    assert get_position_stat_columns("LB") == DEFENSIVE_METRICS
    assert get_position_stat_columns("K") == KICKING_METRICS
    assert get_position_stat_columns("P") == PUNTING_METRICS
    assert get_position_stat_columns("KR") == RETURNING_METRICS
    assert get_position_stat_columns("OL") == []

    logs = pd.DataFrame({
        "game_id": ["g1", "g2", "g3"],
        "def_sacks": [0.0, 2.0, None],
    })
    summary = summarize_player_game_logs(logs, ["def_sacks", "missing_stat"])
    sacks = summary.set_index("statistic").loc["def_sacks"]
    unavailable = summary.set_index("statistic").loc["missing_stat"]

    assert sacks["mean"] == 1.0
    assert sacks["median"] == 1.0
    assert sacks["total"] == 2.0
    assert sacks["minimum"] == 0.0
    assert sacks["maximum"] == 2.0
    assert sacks["valid_records"] == 2
    assert sacks["games_with_stat_records"] == 3
    assert pd.isna(unavailable["mean"])
    assert unavailable["valid_records"] == 0


def test_player_season_kicking_rates_use_attempt_weighted_denominators(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "kicking.duckdb")
    with database.get_connection() as conn:
        conn.execute("""
            CREATE TABLE schedules (
                game_id VARCHAR,
                season INTEGER,
                week INTEGER,
                game_type VARCHAR,
                home_team VARCHAR,
                away_team VARCHAR,
                home_score INTEGER,
                away_score INTEGER
            )
        """)
        conn.execute("""
            INSERT INTO schedules VALUES
                ('g1', 2026, 1, 'REG', 'KC', 'BUF', 20, 10),
                ('g2', 2026, 2, 'REG', 'KC', 'BUF', 20, 10)
        """)
        conn.execute("""
            CREATE TABLE player_stats (
                player_id VARCHAR,
                player_display_name VARCHAR,
                headshot_url VARCHAR,
                position VARCHAR,
                season INTEGER,
                week INTEGER,
                season_type VARCHAR,
                game_id VARCHAR,
                team VARCHAR,
                opponent_team VARCHAR,
                fg_made INTEGER,
                fg_att INTEGER,
                fg_pct DOUBLE,
                pat_made INTEGER,
                pat_att INTEGER,
                pat_pct DOUBLE
            )
        """)
        conn.execute("""
            INSERT INTO player_stats VALUES
                ('k1', 'Kicker', NULL, 'K', 2026, 1, 'REG',
                 'g1', 'KC', 'BUF', 3, 4, 0.75, 2, 2, 1.0),
                ('k1', 'Kicker', NULL, 'K', 2026, 2, 'REG',
                 'g2', 'KC', 'BUF', 1, 1, 1.0, 0, 1, 0.0)
        """)

    totals = get_player_season_stats("k1", 2026).iloc[0]

    assert totals["fg_pct"] == pytest.approx(0.8)
    assert totals["pat_pct"] == pytest.approx(2 / 3)


def test_completed_game_plays_use_requested_game_and_regular_season(monkeypatch):
    source = pl.DataFrame({
        "season": [2026, 2026, 2025],
        "season_type": ["REG", "PRE", "REG"],
        "game_id": ["game-a", "game-a", "game-a"],
        "play_id": [1, 2, 3],
    })
    monkeypatch.setattr(
        historical_game_center,
        "get_completed_game",
        lambda game_id: {"season": 2026},
    )
    monkeypatch.setattr(
        historical_game_center,
        "load_season_pbp_data",
        lambda season: source,
    )

    plays = get_completed_game_plays("game-a", 2026)

    assert plays["play_id"].to_list() == [1]
    with pytest.raises(ValueError, match="requested season"):
        get_completed_game_plays("game-a", 2025)


def test_pbp_missing_fields_and_historical_json_are_explicit():
    plays = pl.DataFrame({
        "play_id": [1],
        "qtr": [1],
        "game_id": ["game-a"],
        "season": [2026],
        "season_type": ["REG"],
        "total_home_score": [7],
        "total_away_score": [0],
    })

    table = play_by_play_table(plays)
    quarter_scores, reconciliation = get_quarter_scores(plays, 7, 0)
    payload = json.loads(historical_game_json(
        {"game_id": "game-a", "season": 2026, "week": 1},
        quarter_scores,
        pd.DataFrame(),
        table,
        "2026-09-10T12:00:00+00:00",
        missing_fields=["epa", "desc"],
    ))

    assert list(table.columns)
    assert "epa" in table.columns
    assert pd.isna(table.loc[0, "epa"])
    assert reconciliation.startswith("CONFIRMED")
    assert quarter_scores.loc[0, "home_points"] == 7
    assert payload["retrieval_timestamp"] == "2026-09-10T12:00:00+00:00"
    assert payload["missing_fields"] == ["epa", "desc"]


def test_snap_counts_join_by_stable_ids_and_drop_ambiguous_mappings(monkeypatch):
    snapshots = pl.DataFrame({
        "game_id": ["g1", "g2"],
        "week": [1, 2],
        "team": ["AAA", "BBB"],
        "opponent": ["BBB", "AAA"],
        "pfr_player_id": ["pfr-1", "pfr-2"],
        "offense_snaps": [30, 40],
        "offense_pct": [0.5, 0.6],
        "defense_snaps": [0, 0],
        "defense_pct": [0.0, 0.0],
        "st_snaps": [2, 3],
        "st_pct": [0.1, 0.2],
    })
    rosters = pl.DataFrame({
        "gsis_id": ["gsis-1", "gsis-2", "gsis-3"],
        "pfr_id": ["pfr-1", "pfr-2", "pfr-2"],
    })
    monkeypatch.setattr(
        historical_player_data,
        "load_historical_snap_counts",
        lambda season: snapshots,
    )
    monkeypatch.setattr(
        historical_player_data,
        "load_historical_rosters",
        lambda season: rosters,
    )

    linked = get_player_snap_counts("gsis-1", 2026)
    ambiguous = get_player_snap_counts("gsis-2", 2026)

    assert linked["game_id"].to_list() == ["g1"]
    assert ambiguous.is_empty()


def test_ftn_participation_is_not_loaded_by_default(monkeypatch):
    def forbidden_loader(*args, **kwargs):
        raise AssertionError("FTN participation must not be loaded.")

    monkeypatch.setattr(
        historical_player_data.nfl,
        "load_participation",
        forbidden_loader,
    )
    with pytest.raises(ValueError, match="excluded"):
        historical_player_data.load_historical_participation(2023)


def test_dataset_registry_persists_local_coverage_and_ftn_exclusion(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "registry.duckdb")
    database.initialize_database()
    with database.get_connection() as conn:
        for table_name in ("schedules", "team_stats", "player_stats", "rosters"):
            conn.execute(
                f"CREATE TABLE {table_name} (season INTEGER, week INTEGER)"
            )

    records = refresh_dataset_registry()
    record_dataset_freshness(
        "play_by_play",
        "2026-09-10T12:00:00+00:00",
        workflow_status="success",
        latest_season=2026,
        latest_week=14,
        row_count=100,
    )
    record_dataset_observation(
        "play_by_play",
        retrieved_at="2026-09-10T12:00:00+00:00",
        latest_season=2026,
        latest_week=14,
        row_count=100,
    )
    record_dataset_freshness(
        "nextgen_stats_passing",
        "2026-09-10T12:00:00+00:00",
        workflow_status="success",
        latest_season=2026,
        latest_week=14,
        row_count=100,
    )
    refreshed_records = refresh_dataset_registry()
    registry = database.get_dataset_availability()
    ftn = registry.loc[
        registry["dataset_name"] == "participation_ftn"
    ].iloc[0]
    charting = registry.loc[
        registry["dataset_name"] == "coverage_charting"
    ].iloc[0]
    pbp = registry.loc[
        registry["dataset_name"] == "play_by_play"
    ].iloc[0]

    assert len(records) >= 10
    assert ftn["workflow_status"] == "Excluded by default policy"
    assert charting["workflow_status"] == "Excluded by default policy"
    assert pd.isna(ftn["retrieval_timestamp"])
    assert pbp["availability_classification"] == "STALE"
    assert pbp["latest_available_week"] == 14
    assert pbp["retrieval_timestamp"] == "2026-09-10T12:00:00+00:00"
    assert "1999 onward" in pbp["available_seasons"]
    assert "retrieved seasons: 2026" in pbp["available_seasons"]
    ngs = registry.loc[
        registry["dataset_name"] == "nextgen_stats_passing"
    ].iloc[0]
    assert "retrieved seasons: 2026" in ngs["available_seasons"]
    assert ngs["availability_classification"] == "STALE"
    assert ngs["local_record_count"] == 100
    assert len(refreshed_records) >= len(records)
    assert _classify_availability(
        {"classification": "unavailable"},
        100,
    ) == "STALE"


def test_registry_latest_week_excludes_future_and_postseason_records(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "week-coverage.duckdb")
    database.initialize_database()
    with database.get_connection() as conn:
        conn.execute("""
            CREATE TABLE schedules (
                season INTEGER, week INTEGER, game_type VARCHAR,
                home_score INTEGER, away_score INTEGER
            )
        """)
        conn.execute("""
            INSERT INTO schedules VALUES
                (2026, 14, 'REG', 20, 17),
                (2026, 18, 'REG', NULL, NULL),
                (2026, 22, 'POST', 24, 21),
                (2025, 18, 'REG', 20, 17)
        """)
        for table_name in ("team_stats", "player_stats"):
            conn.execute(
                f"CREATE TABLE {table_name} "
                "(season INTEGER, week INTEGER, season_type VARCHAR)"
            )
            conn.execute(
                f"INSERT INTO {table_name} VALUES "
                "(2026, 14, 'REG'), (2026, 22, 'POST'), "
                "(2025, 18, 'REG')"
            )
        conn.execute("CREATE TABLE rosters (season INTEGER)")

    registry = {
        record["dataset_name"]: record
        for record in refresh_dataset_registry()
    }

    assert registry["schedules"]["latest_available_week"] == 14
    assert registry["team_stats"]["latest_available_week"] == 14
    assert registry["player_stats"]["latest_available_week"] == 14


def test_synthetic_experiment_reproducibility_and_exports():
    first_samples, first_metadata = run_statistical_experiment(500, 42)
    second_samples, second_metadata = run_statistical_experiment(500, 42)
    parsed_metadata = json.loads(statistical_experiment_json(first_metadata))

    assert (first_samples == second_samples).all()
    assert first_metadata == second_metadata
    assert parsed_metadata["simulation_count"] == 500
    assert parsed_metadata["random_seed"] == 42
    assert "iteration,synthetic_value" in statistical_experiment_csv(
        first_samples
    )
    assert parsed_metadata["summary"]["monte_carlo_standard_error_of_mean"] > 0
