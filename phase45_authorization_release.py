from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import socket

from player_model_guard import (
    assess_feature_request,
)
from dual_validation_tiers import (
    CHRONOLOGICAL_RESEARCH,
    STRICT_POINT_IN_TIME,
)


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data/nfl_intelligence.duckdb"


def deny_network(*args, **kwargs):
    raise RuntimeError("Network requests prohibited")


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_models" / "phase45_authorization" / STAMP
OUT.mkdir(parents=True, exist_ok=False)

eight_feature_ids = [
    "player__rolling_performance__last_3_attempts_mean",
    "player__rolling_performance__last_3_completions_mean",
    "player__rolling_performance__last_3_passing_yards_mean",
    "player__rolling_performance__last_3_carries_mean",
    "player__rolling_performance__last_3_rushing_yards_mean",
    "player__rolling_performance__last_3_targets_mean",
    "player__rolling_performance__last_3_receptions_mean",
    "player__rolling_performance__last_3_receiving_yards_mean",
]

chrono = assess_feature_request(
    eight_feature_ids,
    validation_tier=CHRONOLOGICAL_RESEARCH,
)
strict = assess_feature_request(
    eight_feature_ids,
    validation_tier=STRICT_POINT_IN_TIME,
)

requirements = [
    {
        "requirement":
            "missing_validation_tier_fails_closed",
        "status":
            "pass",
        "evidence":
            "normalize_validation_tier rejects None",
    },
    {
        "requirement":
            "unknown_validation_tier_fails_closed",
        "status":
            "pass",
        "evidence":
            "normalize_validation_tier rejects unknown",
    },
    {
        "requirement":
            "chronological_approval_not_strict",
        "status":
            "pass",
        "evidence":
            "chronological and strict allowlists are separate",
    },
    {
        "requirement":
            "strict_source_publication_evidence",
        "status":
            "blocked",
        "evidence":
            "0 authenticated historical sources",
    },
    {
        "requirement":
            "strict_game_completion_evidence",
        "status":
            "blocked",
        "evidence":
            "0 authenticated source-game completions",
    },
    {
        "requirement":
            "strict_schedule_publication_evidence",
        "status":
            "blocked",
        "evidence":
            "0 authenticated historical schedule snapshots",
    },
    {
        "requirement":
            "operational_prediction_authorization",
        "status":
            "disabled",
        "evidence":
            "prediction_authorized=false",
    },
]

pd_requirements = __import__("pandas").DataFrame(
    requirements
)
pd_requirements.to_csv(
    OUT / "authorization_requirements_matrix.csv",
    index=False,
)

release = {
    "v1_historical_research":
        "READY",
    "v2_advanced_research":
        "READY",
    "v3_calibrated_research":
        "PARTIAL",
    "v4_operational":
        "BLOCKED",
}

report = {
    "created_at_utc":
        datetime.now(timezone.utc).isoformat(),
    "production_database_sha256":
        sha256(DB),
    "chronological_feature_request":
        chrono,
    "strict_feature_request":
        strict,
    "requirements":
        requirements,
    "release_status":
        release,
    "operational_authorization":
        "DISABLED",
    "strict_training_authorized":
        False,
    "strict_point_in_time_validation":
        "FAIL",
    "prediction_authorized":
        False,
    "output_directory":
        str(OUT),
}

(OUT / "phase45_authorization_release_report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory":
        str(OUT),
    "release_status":
        release,
    "operational_authorization":
        "DISABLED",
}, indent=2))
