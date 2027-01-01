"""Unified position-specific historical research datasets."""

import pandas as pd

from central_feature_registry import (
    build_central_registry,
)

from central_matchup_spine import (
    KEYS,
    validate_keys,
)

from central_player_features import (
    select_spine,
    build_player_feature_matrix,
    MAX_MATRIX_CELLS,
)

from central_defensive_features import (
    build_defensive_feature_matrix,
)

from central_environment_features import (
    build_environment_feature_matrix,
)

from central_player_outcomes import (
    POSITION_OUTCOMES,
    load_historical_outcomes,
    summarize_outcome_coverage,
)

from central_dataset_safety import (
    validate_research_dataset,
)

VERSION = "1.0.0"

CATEGORY_FAMILIES = (
    "coverage",
    "front",
    "explosive",
    "situational",
)


def key_set(frame):

    return set(
        frame[KEYS].itertuples(
            index=False,
            name=None,
        )
    )


def validate_block_alignment(
    context,
    dataset,
):

    validate_research_dataset(
        dataset
    )

    if key_set(
        dataset["features"]
    ) != key_set(context):

        raise ValueError(
            "Feature block identity mismatch"
        )

    return True


def build_position_dataset(
    season,
    position,
    *,
    player_ids=None,
    game_ids=None,
    include_quarantined=True,
    include_defensive_categories=True,
    registry=None,
):

    if position not in POSITION_OUTCOMES:

        raise ValueError(
            f"Unsupported position: {position}"
        )

    if season is None:

        raise ValueError(
            "One season per request is required"
        )

    if registry is None:

        registry = build_central_registry()

    context = select_spine(
        season,
        positions=[position],
        player_ids=player_ids,
        game_ids=game_ids,
    )

    validate_keys(
        context,
        KEYS,
        "position dataset context",
    )

    if context.empty:

        raise ValueError(
            "No player-game records available"
        )

    if not context[
        "matchup_identity_valid"
    ].all():

        raise ValueError(
            "Invalid player matchup identity"
        )

    common = {
        "positions": [position],
        "player_ids": player_ids,
        "game_ids": game_ids,
        "registry": registry,
    }

    readers = [
        (
            "player",
            build_player_feature_matrix,
            {
                "engines": ["player"],
                "include_quarantined":
                    include_quarantined,
            },
        ),
        (
            "participation",
            build_player_feature_matrix,
            {
                "engines": ["participation"],
                "include_quarantined":
                    include_quarantined,
            },
        ),
        (
            "defense",
            build_defensive_feature_matrix,
            {
                "include_categories": False,
            },
        ),
        (
            "environment",
            build_environment_feature_matrix,
            {},
        ),
    ]

    if include_defensive_categories:

        for family in CATEGORY_FAMILIES:

            readers.append((
                f"defense_{family}",
                build_defensive_feature_matrix,
                {
                    "families": [family],
                    "include_categories": True,
                    "max_features": 20000,
                },
            ))

    blocks = {}

    registries = []

    diagnostics = []

    feature_ids = set()

    for name, reader, options in readers:

        print(
            f"Assembling {season} {position}: "
            f"{name}",
            flush=True,
        )

        dataset = reader(
            season,
            **common,
            **options,
        )

        validate_block_alignment(
            context,
            dataset,
        )

        block = dataset["features"]

        block_registry = (
            dataset["registry"].copy()
        )

        names = set(
            block_registry[
                "central_feature_id"
            ]
        )

        collisions = (
            feature_ids & names
        )

        if collisions:

            raise ValueError(
                f"Cross-block feature collision: "
                f"{sorted(collisions)[:5]}"
            )

        feature_ids.update(names)

        block_registry["feature_block"] = name

        blocks[name] = block

        registries.append(
            block_registry
        )

        diagnostics.append({
            "season": season,
            "position": position,
            "feature_block": name,
            "records": len(block),
            "features": len(names),
            "status":
                "assembled"
                if names
                else "no_available_features",
        })

        del dataset

    combined_registry = pd.concat(
        registries,
        ignore_index=True,
    )

    if combined_registry[
        "central_feature_id"
    ].duplicated().any():

        raise ValueError(
            "Combined registry contains duplicates"
        )

    outcome_result = (
        load_historical_outcomes(
            context,
            position,
        )
    )

    availability = context[
        KEYS + [
            "reference_cutoff_utc",
            "matchup_identity_valid",
        ]
    ].copy()

    availability["research_only"] = True

    availability[
        "publication_time_verified"
    ] = False

    availability[
        "pregame_feature_eligible"
    ] = False

    availability[
        "model_training_eligible"
    ] = False

    availability["dataset_type"] = (
        "historical_position_research"
    )

    availability[
        "historical_participant_selected"
    ] = True

    availability[
        "central_schema_version"
    ] = VERSION

    result = {
        "season": season,
        "position": position,
        "context": context,
        "feature_blocks": blocks,
        "registry": combined_registry,
        "availability": availability,
        "outcomes":
            outcome_result["outcomes"],
        "outcome_availability":
            outcome_result["availability"],
        "outcome_names":
            outcome_result["outcome_names"],
        "outcome_coverage":
            summarize_outcome_coverage(
                outcome_result
            ),
        "diagnostics":
            pd.DataFrame(diagnostics),
        "research_only": True,
        "training_authorized": False,
        "dataset_version": VERSION,
    }

    validate_position_dataset(
        result
    )

    return result


