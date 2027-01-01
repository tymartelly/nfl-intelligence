"""Position-specific research feature selection."""

from player_dataset_config import (
    get_position_targets,
    get_season_partition,
)

from player_feature_eligibility import (
    build_feature_eligibility_catalog,
)

VERSION = "1.0.0"

DEFAULT_MAX_FEATURES = 150

ALLOWED_ACTIONS = (
    "preserve_numeric",
    "preserve_with_missing_indicator",
)

SOURCE_ENGINES = (
    "player",
    "participation",
    "defense",
    "environment",
)


def build_feature_selection(
    dataset,
    preprocessing_plan,
    *,
    max_features=DEFAULT_MAX_FEATURES,
):

    if (
        not isinstance(max_features, int)
        or max_features < 1
    ):

        raise ValueError(
            "Invalid maximum feature count"
        )

    if get_season_partition(
        dataset["season"]
    ) != "development":

        raise PermissionError(
            "Feature selection requires development data"
        )

    if (
        preprocessing_plan["season"]
        != dataset["season"]
        or preprocessing_plan["position"]
        != dataset["position"]
    ):

        raise ValueError(
            "Preprocessing plan does not match dataset"
        )

    get_position_targets(
        dataset["position"],
        dataset["target_schema_version"],
    )

    registry = dataset["registry"].copy()

    profile = preprocessing_plan[
        "feature_profile"
    ].copy()

    catalog = registry.merge(
        profile[[
            "feature_id",
            "coverage_pct",
            "unique_values",
            "constant_feature",
            "numeric_feature",
            "proposed_action",
        ]],
        left_on="central_feature_id",
        right_on="feature_id",
        validate="one_to_one",
    )

    if len(catalog) != len(registry):

        raise ValueError(
            "Feature profile alignment failure"
        )

    eligibility = build_feature_eligibility_catalog()

    catalog = catalog.merge(
        eligibility[[
            "central_feature_id",
            "eligibility_classification",
            "eligibility_blockers",
        ]],
        on="central_feature_id",
        how="left",
        validate="one_to_one",
    )

    catalog["quality_candidate"] = (
        catalog["proposed_action"].isin(
            ALLOWED_ACTIONS
        )
        & catalog["numeric_feature"].eq(True)
        & catalog["constant_feature"].eq(False)
        & catalog["unique_values"].gt(1)
        & catalog["eligibility_classification"].notna()
        & ~catalog["eligibility_classification"].isin([
            "excluded_non_candidate",
            "forbidden_source",
            "unresolved_source",
            "temporal_quarantine",
        ])
    )

    candidates = catalog.loc[
        catalog["quality_candidate"]
    ].copy()

    candidates = candidates.sort_values(
        [
            "coverage_pct",
            "central_feature_id",
        ],
        ascending=[False, True],
    )

    groups = {
        engine: candidates.loc[
            candidates["source_engine"].eq(engine),
            "central_feature_id",
        ].tolist()
        for engine in SOURCE_ENGINES
    }

    selected = []

    while len(selected) < max_features:

        added = False

        for engine in SOURCE_ENGINES:

            if groups[engine]:

                selected.append(
                    groups[engine].pop(0)
                )

                added = True

            if len(selected) >= max_features:

                break

        if not added:

            break

    catalog["research_shortlisted"] = (
        catalog["central_feature_id"].isin(
            selected
        )
    )

    catalog["selection_rank"] = (
        catalog["central_feature_id"].map({
            feature: rank
            for rank, feature in enumerate(
                selected,
                start=1,
            )
        })
    )

    catalog["research_only"] = True
    catalog["model_training_eligible"] = False
    catalog["pregame_feature_eligible"] = False
    catalog["selection_version"] = VERSION

    return {
        "position": dataset["position"],
        "season": dataset["season"],
        "catalog": catalog,
        "selected_feature_ids": tuple(selected),
        "maximum_features": max_features,
        "selection_method": (
            "coverage_ranked_source_round_robin"
        ),
        "target_based_selection": False,
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "selection_version": VERSION,
    }


def summarize_feature_selection(selection):

    return (
        selection["catalog"]
        .groupby("source_engine")
        .agg(
            available_features=(
                "central_feature_id", "size"
            ),
            quality_candidates=(
                "quality_candidate", "sum"
            ),
            shortlisted_features=(
                "research_shortlisted", "sum"
            ),
            approved_features=(
                "model_training_eligible", "sum"
            ),
        )
        .reset_index()
    )


def get_training_feature_selection(*args, **kwargs):

    raise PermissionError(
        "Research feature shortlists are not "
        "approved training feature sets."
    )
