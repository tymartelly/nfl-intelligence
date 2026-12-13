
from team_aliases import normalize_team


def test_chargers_alias():
    assert normalize_team("SD") == "LAC"


def test_raiders_alias():
    assert normalize_team("OAK") == "LV"


def test_rams_alias():
    assert normalize_team("STL") == "LA"


def test_washington_alias():
    assert normalize_team("WSH") == "WAS"


def test_current_team():
    assert normalize_team("KC") == "KC"


def test_missing_team():
    assert normalize_team(None) is None
