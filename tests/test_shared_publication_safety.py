import json

import pytest

import top_picks.projection_store as store
import top_picks.publish_shared as shared


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(store, "revision", lambda sport: "rev-1")
    root = tmp_path / "data" / "top_picks" / "shared"
    root.mkdir(parents=True)
    served = {
        "sport": "NFL", "revision": "rev-1", "complete": True,
        "values": {"a": {"projection": 1.0}},
        "records": [{"game_id": "1", "player_id": "9", "target": "pts"}],
        "counts": {},
    }
    (root / "nfl.json").write_text(json.dumps(served), encoding="utf-8")
    return root


def test_incomplete_candidate_never_replaces_served_snapshot(workspace):
    before = (workspace / "nfl.json").read_text(encoding="utf-8")
    partial = {"games_completed": 1, "expected_games": 3}

    with pytest.raises(RuntimeError, match="served snapshot kept"):
        shared._validate_complete("NFL", {}, [{"game_id": "1", "player_id": "2", "target": "pts"}], partial)

    store.publish("NFL", "rev-1", {}, [], partial, complete=False, candidate=True)
    assert (workspace / "nfl.json").read_text(encoding="utf-8") == before
    assert (workspace / "nfl.candidate.json").exists()


def test_complete_candidate_is_promoted_atomically(workspace):
    full = {"games_completed": 3, "expected_games": 3}
    record = {"game_id": "1", "player_id": "2", "target": "pts"}
    shared._validate_complete("NFL", {"k": {}}, [record], full)

    store.publish("NFL", "rev-1", {"k": {}}, [record], full, complete=True, candidate=True)
    store.promote_candidate("NFL")

    promoted = json.loads((workspace / "nfl.json").read_text(encoding="utf-8"))
    assert promoted["complete"] is True
    assert promoted["records"] == [record]
    assert not (workspace / "nfl.candidate.json").exists()


def test_concurrent_publisher_is_refused_while_lock_held(workspace):
    with shared._publish_lock("NFL"):
        with pytest.raises(SystemExit, match="already running"):
            with shared._publish_lock("NFL"):
                pass
    assert not (workspace / "nfl.publish.lock").exists()
