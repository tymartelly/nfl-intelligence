"""Historical game completion evidence inventory."""

import duckdb
import pandas as pd

from central_feature_registry import DB_PATH

VERSION = "1.0.0"

COMPLETION_COLUMN_NAMES = {
    "game_end",
    "game_end_time",
    "game_end_timestamp",
    "game_end_utc",
    "game_end_time_utc",
    "game_end_timestamp_utc",
    "game_completed_at",
    "game_completed_at_utc",
    "game_completion_timestamp",
    "game_completion_utc",
    "completed_at",
    "completed_at_utc",
    "end_time",
    "end_timestamp",
    "final_timestamp",
    "finalized_at",
}

SOURCE_TABLES = (
    "schedules",
    "prediction_pbp_archive",
    "prediction_pbp_supplement",
    "central_feature_context",
    "defense_feature_context",
    "environment_feature_context",
)


def discover_completion_fields(
    database_path=DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as con:

        schema = con.execute("""
            SELECT
                table_name,
                column_name,
                data_type
            FROM information_schema.columns
            WHERE table_schema = 'main'
            ORDER BY table_name, column_name
        """).fetchdf()

    names = schema["column_name"].str.lower()

    candidates = (
        names.isin(COMPLETION_COLUMN_NAMES)
        | names.str.contains(
            r"game.*(?:end|complet|finaliz)",
            regex=True,
        )
        | names.str.contains(
            r"(?:complet|finaliz).*(?:time|date|utc|at)",
            regex=True,
        )
    )

    result = schema.loc[
        candidates
        & schema["table_name"].isin(SOURCE_TABLES)
    ].copy()

    result["semantic_verification_required"] = True
    result["completion_timestamp_verified"] = False
    result["research_only"] = True

    return result.reset_index(drop=True)


def build_game_completion_inventory(
    database_path=DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as con:

        games = con.execute("""
            SELECT
                season,
                game_id,
                week,
                game_type,
                gameday,
                gametime,
                home_team,
                away_team,
                home_score,
                away_score
            FROM schedules
            WHERE season BETWEEN 2016 AND 2026
            ORDER BY season, gameday, gametime
        """).fetchdf()

    if games["game_id"].isna().any():

        raise ValueError(
            "Missing game identifiers"
        )

    if games["game_id"].duplicated().any():

        raise ValueError(
            "Duplicate game identifiers"
        )

    games["final_score_recorded"] = (
        games["home_score"].notna()
        & games["away_score"].notna()
    )

    games["partial_score_recorded"] = (
        games["home_score"].notna()
        ^ games["away_score"].notna()
    )

    games["completion_status"] = (
        "no_final_score_recorded"
    )

    games.loc[
        games["partial_score_recorded"],
        "completion_status",
    ] = "partial_score_recorded"

    games.loc[
        games["final_score_recorded"],
        "completion_status",
    ] = "final_score_recorded_time_unverified"

    games["source_completion_utc"] = pd.Series(
        pd.NaT,
        index=games.index,
        dtype="datetime64[ns, UTC]",
    )

    games["completion_evidence_id"] = pd.NA

    games["completion_timestamp_verified"] = False

    games["completion_evidence_source"] = (
        "local_schedule_score_inventory"
    )

    games["research_only"] = True
    games["pregame_feature_eligible"] = False
    games["model_training_eligible"] = False
    games["completion_registry_version"] = VERSION

    return games


def summarize_game_completion(inventory):

    return (
        inventory.groupby("season")
        .agg(
            scheduled_games=("game_id", "size"),
            final_scores_recorded=(
                "final_score_recorded", "sum"
            ),
            partial_scores_recorded=(
                "partial_score_recorded", "sum"
            ),
            verified_completion_times=(
                "completion_timestamp_verified",
                "sum",
            ),
        )
        .reset_index()
    )


def get_verified_completion_records(
    database_path=DB_PATH,
):

    inventory = build_game_completion_inventory(
        database_path
    )

    return inventory.loc[
        inventory["completion_timestamp_verified"]
    ].copy()


if __name__ == "__main__":

    print("HISTORICAL GAME COMPLETION EVIDENCE")

    fields = discover_completion_fields()

    print("\nPOTENTIAL COMPLETION TIMESTAMP FIELDS")

    if fields.empty:

        print(
            "No recognized completion timestamp "
            "fields discovered in selected sources."
        )

    else:

        print(fields.to_string(index=False))

    inventory = build_game_completion_inventory()

    print("\nSEASON COVERAGE")

    print(
        summarize_game_completion(
            inventory
        ).to_string(index=False)
    )

    assert len(inventory) > 0

    assert not inventory[
        "completion_timestamp_verified"
    ].any()

    assert inventory[
        "source_completion_utc"
    ].isna().all()

    assert not inventory[
        "model_training_eligible"
    ].any()

    print("\nTotal scheduled games:", len(inventory))

    print(
        "Final scores recorded:",
        int(inventory["final_score_recorded"].sum()),
    )

    print(
        "Potential completion timestamp fields:",
        len(fields),
    )

    print(
        "Verified completion timestamps:",
        int(
            inventory[
                "completion_timestamp_verified"
            ].sum()
        ),
    )

    print("\nSTEP 9B.4: PASS")
    print("Network requests: 0")
    print("Permanent database writes: 0")
    print("Features newly approved: 0")
    print("Models trained: 0")
    print("NFL predictions generated: 0")
