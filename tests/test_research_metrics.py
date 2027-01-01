"""Hand-checkable tests for the Phase 1 research metrics."""

from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
import pytest

import database
import research_metrics as rm
import research_pbp
from research_pbp import OPTIONAL_COLUMNS, REQUIRED_COLUMNS

TEXT_COLUMNS = {
    "game_id", "posteam", "defteam", "play_type", "passer_player_id",
    "receiver_player_id", "rusher_player_id", "pass_location",
}


def _play(**overrides) -> dict:
    base = {c: np.nan for c in REQUIRED_COLUMNS}
    base.update(
        season=2026, week=1, game_id="g1", posteam="AAA", defteam="BBB",
        qtr=1, wp=0.5, play_type="pass", epa=0.0, success=0.0,
        qb_dropback=1, qb_scramble=0, sack=0, interception=0, fumble_lost=0,
        pass_attempt=1, rush_attempt=0, game_seconds_remaining=3000,
        score_differential=0,
    )
    base.update(overrides)
    return base


def _frame(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(rows)


def test_rank_one_is_best_for_both_directions():
    frame = pd.DataFrame({"team": ["A", "B", "C"], "v": [3.0, 1.0, 2.0]})
    high = rm.add_rank(frame, "v", higher_is_better=True)
    low = rm.add_rank(frame, "v", higher_is_better=False)

    assert high.set_index("team")["v_rank"].to_dict() == {"A": 1, "B": 3, "C": 2}
    assert low.set_index("team")["v_rank"].to_dict() == {"A": 3, "B": 1, "C": 2}


def test_success_rate_denominator_excludes_missing_success_and_covers_defense():
    plays = _frame([
        _play(success=1), _play(success=1), _play(success=0),
        _play(success=np.nan),
        _play(posteam="BBB", defteam="AAA", success=0),
        _play(posteam="BBB", defteam="AAA", success=1),
    ])

    games = rm.success_rate_by_game(plays).set_index(["team", "side"])
    assert games.loc[("AAA", "offense"), "plays"] == 3
    assert games.loc[("AAA", "offense"), "success_rate"] == pytest.approx(2 / 3)
    assert games.loc[("BBB", "defense"), "success_rate"] == pytest.approx(2 / 3)
    assert games.loc[("AAA", "defense"), "success_rate"] == pytest.approx(0.5)

    season = rm.success_rate_by_season(plays).set_index("team")
    assert season.loc["AAA", "off_success_rate"] == pytest.approx(2 / 3)
    assert season.loc["AAA", "off_success_rate_rank"] == 1
    assert season.loc["AAA", "def_success_rate_rank"] == 1  # allows least


def test_team_and_qb_cpoe_exclude_null_and_apply_dropback_minimum():
    plays = _frame([
        _play(passer_player_id="Q1", cpoe=10.0),
        _play(passer_player_id="Q1", cpoe=-4.0),
        _play(passer_player_id="Q1", sack=1, pass_attempt=0, cpoe=np.nan),
        _play(passer_player_id="Q2", cpoe=20.0),
        _play(passer_player_id="Q2", cpoe=np.nan),
    ])

    team = rm.cpoe_by_team(plays).set_index("team")
    assert team.loc["AAA", "off_attempts"] == 3
    assert team.loc["AAA", "off_cpoe"] == pytest.approx((10 - 4 + 20) / 3)

    qbs = rm.cpoe_by_qb(plays, min_dropbacks=3)
    assert list(qbs["player_id"]) == ["Q1"]
    assert qbs.iloc[0]["cpoe"] == pytest.approx(3.0)
    assert qbs.iloc[0]["cpoe_attempts"] == 2
    assert qbs.iloc[0]["dropbacks"] == 3
    assert rm.MIN_QB_DROPBACKS == 100


def test_adot_is_air_yards_per_attempt_with_recorded_air_yards():
    plays = _frame([
        _play(passer_player_id="Q1", air_yards=10.0),
        _play(passer_player_id="Q1", air_yards=-2.0),
        _play(passer_player_id="Q1", air_yards=np.nan),
        _play(passer_player_id="Q1", sack=1, pass_attempt=0, air_yards=np.nan),
    ])

    team = rm.adot_by_team(plays).set_index("team")
    assert team.loc["AAA", "off_attempts"] == 2
    assert team.loc["AAA", "off_adot"] == pytest.approx(4.0)
    qb = rm.adot_by_qb(plays, min_dropbacks=4)
    assert qb.iloc[0]["adot"] == pytest.approx(4.0)
    assert qb.iloc[0]["dropbacks"] == 4


def test_wepa_style_uses_config_weights_and_differs_from_plain_epa():
    plays = _frame([
        _play(epa=1.0),
        _play(play_type="run", qb_dropback=0, pass_attempt=0, epa=-2.0,
              fumble_lost=1),
    ])
    weights = {"play_weights": {
        "pass": 1.0, "rush": 1.0, "sack": 1.0, "interception": 1.0,
        "fumble_lost": 0.5,
    }}

    row = rm.wepa_style_by_team(plays, weights).set_index("team").loc["AAA"]
    assert row["off_epa_per_play"] == pytest.approx(-0.5)
    assert row["off_wepa_style"] == pytest.approx(0.0)
    assert rm.load_wepa_weights()["label"].startswith("WEPA-style (NOT")


def test_pressure_proxy_sack_rate_and_unavailable_qb_hits():
    plays = _frame([
        _play(sack=1, pass_attempt=0), _play(), _play(), _play(),
        _play(play_type="run", qb_dropback=0, pass_attempt=0),
    ])

    row = rm.pressure_proxy_by_team(plays).set_index("team")
    assert row.loc["AAA", "off_dropbacks"] == 4
    assert row.loc["AAA", "off_sack_rate"] == pytest.approx(0.25)
    assert row.loc["BBB", "def_sack_rate"] == pytest.approx(0.25)
    assert np.isnan(row.loc["AAA", "off_qb_hit_rate"])

    plays["qb_hit"] = [1, 1, 0, 0, 0]
    with_hits = rm.pressure_proxy_by_team(plays).set_index("team")
    assert with_hits.loc["AAA", "off_qb_hit_rate"] == pytest.approx(0.5)
    # dropbacks: sack+hit, hit, none, none -> union counts the sack once
    assert with_hits.loc["AAA", "off_pressure_proxy_rate"] == pytest.approx(0.5)


def test_defense_vs_position_adjusts_for_opponent_and_shrinks():
    def target(off, deff, yards, epa, receiver="W"):
        return _play(
            posteam=off, defteam=deff, receiver_player_id=receiver,
            receiving_yards=yards, epa=epa,
        )

    plays = _frame([
        target("A", "X", 10, 1.0), target("A", "Y", 0, -1.0),
        target("B", "X", 20, 2.0), target("B", "Y", 10, 1.0),
        target("A", "X", 5, 0.0, receiver="UNKNOWN"),
    ])
    positions = pd.DataFrame({"player_id": ["W"], "position_group": ["WR"]})

    table, unmapped = rm.defense_vs_position(
        plays, positions, shrinkage_units={"QB": 2.0, "WR": 2.0}
    )
    wr = table.loc[table["group"] == "WR"].set_index("defteam")

    assert unmapped == 1
    assert wr.loc["X", "n"] == 2
    assert wr.loc["X", "adj_epa_allowed"] == pytest.approx(1.125)
    assert wr.loc["Y", "adj_epa_allowed"] == pytest.approx(0.375)
    assert wr.loc["X", "adj_yards_allowed"] == pytest.approx(12.5)
    assert wr.loc["Y", "rank"] == 1
    assert wr.loc["X", "rank"] == 2


class _FixedModel:
    def predict_proba(self, features):
        return np.tile([0.4, 0.6], (len(features), 1))


def _proe_plays(week: int, passes: int, runs: int) -> list[dict]:
    rows = [
        _play(week=week, game_id=f"g{week}", down=1, ydstogo=10)
        for _ in range(passes)
    ]
    rows += [
        _play(week=week, game_id=f"g{week}", down=1, ydstogo=10,
              play_type="run", qb_dropback=0, pass_attempt=0)
        for _ in range(runs)
    ]
    return rows


def test_proe_is_actual_minus_expected_for_season_and_last_games():
    plays = _frame(_proe_plays(1, 4, 0) + _proe_plays(2, 0, 4))

    row = rm.proe_by_team(plays, _FixedModel(), last_games=1).set_index("team").loc["AAA"]
    assert row["season_proe"] == pytest.approx(100 * (0.5 - 0.6))
    assert row["last_proe"] == pytest.approx(100 * (0.0 - 0.6))
    assert row["last_plays"] == 4


def test_proe_trains_only_on_earlier_seasons_and_needs_archived_columns():
    assert rm.proe_training_seasons(2026) == [2021, 2022, 2023, 2024, 2025]
    assert rm.proe_training_seasons(2016) == []

    requested: list[int] = []

    def loader(year: int) -> pd.DataFrame:
        requested.append(year)
        rows = _proe_plays(1, 3, 3)
        for row in rows:
            row["season"] = year
        return _frame(rows)

    plays = _frame(_proe_plays(1, 3, 1))
    table, seasons = rm.build_proe(2026, plays, loader)
    assert requested == seasons == [2021, 2022, 2023, 2024, 2025]
    assert "season_proe" in table

    with pytest.raises(ValueError, match="earlier seasons"):
        rm.build_proe(2022, plays, lambda year: loader(2022))
    with pytest.raises(rm.MetricUnavailable, match="down"):
        rm.proe_by_team(plays.drop(columns=["down"]), _FixedModel())
    with pytest.raises(rm.MetricUnavailable, match="No earlier"):
        rm.build_proe(2016, plays, loader)


# ------------------------------------------------------------ shared filter
def _archive_connection(tmp_path, rows: list[dict], *, with_optional=False):
    path = tmp_path / "research.duckdb"
    columns = list(REQUIRED_COLUMNS) + [
        "season_type", "qb_kneel", "qb_spike", "two_point_attempt",
        "play_deleted", "play", "play_id", "source_file_sha256",
    ] + (list(OPTIONAL_COLUMNS) if with_optional else [])
    with duckdb.connect(str(path)) as connection:
        types = ", ".join(
            f"{c} {'VARCHAR' if c in TEXT_COLUMNS or c in ('season_type', 'source_file_sha256') else 'DOUBLE'}"
            for c in columns
        )
        connection.execute(f"CREATE TABLE prediction_pbp_archive ({types})")
        frame = pd.DataFrame(rows)
        for column in columns:
            if column not in frame:
                frame[column] = np.nan
        frame = frame[columns]
        connection.register("rows_frame", frame)
        connection.execute("INSERT INTO prediction_pbp_archive SELECT * FROM rows_frame")
        connection.execute("""
            CREATE TABLE prediction_pbp_archive_manifest (
                season INTEGER, source_file_sha256 VARCHAR,
                source_version VARCHAR, retrieved_at_utc VARCHAR)
        """)
        connection.execute("""
            INSERT INTO prediction_pbp_archive_manifest VALUES
            (2026, 'oldhash', 'v-old', '2026-01-01T00:00:00+00:00'),
            (2026, 'newhash1234567890', 'v-new', '2026-12-01T00:00:00+00:00')
        """)
        connection.execute("""
            CREATE TABLE schedules (game_id VARCHAR, season INTEGER,
                game_type VARCHAR, home_score INTEGER, away_score INTEGER)
        """)
        connection.execute("""
            INSERT INTO schedules VALUES
            ('g1', 2026, 'REG', 20, 10), ('g_future', 2026, 'REG', NULL, NULL)
        """)
    return path


def _archive_play(**overrides) -> dict:
    base = dict(
        season_type="REG", qb_kneel=0, qb_spike=0, two_point_attempt=0,
        play_deleted=0, play=1, source_file_sha256="newhash1234567890",
    )
    base.update(overrides)
    return _play(**base)


def test_loader_applies_shared_filter_completed_games_and_latest_version(
    monkeypatch, tmp_path
):
    rows = [
        _archive_play(epa=1.0),                                   # kept
        _archive_play(qtr=4, wp=0.05, epa=2.0),                   # garbage
        _archive_play(qtr=4, wp=0.95, epa=3.0),                   # garbage
        _archive_play(qtr=2, wp=0.05, epa=4.0),                   # kept: not Q3-4
        _archive_play(qtr=5, wp=0.02, epa=5.0),                   # overtime kept
        _archive_play(qtr=4, wp=np.nan, epa=6.0),                 # null wp kept
        _archive_play(qb_kneel=1, epa=7.0),                       # kneel
        _archive_play(qb_spike=1, epa=8.0),                       # spike
        _archive_play(game_id="g_future", epa=9.0),               # not completed
        _archive_play(epa=10.0, source_file_sha256="oldhash"),    # old version
        _archive_play(season_type="POST", epa=11.0),              # postseason
        _archive_play(season=2025, epa=12.0),                     # other season
    ]
    path = _archive_connection(tmp_path, rows)
    monkeypatch.setattr(database, "DB_PATH", path)

    result = research_pbp.load_filtered_plays(2026)

    assert sorted(result.plays["epa"]) == [1.0, 4.0, 5.0, 6.0]
    assert result.diagnostics.garbage_time_excluded == 2
    assert result.diagnostics.null_wp_kept == 1
    assert result.source.data_version == "newhash12345"
    assert result.source.season == 2026
    assert result.source.filter_version == "q3-q4-wp-outside-0.10-0.90-v1"
    assert set(result.missing_optional_columns) == set(OPTIONAL_COLUMNS)
    assert not any("vegas" in c or "spread" in c for c in result.plays.columns)


def test_loader_reads_supplement_columns_from_latest_supplement_version(
    monkeypatch, tmp_path
):
    rows = [
        _archive_play(play_id=1.0, epa=1.0),
        _archive_play(play_id=2.0, epa=2.0),
    ]
    path = _archive_connection(tmp_path, rows)
    monkeypatch.setattr(database, "DB_PATH", path)
    with duckdb.connect(str(path)) as connection:
        connection.execute("""
            CREATE TABLE prediction_pbp_supplement (
                season INTEGER, game_id VARCHAR, play_id DOUBLE,
                down DOUBLE, ydstogo DOUBLE, qb_hit DOUBLE,
                source_file_sha256 VARCHAR)
        """)
        connection.execute("""
            CREATE TABLE prediction_pbp_supplement_manifest (
                season INTEGER, source_file_sha256 VARCHAR,
                retrieved_at_utc VARCHAR, columns_json VARCHAR)
        """)
        connection.execute("""
            INSERT INTO prediction_pbp_supplement VALUES
            (2026, 'g1', 1.0, 3, 7, 1, 'supnew'),
            (2026, 'g1', 1.0, 9, 9, 9, 'supold'),
            (2026, 'g1', 2.0, 4, 2, 0, 'supnew')
        """)
        connection.execute("""
            INSERT INTO prediction_pbp_supplement_manifest VALUES
            (2026, 'supold', '2026-01-01', '["down","ydstogo","qb_hit"]'),
            (2026, 'supnew', '2026-12-01', '["down","ydstogo","qb_hit"]')
        """)

    result = research_pbp.load_filtered_plays(2026)

    assert len(result.plays) == 2
    assert sorted(result.plays["down"]) == [3.0, 4.0]
    assert sorted(result.plays["qb_hit"]) == [0.0, 1.0]
    assert result.supplement_data_version == "supnew"
    assert "down" not in result.missing_optional_columns
    assert "shotgun" in result.missing_optional_columns


def test_loader_reports_missing_season_and_missing_required_columns(
    monkeypatch, tmp_path
):
    path = _archive_connection(tmp_path, [_archive_play()])
    monkeypatch.setattr(database, "DB_PATH", path)
    with pytest.raises(LookupError, match="2024"):
        research_pbp.load_filtered_plays(2024)
    with duckdb.connect(str(path)) as connection:
        connection.execute("ALTER TABLE prediction_pbp_archive DROP COLUMN cpoe")
    with pytest.raises(ValueError, match="cpoe"):
        research_pbp.load_filtered_plays(2026)
