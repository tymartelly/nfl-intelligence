"""Tests for 2026 matchup filtering, ranks, grades, and QB availability."""

import json

import pandas as pd
import polars as pl

from matchup_breakdown import _image_bytes, _render_image
import matchup_data
from matchup_calculations import (
    EFFICIENCY_METRIC_DEFINITIONS,
    METRIC_DEFINITIONS,
    NFL_TEAM_ABBREVIATIONS,
    build_matchup_efficiency_data,
    build_matchup_export_payload,
    build_passing_distributions,
    build_team_rankings,
    estimate_research_line,
    filter_2026_completed_records,
    grade_for_rank,
    rank_teams,
    resolve_starting_qb,
)


def _full_team_efficiency_plays():
    """Create 150+ pre-game plays for all 32 teams with ordered EPA values."""

    rows = []
    for team_index, team in enumerate(NFL_TEAM_ABBREVIATIONS):
        opponent = NFL_TEAM_ABBREVIATIONS[
            (team_index + 1) % len(NFL_TEAM_ABBREVIATIONS)
        ]
        for game_index in range(8):
            for play_id in range(20):
                is_pass = play_id < 10
                rows.append({
                    "season": 2026,
                    "season_type": "REG",
                    "game_id": f"{team}-{game_index}",
                    "play_id": play_id,
                    "week": game_index + 1,
                    "posteam": team,
                    "defteam": opponent,
                    "play_type": "pass" if is_pass else "run",
                    "yards_gained": 5.0 if is_pass else 3.0,
                    "epa": float(team_index + 1),
                    "success": 1.0 if team_index >= 16 else 0.0,
                    "pass_attempt": is_pass,
                    "air_yards": 5.0 if is_pass else None,
                    "pass_location": "left" if is_pass else None,
                    "sack": False,
                })
    return pl.DataFrame(rows)


def test_defense_ranks_follow_lower_is_better_direction():
    values = {
        team: float(index)
        for index, team in enumerate(NFL_TEAM_ABBREVIATIONS, start=1)
    }
    sample_sizes = {team: 200 for team in NFL_TEAM_ABBREVIATIONS}

    ranks = rank_teams(
        NFL_TEAM_ABBREVIATIONS,
        values,
        sample_sizes,
        lower_is_better=True,
    )

    assert ranks["ARI"] == 1
    assert ranks["WAS"] == 32


def test_ranks_are_unavailable_when_32_team_sample_is_incomplete():
    values = {team: float(index) for index, team in enumerate(
        NFL_TEAM_ABBREVIATIONS,
        start=1,
    )}
    sample_sizes = {team: 200 for team in NFL_TEAM_ABBREVIATIONS}
    sample_sizes["PIT"] = 149

    ranks = rank_teams(
        NFL_TEAM_ABBREVIATIONS,
        values,
        sample_sizes,
        lower_is_better=True,
    )

    assert set(ranks.values()) == {None}


def test_defensive_averages_use_recorded_denominators_and_preserve_missing():
    rows = []
    for index, team in enumerate(NFL_TEAM_ABBREVIATIONS):
        rows.append({
            "game_id": f"2026_01_SAMPLE_{index}",
            "team": NFL_TEAM_ABBREVIATIONS[(index + 1) % 32],
            "opponent_team": team,
            "attempts": 200,
            "completions": 100,
            "passing_yards": 800,
            "passing_tds": 10,
            "passing_interceptions": 5,
            "carries": 200,
            "rushing_yards": 600,
            "rushing_10": 20,
            "targets": 300,
            "receptions": 200,
            "receiving_yards": 2000,
            "receiving_yards_after_catch": 1000,
            "receiving_air_yards": 3000,
        })

    rankings = build_team_rankings(
        pd.DataFrame(rows),
        pl.DataFrame(),
        NFL_TEAM_ABBREVIATIONS,
    )
    pit = rankings.loc[rankings["team"] == "PIT"].set_index("key")

    assert pit.loc["yards_per_attempt_allowed", "value"] == 4.0
    assert pit.loc["completion_percentage_allowed", "value"] == 50.0
    assert pit.loc["yards_per_carry_allowed", "value"] == 3.0
    assert pit.loc["explosive_run_rate_allowed", "value"] == 10.0
    assert pit.loc["yards_per_reception_allowed", "value"] == 10.0
    assert pit.loc["yac_per_reception_allowed", "value"] == 5.0
    assert pit.loc["targets_allowed_per_game", "value"] == 300.0
    assert pit.loc["adot_allowed", "value"] == 10.0
    assert pd.isna(pit.loc["pressure_rate", "value"])
    assert pd.isna(pit.loc["pressure_rate", "rank"])


