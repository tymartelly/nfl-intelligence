from types import SimpleNamespace

import duckdb
import pandas as pd
import pytest

import contextual_pregame_features as contextual
import database


@pytest.fixture
def contextual_source(tmp_path, monkeypatch):
    path = tmp_path / "context.duckdb"
    with duckdb.connect(str(path)) as con:
        con.execute("""
            CREATE TABLE schedules (
                season INTEGER, game_id VARCHAR, gameday VARCHAR, gametime VARCHAR,
                home_team VARCHAR, away_team VARCHAR, home_score INTEGER,
                away_score INTEGER, location VARCHAR
            )
        """)
        con.executemany("INSERT INTO schedules VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", [
            (2025, "OLD", "2025-09-01", "13:00", "AAA", "BBB", 1, 0, "Home"),
            (2026, "G1", "2026-09-10", "20:15", "AAA", "CCC", 1, 0, "Home"),
            (2026, "G2", "2026-09-17", "20:15", "BBB", "CCC", 1, 0, "Home"),
            (2026, "G3", "2026-09-24", "20:15", "AAA", "BBB", None, None, "Home"),
            (2026, "LATE", "2026-09-24", "21:00", "AAA", "BBB", 1, 0, "Home"),
        ])
        con.execute("""
            CREATE TABLE player_stats (
                season INTEGER, game_id VARCHAR, player_id VARCHAR, team VARCHAR,
                attempts DOUBLE, completions DOUBLE, passing_yards DOUBLE,
                carries DOUBLE, rushing_yards DOUBLE, targets DOUBLE,
                receptions DOUBLE, receiving_yards DOUBLE
            )
        """)
        con.executemany("INSERT INTO player_stats (season, game_id, player_id, team) VALUES (?, ?, ?, ?)", [
            (2025, "OLD", "P1", "AAA"),
            (2026, "G1", "P1", "AAA"),
            (2026, "G3", "P1", "AAA"),
            (2026, "LATE", "P1", "AAA"),
        ])
        con.execute("""
            CREATE TABLE prediction_pbp_archive_manifest (
                season INTEGER, source_file_sha256 VARCHAR, source_version VARCHAR,
                retrieved_at_utc VARCHAR
            )
        """)
        con.execute("INSERT INTO prediction_pbp_archive_manifest VALUES (?, ?, ?, ?)",
                    [2026, "a" * 64, "fixture", "2026-09-01T00:00:00Z"])
        con.execute("CREATE TABLE prediction_pbp_archive (qb_hit DOUBLE, yardline_100 DOUBLE)")
        con.execute("""
            CREATE TABLE defense_actual_position (
                season INTEGER, game_id VARCHAR, defense_team VARCHAR,
                model_position VARCHAR, defense_schema_version VARCHAR,
                passing_yards_allowed DOUBLE, passing_yards_allowed_complete BOOLEAN,
                rushing_yards_allowed DOUBLE, rushing_yards_allowed_complete BOOLEAN,
                receiving_yards_allowed DOUBLE, receiving_yards_allowed_complete BOOLEAN,
                targets_allowed DOUBLE, targets_allowed_complete BOOLEAN
            )
        """)
        con.executemany("INSERT INTO defense_actual_position VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", [
            (2025, "OLD", "BBB", "WR", "v1", 999, True, 999, True, 999, True, 999, True),
            (2026, "G2", "BBB", "WR", "v1", 0, True, 10, False, 120, True, 12, True),
            (2026, "G3", "BBB", "WR", "v1", 999, True, 999, True, 999, True, 999, True),
            (2026, "LATE", "BBB", "WR", "v1", 999, True, 999, True, 999, True, 999, True),
            (2026, "G2", "BBB", "RB", "v1", 0, True, 50, True, 40, True, 5, True),
        ])

    columns = [
        "season", "game_id", "play_id", "posteam", "defteam", "play_type",
        "epa", "success", "yards_gained", "qb_dropback", "pass_attempt",
        "sack", "passer_player_id", "receiver_player_id", "rusher_player_id",
        "qb_hit", "yardline_100",
    ]
    plays = pd.DataFrame([
        [2026, "G1", 1, "AAA", "CCC", "pass", .2, 1, 10, 1, 1, 0, "Q1", "P1", None, 0, 15],
        [2026, "G1", 2, "AAA", "CCC", "pass", -.2, 0, 0, 1, 1, 0, "Q1", "P2", None, None, 50],
        [2026, "G1", 3, "AAA", "CCC", "run", .1, 1, 5, 0, 0, 0, None, None, "P1", 0, 10],
        [2026, "G2", 1, "CCC", "BBB", "pass", .4, 1, 30, 1, 1, 0, "Q2", "P3", None, 1, 20],
        [2026, "G2", 2, "CCC", "BBB", "run", -.2, 0, 0, 0, 0, 0, None, None, "P4", 0, 70],
        [2026, "G3", 1, "BBB", "AAA", "pass", 100, 1, 999, 1, 1, 0, "Q2", "P3", None, 0, 10],
        [2026, "LATE", 1, "AAA", "BBB", "pass", 100, 1, 999, 1, 1, 0, "Q1", "P1", None, 0, 10],
    ], columns=columns)
    source = SimpleNamespace(
        data_version="a" * 12,
        source_version="fixture",
        retrieved_at_utc="2026-09-01T00:00:00Z",
        filter_version="test-filter",
    )
    archive = SimpleNamespace(plays=plays, source=source, supplement_data_version=None)
    monkeypatch.setattr(database, "CURRENT_DB_PATH", path)
    monkeypatch.setattr(contextual, "load_filtered_plays", lambda *args, **kwargs: archive)
    return archive


