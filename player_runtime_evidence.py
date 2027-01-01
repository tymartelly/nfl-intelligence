
"""Runtime evidence reporting for player statistical research."""

from pathlib import Path

from publisher_evidence import verify_publisher_evidence
from player_execution_readiness import assess_execution_readiness

VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parent
SOURCE_VERIFICATION_ROOT = ROOT / "data" / "source_verification"
BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/"
STAGED_PATHS = {
    "schedules": "schedules/games.csv",
    "player_stats": "stats_player/stats_player_week_{season}.csv",
    "rosters": "rosters/roster_{season}.csv",
    "injuries": "injuries/injuries_{season}.csv",
}
DEFAULT_SOURCE_ROOT = (
    ROOT / "data" / "source_verification"
    / "publisher_verified_2f95518f31754a21b6f3ba81efc4cf32"
)
DEFAULT_TIMESTAMP_ROOT = (
    ROOT / "data" / "timestamp_evidence" / "publisher_verified"
    / "2a6369b9620f4f58a4e209bdafbbbc80"
)


def _latest_staged_sources(season, cutoff_utc):
    import json
    import pandas as pd

    cutoff = pd.Timestamp(cutoff_utc)
    if pd.isna(cutoff) or cutoff.tzinfo is None:
        raise ValueError("Timezone-aware cutoff required")
    cutoff = min(cutoff.tz_convert("UTC"), pd.Timestamp.now(tz="UTC"))
    best = {}
    for report_path in SOURCE_VERIFICATION_ROOT.glob("*/staged_source_verification.json"):
        report = json.loads(report_path.read_text(encoding="utf-8"))
        for item in report.get("results", []):
            dataset = item.get("dataset")
            template = STAGED_PATHS.get(dataset)
            if not template:
                continue
            expected_url = BASE_URL + template.format(season=season)
            if item.get("url") != expected_url:
                continue
            if item.get("staged_status") != "staged_verified":
                continue
            if item.get("missing_required_columns") or int(item.get("duplicate_key_rows") or 0) != 0:
                continue
            retrieved = pd.to_datetime(item.get("retrieved_at_utc"), utc=True, errors="coerce")
            modified = pd.to_datetime(item.get("source_last_modified_utc"), utc=True, errors="coerce")
            if pd.isna(retrieved) or retrieved > cutoff or pd.isna(modified) or modified > cutoff:
                continue
            previous = best.get(dataset)
            if previous is None or retrieved > previous["retrieved_at_utc"]:
                best[dataset] = {
                    "dataset": dataset,
                    "retrieved_at_utc": retrieved,
                    "source_last_modified_utc": modified,
                    "content_sha256": item.get("content_sha256"),
                    "url": expected_url,
                }
    return best


def assess_player_observation_content(source_root, publisher, package):
    """Compare selected database rows to timestamp-bound publisher bytes.

    A content match does not authenticate publication or game completion.
    """
    import pandas as pd
    from player_rolling_features import FEATURE_MAP
    from publisher_evidence import sha256

    source = publisher["datasets"]["player_stats"]
    if not source.get("verified"):
        return {"status": "publisher_content_unverified", "observations": []}

    timestamp = pd.Timestamp(source["timestamp_utc"])
    cutoff = pd.Timestamp(package["observation_cutoff_utc"])
    if timestamp.tzinfo is None or timestamp > cutoff:
        return {"status": "content_timestamp_after_observation_cutoff", "observations": []}

    path = Path(source_root) / "player_stats" / "content.csv"
    expected_hash = source["content_sha256"]
    metrics = list(FEATURE_MAP.values())
    columns = ["season", "game_id", "player_id", *metrics]
    try:
        if sha256(path) != expected_hash:
            return {"status": "content_hash_mismatch", "observations": []}
        content = pd.read_csv(path, usecols=columns, dtype={"game_id": str, "player_id": str})
        if sha256(path) != expected_hash:
            return {"status": "content_changed_during_read", "observations": []}
        for metric in metrics:
            content[metric] = pd.to_numeric(content[metric], errors="raise")
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        return {"status": "content_read_failed", "reason": str(exc), "observations": []}

    observations = []
    for row in package["feature_source_observations"]:
        matches = content[
            content["season"].eq(row["season"])
            & content["game_id"].eq(row["game_id"])
            & content["player_id"].eq(row["player_id"])
        ]
        if len(matches) != 1:
            match_status = "missing" if matches.empty else "ambiguous"
            different = []
        else:
            source_row = matches.iloc[0]
            different = [
                metric for metric in metrics
                if not (
                    (pd.isna(source_row[metric]) and pd.isna(row[metric]))
                    or (
                        pd.notna(source_row[metric])
                        and pd.notna(row[metric])
                        and source_row[metric] == row[metric]
                    )
                )
            ]
            match_status = "different" if different else "matched"
        observations.append({
            "season": int(row["season"]),
            "game_id": row["game_id"],
            "player_id": row["player_id"],
            "status": match_status,
            "different_metrics": different,
        })

    return {
        "status": "matched" if observations and all(
            item["status"] == "matched" for item in observations
        ) else "not_fully_matched",
        "content_sha256": expected_hash,
        "content_timestamp_utc": source["timestamp_utc"],
        "observations": observations,
        "publication_verified": False,
        "completion_verified": False,
    }


