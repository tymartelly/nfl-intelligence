"""Central player-level research feature assembly."""

import duckdb
import pandas as pd

from central_feature_registry import (
    DB_PATH,
    build_central_registry,
    get_research_candidates,
)

from central_matchup_spine import (
    KEYS,
    POSITIONS,
    build_matchup_spine,
    validate_keys,
)

VERSION = "1.0.0"

PLAYER_ENGINES = (
    "player",
    "participation",
)

MAX_FEATURES_PER_REQUEST = 3000

MAX_MATRIX_CELLS = 25000000


def quote(identifier):

    return '"' + identifier.replace(
        '"', '""'
    ) + '"'


def select_player_features(
    registry,
    *,
    feature_ids=None,
    families=None,
    engines=None,
    include_quarantined=False,
):

    selected = get_research_candidates(
        registry
    )

    selected = selected.loc[
        selected["source_engine"].isin(
            PLAYER_ENGINES
        )
    ].copy()

    if engines is not None:

        invalid = set(engines) - set(
            PLAYER_ENGINES
        )

        if invalid:

            raise ValueError(
                f"Unsupported engines: {invalid}"
            )

        selected = selected.loc[
            selected["source_engine"].isin(
                engines
            )
        ]

    if families is not None:

        selected = selected.loc[
            selected["feature_family"].isin(
                families
            )
        ]

    if not include_quarantined:

        selected = selected.loc[
            selected["integration_status"].eq(
                "research_candidate"
            )
        ]

    if feature_ids is not None:

        missing = set(feature_ids) - set(
            selected["central_feature_id"]
        )

        if missing:

            raise ValueError(
                "Requested features are unavailable "
                "or quarantined: "
                f"{sorted(missing)[:10]}"
            )

        selected = selected.loc[
            selected["central_feature_id"].isin(
                feature_ids
            )
        ]

    if len(selected) > MAX_FEATURES_PER_REQUEST:

        raise ValueError(
            "Too many requested features"
        )

    return selected.reset_index(drop=True)


def select_spine(
    season,
    *,
    positions=None,
    player_ids=None,
    game_ids=None,
):

    spine = build_matchup_spine(season)

    if positions is not None:

        invalid = set(positions) - set(
            POSITIONS
        )

        if invalid:

            raise ValueError(
                f"Unsupported positions: {invalid}"
            )

        spine = spine.loc[
            spine["model_position"].isin(
                positions
            )
        ]

    if player_ids is not None:

        spine = spine.loc[
            spine["player_id"].isin(
                player_ids
            )
        ]

    if game_ids is not None:

        spine = spine.loc[
            spine["game_id"].isin(
                game_ids
            )
        ]

    spine = spine.reset_index(drop=True)

    validate_keys(
        spine,
        KEYS,
        "selected central spine",
    )

    return spine


def load_feature_block(
    connection,
    table,
    selected,
):

    if selected.empty:

        raise ValueError(
            "Empty feature selection"
        )

    if selected["source_table"].nunique() != 1:

        raise ValueError(
            "Mixed source tables"
        )

    if selected.iloc[0]["source_table"] != table:

        raise ValueError(
            "Source table mismatch"
        )

    columns = [
        f"s.{quote(key)}"
        for key in KEYS
    ]

    for row in selected.itertuples(
        index=False
    ):

        columns.append(
            f"s.{quote(row.source_feature_name)} "
            f"AS {quote(row.central_feature_id)}"
        )

    join_sql = " AND ".join(
        f"s.{quote(key)} = k.{quote(key)}"
        for key in KEYS
    )

    sql = f"""
        SELECT
            {", ".join(columns)}
        FROM {quote(table)} s
        INNER JOIN central_requested_keys k
            ON {join_sql}
    """

    block = connection.execute(
        sql
    ).fetchdf()

    validate_keys(
        block,
        KEYS,
        table,
    )

    return block


def build_player_feature_matrix(
    season,
    *,
    positions=None,
    player_ids=None,
    game_ids=None,
    feature_ids=None,
    families=None,
    engines=None,
    include_quarantined=False,
    registry=None,
):

    if season is None:

        raise ValueError(
            "One season per request is required"
        )

    if registry is None:

        registry = build_central_registry()

    selected = select_player_features(
        registry,
        feature_ids=feature_ids,
        families=families,
        engines=engines,
        include_quarantined=include_quarantined,
    )

    spine = select_spine(
        season,
        positions=positions,
        player_ids=player_ids,
        game_ids=game_ids,
    )

    if len(spine) * len(selected) > MAX_MATRIX_CELLS:

        raise MemoryError(
            "Feature matrix exceeds cell limit. "
            "Request fewer features or players."
        )

    keys = spine[KEYS].copy()

    matrix = keys.copy()

    diagnostics = []

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        connection.register(
            "central_requested_keys",
            keys,
        )

        try:

            for table, features in selected.groupby(
                "source_table",
                sort=True,
            ):

                block = load_feature_block(
                    connection,
                    table,
                    features,
                )

                names = features[
                    "central_feature_id"
                ].tolist()

                collisions = (
                    set(names)
                    & set(matrix.columns)
                )

                if collisions:

                    raise ValueError(
                        f"Feature collisions: {collisions}"
                    )

                matrix = matrix.merge(
                    block,
                    on=KEYS,
                    how="left",
                    validate="one_to_one",
                )

                diagnostics.append({
                    "source_table": table,
                    "requested_records": len(keys),
                    "matched_records": len(block),
                    "unmatched_records":
                        len(keys) - len(block),
                    "feature_count": len(names),
                    "nonmissing_cells": int(
                        block[names]
                        .notna()
                        .sum()
                        .sum()
                    ),
                })

        finally:

            connection.unregister(
                "central_requested_keys"
            )

    if len(matrix) != len(spine):

        raise ValueError(
            "Feature assembly changed row count"
        )

    validate_keys(
        matrix,
        KEYS,
        "central player matrix",
    )

    expected = set(KEYS) | set(
        selected["central_feature_id"]
    )

    if set(matrix.columns) != expected:

        raise ValueError(
            "Unexpected matrix columns"
        )

    availability = spine[
        KEYS + [
            "matchup_identity_valid",
            "reference_cutoff_utc",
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
        "historical_player_research"
    )

    availability[
        "quarantined_features_included"
    ] = bool(
        selected["integration_status"]
        .ne("research_candidate")
        .any()
    )

    availability[
        "central_schema_version"
    ] = VERSION

    return {
        "context": spine,
        "features": matrix,
        "registry": selected,
        "availability": availability,
        "diagnostics": pd.DataFrame(
            diagnostics
        ),
    }


def summarize_feature_coverage(dataset):

    matrix = dataset["features"]

    registry = dataset["registry"].copy()

    names = registry[
        "central_feature_id"
    ].tolist()

    counts = matrix[names].notna().sum()

    registry["observed_records"] = (
        registry["central_feature_id"]
        .map(counts)
        .astype("int64")
    )

    registry["total_records"] = len(matrix)

    if len(matrix):

        registry["coverage_pct"] = (
            registry["observed_records"]
            / len(matrix)
            * 100
        )

    else:

        registry["coverage_pct"] = pd.NA

    registry["entirely_missing"] = (
        registry["observed_records"].eq(0)
    )

    return registry


def build_player_feature_inventory(
    registry=None,
):

    if registry is None:

        registry = build_central_registry()

    selected = select_player_features(
        registry,
        include_quarantined=True,
    )

    return (
        selected.groupby([
            "source_engine",
            "feature_family",
            "source_table",
            "integration_status",
        ])
        .size()
        .rename("feature_count")
        .reset_index()
    )
