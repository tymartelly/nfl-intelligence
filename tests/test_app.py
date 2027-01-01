
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import polars as pl
import pytest
from streamlit.testing.v1 import AppTest

from forecast_dashboard import PRELIMINARY_BANNER

APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "app.py"
)

PAGES = [
    'Games',
    'Statistics',
    'Rosters',
    'Research Lab',
    'Data Quality',
    'Upcoming Game Predictor',
    'Player Prediction Dashboard',
    'Individual Player Analysis',
]


def test_app_launch():

    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60
    ).run()

    assert not app.exception


@pytest.mark.parametrize("page", PAGES)
def test_navigation_pages(page):

    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60
    ).run()

    app.sidebar.radio[0].set_value(page).run()

    assert not app.exception

    if page == "Upcoming Game Predictor":
        assert any("No candidate backtest" in item.value for item in app.error)
    else:
        assert not app.error


def test_navigation_defaults_to_games_and_2026():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()

    assert not app.exception
    assert list(app.sidebar.radio[0].options) == PAGES
    assert app.sidebar.radio[0].value == "Games"
    assert app.sidebar.selectbox(key="app_season").value == 2026


def test_selected_season_survives_navigation():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()
    season_widget = app.sidebar.selectbox(key="app_season")
    other_seasons = [
        int(value) for value in season_widget.options if int(value) != 2026
    ]
    selected_season = other_seasons[0] if other_seasons else 2026
    season_widget.set_value(selected_season).run()
    app.sidebar.radio[0].set_value("Research Lab").run()

    assert not app.exception
    assert app.sidebar.selectbox(key="app_season").value == selected_season


def test_games_page_has_compact_matchups_and_five_detail_tabs():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()

    assert not app.exception
    labels = [tab.label for tab in app.tabs]
    assert labels == [
        "Overview",
        "Team box score",
        "Player box score",
        "Scoring summary",
        "Play-by-play",
        "Matchup Breakdown",
    ]
    assert sum(widget.label == "Week" for widget in app.selectbox) == 1
    assert "Select Game" not in [widget.label for widget in app.selectbox]


def test_game_card_selection_updates_the_active_game():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()
    selected_id = app.session_state["selected_game_id"]
    game_cards = [
        button
        for button in app.button
        if button.key and button.key.startswith("game_card_")
    ]
    alternate = next(
        button
        for button in game_cards
        if button.key != f"game_card_{selected_id}"
    )
    next_game_id = alternate.key.removeprefix("game_card_")

    app.button(key=alternate.key).click().run()

    assert not app.exception
    assert app.session_state["selected_game_id"] == next_game_id
    selected_cards = [
        button.key
        for button in app.button
        if button.label == "Selected matchup"
    ]
    assert selected_cards == [f"game_card_{next_game_id}"]


def test_data_quality_has_five_clear_sections():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()
    app.sidebar.radio[0].set_value("Data Quality").run()

    assert not app.exception
    assert list(app.segmented_control(key="quality_section").options) == [
        "Data Sources",
        "Freshness",
        "Availability",
        "Validation",
        "Database Status",
    ]


def test_research_lab_has_no_live_nfl_schedule_or_box_score():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()
    app.sidebar.radio[0].set_value("Research Lab").run()

    assert not app.exception
    assert "Select NFL Matchup" not in [item.label for item in app.selectbox]
    assert "Historical Box Score" not in [
        item.value for item in app.markdown
    ]


def test_detailed_player_page_offers_2026_ngs_records():
    with patch(
        "historical_player_data.get_player_snap_counts",
        return_value=pl.DataFrame(),
    ):
        app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=60,
        ).run()
        app.sidebar.radio[0].set_value("Statistics").run()
        app.segmented_control(
            key="statistics_section"
        ).set_value("Players").run()
        app.selectbox(key="position_selector_2026").select("QB").run()
        app.segmented_control(
            key="player_research_view_2026_QB"
        ).set_value("Detailed View").run()

    assert not app.exception
    assert "Load 2026 Next Gen Stats" in [
        checkbox.label
        for checkbox in app.checkbox
    ]


def test_forecasts_section_shows_banner_and_empty_log_instructions():
    with patch(
        "forecast_dashboard.load_forecast_data",
        return_value=(pd.DataFrame(), pd.DataFrame()),
    ):
        app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=60,
        ).run()
        app.sidebar.radio[0].set_value("Statistics").run()
        app.segmented_control(
            key="statistics_section"
        ).set_value("Forecasts").run()

    assert not app.exception
    assert any(item.value == PRELIMINARY_BANNER for item in app.warning)
    assert any(
        "No forecasts are logged locally" in item.value
        and "python -m prediction_forecast --generate" in item.value
        for item in app.info
    )


def test_research_tools_section_handles_missing_archive():
    with patch(
        "research_tools_dashboard._load", side_effect=LookupError("none")
    ):
        app = AppTest.from_file(str(APP_PATH), default_timeout=60).run()
        app.sidebar.radio[0].set_value("Statistics").run()
        app.segmented_control(
            key="statistics_section"
        ).set_value("Research Tools").run()

    assert not app.exception
    assert any("No archived play-by-play" in item.value for item in app.warning)


def test_research_tools_section_labels_unavailable_metrics():
    from research_pbp import FilteredPlays, FilterDiagnostics, SourceInfo

    plays = pd.DataFrame({
        "season": [2026] * 2, "week": [1, 1], "game_id": ["g", "g"],
        "posteam": ["AAA", "BBB"], "defteam": ["BBB", "AAA"],
        "qb_dropback": [1, 1], "pass_attempt": [1, 1], "sack": [0, 1],
        "success": [1.0, 0.0], "epa": [0.5, -0.5], "cpoe": [1.0, None],
        "air_yards": [5.0, None], "play_type": ["pass", "pass"],
        "qb_scramble": [0, 0], "interception": [0, 0], "fumble_lost": [0, 0],
        "passer_player_id": ["Q1", "Q2"], "receiver_player_id": ["W1", None],
        "receiving_yards": [7.0, None], "passing_yards": [7.0, 0.0],
        "rush_attempt": [0, 0], "pass_location": ["left", "right"],
    })
    source = SourceInfo("src", 2026, "abc123", "v1", "2026-01-01", "f1")
    data = FilteredPlays(plays, FilterDiagnostics(2, 0, 0), source, ("down", "qb_hit"))
    players = pd.DataFrame({
        "player_id": ["Q1"], "player_name": ["Q One"], "position_group": ["QB"],
    })
    with patch("research_tools_dashboard._load", return_value=data), patch(
        "research_tools_dashboard._load_players", return_value=players
    ):
        app = AppTest.from_file(str(APP_PATH), default_timeout=60).run()
        app.sidebar.radio[0].set_value("Statistics").run()
        app.segmented_control(
            key="statistics_section"
        ).set_value("Research Tools").run()

    assert not app.exception
    warnings = " ".join(item.value for item in app.warning)
    assert "PROE: N/A" in warnings
    assert "QB-hit and proxy rates: N/A" in warnings
    assert "NOT the published" in warnings
    assert "Preliminary" in warnings