def test_contextual_features_are_same_season_lagged_and_research_only(contextual_source):
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    features = {row["feature_id"]: row for row in result["features"]}
    assert features["opponent_yards_allowed_per_play"]["value"] == 15
    assert features["opponent_explosive_rate"]["value"] == .5
    assert features["opponent_position_receiving_yards_allowed"]["value"] == 120
    assert features["opponent_position_receiving_yards_allowed"]["source_game_ids"] == ["G2"]
    assert features["opponent_position_rushing_yards_allowed"]["value"] is None
    assert features["team_pass_rate"]["value"] == pytest.approx(2 / 3)
    assert features["player_target_share"]["value"] == .5
    assert features["player_red_zone_target_share"]["value"] == 1
    assert features["player_red_zone_rush_share"]["value"] == 1
    assert features["team_rest_days"]["value"] == 14
    assert features["home_indicator"]["value"] == 1
    assert features["opponent_qb_hit_rate"]["value"] == 1
    assert all(row["season"] == 2026 for row in result["features"])
    assert all(
        "G3" not in row["source_game_ids"] for row in result["features"]
        if row["feature_group"] not in (
            "home_field", "starting_role_changes", "weather", "wind", "stadium_and_roof",
        )
    )
    assert all("LATE" not in row["source_game_ids"] for row in result["features"])
    assert all(not row["pregame_feature_eligible"] for row in result["features"])
    assert not features["forecast_temperature_f"]["pregame_feature_eligible"]
    assert all(not row["chronological_training_eligible"] for row in result["features"])
    assert not result["player_team_membership_verified"]


def test_existing_feature_definitions_and_missing_opportunities(contextual_source):
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = {row["feature_id"]: row for row in result["features"]}
    expected = {
        "opponent_yards_allowed_per_play": 15,
        "opponent_success_allowed": .5,
        "opponent_explosive_rate": .5,
        "opponent_position_passing_yards_allowed": 0,
        "opponent_position_rushing_yards_allowed": None,
        "opponent_position_receiving_yards_allowed": 120,
        "opponent_position_targets_allowed": 12,
        "opponent_epa_allowed_overall": .1,
        "opponent_epa_allowed_passing": .4,
        "opponent_epa_allowed_rushing": -.2,
        "team_epa_overall": 1 / 30,
        "team_epa_passing": 0,
        "team_epa_rushing": .1,
        "team_pass_rate": 2 / 3,
        "team_run_rate": 1 / 3,
        "opponent_sack_rate": 0,
        "opponent_qb_hit_rate": 1,
        "player_target_share": .5,
        "player_red_zone_pass_share": 0,
        "player_red_zone_target_share": 1,
        "player_red_zone_rush_share": 1,
        "team_rest_days": 14,
        "home_indicator": 1,
        "away_indicator": 0,
        "neutral_indicator": 0,
    }
    for name, value in expected.items():
        if value is None:
            assert rows[name]["value"] is None
        else:
            assert rows[name]["value"] == pytest.approx(value), name
    for name in (
        "attempts", "completions", "passing_yards", "carries",
        "rushing_yards", "targets", "receptions", "receiving_yards",
    ):
        assert rows[f"player_matchup_{name}_per_game"]["value"] is None
    contextual_source.plays.loc[1, "receiver_player_id"] = None
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    target_share = next(row for row in result["features"] if row["feature_id"] == "player_target_share")
    assert target_share["value"] == 1
    assert target_share["sample_count"] == 1
    assert target_share["possible_count"] == 2
    assert target_share["missing_status"] == "partial"


