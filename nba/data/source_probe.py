import json
import time
from datetime import datetime, timezone

from nba_api.stats.static import teams
from nba_api.stats.endpoints import (
    leaguegamelog,
    leaguedashplayerstats,
    leaguedashteamstats,
    commonteamroster,
    scoreboardv2,
)

from nba.config import NBA_SEASON, NBA_DATA_DIR


REPORT_PATH = (
    NBA_DATA_DIR / "reports" / "source_probe.json"
)

results = []


def probe(name, fetch):
    started = time.monotonic()

    try:
        frames = fetch()

        datasets = [
            {
                "rows": len(frame),
                "columns": list(frame.columns),
            }
            for frame in frames
        ]

        row_count = sum(
            item["rows"] for item in datasets
        )

        result = {
            "endpoint": name,
            "status": "PASS" if row_count else "EMPTY",
            "rows": row_count,
            "datasets": datasets,
        }

    except Exception as exc:
        result = {
            "endpoint": name,
            "status": "FAIL",
            "error_type": type(exc).__name__,
            "error": str(exc),
        }

    result["duration_seconds"] = round(
        time.monotonic() - started, 2
    )

    result["checked_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    results.append(result)

    print(
        f"{name}: {result['status']} | "
        f"Rows: {result.get('rows', 'N/A')} | "
        f"Time: {result['duration_seconds']}s",
        flush=True,
    )

    if result["status"] == "FAIL":
        print(result["error"], flush=True)

    time.sleep(2)


def main():
    nba_teams = teams.get_teams()

    print("NBA SOURCE ACCESSIBILITY PROBE")
    print(f"Season: {NBA_SEASON}")
    print(f"Static teams: {len(nba_teams)}")
    print()

    probe(
        "Team Game Logs",
        lambda: leaguegamelog.LeagueGameLog(
            season=NBA_SEASON,
            season_type_all_star="Regular Season",
            player_or_team_abbreviation="T",
            timeout=30,
        ).get_data_frames(),
    )

    probe(
        "Player Game Logs",
        lambda: leaguegamelog.LeagueGameLog(
            season=NBA_SEASON,
            season_type_all_star="Regular Season",
            player_or_team_abbreviation="P",
            timeout=30,
        ).get_data_frames(),
    )

    probe(
        "Traditional Player Statistics",
        lambda: leaguedashplayerstats.LeagueDashPlayerStats(
            season=NBA_SEASON,
            season_type_all_star="Regular Season",
            measure_type_detailed_defense="Base",
            timeout=30,
        ).get_data_frames(),
    )

    probe(
        "Advanced Player Statistics",
        lambda: leaguedashplayerstats.LeagueDashPlayerStats(
            season=NBA_SEASON,
            season_type_all_star="Regular Season",
            measure_type_detailed_defense="Advanced",
            timeout=30,
        ).get_data_frames(),
    )

    probe(
        "Advanced Team Statistics",
        lambda: leaguedashteamstats.LeagueDashTeamStats(
            season=NBA_SEASON,
            season_type_all_star="Regular Season",
            measure_type_detailed_defense="Advanced",
            timeout=30,
        ).get_data_frames(),
    )

    probe(
        "Team Roster - Boston Celtics",
        lambda: commonteamroster.CommonTeamRoster(
            team_id=1610612738,
            season=NBA_SEASON,
            timeout=30,
        ).get_data_frames(),
    )

    probe(
        "Scoreboard - December 29",
        lambda: scoreboardv2.ScoreboardV2(
            game_date="12/29/2026",
            timeout=30,
        ).get_data_frames(),
    )

    report = {
        "season": NBA_SEASON,
        "static_team_count": len(nba_teams),
        "results": results,
    }

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    REPORT_PATH.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print()
    print("SOURCE PROBE SUMMARY")

    for status in ("PASS", "EMPTY", "FAIL"):
        count = sum(
            item["status"] == status
            for item in results
        )

        print(f"{status}: {count}")

    print(f"Report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
