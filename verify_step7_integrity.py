import json
import duckdb

from nfl_automation import statistical_checkpoint as cp
from nfl_automation import verify_refresh as vr

archive_before = vr.verify_protected_archive()
live_before = cp.digest(cp.LIVE)

state = cp.statistical_state()
changes = cp.detect_changes()

assert state["season"] == 2026
assert len(cp.COMPONENTS) == 8
assert not changes["rebuild_required"]
assert not changes["changed_sources"]
assert not changes["stale_feature_tables"]

with duckdb.connect(str(cp.LIVE), read_only=True) as con:

    completed = con.execute("""
        SELECT COUNT(*), COUNT(DISTINCT game_id), MAX(week)
        FROM schedules
        WHERE season = 2026
          AND game_type = 'REG'
          AND home_score IS NOT NULL
          AND away_score IS NOT NULL
    """).fetchone()

    assert completed[0] == completed[1]
    assert completed[0] == state["completed_games"]
    assert completed[2] == state["latest_completed_week"]

    for table in (
        "player_stats",
        "team_stats",
        "prediction_pbp_archive",
        "prediction_pbp_supplement",
        "defense_actual_position",
        "player_feature_context",
        "defense_feature_context",
        "central_feature_context"
    ):

        count = con.execute(
            f'SELECT COUNT(*) FROM "{table}" WHERE season = 2026'
        ).fetchone()[0]

        assert count > 0, f"Empty table: {table}"

        print(f"{table}: {count:,} records - PASS")

assert cp.digest(cp.LIVE) == live_before
assert vr.verify_protected_archive() == archive_before

print("Completed games:", completed[0])
print("Latest completed week:", completed[2])
print("Independent data integrity checks: PASS")
print("Independent predictive accuracy validation: NOT ESTABLISHED")
