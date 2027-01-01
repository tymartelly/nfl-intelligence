"""Position-specific historical research dataset assembly."""

import pandas as pd

from player_dataset_config import (
    DATASET_KEYS,
    START_SEASON,
    END_SEASON,
    LEGACY_TARGET_SCHEMA_VERSION,
    PLAYER_STATS_TARGETS,
    TARGET_SOURCE_COLUMNS,
    get_position_targets,
    get_season_partition,
)

from central_position_dataset import (
    build_position_dataset,
    validate_position_dataset,
)

VERSION = "1.0.0"

KEYS = list(DATASET_KEYS)


def validate_identity(frame, label):

    missing = set(KEYS) - set(frame.columns)

    if missing:

        raise ValueError(
            f"{label}: missing keys {sorted(missing)}"
        )

    if frame[KEYS].isna().any().any():

        raise ValueError(
            f"{label}: null identity keys"
        )

    if frame.duplicated(KEYS).any():

        raise ValueError(
            f"{label}: duplicate identities"
        )


def identity_set(frame):

    return set(
        frame[KEYS].itertuples(
            index=False,
            name=None,
        )
    )


def validate_alignment(
    reference,
    frame,
    label,
):

    validate_identity(frame, label)

    if identity_set(reference) != identity_set(frame):

        raise ValueError(
            f"{label}: player-game alignment failure"
        )


def load_player_stats_outcomes(context, targets):

    """Observed values for targets stored only in player_stats."""

    import duckdb

    from central_feature_registry import DB_PATH

    columns = {
        target: TARGET_SOURCE_COLUMNS.get(target, target)
        for target in targets
    }

    select = ", ".join(
        f'"{source}" AS "{target}"'
        for target, source in columns.items()
    )

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        stats = connection.execute(
            "SELECT season, game_id, player_id, "
            f"{select} FROM player_stats"
        ).fetchdf()

    if stats.duplicated(
        ["season", "game_id", "player_id"]
    ).any():

        raise ValueError(
            "Duplicate player_stats identities"
        )

    merged = context[KEYS].merge(
        stats,
        on=["season", "game_id", "player_id"],
        how="left",
        validate="one_to_one",
    )

    return merged[KEYS + list(targets)]


def build_historical_dataset(
    season,
    position,
    *,
    player_ids=None,
    game_ids=None,
    include_quarantined=False,
    include_defensive_categories=False,
    target_schema_version=LEGACY_TARGET_SCHEMA_VERSION,
):

    position = str(position).upper()

    targets = get_position_targets(
        position,
        target_schema_version,
    )

    if (
        not isinstance(season, int)
        or not START_SEASON <= season <= END_SEASON
    ):

        raise ValueError(
            "Season outside supported range"
        )

    source = build_position_dataset(
        season,
        position,
        player_ids=player_ids,
        game_ids=game_ids,
        include_quarantined=include_quarantined,
        include_defensive_categories=(
            include_defensive_categories
        ),
    )

    validate_position_dataset(source)

    context = source["context"].copy()

    validate_identity(
        context,
        "Player context",
    )

    if context.empty:

        raise ValueError(
            "No matching historical player records"
        )

    if not context["season"].eq(season).all():

        raise ValueError(
            "Unexpected season in dataset"
        )

    if not context["model_position"].eq(position).all():

        raise ValueError(
            "Unexpected player position"
        )

    context["dataset_partition"] = (
        get_season_partition(season)
    )

    extra_targets = [
        target
        for target in targets
        if target in PLAYER_STATS_TARGETS
    ]

    outcomes = source["outcomes"][
        KEYS + [
            target
            for target in targets
            if target not in extra_targets
        ]
    ].copy()

    if extra_targets:

        outcomes = outcomes.merge(
            load_player_stats_outcomes(
                source["outcomes"],
                extra_targets,
            ),
            on=KEYS,
            how="left",
            validate="one_to_one",
        )[KEYS + list(targets)]

    validate_alignment(
        context,
        outcomes,
        "Historical outcomes",
    )

    availability = source["availability"].copy()

    validate_alignment(
        context,
        availability,
        "Feature availability",
    )

    outcome_availability = source[
        "outcome_availability"
    ].copy()

    validate_alignment(
        context,
        outcome_availability,
        "Outcome availability",
    )

    feature_blocks = source["feature_blocks"]

    registry = source["registry"].copy()

    if registry["central_feature_id"].duplicated().any():

        raise ValueError(
            "Duplicate feature definitions"
        )

    registered_features = set(
        registry["central_feature_id"]
    )

    observed_features = set()

    for block_name, block in feature_blocks.items():

        validate_alignment(
            context,
            block,
            block_name,
        )

        block_features = set(
            block.columns
        ) - set(KEYS)

        if block_features & set(targets):

            raise ValueError(
                f"Outcome leakage in {block_name}"
            )

        if observed_features & block_features:

            raise ValueError(
                "Duplicate features across blocks"
            )

        observed_features.update(
            block_features
        )

    if observed_features != registered_features:

        raise ValueError(
            "Feature registry alignment failure"
        )

    for frame in (registry, availability):

        for flag in (
            "pregame_feature_eligible",
            "model_training_eligible",
        ):

            if not frame[flag].eq(False).fillna(False).all():

                raise PermissionError(
                    f"Unexpected eligibility flag: {flag}"
                )

    target_coverage = []

    for target in targets:

        observed = int(
            outcomes[target].notna().sum()
        )

        target_coverage.append({
            "position": position,
            "target": target,
            "records": len(outcomes),
            "observed": observed,
            "missing": len(outcomes) - observed,
            "zero_values": int(
                outcomes[target].eq(0).sum()
            ),
            "coverage_pct": (
                100 * observed / len(outcomes)
            ),
        })

    return {
        "season": season,
        "position": position,
        "partition": get_season_partition(season),
        "context": context,
        "feature_blocks": feature_blocks,
        "registry": registry,
        "outcomes": outcomes,
        "availability": availability,
        "outcome_availability": outcome_availability,
        "target_names": targets,
        "target_schema_version": target_schema_version,
        "target_coverage": pd.DataFrame(
            target_coverage
        ),
        "diagnostics": source["diagnostics"],
        "historical_participant_selected": True,
        "pregame_population_verified": False,
        "quarantined_features_included": (
            include_quarantined
        ),
        "defensive_categories_included": (
            include_defensive_categories
        ),
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "dataset_version": VERSION,
    }


def summarize_historical_dataset(dataset):

    return {
        "season": dataset["season"],
        "position": dataset["position"],
        "partition": dataset["partition"],
        "player_game_records": len(
            dataset["context"]
        ),
        "unique_players": int(
            dataset["context"]["player_id"].nunique()
        ),
        "unique_games": int(
            dataset["context"]["game_id"].nunique()
        ),
        "feature_blocks": len(
            dataset["feature_blocks"]
        ),
        "feature_definitions": len(
            dataset["registry"]
        ),
        "statistical_targets": len(
            dataset["target_names"]
        ),
        "approved_training_features": int(
            dataset["registry"][
                "model_training_eligible"
            ].sum()
        ),
        "pregame_population_verified": False,
        "training_authorized": False,
        "prediction_authorized": False,
    }


def require_training_dataset(dataset):

    raise PermissionError(
        "Historical research datasets are not "
        "authorized for model training."
    )
