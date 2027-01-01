"""Historical source publication evidence inventory."""

import duckdb
import pandas as pd

from central_feature_registry import DB_PATH

VERSION = "1.0.0"

SOURCE_ENGINES = (
    "player",
    "participation",
    "defense",
    "environment",
)

PUBLICATION_TERMS = (
    "publication",
    "published",
    "released",
    "available_at",
    "date_modified",
    "last_modified",
    "updated_at",
    "retrieved",
    "downloaded",
    "captured_at",
    "created_at",
    "issued_at",
    "run_time",
)


def classify_timestamp_field(column_name):

    name = str(column_name).lower()

    if any(term in name for term in (
        "verified",
        "eligible",
        "status",
        "reason",
        "evidence_id",
    )):
        return "metadata_indicator"

    if any(term in name for term in (
        "retrieved",
        "downloaded",
        "captured_at",
    )):
        return "archive_retrieval_timestamp"

    if any(term in name for term in (
        "date_modified",
        "last_modified",
        "updated_at",
    )):
        return "modification_timestamp"

    if any(term in name for term in (
        "issued_at",
        "run_time",
    )):
        return "source_issue_timestamp"

    if any(term in name for term in (
        "publication",
        "published",
        "released",
        "available_at",
    )):
        return "potential_publication_timestamp"

    if "created_at" in name:
        return "creation_timestamp"

    return "unknown_timestamp_semantics"


def discover_publication_fields(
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

    matches = schema["column_name"].apply(
        lambda name: any(
            term in str(name).lower()
            for term in PUBLICATION_TERMS
        )
    )

    fields = schema.loc[matches].copy()

    fields["evidence_classification"] = (
        fields["column_name"].apply(
            classify_timestamp_field
        )
    )

    fields["historical_publication_verified"] = False

    fields["semantic_review_required"] = True

    fields["research_only"] = True

    return fields.reset_index(drop=True)


def build_source_publication_inventory(
    database_path=DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as con:

        registry = con.execute("""
            SELECT
                source_engine,
                feature_family,
                source_table,
                COUNT(*) AS candidate_features
            FROM central_feature_registry
            WHERE candidate_feature
            GROUP BY
                source_engine,
                feature_family,
                source_table
            ORDER BY
                source_engine,
                feature_family,
                source_table
        """).fetchdf()

    fields = discover_publication_fields(
        database_path
    )

    records = []

    for row in registry.itertuples(index=False):

        matched = fields.loc[
            fields["table_name"].eq(
                row.source_table
            )
        ]

        publication_fields = matched.loc[
            matched[
                "evidence_classification"
            ].eq(
                "potential_publication_timestamp"
            )
        ]

        retrieval_fields = matched.loc[
            matched[
                "evidence_classification"
            ].eq(
                "archive_retrieval_timestamp"
            )
        ]

        records.append({
            "source_engine": row.source_engine,
            "feature_family": row.feature_family,
            "source_table": row.source_table,
            "candidate_features": int(
                row.candidate_features
            ),
            "potential_publication_fields": (
                len(publication_fields)
            ),
            "archive_retrieval_fields": (
                len(retrieval_fields)
            ),
            "publication_field_names": ", ".join(
                publication_fields[
                    "column_name"
                ].tolist()
            ),
            "publication_status": (
                "semantic_verification_required"
                if len(publication_fields)
                else "publication_evidence_unavailable"
            ),
            "historical_publication_verified": False,
            "observation_lineage_verified": False,
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
            "publication_registry_version": VERSION,
        })

    return pd.DataFrame(records)


def summarize_publication_inventory(inventory):

    return (
        inventory.groupby("source_engine")
        .agg(
            source_groups=(
                "source_table", "size"
            ),
            candidate_features=(
                "candidate_features", "sum"
            ),
            potential_publication_fields=(
                "potential_publication_fields", "sum"
            ),
            verified_source_groups=(
                "historical_publication_verified",
                "sum",
            ),
        )
        .reset_index()
    )


def get_verified_publication_sources(
    database_path=DB_PATH,
):

    inventory = build_source_publication_inventory(
        database_path
    )

    return inventory.loc[
        inventory[
            "historical_publication_verified"
        ]
    ].copy()


if __name__ == "__main__":

    print("HISTORICAL PUBLICATION EVIDENCE")

    fields = discover_publication_fields()

    print("\nTIMESTAMP EVIDENCE CLASSIFICATIONS")

    print(
        fields.groupby(
            "evidence_classification"
        ).size().to_string()
    )

    inventory = build_source_publication_inventory()

    print("\nSOURCE ENGINE COVERAGE")

    print(
        summarize_publication_inventory(
            inventory
        ).to_string(index=False)
    )

    assert set(
        inventory["source_engine"]
    ) == set(SOURCE_ENGINES)

    assert int(
        inventory["candidate_features"].sum()
    ) == 6836

    assert not inventory[
        "historical_publication_verified"
    ].any()

    assert not inventory[
        "model_training_eligible"
    ].any()

    assert get_verified_publication_sources().empty

    print("\nCandidate features:", int(
        inventory["candidate_features"].sum()
    ))

    print("Source groups:", len(inventory))
    print("Timestamp fields discovered:", len(fields))
    print("Verified publication source groups: 0")
    print("Approved training features: 0")

    print("\nSTEP 9B.5: PASS")
    print("Network requests: 0")
    print("Permanent database writes: 0")
    print("Features newly approved: 0")
    print("Models trained: 0")
    print("NFL predictions generated: 0")
