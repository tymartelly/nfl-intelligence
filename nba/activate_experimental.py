import hashlib
import json
import uuid
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from nba.features.upcoming_features import build_upcoming_features
from nba.features.shared_features import build_shared_features
from nba.features.position_roles import classify_roles
from nba.features.defense_vs_role import build_defense_vs_role
from nba.features.individual_matchups import build_matchup_features
from nba.features.game_context import build_game_context

from nba.models.unified_projection import UnifiedProjectionEngine
from nba.models.joint_probability import (
    JointProbabilityEngine,
    COMPONENTS,
    THRESHOLDS,
)

from nba.storage.prediction_tracking import (
    TRACKING_DB,
    _append_run,
)

ROOT = Path("data/nba")
REPORTS = ROOT / "reports"
SEASON = "2026-27"
KEYS = ["game_id", "player_id"]

PROTECTED = {
    "data/nfl_intelligence.duckdb":
        "6FB15B5FA5992DABC281D0DE23EBF6C237144442E1A70AA639A949E6E0D4D461",
    "data/current/nfl_current.duckdb":
        "46CF97A067BA5A1103E7624A7C26F9B9E0E4060B5CE9866E472B639A82843409",
    "data/nba/nba_current.duckdb":
        "0C1A91040C95AE3397D2419BCF45D70D54EFB572C54069ABEBAE83DA69D4F270",
    "data/nba/staging/nba_foundation_20261230T003552268705Z.duckdb":
        "86AB53036A2716EA739DC3E736C17ADD84543F1AC671121D228C670B7FB8A620",
}


