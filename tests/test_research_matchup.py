"""Hand-checkable tests for the matchup sheet and hit-rate sheet."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import research_matchup as rmu
from tests.test_research_metrics import _frame, _play


def _rec(week, game, receiver, yards, defteam="BBB", **kw):
    return _play(
        week=week, game_id=game, defteam=defteam, receiver_player_id=receiver,
        passer_player_id="Q1", receiving_yards=yards, **kw,
    )


def test_hit_rate_counts_strictly_over_the_line_and_last_n_games():
    plays = _frame([
        _rec(1, "g1", "W", 40.0, defteam="CCC"),
        _rec(1, "g1", "W", 30.0, defteam="CCC"),   # game 1 total 70
        _rec(2, "g2", "W", 50.0, defteam="DDD"),   # push at 50
        _rec(3, "g3", "W", 60.0, defteam="EEE"),
        _rec(3, "g3", "OTHER", 99.0, defteam="EEE"),
    ])

    games, summary = rmu.hit_rate(plays, "W", "Receiving yards", 50.0, last_n=3)
    assert list(games["value"]) == [70.0, 50.0, 60.0]
    assert list(games["opponent"]) == ["CCC", "DDD", "EEE"]
    assert summary == {"games": 3, "cleared": 2, "rate": pytest.approx(2 / 3)}

    _, last_two = rmu.hit_rate(plays, "W", "Receiving yards", 50.0, last_n=2)
    assert last_two["games"] == 2 and last_two["cleared"] == 1


def test_hit_rate_with_no_games_is_nan_not_zero_and_validates_n():
    plays = _frame([_rec(1, "g1", "W", 10.0)])
    games, summary = rmu.hit_rate(plays, "NOBODY", "Passing yards", 200.0, 5)
    assert games.empty and summary["games"] == 0
    assert np.isnan(summary["rate"])
    with pytest.raises(ValueError):
        rmu.hit_rate(plays, "W", "Receiving yards", 10.0, 0)


def test_rushing_and_passing_use_their_own_player_and_yards_columns():
    plays = _frame([
        _play(week=1, game_id="g1", passer_player_id="Q1", passing_yards=250.0),
        _play(week=1, game_id="g1", play_type="run", qb_dropback=0,
              pass_attempt=0, rush_attempt=1, rusher_player_id="R1",
              rushing_yards=12.0),
    ])
    assert rmu.player_game_values(plays, "Q1", "Passing yards")["value"].tolist() == [250.0]
    assert rmu.player_game_values(plays, "R1", "Rushing yards")["value"].tolist() == [12.0]
    assert rmu.player_options(plays, "Rushing yards") == ["R1"]


def test_zone_table_buckets_location_and_depth_with_attempt_denominator():
    def throw(location, air):
        return _play(pass_location=location, air_yards=air)

    plays = _frame([
        throw("left", -3.0), throw("middle", 4.0), throw("middle", 9.0),
        throw("right", 10.0), throw("right", 25.0),
        throw("left", np.nan),          # no air yards: excluded
        throw(np.nan, 5.0),             # no location: excluded
    ])

    zones = rmu.zone_table(plays, "AAA", "offense").set_index("depth")
    assert zones.attrs["attempts"] == 5
    assert zones.loc["Behind LOS (<0)", "left_n"] == 1
    assert zones.loc["Short (0-9)", "middle_n"] == 2
    assert zones.loc["Short (0-9)", "middle_share"] == pytest.approx(0.4)
    assert zones.loc["Deep (10+)", "right_n"] == 2
    defense = rmu.zone_table(plays, "BBB", "defense")
    assert defense.attrs["attempts"] == 5


def test_team_profile_has_ranks_and_run_share():
    rows = [
        _play(posteam="AAA", defteam="BBB", success=1.0, epa=0.4, cpoe=2.0, air_yards=8.0),
        _play(posteam="AAA", defteam="BBB", play_type="run", qb_dropback=0,
              pass_attempt=0, rush_attempt=1, success=0.0, epa=-0.2),
        _play(posteam="BBB", defteam="AAA", success=0.0, epa=-0.5, cpoe=-1.0, air_yards=4.0),
    ]
    profile = rmu.team_profile(_frame(rows)).set_index("team")

    assert profile.loc["AAA", "off_run_share"] == pytest.approx(0.5)
    assert profile.loc["BBB", "off_run_share"] == pytest.approx(0.0)
    assert profile.loc["AAA", "off_success_rate_rank"] == 1
    assert profile.loc["AAA", "def_success_rate_rank"] == 1
    assert "off_wepa_style_rank" in profile.columns
