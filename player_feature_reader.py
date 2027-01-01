
from pathlib import Path

import duckdb

from player_feature_storage_config import (
    DEFAULT_DB_PATH,
    FEATURE_FAMILY_TABLES,
    SUPPORTING_TABLES,
    STORAGE_KEYS,
)


READER_SCHEMA_VERSION = "1.0.0"

SUPPORTED_POSITIONS = (
    "QB",
    "RB",
    "WR",
    "TE",
)


def quote_identifier(value):

    return '"' + value.replace('"', '""') + '"'


def load_feature_catalog(
    database_path=DEFAULT_DB_PATH,
):

    connection = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        registry = quote_identifier(
            SUPPORTING_TABLES["feature_registry"]
        )

        return connection.execute(f"""
            SELECT *
            FROM {registry}
            WHERE candidate_feature = TRUE
            ORDER BY feature_family, column_name
        """).fetchdf()

    finally:
        connection.close()


def load_player_features(
    feature_names,
    *,
    seasons=None,
    positions=None,
    player_ids=None,
    game_ids=None,
    database_path=DEFAULT_DB_PATH,
    max_rows=100000,
):

    """
    Retrieve explicitly selected historical research
    features from the local player feature store.

    This reader does not authorize model training
    or pregame feature use.
    """

    database_path = Path(database_path)

    if not database_path.is_file():
        raise FileNotFoundError(database_path)

    if isinstance(feature_names, str):
        raise TypeError(
            "feature_names must be a sequence"
        )

    feature_names = list(feature_names)

    if not feature_names:
        raise ValueError(
            "At least one feature is required"
        )

    if len(feature_names) != len(set(feature_names)):
        raise ValueError(
            "Duplicate feature names requested"
        )

    max_rows = int(max_rows)

    if max_rows < 1:
        raise ValueError(
            "max_rows must be positive"
        )

    connection = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:

        registry_table = quote_identifier(
            SUPPORTING_TABLES["feature_registry"]
        )

        registry = connection.execute(f"""
            SELECT
                column_name,
                feature_family
            FROM {registry_table}
            WHERE candidate_feature = TRUE
        """).fetchall()

        feature_map = dict(registry)

        unknown = [
            name
            for name in feature_names
            if name not in feature_map
        ]

        if unknown:
            raise ValueError(
                f"Unknown or excluded features: {unknown}"
            )

        selected_families = {}

        for name in feature_names:

            family = feature_map[name]

            if family not in FEATURE_FAMILY_TABLES:
                raise ValueError(
                    f"Unsupported feature family: {family}"
                )

            selected_families.setdefault(
                family,
                [],
            ).append(name)

        context_table = quote_identifier(
            SUPPORTING_TABLES["player_context"]
        )

        availability_table = quote_identifier(
            SUPPORTING_TABLES["availability"]
        )

        select_columns = [
            f"c.{quote_identifier(key)}"
            for key in STORAGE_KEYS
        ]

        select_columns.extend([
            "c.player_display_name",
            "c.model_position",
            "c.opponent_team",
            "c.week",
            "c.season_type",
            "c.game_order_timestamp",
            "a.availability_status",
            "a.pregame_feature_eligible",
            "a.model_training_eligible",
        ])

        def join_condition(alias):

            return " AND ".join(
                f"c.{quote_identifier(key)} = "
                f"{alias}.{quote_identifier(key)}"
                for key in STORAGE_KEYS
            )

        joins = [
            f"LEFT JOIN {availability_table} a "
            f"ON {join_condition('a')}"
        ]

        feature_aliases = {}

        for index, family in enumerate(
            selected_families
        ):

            alias = f"f{index}"

            table = quote_identifier(
                FEATURE_FAMILY_TABLES[family]
            )

            joins.append(
                f"LEFT JOIN {table} {alias} "
                f"ON {join_condition(alias)}"
            )

            for name in selected_families[family]:
                feature_aliases[name] = alias

            select_columns.append(
                f"{alias}.season IS NOT NULL "
                f"AS _family_present_{index}"
            )

        for name in feature_names:

            alias = feature_aliases[name]

            select_columns.append(
                f"{alias}.{quote_identifier(name)}"
            )

        conditions = []
        parameters = []

        def add_filter(column, values):

            if values is None:
                return

            if isinstance(values, str):
                raise TypeError(
                    f"{column} requires a sequence"
                )

            values = list(values)

            if not values:
                raise ValueError(
                    f"Empty filter: {column}"
                )

            placeholders = ", ".join(
                "?" for _ in values
            )

            conditions.append(
                f"{column} IN ({placeholders})"
            )

            parameters.extend(values)

        if seasons is not None:
            seasons = [
                int(season)
                for season in seasons
            ]

        if positions is not None:

            positions = [
                str(position).upper()
                for position in positions
            ]

            if not set(positions).issubset(
                SUPPORTED_POSITIONS
            ):
                raise ValueError(
                    "Unsupported model position"
                )

        add_filter("c.season", seasons)
        add_filter("c.model_position", positions)
        add_filter("c.player_id", player_ids)
        add_filter("c.game_id", game_ids)

        where_sql = (
            "WHERE " + " AND ".join(conditions)
            if conditions
            else ""
        )

        select_sql = ", ".join(select_columns)
        join_sql = "\n".join(joins)

        query = f"""
            SELECT {select_sql}
            FROM {context_table} c
            {join_sql}
            {where_sql}
            ORDER BY
                c.season,
                c.game_order_timestamp,
                c.player_id,
                c.game_id,
                c.team_normalized
            LIMIT ?
        """

        frame = connection.execute(
            query,
            parameters + [max_rows + 1],
        ).fetchdf()

        if len(frame) > max_rows:
            raise ValueError(
                "Requested dataset exceeds max_rows. "
                "Apply narrower filters."
            )

        if frame.duplicated(
            list(STORAGE_KEYS)
        ).any():
            raise ValueError(
                "Duplicate player feature records"
            )

        presence_columns = [
            column
            for column in frame.columns
            if column.startswith("_family_present_")
        ]

        for column in presence_columns:

            if not frame[column].fillna(False).all():
                raise ValueError(
                    f"Missing feature partition: {column}"
                )

        frame = frame.drop(
            columns=presence_columns
        )

        if not frame[
            "availability_status"
        ].eq("historical_research_only").all():
            raise ValueError(
                "Unexpected availability status"
            )

        for column in (
            "pregame_feature_eligible",
            "model_training_eligible",
        ):

            if not frame[column].eq(False).fillna(
                False
            ).all():
                raise ValueError(
                    f"Unexpected eligibility: {column}"
                )

        diagnostics = {
            "records": len(frame),
            "requested_features": len(feature_names),
            "feature_families_loaded": list(
                selected_families
            ),
            "feature_tables_loaded": len(
                selected_families
            ),
            "memory_mib": round(
                frame.memory_usage(
                    deep=True
                ).sum() / 1024**2,
                2,
            ),
            "reader_schema_version":
                READER_SCHEMA_VERSION,
            "storage_mode":
                "historical_research_only",
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        }

        return frame, diagnostics

    finally:
        connection.close()
