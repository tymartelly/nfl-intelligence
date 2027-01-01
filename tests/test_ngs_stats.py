import json

import polars as pl
import pytest

from ngs_stats import (
    build_ngs_player_export,
    get_ngs_types_for_position,
    prepare_2026_ngs_stats,
)


def _ngs_rows():
    return pl.DataFrame({
        "season": [2026, 2026, 2025, 2026, 2026, 2026],
        "season_type": ["REG", "REG", "REG", "POST", "REG", "REG"],
        "week": [1, 0, 1, 1, 2, 1],
        "team_abbr": ["LAR", "LAR", "LA", "LA", "KC", "LA"],
        "player_gsis_id": [
            "player-1",
            "season-summary",
            "prior-season",
            "postseason",
            "incomplete-game",
            None,
        ],
        "avg_separation": [2.4, 3.0, 2.2, 2.8, 2.1, 1.9],
    })


def _completed_schedule():
    return pl.DataFrame({
        "game_id": ["2026_01_LAR_KC"],
        "week": [1],
        "home_team": ["LA"],
        "away_team": ["KC"],
    })


def test_ngs_filtering_uses_2026_completed_regular_games_only():
    prepared, missing_player_ids = prepare_2026_ngs_stats(
        _ngs_rows(),
        _completed_schedule(),
    )

    assert prepared["season"].to_list() == [2026]
    assert prepared["season_type"].to_list() == ["REG"]
    assert prepared["week"].to_list() == [1]
    assert prepared["player_gsis_id"].to_list() == ["player-1"]
    assert prepared["game_id"].to_list() == ["2026_01_LAR_KC"]
    assert prepared["team_abbr"].to_list() == ["LA"]
    assert missing_player_ids == 1


def test_ngs_requires_identifier_and_schedule_fields():
    with pytest.raises(ValueError, match="missing columns"):
        prepare_2026_ngs_stats(
            _ngs_rows().drop("player_gsis_id"),
            _completed_schedule(),
        )

    with pytest.raises(ValueError, match="missing columns"):
        prepare_2026_ngs_stats(
            _ngs_rows(),
            _completed_schedule().drop("game_id"),
        )


def test_ngs_duplicate_player_week_records_are_rejected():
    duplicate = pl.concat([_ngs_rows(), _ngs_rows().head(1)])

    with pytest.raises(ValueError, match="Duplicate 2026 NGS"):
        prepare_2026_ngs_stats(duplicate, _completed_schedule())


def test_ngs_positions_only_request_relevant_datasets():
    assert get_ngs_types_for_position("QB") == ("passing",)
    assert get_ngs_types_for_position("RB") == ("rushing", "receiving")
    assert get_ngs_types_for_position("WR") == ("receiving", "rushing")
    assert get_ngs_types_for_position("CB") == ()


def test_ngs_player_exports_include_source_and_retrieval_metadata():
    rows = pl.DataFrame({
        "week": [1],
        "game_id": ["2026_01_LAR_KC"],
        "avg_separation": [2.4],
    })
    export = build_ngs_player_export(
        rows,
        "player-1",
        "receiving",
        "2026-12-14T16:51:34+00:00",
    ).to_pandas()
    csv_text = export.to_csv(index=False)
    json_rows = json.loads(export.to_json(orient="records", indent=2))

    assert "player_id" in csv_text
    assert "2026-12-14T16:51:34+00:00" in csv_text
    assert json_rows[0]["player_id"] == "player-1"
    assert json_rows[0]["season"] == 2026
    assert json_rows[0]["stat_type"] == "receiving"
    assert json_rows[0]["source"] == "NFL Next Gen Stats via nflreadpy"