def test_all_groups_identify_missing_features_without_claiming_model_use(contextual_source):
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = result["features"]
    assert len({row["feature_group"] for row in rows}) == 20
    assert len(result["group_status"]) == 20
    assert set(result["group_status"].values()) <= {"partial_research_only", "unavailable"}
    assert set(result["unavailable_groups"]) == {
        group for group, status in result["group_status"].items() if status == "unavailable"
    }
    assert "historical_matchup" in result["unavailable_groups"]
    assert "historical_matchup" not in result["partial_groups"]
    assert all(not row["consumed_by_trained_model"] for row in rows)
    assert all(row["missing_reason"] for row in rows if row["value"] is None)
    ngs = [row for row in rows if row["feature_group"] == "next_gen_stats"]
    assert ngs and all(row["value"] is None for row in ngs)
    assert any(row["feature_id"] == "ngs_receiving_avg_separation" for row in ngs)


def test_snap_history_excludes_other_seasons_teams_and_games(contextual_source):
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("""
            CREATE TABLE participation_availability (
                season INTEGER, game_id VARCHAR, player_id VARCHAR,
                team_normalized VARCHAR, offense_snaps DOUBLE, offense_pct DOUBLE
            )
        """)
        con.executemany("INSERT INTO participation_availability VALUES (?, ?, ?, ?, ?, ?)", [
            (2025, "OLD", "P1", "AAA", 999, 1),
            (2026, "G1", "P1", "AAA", 40, .8),
            (2026, "G2", "P1", "BBB", 999, 1),
            (2026, "G3", "P1", "AAA", 999, 1),
            (2026, "LATE", "P1", "AAA", 999, 1),
            (2026, "G1", "P2", "AAA", 999, 1),
        ])
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = {row["feature_id"]: row for row in result["features"]}
    assert rows["prior_offensive_snaps_mean"]["value"] == 40
    assert rows["prior_offensive_snap_share_mean"]["value"] == .8
    assert rows["prior_offensive_snaps_mean"]["source_game_ids"] == ["G1"]
    assert rows["expected_offensive_snap_count"]["value"] is None
    assert rows["expected_offensive_snap_share"]["value"] is None


def test_season_averages_use_only_prior_2026_games(contextual_source):
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("""
            UPDATE player_stats
            SET attempts = 30, completions = 21, passing_yards = 315,
                carries = 4, rushing_yards = 28, targets = 9,
                receptions = 7, receiving_yards = 96
            WHERE season = 2026 AND game_id = 'G1' AND player_id = 'P1'
        """)
        con.execute("""
            UPDATE player_stats
            SET attempts = 999, completions = 999, passing_yards = 9999,
                carries = 999, rushing_yards = 9999, targets = 999,
                receptions = 999, receiving_yards = 9999
            WHERE season = 2025 AND game_id = 'OLD' AND player_id = 'P1'
        """)
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = {row["feature_id"]: row for row in result["features"]}
    assert rows["season_avg_passing_attempts"]["value"] == pytest.approx(30.0)
    assert rows["season_avg_passing_yards"]["value"] == pytest.approx(315.0)
    assert rows["season_avg_rushing_attempts"]["value"] == pytest.approx(4.0)
    assert rows["season_avg_rushing_yards"]["value"] == pytest.approx(28.0)
    assert rows["season_avg_targets"]["value"] == pytest.approx(9.0)
    assert rows["season_avg_receptions"]["value"] == pytest.approx(7.0)
    assert rows["season_avg_receiving_yards"]["value"] == pytest.approx(96.0)
    assert rows["season_avg_passing_attempts"]["source_game_ids"] == ["G1"]


