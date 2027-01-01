import pandas as pd

import top_picks.snapshot_reader as snapshot_reader


def test_frozen_nfl_snapshot_reuses_only_matching_saved_records():
    records = [{"game_id": "game-1", "projection": 21.5}]
    snapshot = {
        "sport": "NFL",
        "complete": True,
        "revision": "local-input-revision",
        "published_at": "2027-01-01T05:55:24.629616+00:00",
        "records": records,
    }
    freshness = {
        "status": "FROZEN_WEEK16",
        "prediction_revision": "frozen-input-revision",
        "prediction_published_at": snapshot["published_at"],
        "prediction_exported_at": "2027-01-01T05:55:36.516662+00:00",
        "prediction_record_count": 1,
        "prediction_records_sha256": (
            "76e165dce0d2dda1b8e452b5aa194985e66acb5b3d05f281b34fe7fc3bf41859"
        ),
    }

    assert snapshot_reader._matches_frozen_nfl_freshness(
        snapshot,
        freshness,
    )

    altered = {**snapshot, "records": [{"game_id": "game-1", "projection": 22}]}
    assert not snapshot_reader._matches_frozen_nfl_freshness(
        altered,
        freshness,
    )


def test_saved_pick_history_is_indexed_once_and_uses_last_ten_same_team_games(
    monkeypatch,
):
    now = pd.Timestamp.now(tz="UTC")
    record = {
        "sport": "NFL",
        "game_id": "upcoming-game",
        "player_id": "player-1",
        "target": "passing_yards",
        "projection": 100.0,
        "player_name": "Player One",
        "team": "KC",
        "position": "QB",
        "start": (now + pd.Timedelta(days=1)).isoformat(),
        "captured_at": (now - pd.Timedelta(minutes=1)).isoformat(),
        "matchup": "KC @ BUF",
    }
    game_dates = pd.date_range(
        end=now.tz_localize(None).normalize() - pd.Timedelta(days=1),
        periods=12,
    )
    history = pd.DataFrame(
        {
            "player_id": ["player-1"] * 12,
            "game_id": [f"game-{index}" for index in range(12)],
            "team": ["BUF"] * 2 + ["KC"] * 10,
            "game_date": game_dates,
            "passing_yards": list(range(1, 13)),
        }
    )
    received = {}

    def fake_qualify(sport, target, projection, prior, *args):
        received["prior"] = prior
        return {
            "sport": sport,
            "game_id": record["game_id"],
            "player_id": record["player_id"],
            "target": target,
            "hits": 10,
            "start": record["start"],
            "player_name": record["player_name"],
        }

    monkeypatch.setattr(
        snapshot_reader,
        "load_combined_projections",
        lambda: [record],
    )
    monkeypatch.setattr(
        snapshot_reader,
        "load_nfl_history",
        lambda: history,
    )
    monkeypatch.setattr(snapshot_reader, "qualify", fake_qualify)

    picks, warnings = snapshot_reader.load_saved_picks()

    assert len(picks) == 1
    assert received["prior"]["actual"].tolist() == list(range(3, 13))
    assert received["prior"]["team"].eq("KC").all()
    assert "_player_key" not in received["prior"]
    assert "_game_date" not in received["prior"]
    assert any("NBA: No displayed projections" in warning for warning in warnings)
