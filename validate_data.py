
import json
from datetime import datetime
from pathlib import Path

from database import get_connection
from team_aliases import normalized_team_sql
from data_freshness import get_dataset_freshness
BASE_DIR = Path(__file__).resolve().parent

REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

QUARANTINE_DIR = BASE_DIR / "data" / "quarantine"

CHECKS = [
    (
        "Duplicate schedule records",
        """
        SELECT game_id, COUNT(*) AS records
        FROM schedules
        GROUP BY game_id
        HAVING COUNT(*) > 1
        """,
        "FAIL"
    ),
    (
        "Duplicate team records",
        """
        SELECT game_id, team, COUNT(*) AS records
        FROM team_stats
        GROUP BY game_id, team
        HAVING COUNT(*) > 1
        """,
        "FAIL"
    ),
    (
        "Duplicate player records",
        """
        SELECT game_id, team, player_id,
               COUNT(*) AS records
        FROM player_stats
        WHERE player_id IS NOT NULL
        GROUP BY game_id, team, player_id
        HAVING COUNT(*) > 1
        """,
        "FAIL"
    ),
    (
        "Missing schedule identifiers",
        """
        SELECT *
        FROM schedules
        WHERE game_id IS NULL
           OR home_team IS NULL
           OR away_team IS NULL
        """,
        "FAIL"
    ),
    (
        "Invalid schedule team identifiers",
        f"""
        SELECT s.game_id, s.home_team, s.away_team
        FROM schedules s
        WHERE NOT EXISTS (
            SELECT 1
            FROM teams t
            WHERE {normalized_team_sql("t.team_abbr")}
                = {normalized_team_sql("s.home_team")}
        )
           OR NOT EXISTS (
            SELECT 1
            FROM teams t
            WHERE {normalized_team_sql("t.team_abbr")}
                = {normalized_team_sql("s.away_team")}
        )
        """,
        "FAIL"
    ),
    (
        "Missing team identifiers",
        """
        SELECT *
        FROM team_stats
        WHERE game_id IS NULL
           OR team IS NULL
        """,
        "FAIL"
    ),
    (
        "Missing player identifiers",
        """
        SELECT season, week, game_id, team, player_id
        FROM player_stats
        WHERE game_id IS NULL
           OR team IS NULL
           OR player_id IS NULL
        """,
        "WARN"
    ),
    (
        "Team statistics season or week mismatch",
        """
        SELECT ts.season, ts.week, ts.game_id, s.season AS schedule_season,
               s.week AS schedule_week
        FROM team_stats ts
        JOIN schedules s ON ts.game_id = s.game_id
        WHERE ts.season IS DISTINCT FROM s.season
           OR ts.week IS DISTINCT FROM s.week
        """,
        "FAIL"
    ),
    (
        "Player statistics season or week mismatch",
        """
        SELECT ps.season, ps.week, ps.game_id, s.season AS schedule_season,
               s.week AS schedule_week
        FROM player_stats ps
        JOIN schedules s ON ps.game_id = s.game_id
        WHERE ps.season IS DISTINCT FROM s.season
           OR ps.week IS DISTINCT FROM s.week
        """,
        "FAIL"
    ),
    (
        "Invalid game scores",
        """
        SELECT game_id, home_score, away_score
        FROM schedules
        WHERE home_score < 0
           OR away_score < 0
        """,
        "FAIL"
    ),
    (
        "Partially recorded scores",
        """
        SELECT game_id, home_score, away_score
        FROM schedules
        WHERE (home_score IS NULL
               AND away_score IS NOT NULL)
           OR (away_score IS NULL
               AND home_score IS NOT NULL)
        """,
        "WARN"
    ),
    (
        "Unmatched team game IDs",
        """
        SELECT t.game_id, t.team
        FROM team_stats t
        LEFT JOIN schedules s
            ON t.game_id = s.game_id
        WHERE s.game_id IS NULL
        """,
        "FAIL"
    ),
    (
        "Unmatched player game IDs",
        """
        SELECT p.game_id, p.player_id
        FROM player_stats p
        LEFT JOIN schedules s
            ON p.game_id = s.game_id
        WHERE s.game_id IS NULL
        """,
        "FAIL"
    ),
    (
        "Invalid team assignments",
        f"""
        SELECT t.game_id, t.team,
               s.home_team, s.away_team
        FROM team_stats t
        JOIN schedules s
            ON t.game_id = s.game_id
        WHERE {normalized_team_sql("t.team")}
        NOT IN (
            {normalized_team_sql("s.home_team")},
            {normalized_team_sql("s.away_team")}
        )
        """,
        "FAIL"
    ),
    (
        "Invalid player team assignments",
        f"""
        SELECT p.game_id, p.team, p.player_id,
               s.home_team, s.away_team
        FROM player_stats p
        JOIN schedules s
            ON p.game_id = s.game_id
        WHERE {normalized_team_sql("p.team")}
        NOT IN (
            {normalized_team_sql("s.home_team")},
            {normalized_team_sql("s.away_team")}
        )
        """,
        "FAIL"
    ),

    (
        "Missing team statistics",
        """
        SELECT game_id, team
        FROM team_stats
        WHERE season_type = 'REG'
          AND (
              passing_yards IS NULL
              OR rushing_yards IS NULL
              OR attempts IS NULL
              OR carries IS NULL
          )
        """,
        "WARN"
    ),
    (
        "Team and player statistics reconciliation",
        f"""
        SELECT
            t.game_id,
            {normalized_team_sql("t.team")} AS team,
            t.rushing_yards AS team_rushing_yards,
            SUM(p.rushing_yards) AS player_rushing_yards,
            t.passing_tds AS team_passing_tds,
            SUM(p.passing_tds) AS player_passing_tds,
            t.attempts AS team_attempts,
            SUM(p.attempts) AS player_attempts
        FROM team_stats t
        JOIN schedules s ON t.game_id = s.game_id
        LEFT JOIN player_stats p
          ON p.game_id = t.game_id
         AND {normalized_team_sql("p.team")} = {normalized_team_sql("t.team")}
         AND p.season_type = 'REG'
        WHERE t.season_type = 'REG'
          AND s.game_type = 'REG'
          AND s.home_score IS NOT NULL
          AND s.away_score IS NOT NULL
        GROUP BY
            t.game_id,
            {normalized_team_sql("t.team")},
            t.rushing_yards,
            t.passing_tds,
            t.attempts
        HAVING t.rushing_yards IS DISTINCT FROM SUM(p.rushing_yards)
            OR t.passing_tds IS DISTINCT FROM SUM(p.passing_tds)
            OR t.attempts IS DISTINCT FROM SUM(p.attempts)
        """,
        "WARN"
    ),
    (
        "Incomplete completed-game team coverage",
        """
        SELECT
            s.game_id,
            COUNT(DISTINCT t.team) AS teams
        FROM schedules s
        LEFT JOIN team_stats t
            ON s.game_id = t.game_id
        WHERE s.game_type = 'REG'
          AND s.home_score IS NOT NULL
          AND s.away_score IS NOT NULL
        GROUP BY s.game_id
        HAVING COUNT(DISTINCT t.team) <> 2
        """,
        "WARN"
    ),
    (
        "Completed games without player records",
        """
        SELECT s.game_id
        FROM schedules s
        LEFT JOIN player_stats p
            ON s.game_id = p.game_id
            AND p.player_id IS NOT NULL
        WHERE s.game_type = 'REG'
          AND s.home_score IS NOT NULL
          AND s.away_score IS NOT NULL
        GROUP BY s.game_id
        HAVING COUNT(p.player_id) = 0
        """,
        "WARN"
    )
]