def test_season_reset_elo_uses_only_previous_same_season_weeks_and_handles_ties(contextual_source):
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("ALTER TABLE schedules ADD COLUMN week INTEGER")
        con.execute("""
            UPDATE schedules SET week = CASE game_id
              WHEN 'OLD' THEN 1 WHEN 'G1' THEN 1 WHEN 'G2' THEN 2
              WHEN 'G3' THEN 3 WHEN 'LATE' THEN 4 END
        """)
        con.execute("UPDATE schedules SET away_score=home_score WHERE game_id='G2'")
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = {row["feature_id"]: row for row in result["features"]}
    assert rows["team_season_reset_elo"]["value"] == pytest.approx(1512)
    assert rows["opponent_season_reset_elo"]["value"] == pytest.approx(
        1500 + 24 * (.5 - 1 / (1 + 10 ** (-12 / 400)))
    )
    assert rows["team_season_reset_elo"]["source_game_ids"] == ["G1", "G2"]


def test_forecast_requires_target_identity_and_cutoff(contextual_source, monkeypatch):
    import weather_forecast_eligibility

    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("""
            CREATE TABLE game_weather_forecasts (
                season INTEGER, game_id VARCHAR, forecast_id VARCHAR,
                retrieved_at_utc TIMESTAMPTZ, kickoff_utc TIMESTAMPTZ,
                weather_data_type VARCHAR, average_temperature_f DOUBLE,
                average_humidity_pct DOUBLE, total_precipitation_mm DOUBLE,
                average_wind_mph DOUBLE, maximum_gust_mph DOUBLE
            )
        """)
        con.execute("""
            CREATE TABLE weather_forecast_manifest (
                game_id VARCHAR, forecast_id VARCHAR, response_sha256 VARCHAR
            )
        """)
        con.execute("CREATE TABLE game_weather_forecast_hourly (game_id VARCHAR)")
        con.execute(
            "INSERT INTO game_weather_forecasts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [2026, "G3", "F1", "2026-09-23T12:00:00Z", "2026-09-25T00:15:00Z",
             "live_forecast", 50, 80, 2, 10, 20],
        )
        con.execute("INSERT INTO weather_forecast_manifest VALUES (?, ?, ?)", ["G3", "F1", "a" * 64])

    def eligible(**kwargs):
        assert kwargs["as_of"] == pd.Timestamp("2026-09-25T00:00:00Z")
        return pd.DataFrame([{
            "game_id": "G3", "forecast_id": "F1",
            "retrieved_at_utc": pd.Timestamp("2026-09-23T12:00:00Z"),
        }])

    monkeypatch.setattr(weather_forecast_eligibility, "load_latest_eligible_forecasts", eligible)
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = {row["feature_id"]: row for row in result["features"]}
    assert rows["forecast_temperature_f"]["value"] == 50
    assert rows["forecast_wind_mph"]["value"] == 10
    assert rows["forecast_gust_mph"]["source_version"] == "a" * 64
    assert not rows["forecast_temperature_f"]["pregame_feature_eligible"]
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("UPDATE game_weather_forecasts SET kickoff_utc='2026-09-26T00:15:00Z'")
    with pytest.raises(ValueError, match="forecast changed"):
        contextual.build_contextual_research_features(
            "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
        )
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("""
            UPDATE game_weather_forecasts
            SET kickoff_utc='2026-09-25T00:15:00Z', retrieved_at_utc='2026-09-25T00:01:00Z'
        """)
    monkeypatch.setattr(weather_forecast_eligibility, "load_latest_eligible_forecasts", lambda **kwargs: pd.DataFrame([{
        "game_id": "G3", "forecast_id": "F1",
        "retrieved_at_utc": pd.Timestamp("2026-09-25T00:01:00Z"),
    }]))
    with pytest.raises(ValueError, match="cutoff-compatible"):
        contextual.build_contextual_research_features(
            "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
        )


