
import sys
import json
import hashlib
import traceback
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nfl_automation.statistical_checkpoint import (
    detect_changes,
    statistical_state,
    digest,
    save_json
)

from contextual_model_inference import find_contract
from contextual_model_contract import validate_contract

STATE = ROOT / "data/current/feature_rebuilds/step7"
ARCHIVE = ROOT / "data/nfl_intelligence.duckdb"
LIVE = ROOT / "data/current/nfl_current.duckdb"

COMPONENTS = {
    "defense_against_positions",
    "offensive_epa",
    "defensive_epa",
    "opponent_defense",
    "target_share",
    "red_zone_usage",
    "offensive_tendencies",
    "season_average"
}

ROUTES = {
    ("QB", "passing_attempts"):
        "contextual_eight_optimized",
    ("QB", "passing_yards"):
        "contextual_eight_final_candidates",
    ("QB", "rushing_yards"):
        "contextual_eight_final_candidates",
    ("RB", "rushing_yards"):
        "contextual_eight_optimized",
    ("RB", "rushing_attempts"):
        "contextual_eight_candidates",
    ("RB", "receptions"):
        "contextual_eight_final_candidates",
    ("WR", "receiving_yards"):
        "contextual_eight_optimized",
    ("WR", "receptions"):
        "contextual_eight_optimized",
    ("TE", "receiving_yards"):
        "contextual_eight_final_candidates",
    ("TE", "receptions"):
        "contextual_eight_final_candidates"
}

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def verify_models():

    verified = []

    for (position, target), directory in ROUTES.items():

        record = find_contract(
            position,
            target,
            contract_directory=(
                ROOT / "research_models" / directory
            ),
            decision_scope=(
                "experimental_statistical_projection"
            )
        )

        contract = validate_contract(
            record.contract,
            record.artifact_path
        )

        assert contract["training"][
            "training_seasons"
        ] == [2026]

        groups = {
            item["group"]
            for item in contract["feature_manifest"]
        }

        assert groups == COMPONENTS

        assert contract[
            "operational_prediction_authorized"
        ] is False

        verified.append({
            "position": position,
            "target": target,
            "contract_sha256": record.file_sha256,
            "artifact_sha256": digest(
                record.artifact_path
            ),
            "components": sorted(groups)
        })

        print(
            position,
            target,
            "VERIFIED",
            flush=True
        )

    assert len(verified) == 10

    return verified

def verify_protected_archive():

    activation = json.loads(
        (
            ROOT
            / "data/current/feature_rebuilds"
            / "latest_central_final_checkpoint.json"
        ).read_text(encoding="utf-8")
    )

    expected = activation[
        "protected_archive_sha256"
    ].lower()

    actual = digest(ARCHIVE).lower()

    if actual != expected:

        raise RuntimeError(
            "Protected archive fingerprint mismatch."
        )

    return actual

def verify_sources():

    staging = ROOT / "data/source_verification"

    required = {
        "play_by_play",
        "player_stats",
        "team_stats",
        "schedules",
        "rosters",
        "depth_charts",
        "injuries"
    }

    latest = {}

    for report_path in sorted(
        staging.glob(
            "*/staged_source_verification.json"
        )
    ):

        report = json.loads(
            report_path.read_text(encoding="utf-8")
        )

        for item in report.get("results", []):

            name = item.get("dataset")

            if name not in required:
                continue

            if item.get(
                "staged_status"
            ) != "staged_verified":
                continue

            url = str(item.get("url", ""))

            if name == "schedules":
                if url != (
                    "https://github.com/nflverse/"
                    "nflverse-data/releases/download/"
                    "schedules/games.csv"
                ):
                    continue
            elif "2026" not in url:
                continue

            path = (
                report_path.parent
                / "staged"
                / f"{name}.csv"
            )

            if not path.is_file():
                continue

            latest[name] = {
                "path": str(path),
                "sha256": item.get(
                    "content_sha256"
                ),
                "retrieved_at_utc": item.get(
                    "retrieved_at_utc"
                ),
                "report": str(report_path)
            }

    for name, details in latest.items():

        actual = digest(
            Path(details["path"])
        )

        if actual != details["sha256"]:

            raise RuntimeError(
                f"Source fingerprint mismatch: {name}"
            )

    if "schedules" in latest:
        import pandas as pd
        frame = pd.read_csv(
            latest["schedules"]["path"],
            low_memory=False
        )
        frame = frame.loc[
            frame["season"].eq(2026)
            & frame["game_type"].eq("REG")
        ].copy()
        if (
            len(frame) != 272
            or frame["game_id"].isna().any()
            or frame["game_id"].duplicated().any()
            or not frame["week"].between(1, 18).all()
        ):
            raise RuntimeError(
                "Invalid 2026 schedule source"
            )
        latest["schedules"]["verified_season"] = 2026
        latest["schedules"]["regular_season_games"] = len(frame)

    return {
        "verified": latest,
        "missing": sorted(
            required - set(latest)
        )
    }

