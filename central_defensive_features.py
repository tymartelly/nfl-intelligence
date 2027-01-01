"""Central defensive matchup research feature assembly."""

import json
import hashlib

import duckdb
import pandas as pd

from central_feature_registry import (
    DB_PATH,
    build_central_registry,
    get_research_candidates,
    DEFENSE_EXTRA_KEYS,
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

BASE_KEYS = [
    "season",
    "game_id",
    "defense_team",
]

POSITION_FAMILIES = (
    "position",
    "adjusted",
)

CATEGORY_FAMILIES = (
    "coverage",
    "front",
    "explosive",
    "situational",
)


def select_defensive_features(
    registry,
    *,
    families=None,
    feature_ids=None,
    include_categories=False,
):

    selected = get_research_candidates(
        registry
    )

    selected = selected.loc[
        selected["source_engine"].eq(
            "defense"
        )
    ].copy()

    allowed = ["research_candidate"]

    if include_categories:

        allowed.append(
            "requires_category_expansion"
        )

    selected = selected.loc[
        selected["integration_status"].isin(
            allowed
        )
    ]

    if families is not None:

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
                f"Unavailable defensive features: "
                f"{sorted(missing)[:10]}"
            )

        selected = selected.loc[
            selected["central_feature_id"].isin(
                feature_ids
            )
        ]

    return selected.reset_index(drop=True)


def category_suffix(columns, values):

    payload = json.dumps(
        dict(zip(columns, values)),
        sort_keys=True,
        default=str,
        ensure_ascii=True,
    )

    digest = hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()[:16]

    return digest, payload


def load_defensive_block(
    connection,
    table,
    selected,
    family,
):

    extra = list(
        DEFENSE_EXTRA_KEYS.get(
            family, ()
        )
    )

    source_keys = BASE_KEYS + extra

    columns = [
        f"d.{quote(key)}"
        for key in source_keys
    ]

    columns += [
        (
            f"d.{quote(row.source_feature_name)} "
            f"AS {quote(row.central_feature_id)}"
        )
        for row in selected.itertuples(
            index=False
        )
    ]

    join_keys = BASE_KEYS.copy()

    if family in POSITION_FAMILIES:

        join_keys.append(
            "model_position"
        )

    join_sql = " AND ".join(
        f"d.{quote(key)} = k.{quote(key)}"
        for key in join_keys
    )

    block = connection.execute(f"""
        SELECT {", ".join(columns)}
        FROM {quote(table)} d
        INNER JOIN (
            SELECT DISTINCT
                {", ".join(quote(k) for k in join_keys)}
            FROM central_defense_requested
        ) k
            ON {join_sql}
    """).fetchdf()

    validate_keys(
        block,
        source_keys,
        table,
    )

    return block


def expand_category_block(
    block,
    selected,
    family,
    max_columns,
):

    category_columns = list(
        DEFENSE_EXTRA_KEYS[family]
    )

    names = selected[
        "central_feature_id"
    ].tolist()

    categories = list(
        block.groupby(
            category_columns,
            dropna=False,
            sort=True,
        )
    )

    expected_columns = (
        len(categories) * len(names)
    )

    if expected_columns > max_columns:

        raise MemoryError(
            "Category expansion exceeds "
            "the remaining feature limit"
        )

    expanded_blocks = []

    expanded_registry = []

    for category, group in categories:

        if not isinstance(category, tuple):

            category = (category,)

        suffix, definition = category_suffix(
            category_columns,
            category,
        )

        renamed = {
            name: (
                f"{name}__category_{suffix}"
            )
            for name in names
        }

        part = group[
            BASE_KEYS + names
        ].rename(columns=renamed)

        validate_keys(
            part,
            BASE_KEYS,
            f"{family}/{definition}",
        )

        expanded_blocks.append(
            part.set_index(BASE_KEYS)
        )

        records = selected.copy()

        records["parent_feature_id"] = (
            records["central_feature_id"]
        )

        records["central_feature_id"] = (
            records["central_feature_id"]
            .map(renamed)
        )

        records["category_definition"] = (
            definition
        )

        records["category_expanded"] = True

        expanded_registry.append(records)

    if not expanded_blocks:

        empty = block[BASE_KEYS].copy()

        return empty, pd.DataFrame()

    expanded = pd.concat(
        expanded_blocks,
        axis=1,
        join="outer",
    ).reset_index()

    registry = pd.concat(
        expanded_registry,
        ignore_index=True,
    )

    if expanded.columns.duplicated().any():

        raise ValueError(
            "Expanded category collision"
        )

    return expanded, registry


