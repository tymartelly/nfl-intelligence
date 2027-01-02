from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "app.py"
)

PAGES = [
    "Dashboard",
    "NFL Player Predictions",
    "NBA Player Predictions",
    "Top Picks",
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
    assert not app.error
    assert not any(
        "Official injury report is outdated" in item.value
        for item in app.markdown
    )


def test_navigation_has_exactly_the_four_approved_pages():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()

    assert not app.exception
    assert len(app.sidebar.radio) == 1
    assert list(app.sidebar.radio[0].options) == PAGES
    assert app.sidebar.radio[0].value == "Dashboard"


@pytest.mark.parametrize("page", PAGES[1:])
def test_secondary_nba_navigation_is_not_shown(page):
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()
    app.sidebar.radio[0].set_value(page).run()

    assert not app.exception
    assert len(app.sidebar.radio) == 1
    assert "NBA Intelligence" not in [item.value for item in app.sidebar.markdown]



