from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pandas as pd
import pytest

import database
from data_freshness import (
    classify_freshness,
    fetch_nflverse_workflow_status,
    fetch_provider_update_timestamp,
)
from database import (
    get_connection,
    initialize_database,
    update_season_statistics,
)


class MockResponse:
    def __init__(self, payload=None, error=None):
        self.payload = payload
        self.error = error

    def raise_for_status(self):
        if self.error:
            raise self.error

    def json(self):
        return self.payload


def test_successful_workflow_retrieval():
    session = Mock()
    session.get.return_value = MockResponse({
        "workflow_runs": [{
            "name": "archive_nflversedata",
            "conclusion": "success",
            "status": "completed",
            "updated_at": "2026-12-13T20:00:00Z",
        }]
    })

    status = fetch_nflverse_workflow_status(session=session)

    assert status["status"] == "success"
    assert status["conclusion"] == "success"
    assert status["page_url"].endswith("/nflverse-data/actions")


def test_unavailable_workflow_source():
    session = Mock()
    session.get.return_value = MockResponse(
        error=RuntimeError("source unavailable")
    )

    status = fetch_nflverse_workflow_status(session=session)

    assert status["status"] == "unavailable"


def test_missing_provider_metadata_is_unverified():
    session = Mock()
    session.get.return_value = MockResponse({})

    timestamp = fetch_provider_update_timestamp(
        "rosters",
        session=session,
    )

    assert timestamp is None
    assert classify_freshness(
        datetime.now(timezone.utc),
        None,
        "success",
    ) == "unverified"


def test_current_delayed_and_stale_classification():
    now = datetime.now(timezone.utc)

    assert classify_freshness(
        now,
        now,
        "success",
        now=now,
    ) == "current"
    assert classify_freshness(
        now - timedelta(hours=73),
        now,
        "success",
        now=now,
    ) == "delayed"
    assert classify_freshness(
        now - timedelta(days=8),
        now - timedelta(days=8),
        "success",
        now=now,
    ) == "stale"


def test_failed_statistics_update_preserves_existing_records(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test.duckdb",
    )
    initialize_database()

    with get_connection() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS team_stats ("
            "season INTEGER, game_id VARCHAR, team VARCHAR,"
            "passing_yards DOUBLE, rushing_yards DOUBLE)"
        )
        conn.execute(
            "DELETE FROM team_stats"
        )
        conn.execute(
            "INSERT INTO team_stats VALUES "
            "(2025, 'existing-game', 'KC', 300.0, 100.0)"
        )
        before = conn.execute(
            "SELECT COUNT(*) FROM team_stats"
        ).fetchone()[0]

    invalid = pd.DataFrame([{
        "season": 2024,
        "game_id": "bad-game",
        "team": "KC",
    }])

    with pytest.raises(ValueError):
        update_season_statistics(
            "team_stats",
            2025,
            invalid,
        )

    with get_connection() as conn:
        after = conn.execute(
            "SELECT COUNT(*) FROM team_stats"
        ).fetchone()[0]
        preserved = conn.execute(
            "SELECT game_id FROM team_stats"
        ).fetchall()

    assert after == before == 1
    assert preserved == [("existing-game",)]
