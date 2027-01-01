"""Isolated historical player statistical outcomes."""

import duckdb
import pandas as pd

from central_feature_registry import DB_PATH

from central_player_features import quote

from central_matchup_spine import (
    KEYS,
    validate_keys,
)

VERSION = "1.0.0"

OUTCOME_TABLE = "player_historical_actuals"

POSITION_OUTCOMES = {
    "QB": (
        "passing_yards",
        "passing_tds",
        "passing_interceptions",
        "rushing_yards",
        "rushing_tds",
    ),
    "RB": (
        "rushing_yards",
        "rushing_tds",
        "receiving_yards",
        "receiving_tds",
        "receptions",
        "scrimmage_yards",
        "scrimmage_tds",
    ),
    "WR": (
        "receiving_yards",
        "receiving_tds",
        "receptions",
        "rushing_yards",
        "rushing_tds",
        "scrimmage_yards",
        "scrimmage_tds",
    ),
    "TE": (
        "receiving_yards",
        "receiving_tds",
        "receptions",
        "rushing_yards",
        "rushing_tds",
        "scrimmage_yards",
        "scrimmage_tds",
    ),
}

ALL_OUTCOMES = tuple(sorted({
    outcome
    for outcomes in POSITION_OUTCOMES.values()
    for outcome in outcomes
}))


def get_position_outcomes(position):

    if position not in POSITION_OUTCOMES:

        raise ValueError(
            f"Unsupported position: {position}"
        )

    return list(
        POSITION_OUTCOMES[position]
    )


def load_historical_outcomes(
    context,
    position,
):

    validate_keys(
        context,
        KEYS,
        "outcome request context",
    )

    if not context[
        "model_position"
    ].eq(position).all():

        raise ValueError(
            "Outcome request contains mixed positions"
        )

    names = get_position_outcomes(
        position
    )

    requested = context[KEYS].copy()

    columns = [
        f"a.{quote(column)}"
        for column in KEYS + names
    ]

    join_sql = " AND ".join(
        f"a.{quote(key)} = k.{quote(key)}"
        for key in KEYS
    )

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
    ) as connection:

        connection.register(
            "central_outcome_requested",
            requested,
        )

        try:

            actuals = connection.execute(f"""
                SELECT {", ".join(columns)}
                FROM {quote(OUTCOME_TABLE)} a
                INNER JOIN central_outcome_requested k
                    ON {join_sql}
            """).fetchdf()

        finally:

            connection.unregister(
                "central_outcome_requested"
            )

    validate_keys(
        actuals,
        KEYS,
        "historical outcomes",
    )

    outcomes = requested.merge(
        actuals,
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator="outcome_join",
    )

    availability = outcomes[KEYS].copy()

    availability["outcome_record_matched"] = (
        outcomes["outcome_join"].eq("both")
    )

    for name in names:

        availability[
            f"{name}_observed"
        ] = outcomes[name].notna()

    availability["outcome_source"] = (
        OUTCOME_TABLE
    )

    availability["outcome_data_type"] = (
        "historical_full_game_actual"
    )

    availability["research_only"] = True

    availability[
        "pregame_feature_eligible"
    ] = False

    availability[
        "model_training_eligible"
    ] = False

    outcomes = outcomes[
        KEYS + names
    ].copy()

    if len(outcomes) != len(context):

        raise ValueError(
            "Outcome alignment changed row count"
        )

    return {
        "outcomes": outcomes,
        "availability": availability,
        "outcome_names": names,
    }


def summarize_outcome_coverage(result):

    outcomes = result["outcomes"]

    records = []

    for name in result["outcome_names"]:

        series = outcomes[name]

        observed = int(
            series.notna().sum()
        )

        records.append({
            "outcome": name,
            "records": len(series),
            "observed": observed,
            "missing":
                len(series) - observed,
            "zero_values":
                int(series.eq(0).sum()),
            "coverage_pct":
                observed / len(series) * 100
                if len(series)
                else 0.0,
        })

    return pd.DataFrame(records)
