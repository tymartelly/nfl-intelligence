from io import StringIO

import duckdb
import polars as pl
import pytest
from streamlit.testing.v1 import AppTest

import database
import efficiency_dashboard
import efficiency_provider
import efficiency_stats


def _pbp_rows(rows):
    """Build source-shaped play-by-play data for provider tests."""

    return pl.DataFrame({
        "season": [row.get("season", 2026) for row in rows],
        "season_type": [row.get("season_type", "REG") for row in rows],
        "game_id": [row.get("game_id", "completed") for row in rows],
        "play_id": [row.get("play_id", index) for index, row in enumerate(rows)],
        "week": [row.get("week", 1) for row in rows],
        "posteam": [row.get("posteam", "WAS") for row in rows],
        "defteam": [row.get("defteam", "KC") for row in rows],
        "play_type": [row.get("play_type", "pass") for row in rows],
        "yards_gained": [row.get("yards_gained", 5.0) for row in rows],
        "epa": [row.get("epa", 0.1) for row in rows],
        "success": [row.get("success", 1.0) for row in rows],
        "qb_kneel": [row.get("qb_kneel", False) for row in rows],
        "qb_spike": [row.get("qb_spike", False) for row in rows],
    })


def _efficiency_plays():
    """Provide recorded and missing values across three teams."""

    return pl.DataFrame({
        "season": [2026] * 6,
        "season_type": ["REG"] * 6,
        "game_id": ["game1"] * 6,
        "play_id": [1, 2, 3, 4, 5, 6],
        "week": [1] * 6,
        "posteam": ["A", "A", "A", "A", "B", "C"],
        "defteam": ["B", "B", "B", "B", "A", "A"],
        "play_type": ["pass", "pass", "run", "run", "run", "pass"],
        "yards_gained": [25.0, None, 12.0, 4.0, 3.0, None],
        "epa": [0.4, None, -0.2, 0.1, None, None],
        "success": [1.0, 2.0, 0.0, 1.0, 1.0, None],
    })


def test_provider_uses_only_completed_2026_regular_season_plays(
    monkeypatch,
):
    completed_games = {
        "completed": ("WAS", "KC"),
        "preseason": ("WAS", "KC"),
        "postseason": ("WAS", "KC"),
        "other-season": ("WAS", "KC"),
    }
    monkeypatch.setattr(
        efficiency_provider,
        "get_completed_games",
        lambda: completed_games,
    )
    source = _pbp_rows([
        {"play_id": 1, "game_id": "completed"},
        {"play_id": 2, "game_id": "completed", "play_type": "run"},
        {
            "play_id": 3,
            "game_id": "completed",
            "play_type": "run",
            "qb_kneel": True,
        },
        {
            "play_id": 4,
            "game_id": "completed",
            "qb_spike": True,
        },
        {
            "play_id": 5,
            "game_id": "preseason",
            "season_type": "PRE",
        },
        {
            "play_id": 6,
            "game_id": "postseason",
            "season_type": "POST",
        },
        {"play_id": 7, "game_id": "not-completed"},
        {
            "play_id": 8,
            "game_id": "other-season",
            "season": 2025,
        },
    ])

    plays = efficiency_provider.prepare_historical_plays(source)

    assert plays["season"].unique().to_list() == [2026]
    assert plays["game_id"].unique().to_list() == ["completed"]
    assert plays["play_id"].to_list() == [1, 2]
    assert not plays["qb_kneel"].any()
    assert not plays["qb_spike"].any()


