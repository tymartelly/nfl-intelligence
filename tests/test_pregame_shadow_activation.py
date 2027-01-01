import pandas as pd
import pytest
from pathlib import Path

import duckdb

from player_feature_data import build_pregame_features
from historical_research_inference import (
    HistoricalInferenceError,
    infer_prospective_shadow,
)


def _write_player_database(path):
    con = duckdb.connect(str(path))
    con.execute("""
        CREATE TABLE schedules (
            season INTEGER,
            game_id VARCHAR,
            gameday VARCHAR,
            gametime VARCHAR
        )
    """)
    con.execute("""
        CREATE TABLE player_stats (
            season INTEGER,
            game_id VARCHAR,
            player_id VARCHAR,
            attempts DOUBLE,
            completions DOUBLE,
            passing_yards DOUBLE,
            carries DOUBLE,
            rushing_yards DOUBLE,
            targets DOUBLE,
            receptions DOUBLE,
            receiving_yards DOUBLE
        )
    """)
    con.executemany(
        "INSERT INTO schedules VALUES (?, ?, ?, ?)",
        [
            (2026, "G1", "2026-09-10", "20:15"),
            (2026, "G2", "2026-09-17", "20:15"),
            (2026, "G3", "2026-09-24", "20:15"),
        ],
    )
    con.executemany(
        """
        INSERT INTO player_stats VALUES
        (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (2026, "G1", "P1", 30, 20, 200, 2, 10, 8, 7, 70),
            (2026, "G2", "P1", 40, 30, 300, 4, 20, 10, 9, 90),
        ],
    )
    con.close()


def test_pregame_features_exclude_target_and_future(tmp_path):
    path = tmp_path / "players.duckdb"
    _write_player_database(path)

    package = build_pregame_features(
        "G3",
        "P1",
        "2026-09-24T00:15:00+00:00",
        season=2026,
        database_path=path,
    )

    assert package["prior_observation_count"] == 2
    assert package["features"]["last_3_attempts_mean"] == 35.0
    assert package["features"]["last_3_passing_yards_mean"] == 250.0
    assert [row["game_id"] for row in package["feature_source_observations"]] == ["G1", "G2"]


def test_pregame_features_reject_missing_prior_observations(tmp_path):
    path = tmp_path / "players.duckdb"
    _write_player_database(path)

    with pytest.raises(ValueError, match="No prior observations"):
        build_pregame_features(
            "G3",
            "P2",
            "2026-09-24T00:15:00+00:00",
            season=2026,
            database_path=path,
        )


def test_pregame_features_exclude_previous_season_and_eastern_future(tmp_path):
    path = tmp_path / "players.duckdb"
    _write_player_database(path)
    with duckdb.connect(str(path)) as con:
        con.executemany(
            "INSERT INTO schedules VALUES (?, ?, ?, ?)",
            [
                (2025, "OLD", "2025-12-01", "20:15"),
                (2026, "LATE", "2026-09-23", "22:00"),
            ],
        )
        con.executemany(
            "INSERT INTO player_stats VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (2025, "OLD", "P1", 900, 900, 900, 900, 900, 900, 900, 900),
                (2025, "OLD", "P2", 900, 900, 900, 900, 900, 900, 900, 900),
                (2026, "LATE", "P1", 999, 999, 999, 999, 999, 999, 999, 999),
                (2026, "G3", "P1", 888, 888, 888, 888, 888, 888, 888, 888),
            ],
        )

    package = build_pregame_features(
        "G3", "P1", "2026-09-24T00:15:00Z",
        season=2026, database_path=path,
    )
    assert package["prior_observation_count"] == 2
    assert [row["game_id"] for row in package["feature_source_observations"]] == ["G1", "G2"]
    assert package["features"] == {
        "last_3_attempts_mean": 35.0,
        "last_3_completions_mean": 25.0,
        "last_3_passing_yards_mean": 250.0,
        "last_3_carries_mean": 3.0,
        "last_3_rushing_yards_mean": 15.0,
        "last_3_targets_mean": 9.0,
        "last_3_receptions_mean": 8.0,
        "last_3_receiving_yards_mean": 80.0,
    }
    with pytest.raises(ValueError, match="No prior observations"):
        build_pregame_features(
            "G3", "P2", "2026-09-24T00:15:00Z",
            season=2026, database_path=path,
        )


def test_pregame_features_reject_cutoff_at_or_after_kickoff(tmp_path):
    path = tmp_path / "players.duckdb"
    _write_player_database(path)
    with pytest.raises(ValueError, match="cutoff.*before.*kickoff"):
        build_pregame_features(
            "G3", "P1", "2026-09-25T00:15:00Z",
            season=2026, database_path=path,
        )


def test_pregame_features_exclude_games_after_current_time(tmp_path, monkeypatch):
    import player_feature_data

    path = tmp_path / "players.duckdb"
    _write_player_database(path)
    with duckdb.connect(str(path)) as con:
        con.execute(
            "INSERT INTO schedules VALUES (?, ?, ?, ?)",
            [2026, "NOT_YET", "2026-09-22", "20:15"],
        )
        con.execute(
            "INSERT INTO player_stats VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [2026, "NOT_YET", "P1", 999, 999, 999, 999, 999, 999, 999, 999],
        )
    monkeypatch.setattr(
        player_feature_data, "_now_utc",
        lambda: pd.Timestamp("2026-09-20T00:00:00Z"),
    )
    package = build_pregame_features(
        "G3", "P1", "2026-09-24T00:15:00Z",
        season=2026, database_path=path,
    )
    assert package["prior_observation_count"] == 2
    assert package["features"]["last_3_passing_yards_mean"] == 250.0
    assert package["observation_cutoff_utc"] == "2026-09-20T00:00:00+00:00"


def test_observation_content_comparison_is_bound_and_does_not_authenticate_times(tmp_path):
    from player_runtime_evidence import assess_player_observation_content
    from publisher_evidence import sha256

    path = tmp_path / "players.duckdb"
    _write_player_database(path)
    package = build_pregame_features(
        "G3", "P1", "2026-09-24T00:15:00Z", season=2026, database_path=path,
    )
    source = tmp_path / "player_stats"
    source.mkdir()
    content = source / "content.csv"
    rows = pd.DataFrame(package["feature_source_observations"])
    rows.to_csv(content, index=False)
    publisher = {"datasets": {"player_stats": {
        "verified": True, "content_sha256": sha256(content),
        "timestamp_utc": "2026-09-20T00:00:00Z",
    }}}
    result = assess_player_observation_content(tmp_path, publisher, package)
    assert result["status"] == "matched"
    assert [item["game_id"] for item in result["observations"]] == ["G1", "G2"]
    assert not result["publication_verified"]
    assert not result["completion_verified"]

    rows.loc[0, "passing_yards"] = 201
    rows.to_csv(content, index=False)
    assert assess_player_observation_content(tmp_path, publisher, package)["status"] == "content_hash_mismatch"
    publisher["datasets"]["player_stats"]["content_sha256"] = sha256(content)
    result = assess_player_observation_content(tmp_path, publisher, package)
    assert result["status"] == "not_fully_matched"
    assert result["observations"][0]["different_metrics"] == ["passing_yards"]

    rows = pd.DataFrame(package["feature_source_observations"])
    rows.loc[0, "player_id"] = "OTHER"
    rows.to_csv(content, index=False)
    publisher["datasets"]["player_stats"]["content_sha256"] = sha256(content)
    result = assess_player_observation_content(tmp_path, publisher, package)
    assert result["observations"][0]["status"] == "missing"

    rows = pd.DataFrame(package["feature_source_observations"])
    pd.concat([rows, rows.iloc[[0]]]).to_csv(content, index=False)
    publisher["datasets"]["player_stats"]["content_sha256"] = sha256(content)
    result = assess_player_observation_content(tmp_path, publisher, package)
    assert result["observations"][0]["status"] == "ambiguous"

    publisher["datasets"]["player_stats"]["timestamp_utc"] = "2026-09-25T00:00:00Z"
    assert assess_player_observation_content(tmp_path, publisher, package)["status"] == "content_timestamp_after_observation_cutoff"


def test_shadow_inference_requires_complete_evidence():
    cutoff = pd.Timestamp("2026-09-24T00:15:00Z")
    kickoff = pd.Timestamp("2026-09-24T20:15:00Z")
    features = {
        "last_3_attempts_mean": 35.0,
        "last_3_completions_mean": 25.0,
        "last_3_passing_yards_mean": 250.0,
        "last_3_carries_mean": 3.0,
        "last_3_rushing_yards_mean": 15.0,
    }

    with pytest.raises(HistoricalInferenceError, match="denied"):
        infer_prospective_shadow(
            position="QB",
            outcome="passing_yards",
            feature_values=features,
            game_id="G3",
            player_id="P1",
            cutoff_utc=cutoff,
            kickoff_utc=kickoff,
            authorization_facts={
                "feature_eligibility": True,
                "dataset_eligibility": True,
                "model_compatibility": True,
                "artifact_integrity": True,
                "temporal_validity": True,
                "evidence_completeness": False,
                "source_freshness": False,
            },
        )


def test_shadow_inference_rejects_unmatched_2026_inputs(tmp_path, monkeypatch):
    import database
    import operational_authorization_assessment
    import player_runtime_evidence

    path = tmp_path / "players.duckdb"
    _write_player_database(path)
    monkeypatch.setattr(database, "CURRENT_DB_PATH", path)
    monkeypatch.setattr(
        operational_authorization_assessment,
        "assess_authorization",
        lambda *args, **kwargs: {"authorized": True},
    )
    monkeypatch.setattr(
        player_runtime_evidence, "assess_runtime_evidence",
        lambda **kwargs: {
            "facts": {"temporal_validity": True},
            "shadow_readiness": {"scope_authorized": True},
        },
    )
    cutoff = "2026-09-24T00:15:00Z"
    kickoff = "2026-09-25T00:15:00Z"
    package = build_pregame_features(
        "G3", "P1", cutoff, season=2026, database_path=path,
    )
    arguments = {
        "position": "QB",
        "outcome": "passing_yards",
        "game_id": "G3",
        "player_id": "P1",
        "cutoff_utc": cutoff,
        "kickoff_utc": kickoff,
        "authorization_facts": {},
    }

    result = infer_prospective_shadow(
        **arguments, feature_values=package["features"],
    )
    assert result["game_id"] == "G3"

    altered = dict(package["features"], last_3_passing_yards_mean=999.0)
    with pytest.raises(HistoricalInferenceError, match="2026.*features"):
        infer_prospective_shadow(**arguments, feature_values=altered)

    arguments["kickoff_utc"] = "2026-09-25T01:15:00Z"
    with pytest.raises(HistoricalInferenceError, match="kickoff"):
        infer_prospective_shadow(**arguments, feature_values=package["features"])

    with duckdb.connect(str(path)) as con:
        con.execute("UPDATE schedules SET season = 2025 WHERE game_id = 'G3'")
    arguments["kickoff_utc"] = kickoff
    with pytest.raises(HistoricalInferenceError, match="requires 2026-season inputs"):
        infer_prospective_shadow(**arguments, feature_values=package["features"])


def test_shadow_inference_rechecks_temporal_evidence(tmp_path, monkeypatch):
    import database
    import operational_authorization_assessment
    import player_runtime_evidence

    path = tmp_path / "players.duckdb"
    _write_player_database(path)
    monkeypatch.setattr(database, "CURRENT_DB_PATH", path)
    monkeypatch.setattr(
        operational_authorization_assessment, "assess_authorization",
        lambda *args, **kwargs: {"authorized": True},
    )
    monkeypatch.setattr(
        player_runtime_evidence, "assess_runtime_evidence",
        lambda **kwargs: {
            "facts": {"temporal_validity": False},
            "shadow_readiness": {"scope_authorized": False},
        },
    )
    cutoff = "2026-09-24T00:15:00Z"
    package = build_pregame_features("G3", "P1", cutoff, season=2026, database_path=path)
    with pytest.raises(HistoricalInferenceError, match="temporal evidence unverified"):
        infer_prospective_shadow(
            position="QB", outcome="passing_yards", feature_values=package["features"],
            game_id="G3", player_id="P1", cutoff_utc=cutoff,
            kickoff_utc="2026-09-25T00:15:00Z",
            authorization_facts={"temporal_validity": True},
        )


def test_runtime_evidence_resolves_actual_shadow_prerequisites():
    from player_runtime_evidence import assess_runtime_evidence

    root = Path(__file__).resolve().parents[1]
    runtime = assess_runtime_evidence(
        root / "data" / "source_verification"
        / "publisher_verified_2f95518f31754a21b6f3ba81efc4cf32",
        root / "data" / "timestamp_evidence"
        / "publisher_verified"
        / "2a6369b9620f4f58a4e209bdafbbbc80",
        "2026-12-19T21:00:00+00:00",
        game_id="2026_15_SEA_PHI",
        player_id="00-0036389",
        season=2026,
        position="QB",
    )

    assert runtime["facts"]["feature_eligibility"] is True
    assert runtime["facts"]["dataset_eligibility"] is True
    assert runtime["facts"]["model_compatibility"] is True
    assert runtime["facts"]["artifact_integrity"] is True
    assert runtime["facts"]["chronological_validity"] is True
    assert runtime["facts"]["temporal_validity"] is True
    assert runtime["facts"]["evidence_completeness"] is True
    assert runtime["temporal_evidence"]["publication_verified"] is True
    assert runtime["temporal_evidence"]["completion_verified"] is True
    assert runtime["facts"]["source_freshness"] is True
    assert runtime["facts"]["player_eligibility"] is True
    assert runtime["shadow_readiness"]["scope_authorized"] is True