def build_defensive_feature_matrix(
    season,
    *,
    positions=None,
    player_ids=None,
    game_ids=None,
    families=None,
    feature_ids=None,
    include_categories=False,
    registry=None,
    max_features=6000,
):

    if season is None:

        raise ValueError(
            "One season per request is required"
        )

    if registry is None:

        registry = build_central_registry()

    selected = select_defensive_features(
        registry,
        families=families,
        feature_ids=feature_ids,
        include_categories=include_categories,
    )

    spine = select_spine(
        season,
        positions=positions,
        player_ids=player_ids,
        game_ids=game_ids,
    )

    matrix = spine[KEYS].copy()

    matchup = spine[
        KEYS + [
            "opponent_team",
            "model_position",
        ]
    ].rename(columns={
        "opponent_team": "defense_team",
    })

    if not spine[
        "matchup_identity_valid"
    ].all():

        raise ValueError(
            "Invalid matchup identity"
        )

    requested = matchup[
        BASE_KEYS + ["model_position"]
    ].drop_duplicates()

    diagnostics = []

    output_registries = []

    cell_limit = (
        MAX_MATRIX_CELLS // max(len(spine), 1)
    )

    column_limit = min(
        max_features,
        cell_limit,
    )

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        connection.register(
            "central_defense_requested",
            requested,
        )

        try:

            for (family, table), features in (
                selected.groupby([
                    "feature_family",
                    "source_table",
                ], sort=True)
            ):

                block = load_defensive_block(
                    connection,
                    table,
                    features,
                    family,
                )

                source_records = len(block)

                remaining = (
                    column_limit
                    - (len(matrix.columns) - len(KEYS))
                )

                if family in CATEGORY_FAMILIES:

                    block, output_registry = (
                        expand_category_block(
                            block,
                            features,
                            family,
                            remaining,
                        )
                    )

                    if output_registry.empty:

                        diagnostics.append({
                            "family": family,
                            "source_table": table,
                            "source_records": source_records,
                            "candidate_definitions": len(features),
                            "output_features": 0,
                            "matched_player_games": 0,
                            "status": "no_category_records",
                        })

                        continue

                    join_keys = BASE_KEYS

                else:

                    output_registry = features.copy()

                    output_registry[
                        "parent_feature_id"
                    ] = output_registry[
                        "central_feature_id"
                    ]

                    output_registry[
                        "category_definition"
                    ] = pd.NA

                    output_registry[
                        "category_expanded"
                    ] = False

                    join_keys = BASE_KEYS.copy()

                    if family in POSITION_FAMILIES:

                        join_keys.append(
                            "model_position"
                        )

                names = output_registry[
                    "central_feature_id"
                ].tolist()

                if len(names) > remaining:

                    raise MemoryError(
                        "Defensive matrix exceeds "
                        "the feature or cell limit"
                    )

                validate_keys(
                    block,
                    join_keys,
                    table,
                )

                aligned = matchup.merge(
                    block,
                    on=join_keys,
                    how="left",
                    validate="many_to_one",
                    indicator="defense_source_join",
                )

                matched = int(
                    aligned["defense_source_join"]
                    .eq("both")
                    .sum()
                )

                if len(aligned) != len(spine):

                    raise ValueError(
                        "Defensive join changed "
                        "player-game row count"
                    )

                if set(names) & set(matrix.columns):

                    raise ValueError(
                        "Defensive feature collision"
                    )

                matrix = matrix.merge(
                    aligned[KEYS + names],
                    on=KEYS,
                    how="left",
                    validate="one_to_one",
                )

                output_registries.append(
                    output_registry
                )

                diagnostics.append({
                    "family": family,
                    "source_table": table,
                    "source_records": source_records,
                    "candidate_definitions": len(features),
                    "output_features": len(names),
                    "matched_player_games": matched,
                    "unmatched_player_games":
                        len(spine) - matched,
                    "status": "assembled",
                })

        finally:

            connection.unregister(
                "central_defense_requested"
            )

    if output_registries:

        output_registry = pd.concat(
            output_registries,
            ignore_index=True,
        )

    else:

        output_registry = selected.iloc[:0].copy()

    if output_registry[
        "central_feature_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate defensive feature identifiers"
        )

    validate_keys(
        matrix,
        KEYS,
        "central defensive matrix",
    )

    if len(matrix) != len(spine):

        raise ValueError(
            "Defensive matrix row count changed"
        )

    expected = set(KEYS) | set(
        output_registry["central_feature_id"]
    )

    if set(matrix.columns) != expected:

        raise ValueError(
            "Unexpected defensive matrix columns"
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
        "historical_defensive_matchup_research"
    )

    availability[
        "central_schema_version"
    ] = VERSION

    return {
        "context": spine,
        "features": matrix,
        "registry": output_registry,
        "availability": availability,
        "diagnostics": pd.DataFrame(
            diagnostics
        ),
    }