def validate_data():

    results = []

    print("=" * 60)
    print("NFL INTELLIGENCE DATA VALIDATION")
    print(datetime.now())
    print("=" * 60)

    with get_connection() as conn:

        for name, query, severity in CHECKS:

            try:

                data = conn.execute(query).df()

                count = len(data)

                status = (
                    "PASS" if count == 0
                    else severity
                )

                results.append({
                    "check": name,
                    "status": status,
                    "classification": (
                        "CONFIRMED"
                        if status == "PASS"
                        else "MISSING" if status == "WARN"
                        else "CONFLICTED"
                    ),
                    "issues": count
                })

                print(
                    f"[{status}] {name}: "
                    f"{count} issues"
                )

                if count > 0:

                    print(
                        data.head(5).to_string(
                            index=False
                        )
                    )

            except Exception as error:

                results.append({
                    "check": name,
                    "status": "FAIL",
                    "classification": "CONFLICTED",
                    "error": str(error)
                })

                print(f"[FAIL] {name}: {error}")

        print("\nSEASON COVERAGE")

        coverage = conn.execute("""
            SELECT
                season,
                COUNT(DISTINCT team) AS teams,
                COUNT(DISTINCT game_id) AS games,
                COUNT(*) AS records
            FROM team_stats
            WHERE season_type = 'REG'
            GROUP BY season
            ORDER BY season DESC
        """).df()

        print(coverage.to_string(index=False))

        print("\nPLAYER COVERAGE")

        players = conn.execute("""
            SELECT
                season,
                COUNT(DISTINCT player_id) AS players,
                COUNT(DISTINCT game_id) AS games,
                COUNT(*) AS records
            FROM player_stats
            WHERE season_type = 'REG'
            GROUP BY season
            ORDER BY season DESC
        """).df()

        print(players.to_string(index=False))

        print("\nDATA FRESHNESS")

        registry = conn.execute("""
            SELECT
                table_name,
                row_count,
                updated_at,
                ROUND(
                    EPOCH(
                        CURRENT_TIMESTAMP - updated_at
                    ) / 3600,
                    2
                ) AS hours_since_update
            FROM data_registry
            ORDER BY table_name
        """).df()

        print(registry.to_string(index=False))

    results.append({
        "check": "Cross-provider source discrepancy review",
        "status": "MISSING",
        "classification": "MISSING",
        "issues": None,
        "details": (
            "No independent ESPN, Pro Football Reference, or official NFL "
            "stat feed is currently ingested for automated comparison."
        ),
    })
    freshness_classifications = {
        "current": ("PASS", "CONFIRMED"),
        "delayed": ("WARN", "STALE"),
        "stale": ("WARN", "STALE"),
        "unavailable": ("MISSING", "MISSING"),
        "unverified": ("MISSING", "MISSING"),
    }
    for dataset in get_dataset_freshness():
        status, classification = freshness_classifications.get(
            dataset.get("classification"),
            ("MISSING", "MISSING"),
        )
        results.append({
            "check": f"Dataset freshness: {dataset['dataset_name']}",
            "status": status,
            "classification": classification,
            "retrieved_at": dataset.get("retrieved_at"),
            "provider_updated_at": dataset.get("provider_updated_at"),
            "details": dataset.get("workflow_status"),
        })

    print("\nQUARANTINE FILES")

    quarantine_files = list(
        QUARANTINE_DIR.glob("*.parquet")
    )

    for file in quarantine_files:
        print(file.name)

    if not quarantine_files:
        print("No quarantine files found.")

    passed = sum(
        r["status"] == "PASS" for r in results
    )

    warnings = sum(
        r["status"] == "WARN" for r in results
    )

    failed = sum(
        r["status"] == "FAIL" for r in results
    )
    missing = sum(
        r.get("classification") == "MISSING" for r in results
    )
    classifications = {
        name: sum(
            r.get("classification") == name
            for r in results
        )
        for name in (
            "CONFIRMED",
            "ESTIMATED",
            "MISSING",
            "STALE",
            "CONFLICTED",
        )
    }

    report = {
        "timestamp": datetime.now().isoformat(),
        "total_checks": len(results),
        "passed": passed,
        "warnings": warnings,
        "failed": failed,
        "missing": missing,
        "classifications": classifications,
        "results": results,
        "season_coverage": coverage.to_dict("records"),
        "player_coverage": players.to_dict("records"),
        "data_registry": registry.to_dict("records"),
        "dataset_freshness": get_dataset_freshness(),
        "quarantine_files": [
            file.name for file in quarantine_files
        ]
    }

    report_path = REPORT_DIR / (
        "validation_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".json"
    )

    report_path.write_text(
        json.dumps(report, indent=4, default=str),
        encoding="utf-8"
    )

    latest_path = REPORT_DIR / "latest_validation.json"

    latest_path.write_text(
        json.dumps(report, indent=4, default=str),
        encoding="utf-8"
    )

    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)

    print(f"Total checks: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Warnings: {warnings}")
    print(f"Failed: {failed}")

    print(f"\nReport saved: {report_path}")

    return report


if __name__ == "__main__":

    report = validate_data()

    if report["failed"] > 0:
        raise SystemExit(1)