def test_rankings_project_play_fields_before_pandas_conversion(monkeypatch):
    rows = [{
        "game_id": f"2026_01_SAMPLE_{index}",
        "team": NFL_TEAM_ABBREVIATIONS[(index + 1) % 32],
        "opponent_team": team,
        "attempts": 200,
        "completions": 100,
        "passing_yards": 800,
        "passing_tds": 10,
        "passing_interceptions": 5,
        "carries": 200,
        "rushing_yards": 600,
        "rushing_10": 20,
        "targets": 300,
        "receptions": 200,
        "receiving_yards": 2000,
        "receiving_yards_after_catch": 1000,
        "receiving_air_yards": 3000,
    } for index, team in enumerate(NFL_TEAM_ABBREVIATIONS)]
    plays = pl.DataFrame({
        "posteam": ["PIT", "JAX"],
        "defteam": ["JAX", "PIT"],
        "play_type": ["pass", "run"],
        "pass_attempt": [True, False],
        "air_yards": [12.0, None],
        "xpass": [0.6, 0.3],
        "yards_gained": [10.0, 2.0],
        "unneeded_description": ["x" * 1000, "y" * 1000],
    })
    converted_columns = []
    original_to_pandas = pl.DataFrame.to_pandas

    def record_conversion(frame, *args, **kwargs):
        converted_columns.append(frame.columns)
        return original_to_pandas(frame, *args, **kwargs)

    monkeypatch.setattr(pl.DataFrame, "to_pandas", record_conversion)
    rankings = build_team_rankings(
        pd.DataFrame(rows),
        plays,
        NFL_TEAM_ABBREVIATIONS,
    )

    assert len(rankings) == 32 * len(METRIC_DEFINITIONS)
    assert len(converted_columns) == 1
    assert "unneeded_description" not in converted_columns[0]
    assert set(converted_columns[0]).issubset({
        "posteam",
        "defteam",
        "play_type",
        "pass_attempt",
        "air_yards",
        "xpass",
        "yards_gained",
    })


def test_matchup_grade_and_research_line_are_reproducible():
    assert grade_for_rank(1) == "D"
    assert grade_for_rank(25) == "A"
    assert grade_for_rank(32) == "A+"
    assert grade_for_rank(None) == "N/A"
    assert estimate_research_line(20, 10, 1) == 16.9
    assert estimate_research_line(20, 10, 32) == 23.1
    assert estimate_research_line(20, 1, 32) is None


def test_only_completed_2026_plays_before_selected_week_are_retained():
    data = pl.DataFrame({
        "season": [2026, 2026, 2025, 2026, 2026, 2026],
        "season_type": ["REG", "REG", "REG", "PRE", "REG", "REG"],
        "game_id": [
            "2026_01_ARI_LAC",
            "2026_14_PIT_JAX",
            "2025_01_ARI_NO",
            "2026_01_ARI_LAC",
            "2026_01_ARI_LAC",
            "2026_01_ARI_LAC",
        ],
        "play_id": [1, 1, 1, 2, 3, 4],
        "week": [1, 14, 1, 1, 1, 1],
        "posteam": ["ARI", "PIT", "ARI", "ARI", "ARI", "ARI"],
        "defteam": ["LAC", "JAX", "NO", "LAC", "LAC", "LAC"],
        "play_type": ["pass", "pass", "run", "run", "run", "run"],
        "qb_kneel": [False, False, False, False, True, False],
        "qb_spike": [False, False, False, False, False, True],
    })

    eligible = filter_2026_completed_records(
        data,
        completed_game_ids={"2026_01_ARI_LAC"},
        before_week=14,
    )

    assert eligible.select(["season", "game_id", "play_id"]).to_dicts() == [
        {"season": 2026, "game_id": "2026_01_ARI_LAC", "play_id": 1}
    ]


