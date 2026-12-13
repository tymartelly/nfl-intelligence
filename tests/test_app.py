
import pytest

from pathlib import Path
from streamlit.testing.v1 import AppTest

APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "app.py"
)

PAGES = [
    "Dashboard",
    "Game Center",
    "Team Statistics",
    "Advanced Statistics",
    "Defensive Rankings",
    "Player Statistics",
    "Historical Games",
    "Data Center",
    "Data Quality Center"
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
