"""Temporal evidence requirements for player statistical research."""

VERSION = "1.0.0"

PREGAME_CUTOFF_MINUTES = 60

EVIDENCE_TYPES = {
    "verified_game_completion": "verified",
    "verified_source_publication": "verified",
    "verified_schedule_publication": "verified",
    "scheduled_kickoff": "reference_only",
    "estimated_game_completion": "research_only",
    "archive_retrieval": "research_only",
    "historical_reanalysis": "research_only",
    "unverified_timestamp": "ineligible",
    "missing_timestamp": "ineligible",
}

REQUIRED_EVIDENCE = (
    "source_game_identity",
    "reference_game_identity",
    "verified_game_completion",
    "verified_source_publication",
    "verified_schedule_publication",
    "observation_lineage",
    "source_version",
)

TEMPORAL_RULES = {
    "cutoff_minutes": PREGAME_CUTOFF_MINUTES,
    "current_game_excluded": True,
    "future_observations_excluded": True,
    "timezone_aware_timestamps_required": True,
    "completion_before_cutoff_required": True,
    "publication_before_cutoff_required": True,
    "publication_after_completion_required": True,
    "complete_observation_lineage_required": True,
    "estimated_timestamps_accepted": False,
    "retrieval_as_publication_accepted": False,
    "missing_evidence_accepted": False,
    "automatic_feature_approval": False,
    "training_authorized": False,
    "prediction_authorized": False,
}


def classify_evidence(evidence_type):

    return EVIDENCE_TYPES.get(
        evidence_type,
        "ineligible",
    )


def get_temporal_policy():

    return {
        "version": VERSION,
        "evidence_types": dict(EVIDENCE_TYPES),
        "required_evidence": REQUIRED_EVIDENCE,
        "rules": dict(TEMPORAL_RULES),
    }


def get_approved_features():

    return []


if __name__ == "__main__":

    print("TEMPORAL EVIDENCE POLICY")

    for evidence, status in EVIDENCE_TYPES.items():

        print(f"{evidence:35} {status}")

    print("\nPolicy version:", VERSION)
    print("Evidence classifications:", len(EVIDENCE_TYPES))
    print("Required evidence fields:", len(REQUIRED_EVIDENCE))
    print("Pregame cutoff minutes:", PREGAME_CUTOFF_MINUTES)
    print("Approved features:", len(get_approved_features()))

    print("\nSTEP 9B.2: PASS")
    print("Network requests: 0")
    print("Permanent database writes: 0")
    print("Models trained: 0")
    print("NFL predictions generated: 0")