def test_depth_chart_selects_backup_when_2026_qb1_is_out():
    depth_chart = pd.DataFrame([
        {
            "dt": "2026-12-14T17:01:10Z",
            "team": "PIT",
            "gsis_id": "00-0034771",
            "player_name": "Mason Rudolph",
            "pos_abb": "QB",
            "pos_rank": 1,
        },
        {
            "dt": "2026-12-14T17:01:10Z",
            "team": "PIT",
            "gsis_id": "00-0040203",
            "player_name": "Will Howard",
            "pos_abb": "QB",
            "pos_rank": 2,
        },
        {
            "dt": "2026-12-14T17:01:10Z",
            "team": "PIT",
            "gsis_id": "00-0041565",
            "player_name": "Drew Allar",
            "pos_abb": "QB",
            "pos_rank": 3,
        },
    ])
    injuries = pd.DataFrame([{
        "team": "PIT",
        "week": 14,
        "gsis_id": "00-0034771",
        "report_status": "Out",
    }])

    qb = resolve_starting_qb(
        depth_chart,
        injuries,
        "PIT",
        14,
        "2026-12-15T01:15:00Z",
    )

    assert qb["player_id"] == "00-0040203"
    assert qb["player_name"] == "Will Howard"
    assert qb["depth_rank"] == 2
    assert qb["fallback"] is True


def test_matchup_image_and_pdf_exports_are_encoded():
    image = _render_image([
        "MATCHUP BREAKDOWN - TEAM RANKINGS",
        "PIT @ JAX · 2026 Week 14",
    ])

    assert _image_bytes(image, "PNG").startswith(b"\x89PNG\r\n\x1a\n")
    assert _image_bytes(image, "PDF").startswith(b"%PDF")


def test_efficiency_comparisons_rank_all_teams_in_the_same_window():
    data = build_matchup_efficiency_data(
        _full_team_efficiency_plays(),
        NFL_TEAM_ABBREVIATIONS,
        "ARI",
        "ATL",
        selected_week=9,
    )
    comparison = data["comparisons"]["away_offense_home_defense"]

    assert data["scope"]["through_week"] == 8
    assert data["scope"]["latest_included_week"] == 8
    assert data["scope"]["selected_game_included"] is False
    assert comparison["offense"]["epa_per_play"]["rank"] == 32
    assert comparison["defense_allowed"]["epa_per_play"]["rank"] == 1
    assert comparison["offense"]["epa_per_play"]["numerator"] == 160
    assert comparison["offense"]["epa_per_play"]["denominator"] == 160
    assert comparison["offense"]["success_rate"]["value"] == 0.0
    assert comparison["sample_warnings"] == []


def test_efficiency_definitions_expose_units_and_denominators():
    definitions = {
        item["key"]: item for item in EFFICIENCY_METRIC_DEFINITIONS
    }

    assert definitions["epa_per_play"]["unit"] == "EPA/play"
    assert definitions["epa_per_play"]["denominator_column"] == "epa_plays"
    assert definitions["success_rate"]["denominator_column"] == "success_plays"
    assert definitions["explosive_play_rate"]["denominator_column"] == "yards_plays"
    assert definitions["yards_per_play"]["denominator_column"] == "yards_plays"
    assert all(item["definition"] for item in definitions.values())