def validate_position_dataset(dataset):

    context = dataset["context"]

    reference_keys = key_set(
        context
    )

    registry = dataset["registry"]

    if registry[
        "central_feature_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate registry identifiers"
        )

    if not context[
        "model_position"
    ].eq(dataset["position"]).all():

        raise ValueError(
            "Position dataset contains mixed positions"
        )

    for name in (
        "outcomes",
        "outcome_availability",
        "availability",
    ):

        frame = dataset[name]

        validate_keys(
            frame,
            KEYS,
            name,
        )

        if key_set(frame) != reference_keys:

            raise ValueError(
                f"Identity mismatch: {name}"
            )

    expected_outcomes = (
        set(KEYS)
        | set(dataset["outcome_names"])
    )

    if set(
        dataset["outcomes"].columns
    ) != expected_outcomes:

        raise ValueError(
            "Unexpected historical outcome columns"
        )

    registered = set()

    for name, block in (
        dataset["feature_blocks"].items()
    ):

        block_registry = registry.loc[
            registry["feature_block"].eq(
                name
            )
        ]

        safety_dataset = {
            "context": context,
            "features": block,
            "registry": block_registry,
            "availability":
                dataset["availability"],
        }

        validate_research_dataset(
            safety_dataset
        )

        names = set(
            block_registry[
                "central_feature_id"
            ]
        )

        if registered & names:

            raise ValueError(
                "Duplicate cross-block features"
            )

        registered.update(names)

        if set(
            dataset["outcome_names"]
        ) & set(block.columns):

            raise ValueError(
                "Outcome leaked into feature block"
            )

    if registered != set(
        registry["central_feature_id"]
    ):

        raise ValueError(
            "Feature registry mismatch"
        )

    if not dataset["research_only"]:

        raise PermissionError(
            "Research restriction missing"
        )

    if dataset["training_authorized"]:

        raise PermissionError(
            "Unauthorized training status"
        )

    return {
        "records": len(context),
        "feature_blocks": len(
            dataset["feature_blocks"]
        ),
        "features": len(registry),
        "outcomes": len(
            dataset["outcome_names"]
        ),
        "identity_validation": "PASS",
        "outcome_isolation": "PASS",
        "eligibility_validation": "PASS",
        "training_authorized": False,
    }


def materialize_feature_matrix(
    dataset,
    *,
    feature_ids=None,
    feature_blocks=None,
    max_cells=MAX_MATRIX_CELLS,
):

    validate_position_dataset(
        dataset
    )

    registry = dataset["registry"]

    if feature_blocks is not None:

        unknown = (
            set(feature_blocks)
            - set(dataset["feature_blocks"])
        )

        if unknown:

            raise ValueError(
                f"Unknown feature blocks: {unknown}"
            )

        registry = registry.loc[
            registry["feature_block"].isin(
                feature_blocks
            )
        ]

    if feature_ids is not None:

        missing = (
            set(feature_ids)
            - set(registry["central_feature_id"])
        )

        if missing:

            raise ValueError(
                f"Unavailable features: "
                f"{sorted(missing)[:10]}"
            )

        registry = registry.loc[
            registry["central_feature_id"].isin(
                feature_ids
            )
        ]

    registry = registry.copy()

    context = dataset["context"]

    cells = len(context) * (
        len(registry) + len(KEYS)
    )

    if cells > max_cells:

        raise MemoryError(
            f"Requested matrix contains {cells:,} cells. "
            "Select fewer feature blocks or features."
        )

    matrix = context[KEYS].copy()

    for name, group in registry.groupby(
        "feature_block",
        sort=True,
    ):

        names = group[
            "central_feature_id"
        ].tolist()

        block = dataset[
            "feature_blocks"
        ][name]

        matrix = matrix.merge(
            block[KEYS + names],
            on=KEYS,
            how="left",
            validate="one_to_one",
        )

    result = {
        "context": context,
        "features": matrix,
        "registry": registry,
        "availability":
            dataset["availability"],
    }

    validate_research_dataset(
        result
    )

    return result


def summarize_position_dataset(dataset):

    validation = validate_position_dataset(
        dataset
    )

    return {
        "season": dataset["season"],
        "position": dataset["position"],
        **validation,
        "candidate_definitions":
            dataset["registry"][
                "central_feature_id"
            ].nunique(),
        "approved_training_features": 0,
        "approved_pregame_features": 0,
        "research_only": True,
    }
