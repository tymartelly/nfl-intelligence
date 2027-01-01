"""Unified temporal feature eligibility classifications."""

import duckdb
import pandas as pd

from central_feature_registry import DB_PATH

VERSION = "1.0.0"

CLASSIFICATIONS = (
    "excluded_non_candidate",
    "forbidden_source",
    "unresolved_source",
    "temporal_quarantine",
    "lineage_restricted",
    "completion_restricted",
    "publication_restricted",
    "schedule_restricted",
    "approval_pending",
    "approved",
)


def is_verified(value):

    return bool(
        pd.notna(value) and value == True
    )


def classify_feature(row):

    blockers = []

    if not is_verified(
        row.get("candidate_feature")
    ):
        return (
            "excluded_non_candidate",
            ["not_candidate_feature"],
        )

    if is_verified(
        row.get("forbidden_direct_source")
    ):

        blockers.append(
            "forbidden_direct_source"
        )

    if not is_verified(
        row.get("physical_column_resolved")
    ):

        blockers.append(
            "physical_source_unresolved"
        )

    missing_keys = row.get(
        "missing_source_join_keys"
    )

    if pd.notna(missing_keys):

        if str(missing_keys).strip() not in (
            "", "[]", "()", "None"
        ):

            blockers.append(
                "source_join_keys_missing"
            )

    if not is_verified(
        row.get("current_game_excluded")
    ):

        blockers.append(
            "current_game_exclusion_unverified"
        )

    if not is_verified(
        row.get("lineage_verified")
    ):

        blockers.append(
            "observation_lineage_unverified"
        )

    if not is_verified(
        row.get("source_completion_verified")
    ):

        blockers.append(
            "source_completion_unverified"
        )

    if not is_verified(
        row.get("source_publication_verified")
    ):

        blockers.append(
            "source_publication_unverified"
        )

    # Historical schedule evidence has not
    # been independently authenticated.

    blockers.append(
        "schedule_publication_unverified"
    )

    priority = (
        (
            "forbidden_direct_source",
            "forbidden_source",
        ),
        (
            "physical_source_unresolved",
            "unresolved_source",
        ),
        (
            "source_join_keys_missing",
            "unresolved_source",
        ),
        (
            "current_game_exclusion_unverified",
            "temporal_quarantine",
        ),
        (
            "observation_lineage_unverified",
            "lineage_restricted",
        ),
        (
            "source_completion_unverified",
            "completion_restricted",
        ),
        (
            "source_publication_unverified",
            "publication_restricted",
        ),
        (
            "schedule_publication_unverified",
            "schedule_restricted",
        ),
    )

    classification = "approval_pending"

    for blocker, status in priority:

        if blocker in blockers:

            classification = status
            break

    return classification, blockers


def build_feature_eligibility_catalog(
    database_path=DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as con:

        registry = con.execute("""
            SELECT
                central_feature_id,
                source_engine,
                feature_family,
                source_feature_name,
                source_table,
                candidate_feature,
                physical_column_resolved,
                missing_source_join_keys,
                current_game_excluded
            FROM central_feature_registry
        """).fetchdf()

        temporal = con.execute("""
            SELECT
                central_feature_id,
                forbidden_direct_source,
                lineage_verified,
                source_completion_verified,
                source_publication_verified
            FROM central_temporal_catalog
        """).fetchdf()

    catalog = registry.merge(
        temporal,
        on="central_feature_id",
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    if not catalog["_merge"].eq("both").all():

        raise ValueError(
            "Incomplete temporal catalog alignment"
        )

    catalog = catalog.drop(columns="_merge")

    assessments = [
        classify_feature(row)
        for row in catalog.to_dict("records")
    ]

    catalog["eligibility_classification"] = [
        item[0] for item in assessments
    ]

    catalog["eligibility_blockers"] = [
        "; ".join(item[1])
        for item in assessments
    ]

    catalog["blocker_count"] = [
        len(item[1])
        for item in assessments
    ]

    catalog["research_only"] = True
    catalog["pregame_feature_eligible"] = False
    catalog["model_training_eligible"] = False
    catalog["prediction_authorized"] = False

    catalog["eligibility_version"] = VERSION

    return catalog


def summarize_eligibility(catalog):

    return (
        catalog.groupby(
            [
                "source_engine",
                "eligibility_classification",
            ],
            dropna=False,
        )
        .size()
        .reset_index(name="features")
        .sort_values(
            ["source_engine", "features"],
            ascending=[True, False],
        )
    )


def summarize_blockers(catalog):

    candidates = catalog.loc[
        catalog["candidate_feature"].eq(True)
    ]

    blockers = (
        candidates["eligibility_blockers"]
        .str.split("; ")
        .explode()
    )

    return (
        blockers.loc[blockers.ne("")]
        .value_counts()
        .rename_axis("blocker")
        .reset_index(name="affected_features")
    )


def get_approved_feature_ids(
    database_path=DB_PATH,
):

    catalog = build_feature_eligibility_catalog(
        database_path
    )

    return catalog.loc[
        catalog["model_training_eligible"],
        "central_feature_id",
    ].tolist()


if __name__ == "__main__":

    catalog = build_feature_eligibility_catalog()

    print("UNIFIED FEATURE ELIGIBILITY")

    print("\nCLASSIFICATIONS BY SOURCE ENGINE")

    print(
        summarize_eligibility(
            catalog
        ).to_string(index=False)
    )

    print("\nELIGIBILITY BLOCKERS")

    print(
        summarize_blockers(
            catalog
        ).to_string(index=False)
    )

    assert len(catalog) == 7296

    assert int(
        catalog["candidate_feature"].sum()
    ) == 6836

    assert not catalog[
        "central_feature_id"
    ].duplicated().any()

    assert set(
        catalog["eligibility_classification"]
    ).issubset(CLASSIFICATIONS)

    assert not catalog[
        "model_training_eligible"
    ].any()

    assert not catalog[
        "pregame_feature_eligible"
    ].any()

    assert not catalog[
        "prediction_authorized"
    ].any()

    assert catalog.loc[
        catalog["candidate_feature"],
        "blocker_count",
    ].gt(0).all()

    print("\nRegistry definitions:", len(catalog))

    print(
        "Candidate features:",
        int(catalog["candidate_feature"].sum()),
    )

    print(
        "Excluded non-candidates:",
        int((~catalog["candidate_feature"]).sum()),
    )

    print("Approved training features: 0")
    print("Eligibility alignment: PASS")
    print("Restriction preservation: PASS")

    print("\nSTEP 9B.6: PASS")
    print("Network requests: 0")
    print("Permanent database writes: 0")
    print("Features newly approved: 0")
    print("Models trained: 0")
    print("NFL predictions generated: 0")