def fingerprint(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(
            handle, "sha256"
        ).hexdigest().upper()


def read_report(name):
    return json.loads(
        (REPORTS / name).read_text(encoding="utf-8")
    )


def verify_protected():
    for path, expected in PROTECTED.items():
        if path == "data/current/nfl_current.duckdb":
            assert Path(path).is_file(), path
            continue

        assert fingerprint(path) == expected, path


def fresh(timestamp):
    age = (
        pd.Timestamp.now(tz="UTC")
        - pd.Timestamp(timestamp)
    ).total_seconds() / 60

    assert 0 <= age <= 15, (
        f"Source freshness failure: {age:.2f} minutes"
    )


def main():

    verify_protected()

    authorization = read_report(
        "experimental_authorization.json"
    )

    assert authorization[
        "experimental_training_authorized_by_user"
    ]

    assert not authorization["strict_training_approved"]

    snapshot = read_report(
        "nba13_working_database.json"
    )

    database = Path(snapshot["database"])

    assert fingerprint(database) == snapshot[
        "database_sha256"
    ]

    manifest_path = Path(snapshot["core_manifest"])

    assert fingerprint(manifest_path) == snapshot[
        "core_manifest_sha256"
    ]

    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    assert manifest["season"] == SEASON

    entries = {
        item["dataset"]: item
        for item in manifest["datasets"]
        if item["status"] == "PASS"
    }

    sources = [
        entries["league_schedule"],
        *[
            item for name, item in entries.items()
            if name.startswith("roster_")
        ],
    ]

    assert len(sources) == 31

    for item in sources:
        fresh(item["retrieved_at"])

        assert fingerprint(item["path"]) == (
            item["sha256"].upper()
        )

    as_of = pd.Timestamp.now(tz="UTC")

    print("PASS: Fresh source verification")

    with duckdb.connect(
        str(database), read_only=True
    ) as conn:

        candidates = build_upcoming_features(
            conn, as_of=as_of
        )

        assert not candidates.empty

        features = build_shared_features(
            conn, candidates, as_of=as_of
        )

        roles = classify_roles(
            conn,
            candidates=candidates,
            as_of=as_of,
        )

        historical_roles = classify_roles(
            conn, history_as_of=as_of
        )

        dvp = build_defense_vs_role(
            conn,
            historical_roles,
            candidates=candidates,
            as_of=as_of,
        )

        matchups = build_matchup_features(
            conn, candidates, as_of=as_of
        )

        context = build_game_context(
            conn, candidates, as_of=as_of
        )

        for frame in (dvp, matchups, context):

            columns = KEYS + [
                column for column in frame.columns
                if column not in features.columns
            ]

            features = features.merge(
                frame[columns],
                on=KEYS,
                how="left",
                validate="one_to_one",
            )

        history = conn.execute("""
            SELECT
                y.*,
                s.game_date
            FROM nba_player_game_outcomes y
            JOIN nba_schedule s
              ON y.game_id = s.game_id
             AND y.season = s.season
            WHERE y.season = ?
              AND s.game_status = 3
              AND y.retrieved_at <= ?
              AND s.retrieved_at <= ?
              AND s.game_date < ?
        """, [
            SEASON,
            as_of.to_pydatetime(),
            as_of.to_pydatetime(),
            as_of.date(),
        ]).df()

    assert len(features) == len(candidates)

    engine = UnifiedProjectionEngine()

    projections = engine.project_research(
        features, history
    )

    eligible = projections[
        projections["prior_player_games"] >= 5
    ].copy()

    assert not eligible.empty

    probability_report = read_report(
        "nba10_probability_latest.json"
    )

    matching_libraries = [
        path
        for path in (
            REPORTS / "joint_probability"
        ).rglob("residual_library.csv")
        if fingerprint(path) == probability_report[
            "residual_library_sha256"
        ].upper()
    ]

    assert matching_libraries, (
        "Verified residual library not found"
    )

    residual_path = sorted(matching_libraries)[-1]

    print("PASS: Verified residual library located")

    assert fingerprint(residual_path) == (
        probability_report[
            "residual_library_sha256"
        ].upper()
    )

    joint = JointProbabilityEngine(
        pd.read_csv(residual_path)
    )

    probability_frames = []

    for row in eligible.to_dict("records"):

        means = {
            target: float(row[f"{target}_projection"])
            for target in COMPONENTS
        }

        seed = int(
            hashlib.sha256(
                f'{row["game_id"]}:{row["player_id"]}'
                .encode()
            ).hexdigest()[:8],
            16,
        )

        draws = joint.simulate(means, seed=seed)

        frame = joint.summarize(draws)

        frame["game_id"] = row["game_id"]
        frame["player_id"] = row["player_id"]

        probability_frames.append(frame)

    probabilities = pd.concat(
        probability_frames, ignore_index=True
    )

    assert len(probabilities) == len(eligible) * 80

    stamp = as_of.strftime("%Y%m%dT%H%M%S%fZ")

    directory = (
        REPORTS / "prospective_preview" / stamp
    )

    directory.mkdir(parents=True, exist_ok=False)

    frames = {
        "candidates": candidates,
        "features": features,
        "roles": roles,
        "projections": projections,
        "probabilities": probabilities,
    }

    hashes = {}

    for name, frame in frames.items():

        path = directory / f"{name}.csv"

        frame.to_csv(path, index=False)

        hashes[name] = fingerprint(path)

    preview = {
        "season": SEASON,
        "status": "PROSPECTIVE_RESEARCH_PREVIEW_READY",
        "as_of": as_of.isoformat(),
        "directory": str(directory.resolve()),
        "database_sha256": fingerprint(database),
        "candidate_players": len(candidates),
        "eligible_players": len(eligible),
        "eligible_games": eligible["game_id"].nunique(),
        "registered_features": 124,
        "prediction_categories": 9,
        "thresholds_per_player": 80,
        "probability_records": len(probabilities),
        "file_sha256": hashes,
        "strict_training_approved": False,
        "probabilities_calibrated": False,
        "live_inference_enabled": False,
    }

    (REPORTS / "nba13_preview_latest.json").write_text(
        json.dumps(preview, indent=2),
        encoding="utf-8",
    )

    print("PASS: Upcoming projections generated")

    # Build the experimental tracking records.

    registry_pointer = read_report(
        "nba09_registry_latest.json"
    )

    registry_path = Path(
        registry_pointer["registry_path"]
    )

    registry_hash = fingerprint(registry_path)

    registry = json.loads(
        registry_path.read_text(encoding="utf-8")
    )

    assert registry["season"] == SEASON

    model_version = registry["model_version"]

    players = candidates.merge(
        eligible[KEYS + ["prior_player_games"]],
        on=KEYS,
        suffixes=("", "_verified"),
        validate="one_to_one",
    )

    players = players.merge(
        roles[KEYS + ["estimated_position"]],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    minutes = features[
        KEYS + ["projected_minutes_baseline"]
    ]

    players = players.merge(
        minutes,
        on=KEYS,
        suffixes=("", "_verified"),
        validate="one_to_one",
    )

    run_id = str(uuid.uuid4())

    records = []
    thresholds = []

    now = pd.Timestamp.now(tz="UTC")

    for row in players.to_dict("records"):

        tipoff = pd.Timestamp(
            row["scheduled_tipoff_utc"]
        )

        if tipoff <= now:
            continue

        lines = probabilities[
            probabilities["game_id"].eq(row["game_id"])
            & probabilities["player_id"].eq(row["player_id"])
        ]

        position = row["estimated_position"]

        if pd.isna(position):
            position = "UNRESOLVED"

        for target in THRESHOLDS:

            group = lines[
                lines["target"].eq(target)
            ]

            assert len(group) == len(THRESHOLDS[target])

            first = group.iloc[0]

            prediction_id = str(uuid.uuid4())

            projected = float(first["simulation_mean"])

            if target in ("dd", "td"):
                projected = float(first["probability_yes"])

            records.append({
                "prediction_id": prediction_id,
                "run_id": run_id,
                "season": SEASON,
                "game_id": str(row["game_id"]),
                "player_id": int(row["player_id"]),
                "team_id": int(row["team_id"]),
                "opponent_id": int(row["opponent_id"]),
                "position": position,
                "target": target,
                "model_version": model_version,
                "generated_at": now.to_pydatetime(),
                "scheduled_tipoff_utc":
                    tipoff.to_pydatetime(),
                "projected_value": projected,
                "projected_minutes": (
                    None
                    if pd.isna(row["projected_minutes_baseline"])
                    else float(row["projected_minutes_baseline"])
                ),
                "interval_80_lower":
                    float(first["interval_80_lower"]),
                "interval_80_upper":
                    float(first["interval_80_upper"]),
                "prior_player_games":
                    int(row["prior_player_games"]),
                "availability_status": "UNVERIFIED",
                "conditional_on_playing": True,
            })

            for line in group.to_dict("records"):

                thresholds.append({
                    "prediction_id": prediction_id,
                    "threshold": float(line["threshold"]),
                    "probability_yes":
                        float(line["probability_yes"]),
                    "probability_no":
                        float(line["probability_no"]),
                    "simulations":
                        int(line["simulations"]),
                })

    roster_hash = hashlib.sha256(
        json.dumps(
            sorted(
                item["sha256"]
                for item in sources
                if item["dataset"].startswith("roster_")
            )
        ).encode()
    ).hexdigest().upper()

    run = {
        "run_id": run_id,
        "season": SEASON,
        "created_at": now.to_pydatetime(),
        "feature_cutoff": as_of.to_pydatetime(),
        "model_version": model_version,
        "model_registry_sha256": registry_hash,
        "feature_snapshot_sha256": hashes["features"],
        "schedule_snapshot_sha256":
            entries["league_schedule"]["sha256"],
        "roster_snapshot_sha256": roster_hash,
        "validation_tier": "EXPERIMENTAL_UNVALIDATED",
    }

    # Recheck freshness immediately before recording.

    verify_protected()

    assert fingerprint(database) == snapshot[
        "database_sha256"
    ]

    for item in sources:
        fresh(item["retrieved_at"])

    fresh(as_of)

    assert records
    assert len(records) % 9 == 0
    assert len(thresholds) == len(records) // 9 * 80

    with duckdb.connect(str(TRACKING_DB)) as conn:

        existing = conn.execute("""
            SELECT COUNT(*)
            FROM nba_prediction_records
        """).fetchone()[0]

        assert existing == 0, (
            "Initial activation already recorded; "
            "duplicate recording refused."
        )

        result = _append_run(
            conn, run, records, thresholds
        )

    verify_protected()

    final = {
        "season": SEASON,
        "status": "EXPERIMENTAL_PREDICTIONS_RECORDED",
        "run_id": run_id,
        "recorded_players": len(records) // 9,
        "prediction_records": len(records),
        "threshold_records": len(thresholds),
        "model_version": model_version,
        "strict_training_approved": False,
        "probabilities_calibrated": False,
        "experimental_recording_succeeded": True,
        "protected_databases_unchanged": True,
    }

    (REPORTS / "nba13_activation_result.json").write_text(
        json.dumps(final, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(final, indent=2))


if __name__ == "__main__":
    main()
