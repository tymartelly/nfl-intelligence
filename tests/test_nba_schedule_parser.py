import hashlib
import json

import pytest

from nba.unified_dashboard import (
    NBA_SEASON,
    _schedule_frame_from_payload,
    load_schedule,
)


def test_schedule_frame_fallback_reads_nested_league_schedule():
    payload = {
        "leagueSchedule": {
            "gameDates": [
                {
                    "gameDate": "10/20/2026",
                    "games": [
                        {
                            "gameId": "0022600001",
                            "weekNumber": 1,
                            "gameStatus": 1,
                            "gameDateEst": "2026-10-20T00:00:00Z",
                            "gameDateTimeUTC": "2026-10-20T23:30:00Z",
                            "homeTeam": {"teamTricode": "BOS"},
                            "awayTeam": {"teamTricode": "NYK"},
                        }
                    ],
                }
            ]
        }
    }

    frame = _schedule_frame_from_payload(json.dumps(payload))

    assert frame.to_dict("records") == [
        {
            "gameId": "0022600001",
            "weekNumber": 1,
            "gameStatus": 1,
            "gameDateEst": "2026-10-20T00:00:00Z",
            "gameDateTimeUTC": "2026-10-20T23:30:00Z",
            "homeTeam_teamTricode": "BOS",
            "awayTeam_teamTricode": "NYK",
        }
    ]


def test_schedule_frame_fallback_rejects_unrecognized_payload():
    with pytest.raises(ValueError, match="Unsupported NBA league schedule"):
        _schedule_frame_from_payload(json.dumps({"resultSets": []}))


def test_load_schedule_falls_back_when_nba_api_parser_raises(
    tmp_path, monkeypatch
):
    from nba_api.stats.endpoints.scheduleleaguev2 import ScheduleLeagueV2

    schedule_path = tmp_path / "schedule.json"
    schedule_path.write_text(
        json.dumps(
            {
                "leagueSchedule": {
                    "gameDates": [
                        {
                            "games": [
                                {
                                    "gameId": "0022600001",
                                    "weekNumber": 1,
                                    "gameStatus": 1,
                                    "gameDateEst": "2026-10-20",
                                    "gameDateTimeUTC": "2026-10-20T23:30:00Z",
                                    "homeTeam": {"teamTricode": "BOS"},
                                    "awayTeam": {"teamTricode": "NYK"},
                                }
                            ]
                        }
                    ]
                }
            }
        ),
        encoding="utf-8",
    )
    schedule_hash = hashlib.sha256(schedule_path.read_bytes()).hexdigest().upper()
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "season": NBA_SEASON,
                "datasets": [
                    {
                        "dataset": "league_schedule",
                        "status": "PASS",
                        "path": str(schedule_path),
                        "sha256": schedule_hash,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    manifest_hash = hashlib.sha256(manifest_path.read_bytes()).hexdigest().upper()

    def fail_nba_api_parse(self):
        raise IndexError("list index out of range")

    monkeypatch.setattr(ScheduleLeagueV2, "load_response", fail_nba_api_parse)

    frame = load_schedule(str(manifest_path), manifest_hash)

    assert frame[["game_id", "week", "status", "home_team", "away_team"]].to_dict(
        "records"
    ) == [
        {
            "game_id": "0022600001",
            "week": 1,
            "status": 1,
            "home_team": "BOS",
            "away_team": "NYK",
        }
    ]
