"""Unified NBA statistical schema."""

from nba.storage.schema import (
    create_schema,
    FOUNDATION_TABLES,
)

from nba.storage.statistical_schema import (
    create_statistical_schema,
    STATISTICAL_TABLES,
)

from nba.storage.extended_schema import (
    create_extended_schema,
    EXTENDED_TABLES,
)

from nba.storage.context_schema import (
    create_context_schema,
    CONTEXT_TABLES,
)

from nba.storage.outcomes import create_outcome_view

ALL_STATISTICAL_TABLES = (
    FOUNDATION_TABLES
    | STATISTICAL_TABLES
    | EXTENDED_TABLES
    | CONTEXT_TABLES
)


def initialize_statistical_schema(connection):
    create_schema(connection)
    create_statistical_schema(connection)
    create_extended_schema(connection)
    create_context_schema(connection)
    create_outcome_view(connection)
