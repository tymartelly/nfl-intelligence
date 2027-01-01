"""Standardized defensive research category catalog."""

import duckdb
import pandas as pd

from central_feature_registry import (
    DB_PATH,
    DEFENSE_EXTRA_KEYS,
    build_central_registry,
)

from central_defensive_features import (
    category_suffix,
    CATEGORY_FAMILIES,
)

from central_player_features import quote

VERSION = "1.0.0"


def build_central_category_catalog(
    registry=None,
):

    if registry is None:

        registry = build_central_registry()

    records = []

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        for family in CATEGORY_FAMILIES:

            selected = registry.loc[
                registry["source_engine"].eq(
                    "defense"
                )
                & registry["feature_family"].eq(
                    family
                )
                & registry["candidate_feature"]
            ]

            tables = (
                selected["source_table"]
                .drop_duplicates()
                .tolist()
            )

            if len(tables) != 1:

                raise ValueError(
                    f"Unexpected source tables: "
                    f"{family}/{tables}"
                )

            table = tables[0]

            keys = list(
                DEFENSE_EXTRA_KEYS[family]
            )

            columns = ", ".join(
                quote(key)
                for key in keys
            )

            categories = connection.execute(f"""
                SELECT
                    {columns},
                    MIN(season) AS first_season,
                    MAX(season) AS last_season,
                    COUNT(*) AS source_records
                FROM {quote(table)}
                GROUP BY {columns}
                ORDER BY {columns}
            """).fetchdf()

            if categories[keys].isna().any().any():

                raise ValueError(
                    f"Missing category identity: {family}"
                )

            for row in categories.to_dict(
                "records"
            ):

                values = [
                    row[key]
                    for key in keys
                ]

                suffix, definition = (
                    category_suffix(
                        keys,
                        values,
                    )
                )

                records.append({
                    "category_id":
                        f"{family}__{suffix}",
                    "feature_family": family,
                    "source_table": table,
                    "category_suffix": suffix,
                    "category_definition":
                        definition,
                    "first_observed_season":
                        row["first_season"],
                    "last_observed_season":
                        row["last_season"],
                    "source_records":
                        row["source_records"],
                    "base_feature_definitions":
                        len(selected),
                    "catalog_version": VERSION,
                    "research_only": True,
                    "publication_time_verified":
                        False,
                    "pregame_feature_eligible":
                        False,
                    "model_training_eligible":
                        False,
                })

    catalog = pd.DataFrame(records)

    if catalog["category_id"].duplicated().any():

        raise ValueError(
            "Category identifier collision"
        )

    return catalog


def summarize_category_catalog(catalog):

    return (
        catalog.groupby("feature_family")
        .agg(
            categories=(
                "category_id",
                "size",
            ),
            expanded_feature_columns=(
                "base_feature_definitions",
                "sum",
            ),
            first_season=(
                "first_observed_season",
                "min",
            ),
            last_season=(
                "last_observed_season",
                "max",
            ),
        )
        .reset_index()
    )