def test_current_role_joins_player_and_team_without_assuming_transition(contextual_source, monkeypatch):
    import player_dashboard_players

    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("ALTER TABLE schedules ADD COLUMN week INTEGER")
        con.execute("UPDATE schedules SET week = 3 WHERE game_id='G3'")
    depth_frame = pd.DataFrame([
        {"dt": "2026-09-23T00:00:00Z", "team": "BBB", "gsis_id": "P1", "pos_abb": "WR", "pos_rank": 9},
        {"dt": "2026-09-23T00:00:00Z", "team": "AAA", "gsis_id": "P1", "pos_abb": "WR", "pos_rank": 1},
        {"dt": "2026-09-26T00:00:00Z", "team": "AAA", "gsis_id": "P1", "pos_abb": "WR", "pos_rank": 3},
    ])
    monkeypatch.setattr(
        player_dashboard_players, "load_upcoming_sources",
        lambda season, cutoff: ({"depth_charts": depth_frame}, {
            name: {"retrieved_at": "2026-09-23T00:00:00Z", "content_sha256": "a" * 64}
            for name in ("depth_charts", "rosters", "injuries")
        }, cutoff),
    )
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = {row["feature_id"]: row for row in result["features"]}
    assert rows["current_projected_depth_rank"]["value"] == 1
    assert rows["current_projected_depth_rank"]["source_timestamp_utc"].startswith("2026-09-23")
    assert "depth_charts:" + "a" * 64 in rows["current_projected_depth_rank"]["source_version"]
    assert rows["confirmed_starting_role_change"]["value"] is None


def test_stadium_metadata_requires_exact_identity_and_prior_verification(contextual_source, monkeypatch):
    import stadium_registry

    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("ALTER TABLE schedules ADD COLUMN stadium_id VARCHAR")
        con.execute("ALTER TABLE schedules ADD COLUMN stadium VARCHAR")
        con.execute("UPDATE schedules SET stadium_id='S1', stadium='Venue' WHERE game_id='G3'")
    venue = {
        "physical_venue_id": "venue-1", "verified_roof_type": "outdoor",
        "elevation_ft": 12, "verification_status": "verified",
        "verification_date": "2026-09-20",
    }

    def resolve(stadium_id, stadium_name):
        assert (stadium_id, stadium_name) == ("S1", "Venue")
        return venue

    monkeypatch.setattr(stadium_registry, "resolve_stadium", resolve)
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = {row["feature_id"]: row for row in result["features"]}
    assert rows["venue_physical_id"]["value"] == "venue-1"
    assert rows["venue_roof_type"]["value"] == "outdoor"
    assert rows["game_roof_position"]["value"] is None
    venue["verification_date"] = "2026-09-25"
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    rows = {row["feature_id"]: row for row in result["features"]}
    assert rows["venue_physical_id"]["value"] is None


def test_position_defense_rejects_missing_version_in_used_rows(contextual_source):
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute("UPDATE defense_actual_position SET defense_schema_version=NULL WHERE game_id='G2'")
    with pytest.raises(ValueError, match="source version"):
        contextual.build_contextual_research_features(
            "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
        )


def test_contextual_features_reject_cross_season_and_wrong_team(contextual_source):
    with pytest.raises(ValueError, match="matchup or team"):
        contextual.build_contextual_research_features(
            "G3", "P1", "DDD", "2026-09-25T00:00:00Z", position="WR",
        )
    contextual_source.plays.loc[0, "season"] = 2025
    with pytest.raises(ValueError, match="Cross-season"):
        contextual.build_contextual_research_features(
            "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
        )


def test_contextual_features_keep_unknown_opportunities_missing(contextual_source):
    contextual_source.plays["qb_hit"] = None
    contextual_source.plays.loc[0, "yardline_100"] = None
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    features = {row["feature_id"]: row for row in result["features"]}
    assert features["opponent_qb_hit_rate"]["value"] is None
    assert features["opponent_qb_hit_rate"]["missing_status"] == "missing"
    assert features["player_red_zone_target_share"]["value"] is None
    assert features["player_red_zone_target_share"]["missing_status"] == "missing"


