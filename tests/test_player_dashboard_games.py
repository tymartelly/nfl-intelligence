import duckdb
import pandas as pd

import player_dashboard_games as dashboard_games


def _write_schedule(path, rows):
    with duckdb.connect(str(path)) as con:
        con.execute(
            """
            CREATE TABLE schedules (
                season INTEGER,
                week INTEGER,
                game_id VARCHAR,
                game_type VARCHAR,
                gameday DATE,
                gametime VARCHAR,
                away_team VARCHAR,
                home_team VARCHAR,
                away_score DOUBLE,
                home_score DOUBLE
            )
            """
        )
        con.executemany(
            "INSERT INTO schedules VALUES (?,?,?,?,?,?,?,?,?,?)",
            rows,
        )


def _set_now(monkeypatch, iso_utc):
    fixed = pd.Timestamp(iso_utc)

    def fake_now(tz=None):
        return fixed if tz is None else fixed.tz_convert(tz)

    monkeypatch.setattr(dashboard_games.pd.Timestamp, "now", staticmethod(fake_now))


def test_upcoming_keeps_future_kickoff_even_after_feature_cutoff(monkeypatch, tmp_path):
    db = tmp_path / "games.duckdb"
    _write_schedule(
        db,
        [(
            2026, 15, "2026_15_CHI_BUF", "REG", "2026-12-19", "20:20",
            "CHI", "BUF", None, None,
        )],
    )
    _set_now(monkeypatch, "2026-12-20T00:34:00+00:00")
    games = dashboard_games.load_dashboard_games(2026, mode="Upcoming Matchups", database_path=db)
    assert "2026_15_CHI_BUF" in set(games["game_id"])
    row = games.loc[games["game_id"] == "2026_15_CHI_BUF"].iloc[0]
    assert not bool(row["pregame_eligible"])
    assert row["kickoff_utc"] > pd.Timestamp("2026-12-20T00:34:00+00:00")


def test_upcoming_excludes_started_games(monkeypatch, tmp_path):
    db = tmp_path / "games.duckdb"
    _write_schedule(
        db,
        [(
            2026, 15, "2026_15_CHI_BUF", "REG", "2026-12-19", "20:20",
            "CHI", "BUF", None, None,
        )],
    )
    _set_now(monkeypatch, "2026-12-20T01:25:00+00:00")
    games = dashboard_games.load_dashboard_games(2026, mode="Upcoming Matchups", database_path=db)
    assert "2026_15_CHI_BUF" not in set(games["game_id"])


def test_upcoming_includes_saturday_and_sunday_games(monkeypatch, tmp_path):
    db = tmp_path / "games.duckdb"
    _write_schedule(
        db,
        [
            (2026, 15, "sat_game", "REG", "2026-12-19", "20:20", "CHI", "BUF", None, None),
            (2026, 15, "sun_game", "REG", "2026-12-20", "13:00", "ATL", "WAS", None, None),
        ],
    )
    _set_now(monkeypatch, "2026-12-20T00:00:00+00:00")
    games = dashboard_games.load_dashboard_games(2026, mode="Upcoming Matchups", database_path=db)
    assert {"sat_game", "sun_game"} <= set(games["game_id"])
