"""Central research dataset safety gate."""

from central_matchup_spine import (
    KEYS,
    validate_keys,
)

from central_temporal_validation import (
    require_training_approval,
)

VERSION = "1.0.0"

OUTCOME_COLUMNS = {
    "passing_yards",
    "passing_tds",
    "passing_interceptions",
    "rushing_yards",
    "rushing_tds",
    "receiving_yards",
    "receiving_tds",
    "receptions",
    "scrimmage_yards",
    "scrimmage_tds",
    "home_score",
    "away_score",
    "team_points",
    "opponent_points",
    "points_allowed",
    "game_total_points",
    "final_score_differential",
}


def validate_research_dataset(dataset):

    required = {
        "context",
        "features",
        "registry",
        "availability",
    }

    missing = required - set(dataset)

    if missing:

        raise ValueError(
            f"Missing dataset components: {missing}"
        )

    matrix = dataset["features"]

    context = dataset["context"]

    availability = dataset["availability"]

    registry = dataset["registry"]

    for name, frame in (
        ("features", matrix),
        ("context", context),
        ("availability", availability),
    ):

        validate_keys(
            frame,
            KEYS,
            name,
        )

    if matrix.columns.duplicated().any():

        raise ValueError(
            "Duplicate feature columns"
        )

    if registry[
        "central_feature_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate feature identifiers"
        )

    if not (
        len(matrix)
        == len(context)
        == len(availability)
    ):

        raise ValueError(
            "Dataset row count mismatch"
        )

    reference_keys = set(
        matrix[KEYS].itertuples(
            index=False,
            name=None,
        )
    )

    for name, frame in (
        ("context", context),
        ("availability", availability),
    ):

        actual_keys = set(
            frame[KEYS].itertuples(
                index=False,
                name=None,
            )
        )

        if actual_keys != reference_keys:

            raise ValueError(
                f"Dataset key mismatch: {name}"
            )

    feature_ids = set(
        registry["central_feature_id"]
    )

    expected = set(KEYS) | feature_ids

    if set(matrix.columns) != expected:

        raise ValueError(
            "Unregistered matrix columns"
        )

    if OUTCOME_COLUMNS & set(matrix.columns):

        raise ValueError(
            "Raw outcome leakage detected"
        )

    for name, frame in (
        ("registry", registry),
        ("availability", availability),
    ):

        for flag in (
            "pregame_feature_eligible",
            "model_training_eligible",
        ):

            if flag not in frame.columns:

                raise ValueError(
                    f"Missing safety flag: {name}/{flag}"
                )

            if (
                frame[flag].isna().any()
                or not frame[flag].eq(False).all()
            ):

                raise PermissionError(
                    f"Unexpected eligibility: {name}/{flag}"
                )

        if (
            "research_only" not in frame.columns
            or frame["research_only"].isna().any()
            or not frame["research_only"].eq(True).all()
        ):

            raise PermissionError(
                f"Research restriction missing: {name}"
            )

    return {
        "records": len(matrix),
        "feature_count": len(feature_ids),
        "identity_validation": "PASS",
        "registry_validation": "PASS",
        "outcome_isolation": "PASS",
        "eligibility_validation": "PASS",
        "research_only": True,
        "training_authorized": False,
        "validation_version": VERSION,
    }


def request_training_dataset(dataset):

    validate_research_dataset(dataset)

    feature_ids = dataset[
        "registry"
    ]["central_feature_id"].tolist()

    require_training_approval(
        feature_ids
    )

    raise PermissionError(
        "Central model training is disabled"
    )