def test_historical_play_cache_projects_supported_fields_and_reuses_result(
    monkeypatch,
):
    source = _pbp_rows([{"play_id": 1, "game_id": "completed"}]).with_columns([
        pl.lit(True).alias("pass_attempt"),
        pl.lit(7.0).alias("air_yards"),
        pl.lit("left").alias("pass_location"),
        pl.lit("unused").alias("unneeded_description"),
    ])
    calls = 0

    def load_source(season, sync_version):
        nonlocal calls
        calls += 1
        assert season == 2026
        assert sync_version == "test-sync"
        return source

    monkeypatch.setattr(
        efficiency_provider,
        "get_schedule_sync_version",
        lambda: "test-sync",
    )
    monkeypatch.setattr(
        efficiency_provider,
        "_load_season_pbp_data_cached",
        load_source,
    )
    monkeypatch.setattr(
        efficiency_provider,
        "get_completed_games",
        lambda: {"completed": ("WAS", "KC")},
    )
    efficiency_provider._load_historical_plays_cached.clear()
    try:
        first = efficiency_provider.load_historical_plays(2026)
        second = efficiency_provider.load_historical_plays(2026)
    finally:
        efficiency_provider._load_historical_plays_cached.clear()

    assert calls == 1
    assert first.columns == second.columns
    assert {"air_yards", "pass_attempt", "pass_location"}.issubset(
        first.columns
    )
    assert "unneeded_description" not in first.columns


def test_completed_game_lookup_is_2026_regular_season_only(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "schedule.duckdb")
    with duckdb.connect(str(database.DB_PATH)) as conn:
        conn.execute("""
            CREATE TABLE schedules (
                season INTEGER,
                game_id VARCHAR,
                game_type VARCHAR,
                home_team VARCHAR,
                away_team VARCHAR,
                home_score INTEGER,
                away_score INTEGER
            )
        """)
        conn.execute("""
            INSERT INTO schedules VALUES
            (2026, 'regular-complete', 'REG', 'WSH', 'KC', 24, 21),
            (2026, 'regular-open', 'REG', 'BUF', 'MIA', NULL, NULL),
            (2026, 'preseason', 'PRE', 'WAS', 'KC', 10, 7),
            (2026, 'postseason', 'POST', 'BUF', 'MIA', 20, 17),
            (2025, 'previous-season', 'REG', 'WSH', 'KC', 24, 21)
        """)

    assert efficiency_provider.get_completed_games() == {
        "regular-complete": ("WAS", "KC"),
    }


def test_provider_rejects_invalid_game_identifiers(monkeypatch):
    monkeypatch.setattr(
        efficiency_provider,
        "get_completed_games",
        lambda: {"completed": ("WAS", "KC")},
    )
    source = _pbp_rows([{"play_id": 1, "game_id": None}])

    with pytest.raises(ValueError, match="game identifiers"):
        efficiency_provider.prepare_historical_plays(source)


def test_provider_requires_quarterback_exclusion_flags():
    source = _pbp_rows([{"play_id": 1}]).drop("qb_spike")

    with pytest.raises(ValueError, match="qb_spike"):
        efficiency_provider.prepare_historical_plays(source)


def test_offense_defense_aggregation_and_statistical_denominators(
    monkeypatch,
):
    plays = _efficiency_plays()
    monkeypatch.setattr(
        efficiency_stats,
        "load_historical_plays",
        lambda: plays,
    )

    team_stats = efficiency_stats.get_historical_team_statistics()
    a_offense = team_stats.filter(
        (pl.col("team") == "A") & (pl.col("side") == "Offense")
    ).row(0, named=True)
    b_defense = team_stats.filter(
        (pl.col("team") == "B") & (pl.col("side") == "Defense")
    ).row(0, named=True)

    assert a_offense["total_plays"] == 4
    assert a_offense["passing_plays"] == 2
    assert a_offense["rushing_plays"] == 2
    assert a_offense["yards_plays"] == 3
    assert a_offense["total_yards"] == 41.0
    assert a_offense["yards_per_play"] == 13.67
    assert a_offense["passing_yards"] == 25.0
    assert a_offense["passing_yards_plays"] == 1
    assert a_offense["rushing_yards"] == 16.0
    assert a_offense["epa_plays"] == 3
    assert a_offense["total_epa"] == pytest.approx(0.3)
    assert a_offense["epa_per_play"] == pytest.approx(0.1)
    assert a_offense["success_plays"] == 3
    assert a_offense["successful_plays"] == 2
    assert a_offense["success_rate"] == 66.67
    assert a_offense["explosive_plays"] == 2
    assert a_offense["explosive_play_rate"] == 66.67
    assert b_defense["total_plays"] == 4
    assert b_defense["total_yards"] == 41.0