def test_position_defense_uses_selected_position_and_does_not_backfill(contextual_source):
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute(
            "INSERT INTO schedules VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [2026, "G4", "2026-09-21", "20:15", "BBB", "DDD", 1, 0, "Home"],
        )
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="RB",
    )
    features = {row["feature_id"]: row for row in result["features"]}
    rush = features["opponent_position_rushing_yards_allowed"]
    assert rush["value"] == 50
    assert rush["missing_status"] == "partial"
    assert rush["source_game_ids"] == ["G2"]
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z",
        position="RB", window="last_1",
    )
    features = {row["feature_id"]: row for row in result["features"]}
    assert features["opponent_position_rushing_yards_allowed"]["value"] is None


def test_matchup_history_uses_only_same_season_prior_meetings(contextual_source):
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute(
            "INSERT INTO schedules VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [2026, "G4", "2026-09-21", "20:15", "AAA", "BBB", 1, 0, "Home"],
        )
        con.execute(
            "INSERT INTO player_stats (season, game_id, player_id, team, targets, receiving_yards) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [2026, "G4", "P1", "AAA", 5, 42],
        )
        con.execute(
            "UPDATE player_stats SET receiving_yards = 999 WHERE game_id IN ('OLD', 'G3', 'LATE')"
        )
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
    )
    features = {row["feature_id"]: row for row in result["features"]}
    receiving = features["player_matchup_receiving_yards_per_game"]
    assert receiving["value"] == 42
    assert receiving["source_game_ids"] == ["G4"]
    assert features["player_matchup_targets_per_game"]["value"] == 5
    assert features["player_matchup_passing_yards_per_game"]["value"] is None


def test_contextual_feature_order_is_stable_when_plays_are_reordered(contextual_source):
    kwargs = dict(position="WR")
    first = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", **kwargs,
    )
    contextual_source.plays = contextual_source.plays.iloc[::-1].reset_index(drop=True)
    reordered = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", **kwargs,
    )
    assert [row["feature_id"] for row in first["features"]] == [
        row["feature_id"] for row in reordered["features"]
    ]


def test_contextual_windows_disclose_limited_history(contextual_source):
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR", window="last_8",
    )
    features = {row["feature_id"]: row for row in result["features"]}
    assert features["team_pass_rate"]["missing_status"] == "partial"
    assert features["team_pass_rate"]["window_coverage"] == {
        "requested_game_count": 8, "selected_game_count": 1,
        "games_with_plays": 1, "complete": False,
    }
    assert set(result["unavailable_groups"]) == {
        group for group, status in result["group_status"].items() if status == "unavailable"
    }
    with pytest.raises(ValueError, match="Unsupported contextual window"):
        contextual.build_contextual_research_features(
            "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR", window="since_starter",
        )


def test_last_game_does_not_backfill_older_opportunities(contextual_source):
    with duckdb.connect(str(database.CURRENT_DB_PATH)) as con:
        con.execute(
            "INSERT INTO schedules VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [2026, "G4", "2026-09-21", "20:15", "AAA", "DDD", 1, 0, "Home"],
        )
        con.execute("INSERT INTO player_stats (season, game_id, player_id, team) VALUES (?, ?, ?, ?)", [2026, "G4", "P1", "AAA"])
    row = contextual_source.plays.iloc[2].copy()
    row["game_id"] = "G4"
    row["defteam"] = "DDD"
    contextual_source.plays = pd.concat(
        [contextual_source.plays, row.to_frame().T], ignore_index=True,
    )
    result = contextual.build_contextual_research_features(
        "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR", window="last_1",
    )
    features = {row["feature_id"]: row for row in result["features"]}
    assert features["team_pass_rate"]["value"] == 0
    assert features["team_pass_rate"]["source_game_ids"] == ["G4"]
    assert features["player_target_share"]["value"] is None


def test_contextual_features_reject_inconsistent_archive_and_kickoff(contextual_source):
    with pytest.raises(ValueError, match="cutoff must be before kickoff"):
        contextual.build_contextual_research_features(
            "G3", "P1", "AAA", "2026-09-25T00:15:00Z", position="WR",
        )
    contextual_source.source.data_version = "b" * 12
    with pytest.raises(ValueError, match="archive version changed"):
        contextual.build_contextual_research_features(
            "G3", "P1", "AAA", "2026-09-25T00:00:00Z", position="WR",
        )
