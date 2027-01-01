"""Position-specific central feature quality audit."""

import pandas as pd

from central_feature_registry import (
    build_central_registry,
)

from central_player_features import (
    build_player_feature_matrix,
)

from central_defensive_features import (
    build_defensive_feature_matrix,
)

from central_environment_features import (
    build_environment_feature_matrix,
)

from central_feature_quality import (
    POSITIONS,
    build_feature_quality_report,
    summarize_quality,
)

VERSION = "1.0.0"


def build_position_quality_audit(
    season,
    position,
    *,
    include_quarantined=True,
    include_defensive_categories=True,
    registry=None,
):

    if position not in POSITIONS:

        raise ValueError(
            f"Unsupported position: {position}"
        )

    if registry is None:

        registry = build_central_registry()

    readers = [
        (
            "player",
            build_player_feature_matrix,
            {
                "engines": ["player"],
                "include_quarantined":
                    include_quarantined,
            },
        ),
        (
            "participation",
            build_player_feature_matrix,
            {
                "engines": ["participation"],
                "include_quarantined":
                    include_quarantined,
            },
        ),
        (
            "defense",
            build_defensive_feature_matrix,
            {
                "include_categories": False,
            },
        ),
        (
            "environment",
            build_environment_feature_matrix,
            {},
        ),
    ]

    if include_defensive_categories:

        for family in (
            "coverage",
            "front",
            "explosive",
            "situational",
        ):

            readers.append((
                f"defense_{family}",
                build_defensive_feature_matrix,
                {
                    "families": [family],
                    "include_categories": True,
                    "max_features": 20000,
                },
            ))

    profiles = []

    summaries = []

    duplicates = []

    diagnostics = []

    for name, reader, options in readers:

        print(
            f"Auditing {season} {position}: "
            f"{name}",
            flush=True,
        )

        dataset = reader(
            season,
            positions=[position],
            registry=registry,
            **options,
        )

        if dataset["registry"].empty:

            diagnostics.append({
                "season": season,
                "position": position,
                "audit_block": name,
                "records": len(
                    dataset["features"]
                ),
                "features": 0,
                "status":
                    "no_available_features",
            })

            continue

        report = build_feature_quality_report(
            dataset,
            position=position,
            calculate_duplicates=True,
            calculate_correlations=False,
        )

        profile = report["profiles"].copy()

        profile["audit_season"] = season

        profile["audit_block"] = name

        profiles.append(profile)

        summary = summarize_quality(
            report
        )

        summary["season"] = season

        summary["position"] = position

        summary["audit_block"] = name

        summaries.append(summary)

        if not report["duplicates"].empty:

            duplicate = report[
                "duplicates"
            ].copy()

            duplicate["season"] = season

            duplicate["position"] = position

            duplicate["audit_block"] = name

            duplicates.append(duplicate)

        diagnostics.append({
            "season": season,
            "position": position,
            "audit_block": name,
            "records": report["records"],
            "features": len(profile),
            "status": "audited",
        })

        del dataset, report

    combined = pd.concat(
        profiles,
        ignore_index=True,
    )

    if combined[
        "central_feature_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate feature identifiers "
            "across audit blocks"
        )

    return {
        "profiles": combined,
        "summary": pd.concat(
            summaries,
            ignore_index=True,
        ),
        "duplicates": (
            pd.concat(
                duplicates,
                ignore_index=True,
            )
            if duplicates
            else pd.DataFrame()
        ),
        "diagnostics": pd.DataFrame(
            diagnostics
        ),
        "features_removed": 0,
        "research_only": True,
        "audit_version": VERSION,
    }