def test_missing_statistics_remain_unavailable(monkeypatch):
    plays = _efficiency_plays()
    monkeypatch.setattr(
        efficiency_stats,
        "load_historical_plays",
        lambda: plays,
    )

    team_stats = efficiency_stats.get_historical_team_statistics()
    c_offense = team_stats.filter(
        (pl.col("team") == "C") & (pl.col("side") == "Offense")
    ).row(0, named=True)

    assert c_offense["total_plays"] == 1
    assert c_offense["yards_plays"] == 0
    assert c_offense["total_yards"] is None
    assert c_offense["yards_per_play"] is None
    assert c_offense["passing_yards"] is None
    assert c_offense["epa_per_play"] is None
    assert c_offense["success_rate"] is None
    assert c_offense["explosive_play_rate"] is None


def test_missing_table_values_display_as_unavailable():
    frame = pl.DataFrame({
        "yards_per_play": [None],
    }, schema={"yards_per_play": pl.Float64})

    displayed = efficiency_dashboard._display_table(frame)

    assert displayed.loc[0, "yards_per_play"] == "Unavailable"


def test_small_sample_warnings_cover_offense_and_defense():
    team_stats = efficiency_stats.get_historical_team_statistics(
        _efficiency_plays()
    )
    warnings = efficiency_stats.get_sample_size_warnings(team_stats, "A")
    threshold_warnings = efficiency_stats.get_sample_size_warnings(
        team_stats,
        "A",
        minimum_plays=4,
    )

    assert len(warnings) == 2
    assert "Offense sample: 4 plays" in warnings[0]
    assert "Defense sample: 2 plays" in warnings[1]
    assert len(threshold_warnings) == 1
    assert threshold_warnings[0].startswith("Defense sample:")


def test_historical_csv_exports_include_coverage_and_splits():
    plays = _efficiency_plays()

    team_csv = efficiency_stats.get_historical_team_statistics_csv(plays)
    split_csv = efficiency_stats.get_historical_passing_rushing_csv(plays)
    team_export = pl.read_csv(StringIO(team_csv))
    split_export = pl.read_csv(StringIO(split_csv))

    assert team_export["season"].unique().to_list() == [2026]
    assert team_export["latest_included_week"].unique().to_list() == [1]
    assert {"Offense", "Defense"}.issubset(set(team_export["side"]))
    assert "epa_plays" in team_export.columns
    assert {"pass", "run"}.issubset(set(split_export["play_type"]))
    assert split_export["season"].unique().to_list() == [2026]


def test_efficiency_dashboard_renders_with_available_historical_data():
    plays = _efficiency_plays()
    script = f"""
import efficiency_dashboard as dashboard
import polars as pl

plays = pl.DataFrame({plays.to_dict(as_series=False)!r})
dashboard.load_historical_plays = lambda _season=2026: plays
dashboard.get_data_summary = lambda _plays: {{
    "season": 2026,
    "source": "nflverse via nflreadpy",
    "loaded_at": "2026-09-10T12:00:00+00:00",
}}
dashboard.get_dataset_freshness = lambda _dataset: {{
    "retrieved_at": "2026-09-10T12:00:00+00:00",
    "classification": "unverified",
}}
dashboard.render_team_branding = lambda _team: None
dashboard.render_efficiency_dashboard()
"""

    app = AppTest.from_string(script).run(timeout=30)

    assert not app.exception
    labels = [selectbox.label for selectbox in app.selectbox]
    assert "Completed game" in labels
    assert "Historical team" in labels