def assess_runtime_evidence(
    source_root,
    timestamp_root,
    cutoff_utc,
    game_id=None,
    player_id=None,
    season=None,
    position=None,
    database_path=None,
):
    import ast
    import json
    import duckdb
    import joblib
    import pandas as pd

    cutoff = pd.Timestamp(cutoff_utc)
    if pd.isna(cutoff):
        raise ValueError("Invalid cutoff timestamp")
    if cutoff.tzinfo is None:
        cutoff = cutoff.tz_localize("UTC")
    else:
        cutoff = cutoff.tz_convert("UTC")

    publisher = verify_publisher_evidence(
        source_root=source_root,
        timestamp_root=timestamp_root,
        cutoff_utc=cutoff.to_pydatetime(),
    )

    main_dir = (
        Path(__file__).resolve().parent
        / "research_models"
        / "chronological_research"
        / "20261217_225206_786066"
    )
    supplement_dir = (
        Path(__file__).resolve().parent
        / "research_models"
        / "chronological_research"
        / "20261217_233537_009619"
    )

    registry = {}
    artifact_integrity = True
    model_compatibility = True
    feature_eligibility = True
    for directory in (main_dir, supplement_dir):
        path = directory / "chronological_model_results.csv"
        if not path.exists():
            continue
        frame = pd.read_csv(path)
        for _, row in frame.iterrows():
            dataset_id = row["dataset_id"]
            model_family = row["model_family"]
            artifact = main_dir / f"{dataset_id}_{model_family}.joblib"
            if not artifact.exists():
                artifact = supplement_dir / f"{dataset_id}_{model_family}.joblib"
            try:
                feature_names = ast.literal_eval(row["feature_manifest"])
                pipeline = joblib.load(artifact)
                n_features = getattr(pipeline, "n_features_in_", None)
                if n_features is not None and int(n_features) != len(feature_names):
                    artifact_integrity = False
            except Exception:
                artifact_integrity = False
                continue
            if artifact.exists():
                registry[dataset_id] = artifact
            else:
                artifact_integrity = False

            known = {
                "last_3_attempts_mean",
                "last_3_completions_mean",
                "last_3_passing_yards_mean",
                "last_3_carries_mean",
                "last_3_rushing_yards_mean",
                "last_3_targets_mean",
                "last_3_receptions_mean",
                "last_3_receiving_yards_mean",
            }
            if any(name not in known for name in feature_names):
                feature_eligibility = False

    model_compatibility = len(registry) == 25

    source_root = Path(source_root)
    staged_status = "no_fresh_source_report"
    staged = _latest_staged_sources(int(season) if season is not None else 2026, cutoff)
    source_freshness = {"schedules", "player_stats", "rosters", "injuries"}.issubset(staged)
    if source_freshness:
        staged_status = "fresh_and_schema_verified"
    elif staged:
        staged_status = "staged_but_not_cutoff_compatible"

    dataset_eligibility = False
    temporal_validity = False
    chronological_validity = False
    player_eligibility = False
    publication_verified = False
    completion_verified = False
    identity_status = "not_requested"
    observation_content = {"status": "not_requested", "observations": []}

    if database_path is None:
        from database import CURRENT_DB_PATH

        database_path = CURRENT_DB_PATH

    if game_id and player_id and season:
        from player_feature_data import build_pregame_features

        try:
            package = build_pregame_features(
                game_id, player_id, cutoff,
                season=season, database_path=Path(database_path),
            )
        except (ValueError, OSError, duckdb.Error) as exc:
            identity_status = f"chronological_check_failed:{exc}"
        else:
            dataset_eligibility = True
            player_eligibility = True
            chronological_validity = True
            identity_status = "chronological_observations_found"
            observation_content = assess_player_observation_content(
                source_root, publisher, package,
            )
            publisher_rows_matched = (
                observation_content.get("status") == "matched"
                and bool(observation_content.get("observations"))
            )
            source_games = {row["game_id"] for row in observation_content.get("observations", [])}
            try:
                with duckdb.connect(str(database_path), read_only=True) as con:
                    prior = con.execute(
                        """
                        SELECT game_id, gameday, gametime, home_score, away_score
                        FROM schedules
                        WHERE season = ? AND game_id IN ({})
                        """.format(",".join("?" for _ in source_games) if source_games else "''"),
                        [int(season), *sorted(source_games)] if source_games else [int(season)],
                    ).df()
            except duckdb.Error:
                prior = pd.DataFrame()
            if source_games and not prior.empty:
                kickoff = pd.to_datetime(
                    prior["gameday"].astype(str) + " " + prior["gametime"].astype(str), errors="coerce",
                ).dt.tz_localize(
                    "America/New_York", ambiguous="raise", nonexistent="raise",
                ).dt.tz_convert("UTC")
                prior = prior.assign(kickoff_utc=kickoff)
                completion_verified = bool(
                    set(prior["game_id"]) == source_games
                    and prior["home_score"].notna().all()
                    and prior["away_score"].notna().all()
                    and prior["kickoff_utc"].lt(cutoff).all()
                )
            publication_verified = bool(
                source_freshness
                and publisher_rows_matched
                and publisher["datasets"]["player_stats"].get("verified")
                and publisher["datasets"]["schedules"].get("verified")
                and all(staged[name]["source_last_modified_utc"] <= cutoff for name in ("player_stats", "schedules"))
            )
            temporal_validity = bool(publication_verified and completion_verified and publisher_rows_matched)

    publisher_complete = (
        publisher["all_content_verified"]
        and publisher["verified_count"] == 4
    )
    evidence_completeness = (
        publisher_complete
        and source_freshness
        and temporal_validity
        and dataset_eligibility
        and player_eligibility
    )

    facts = {
        "feature_eligibility": feature_eligibility,
        "dataset_eligibility": dataset_eligibility,
        "model_compatibility": model_compatibility,
        "artifact_integrity": artifact_integrity,
        "temporal_validity": temporal_validity,
        "chronological_validity": chronological_validity,
        "evidence_completeness": evidence_completeness,
        "source_freshness": source_freshness,
        "player_eligibility": player_eligibility,
        "independent_statistical_validation": False,
    }

    return {
        "version": VERSION,
        "publisher_evidence": publisher,
        "facts": facts,
        "temporal_evidence": {
            "chronological_exclusion_checked": chronological_validity,
            "publication_verified": publication_verified,
            "completion_verified": completion_verified,
            "reason": (
                "verified"
                if temporal_validity
                else "observation_level_publication_or_completion_unverified"
            ),
            "identity_status": identity_status,
            "staged_source_status": staged_status,
            "staged_sources": {
                name: {
                    "retrieved_at_utc": values["retrieved_at_utc"].isoformat(),
                    "source_last_modified_utc": values["source_last_modified_utc"].isoformat(),
                    "content_sha256": values["content_sha256"],
                }
                for name, values in staged.items()
            },
            "player_stats_content_comparison": observation_content,
        },
        "shadow_readiness": assess_execution_readiness(
            "prospective_shadow", facts
        ),
        "production_readiness": assess_execution_readiness(
            "operational_production", facts
        ),
    }
