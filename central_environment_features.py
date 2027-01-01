"""Central game environment research feature assembly."""

import duckdb
import pandas as pd

from central_feature_registry import (
    DB_PATH,
    build_central_registry,
    get_research_candidates,
)

from central_player_features import (
    quote,
    select_spine,
    MAX_MATRIX_CELLS,
)

from central_matchup_spine import (
    KEYS,
    validate_keys,
)

VERSION = "1.0.0"

ENVIRONMENT_KEYS = [
    "season",
    "game_id",
    "offense_team",
]


def select_environment_features(
    registry,
    *,
    families=None,
    feature_ids=None,
):

    selected = get_research_candidates(
        registry
    )

    selected = selected.loc[
        selected["source_engine"].eq(
            "environment"
        )
        & selected["integration_status"].eq(
            "research_candidate"
        )
    ].copy()

    if families is not None:

        invalid = (
            set(families)
            - set(selected["feature_family"])
        )

        if invalid:

            raise ValueError(
                f"Unknown environment families: {invalid}"
            )

        selected = selected.loc[
            selected["feature_family"].isin(
                families
            )
        ]

    if feature_ids is not None:

        missing = (
            set(feature_ids)
            - set(selected["central_feature_id"])
        )

        if missing:

            raise ValueError(
                f"Unavailable features: {sorted(missing)[:10]}"
            )

        selected = selected.loc[
            selected["central_feature_id"].isin(
                feature_ids
            )
        ]

    return selected.reset_index(drop=True)


def load_environment_block(
    connection,
    table,
    selected,
):

    columns = [
        f"e.{quote(key)}"
        for key in ENVIRONMENT_KEYS
    ]

    columns += [
        (
            f"e.{quote(row.source_feature_name)} "
            f"AS {quote(row.central_feature_id)}"
        )
        for row in selected.itertuples(
            index=False
        )
    ]

    join_sql = " AND ".join(
        f"e.{quote(key)} = k.{quote(key)}"
        for key in ENVIRONMENT_KEYS
    )

    block = connection.execute(f"""
        SELECT {", ".join(columns)}
        FROM {quote(table)} e
        INNER JOIN central_environment_requested k
            ON {join_sql}
    """).fetchdf()

    validate_keys(
        block,
        ENVIRONMENT_KEYS,
        table,
    )

    return block


def build_environment_feature_matrix(
    season,
    *,
    positions=None,
    player_ids=None,
    game_ids=None,
    families=None,
    feature_ids=None,
    registry=None,
):

    if season is None:

        raise ValueError(
            "One season per request is required"
        )

    if registry is None:

        registry = build_central_registry()

    selected = select_environment_features(
        registry,
        families=families,
        feature_ids=feature_ids,
    )

    spine = select_spine(
        season,
        positions=positions,
        player_ids=player_ids,
        game_ids=game_ids,
    )

    if not spine[
        "matchup_identity_valid"
    ].all():

        raise ValueError(
            "Invalid matchup identity"
        )

    if len(spine) * len(selected) > MAX_MATRIX_CELLS:

        raise MemoryError(
            "Environment matrix exceeds cell limit"
        )

    matchup = spine[KEYS].copy()

    matchup["offense_team"] = (
        matchup["team_normalized"]
    )

    requested = matchup[
        ENVIRONMENT_KEYS
    ].drop_duplicates()

    matrix = spine[KEYS].copy()

    diagnostics = []

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        connection.register(
            "central_environment_requested",
            requested,
        )

        try:

            for (family, table), features in (
                selected.groupby([
                    "feature_family",
                    "source_table",
                ], sort=True)
            ):

                block = load_environment_block(
                    connection,
                    table,
                    features,
                )

                names = features[
                    "central_feature_id"
                ].tolist()

                aligned = matchup.merge(
                    block,
                    on=ENVIRONMENT_KEYS,
                    how="left",
                    validate="many_to_one",
                    indicator="environment_join",
                )

                matched = int(
                    aligned["environment_join"]
                    .eq("both")
                    .sum()
                )

                if len(aligned) != len(spine):

                    raise ValueError(
                        "Environment join changed row count"
                    )

                if set(names) & set(matrix.columns):

                    raise ValueError(
                        "Environment feature collision"
                    )

                matrix = matrix.merge(
                    aligned[KEYS + names],
                    on=KEYS,
                    how="left",
                    validate="one_to_one",
                )

                diagnostics.append({
                    "family": family,
                    "source_table": table,
                    "source_records": len(block),
                    "feature_count": len(names),
                    "matched_player_games": matched,
                    "unmatched_player_games":
                        len(spine) - matched,
                })

        finally:

            connection.unregister(
                "central_environment_requested"
            )

    validate_keys(
        matrix,
        KEYS,
        "central environment matrix",
    )

    if len(matrix) != len(spine):

        raise ValueError(
            "Environment matrix row count changed"
        )

    expected = set(KEYS) | set(
        selected["central_feature_id"]
    )

    if set(matrix.columns) != expected:

        raise ValueError(
            "Unexpected environment matrix columns"
        )

    availability = spine[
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
        "historical_environment_research"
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