def test_efficiency_comparisons_flag_small_offense_and_defense_samples():
    rows = []
    for index, team in enumerate(NFL_TEAM_ABBREVIATIONS):
        opponent = NFL_TEAM_ABBREVIATIONS[(index + 1) % 32]
        rows.append({
            "season": 2026,
            "season_type": "REG",
            "game_id": f"game-{index}",
            "week": 1,
            "posteam": team,
            "defteam": opponent,
            "play_type": "run",
            "yards_gained": 3.0,
            "epa": 0.1,
            "success": 0.0,
        })

    data = build_matchup_efficiency_data(
        pl.DataFrame(rows),
        NFL_TEAM_ABBREVIATIONS,
        "ARI",
        "ATL",
        selected_week=2,
    )
    warnings = data["comparisons"]["away_offense_home_defense"][
        "sample_warnings"
    ]

    assert len(warnings) == 2
    assert all("1 plays" in warning for warning in warnings)
    assert all("150-play guideline" in warning for warning in warnings)


def test_pregame_play_cache_reuses_results_and_refreshes_for_new_window(
    monkeypatch,
):
    source = pl.DataFrame({
        "season": [2026, 2026],
        "season_type": ["REG", "REG"],
        "game_id": ["prior-game", "prior-game"],
        "play_id": [1, 2],
        "week": [1, 2],
        "posteam": ["ARI", "ARI"],
        "defteam": ["ATL", "ATL"],
        "play_type": ["pass", "run"],
        "qb_kneel": [False, False],
        "qb_spike": [False, False],
    })
    calls = 0

    def load_plays(season):
        nonlocal calls
        calls += 1
        assert season == 2026
        return source

    monkeypatch.setattr(matchup_data, "load_historical_plays", load_plays)
    matchup_data._load_pregame_plays_cached.clear()
    try:
        first = matchup_data._load_pregame_plays_cached(
            "test-cache-token",
            2,
            ("prior-game",),
        )
        second = matchup_data._load_pregame_plays_cached(
            "test-cache-token",
            2,
            ("prior-game",),
        )
        later_window = matchup_data._load_pregame_plays_cached(
            "test-cache-token",
            3,
            ("prior-game",),
        )
    finally:
        matchup_data._load_pregame_plays_cached.clear()

    assert calls == 2
    assert first["play_id"].to_list() == [1]
    assert second.equals(first)
    assert later_window["play_id"].to_list() == [1, 2]


def test_passing_distribution_excludes_sacks_and_reports_omissions():
    rows = []
    play_id = 0
    for depth, air_yards in (
        ("short", 5.0),
        ("intermediate", 15.0),
        ("deep", 25.0),
    ):
        for direction in ("left", "middle", "right"):
            for _ in range(10):
                rows.append({
                    "posteam": "ARI",
                    "defteam": "ATL",
                    "play_type": "pass",
                    "pass_attempt": True,
                    "air_yards": air_yards,
                    "pass_location": direction,
                    "sack": False,
                    "play_id": play_id,
                })
                play_id += 1
    for _ in range(10):
        rows.append({
            "posteam": "ARI",
            "defteam": "ATL",
            "play_type": "pass",
            "pass_attempt": True,
            "air_yards": -2.0,
            "pass_location": "middle",
            "sack": False,
            "play_id": play_id,
        })
        play_id += 1
    for _ in range(2):
        rows.append({
            "posteam": "ARI",
            "defteam": "ATL",
            "play_type": "pass",
            "pass_attempt": True,
            "air_yards": 12.0,
            "pass_location": "middle",
            "sack": True,
            "play_id": play_id,
        })
        play_id += 1
    for missing_field in ("air_yards", "pass_location", "air_yards"):
        row = {
            "posteam": "ARI",
            "defteam": "ATL",
            "play_type": "pass",
            "pass_attempt": True,
            "air_yards": 12.0,
            "pass_location": "right",
            "sack": False,
            "play_id": play_id,
        }
        row[missing_field] = None
        rows.append(row)
        play_id += 1

    distributions = build_passing_distributions(
        pl.DataFrame(rows),
        NFL_TEAM_ABBREVIATIONS,
    )
    offense = distributions["ARI"]["offense"]
    allowed = distributions["ATL"]["defense_allowed"]
    cell = next(
        item for item in offense["cells"]
        if item["depth"] == "short" and item["direction"] == "left"
    )
    behind = next(
        item for item in offense["cells"]
        if item["depth"] == "behind"
    )

    assert offense["total_pass_attempts"] == 105
    assert offense["sacks_excluded"] == 2
    assert offense["denominator"] == 100
    assert offense["omitted_count"] == 3
    assert offense["omitted_share"] == 3 / 103
    assert offense["omitted_share_warning"] is False
    assert cell["attempts"] == 10
    assert cell["share"] == 0.1
    assert cell["display_available"] is True
    assert behind["attempts"] == 10
    assert allowed["denominator"] == offense["denominator"]
    assert allowed["cells"] == offense["cells"]


