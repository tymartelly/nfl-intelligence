from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from nba.config import (
    NBA_DB_PATH,
    NBA_SEASON,
    NBA_POSITIONS,
    NBA_TARGETS,
    NBA_PAGES,
)

from nba.database import (
    database_status,
    get_connection,
)

ROOT = Path(__file__).resolve().parents[2]
APP_PATH = ROOT / "app.py"


def test_nba_season():
    assert NBA_SEASON == "2026-27"


def test_nba_positions():
    assert set(NBA_POSITIONS) == {
        "PG", "SG", "SF", "PF", "C"
    }


def test_nba_prediction_targets():
    assert set(NBA_TARGETS) == {
        "PTS", "AST", "REB", "PRA",
        "3PM", "STL", "BLK", "DD", "TD"
    }


def test_position_target_combinations():
    assert len(NBA_POSITIONS) * len(NBA_TARGETS) == 45


def test_nba_database_exists():
    assert NBA_DB_PATH.exists()


def test_database_isolation():
    nfl_archive = ROOT / "data" / "nfl_intelligence.duckdb"
    nfl_current = ROOT / "data" / "current" / "nfl_current.duckdb"

    assert not NBA_DB_PATH.samefile(nfl_archive)
    assert not NBA_DB_PATH.samefile(nfl_current)


def test_nba_database_tables():
    status = database_status()

    assert status["connected"]
    assert set(status["tables"]) == {
        "nba_metadata",
        "nba_dataset_registry",
    }


def test_nba_metadata():
    with get_connection() as conn:
        metadata = dict(
            conn.execute(
                "SELECT key, value FROM nba_metadata"
            ).fetchall()
        )

    assert metadata["sport"] == "NBA"
    assert metadata["season"] == NBA_SEASON


def test_nba_read_only_connection():
    import duckdb

    with get_connection() as conn:
        with pytest.raises(duckdb.Error):
            conn.execute(
                "CREATE TEMPORARY TABLE prohibited_test (id INTEGER)"
            ) if False else conn.execute(
                "CREATE TABLE prohibited_test (id INTEGER)"
            )


def launch_nba():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()

    assert not app.exception

    app.sidebar.selectbox(
        key="selected_sport"
    ).set_value("NBA").run()

    assert not app.exception

    return app


def test_default_sport_is_nfl():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()

    assert not app.exception
    assert app.sidebar.selectbox(
        key="selected_sport"
    ).value == "NFL"


def test_nba_dashboard():
    app = launch_nba()

    assert app.sidebar.radio(
        key="nba_navigation"
    ).value == "Dashboard"

    assert not app.error


@pytest.mark.parametrize("page", NBA_PAGES)
def test_nba_navigation(page):
    app = launch_nba()

    app.sidebar.radio(
        key="nba_navigation"
    ).set_value(page).run()

    assert not app.exception
    assert not app.error


def test_nba_prediction_selectors():

    app = launch_nba()

    app.sidebar.radio(
        key="nba_navigation"
    ).set_value("Player Predictions").run()

    assert not app.exception
    assert not app.error

    assert app.selectbox(
        key="nba_unified_season"
    ).value == NBA_SEASON

    assert app.selectbox(
        key="nba_unified_week"
    ).options

    assert list(app.radio(
        key="nba_unified_position"
    ).options) == list(NBA_POSITIONS) + ["UNRESOLVED"]

    assert any(
        widget.label == "Matchup"
        for widget in app.selectbox
    )

    assert not any(
        widget.label == "Prediction mode"
        for widget in app.radio
    )

    assert not any(
        "threshold" in widget.label.lower()
        for widget in app.selectbox
    )

    targets = [
        widget for widget in app.selectbox
        if widget.key == "nba_unified_target"
    ]

    if targets:
        assert list(targets[0].options) == list(
            NBA_TARGETS.values()
        )
    else:
        assert app.info


def test_switch_back_to_nfl():
    app = launch_nba()

    app.sidebar.selectbox(
        key="selected_sport"
    ).set_value("NFL").run()

    assert not app.exception
    assert app.sidebar.radio(
        key="app_navigation"
    ).value == "Games"



def test_nba_unified_prediction_layout():

    app = launch_nba()

    app.sidebar.radio(
        key="nba_navigation"
    ).set_value("Player Predictions").run()

    assert not app.exception
    assert not app.error

    labels = [
        widget.label for widget in app.selectbox
    ]

    assert labels.index("Season") < labels.index("Week")
    assert labels.index("Week") < labels.index("Matchup")

    assert not any(
        "threshold" in label.lower()
        for label in labels
    )

    assert not any(
        widget.key == "nba_player_prediction_mode"
        for widget in app.radio
    )