def run():

    STATE.mkdir(parents=True, exist_ok=True)

    run_id = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%S%fZ")

    run_dir = STATE / "runs" / run_id

    run_dir.mkdir(
        parents=True,
        exist_ok=False
    )

    report = {
        "run_id": run_id,
        "started_at_utc": utc_now(),
        "season": 2026,
        "components": sorted(COMPONENTS),
        "weather_enabled": False,
        "historical_matchups_enabled": False,
        "automatic_model_training": False,
        "database_writes": 0,
        "predictions_generated": 0,
        "status": "STARTED"
    }

    archive_before = verify_protected_archive()

    live_before = digest(LIVE)

    try:

        print(
            "Checking existing statistical state",
            flush=True
        )

        changes = detect_changes()

        report["statistical_changes"] = changes

        print(
            "Verifying model contracts",
            flush=True
        )

        report["verified_models"] = verify_models()

        print(
            "Verifying staged source fingerprints",
            flush=True
        )

        report["source_verification"] = (
            verify_sources()
        )

        if changes["rebuild_required"]:

            report["status"] = (
                "REBUILD_REQUIRED"
            )

            report["reason"] = (
                "New statistical inputs or stale "
                "dependent features detected. "
                "A verified rebuild worker must "
                "complete before publication."
            )

        elif report[
            "source_verification"
        ]["missing"]:

            report["status"] = (
                "SOURCE_VERIFICATION_INCOMPLETE"
            )

        else:

            report["status"] = (
                "CURRENT_STATISTICS_VERIFIED"
            )

        report["website_runtime_verified"] = False

        report["independent_validation"] = False

        report["finished_at_utc"] = utc_now()

        assert digest(LIVE) == live_before

        assert verify_protected_archive() == (
            archive_before
        )

        report["protected_archive_unchanged"] = True

        report["live_database_unchanged"] = True

        save_json(
            run_dir / "report.json",
            report
        )

        save_json(
            STATE / "latest_refresh_verification.json",
            report
        )

        print()
        print("=== NFL AUTOMATIC REFRESH VERIFICATION ===")
        print("Season: 2026 ONLY")
        print("Statistical components: 8")
        print("Verified model routes: 10/10")
        print("Weather: EXCLUDED")
        print("Historical matchups: EXCLUDED")
        print(
            "Latest fully completed week:",
            changes["statistics"][
                "latest_fully_completed_week"
            ]
        )
        print(
            "Fully completed games:",
            changes["statistics"][
                "fully_completed_games"
            ]
        )
        print(
            "Changed statistical sources:",
            changes["changed_sources"]
        )
        print(
            "Stale feature tables:",
            changes["stale_feature_tables"]
        )
        print(
            "Missing verified sources:",
            report["source_verification"]["missing"]
        )
        print(
            "Rebuild required:",
            changes["rebuild_required"]
        )
        print("Database writes: 0")
        print("Model training: DISABLED")
        print("Status:", report["status"])
        print("Report:", run_dir / "report.json")

        return (
            0 if report["status"] ==
            "CURRENT_STATISTICS_VERIFIED"
            else 2
        )

    except Exception as exc:

        report["status"] = "FAILED"

        report["error"] = str(exc)

        report["traceback"] = (
            traceback.format_exc()
        )

        report["finished_at_utc"] = utc_now()

        save_json(
            run_dir / "report.json",
            report
        )

        save_json(
            STATE / "latest_refresh_verification.json",
            report
        )

        raise

if __name__ == "__main__":

    sys.exit(run())