def test_passing_cells_under_ten_attempts_are_na_but_keep_raw_shares():
    plays = pl.DataFrame({
        "posteam": ["ARI"] * 4,
        "defteam": ["ATL"] * 4,
        "play_type": ["pass"] * 4,
        "pass_attempt": [True] * 4,
        "air_yards": [5.0] * 4,
        "pass_location": ["left"] * 4,
        "sack": [False] * 4,
    })
    distributions = build_passing_distributions(
        plays,
        NFL_TEAM_ABBREVIATIONS,
    )
    cell = next(
        item for item in distributions["ARI"]["offense"]["cells"]
        if item["depth"] == "short" and item["direction"] == "left"
    )

    assert cell["attempts"] == 4
    assert cell["share"] == 1.0
    assert cell["display_available"] is False


def test_missing_sack_or_distribution_fields_are_unavailable_not_zero():
    plays = pl.DataFrame({
        "posteam": ["ARI"],
        "defteam": ["ATL"],
        "play_type": ["pass"],
        "pass_attempt": [True],
        "air_yards": [5.0],
        "pass_location": ["left"],
    })
    distributions = build_passing_distributions(
        plays,
        NFL_TEAM_ABBREVIATIONS,
    )

    assert distributions["ARI"]["offense"]["available"] is False
    assert distributions["ARI"]["offense"]["denominator"] is None
    assert "sack" in distributions["ARI"]["offense"]["reason"]


def test_matchup_json_export_keeps_raw_unrounded_pass_shares():
    rows = []
    for index, (air_yards, direction) in enumerate((
        (5.0, "left"),
        (15.0, "middle"),
        (15.0, "middle"),
    )):
        rows.append({
            "season": 2026,
            "season_type": "REG",
            "game_id": "prior-game",
            "play_id": index,
            "week": 1,
            "posteam": "ARI",
            "defteam": "ATL",
            "play_type": "pass",
            "yards_gained": 5.0,
            "epa": 0.0,
            "success": 0.0,
            "pass_attempt": True,
            "air_yards": air_yards,
            "pass_location": direction,
            "sack": False,
        })
    efficiency_data = build_matchup_efficiency_data(
        pl.DataFrame(rows),
        NFL_TEAM_ABBREVIATIONS,
        "ARI",
        "ATL",
        selected_week=2,
    )
    payload = build_matchup_export_payload(
        {
            "game_id": "selected-game",
            "season": 2026,
            "week": 2,
            "day": "Sunday",
            "date": "2026-09-13",
            "kickoff_et": "1:00 PM ET",
            "away_team": "ARI",
            "home_team": "ATL",
            "status": "Final",
        },
        efficiency_data,
        "2026-09-14T01:00:00+00:00",
    )
    encoded = json.dumps(payload, allow_nan=False)
    decoded = json.loads(encoded)
    left_short = next(
        item
        for item in decoded["passing_distributions"]["away_offense"]["cells"]
        if item["depth"] == "short" and item["direction"] == "left"
    )

    assert decoded["schema_version"] == "matchup-efficiency-v1"
    assert decoded["scope"]["selected_game_included"] is False
    assert left_short["attempts"] == 1
    assert left_short["share"] == 1 / 3
    assert "potential_players" not in decoded
    assert "matchup_grade" not in encoded
