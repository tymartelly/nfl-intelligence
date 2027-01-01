from dataset_registry import (
    ADVANCED_METRIC_DEFINITIONS,
    build_advanced_metric_availability,
)
from ngs_stats import NGS_STAT_COLUMNS


def test_advanced_metric_matrix_reports_verified_ngs_and_unavailable_sources():
    matrix = build_advanced_metric_availability([
        {
            "dataset_name": "nextgen_stats_passing",
            "original_provider": "NFL Next Gen Stats via nflverse",
            "available_seasons": "2016 onward; retrieved seasons: 2026",
            "retrieval_timestamp": "2026-12-14T16:51:34+00:00",
            "workflow_status": "nflverse archive workflow: success",
            "availability_classification": "STALE",
        },
        {
            "dataset_name": "play_by_play",
            "original_provider": "NFL play-by-play via nflverse",
            "available_seasons": "1999 onward; retrieved seasons: 2026",
            "retrieval_timestamp": "2026-12-14T16:03:30+00:00",
            "workflow_status": "success",
            "availability_classification": "CONFIRMED",
        },
        {
            "dataset_name": "pfr_advanced_stats",
            "original_provider": "Pro Football Reference via nflverse",
            "available_seasons": (
                "2026 loader response observed during schema validation; "
                "not persisted"
            ),
            "retrieval_timestamp": None,
            "workflow_status": "Not checked",
            "availability_classification": "MISSING",
        },
    ])
    by_metric = {record["metric"]: record for record in matrix}

    assert by_metric["EPA per play"]["availability_classification"] == "CONFIRMED"
    assert by_metric["EPA per play"]["retrieval_timestamp"].startswith("2026-12-14")
    assert (
        by_metric["Average time to throw"]["availability_classification"]
        == "CONFIRMED"
    )
    assert by_metric["Average time to throw"]["source_freshness"] == "STALE"
    assert (
        by_metric["Pressure and missed-tackle metrics"][
            "availability_classification"
        ]
        == "MISSING"
    )
    assert "2026" in by_metric["Pressure and missed-tackle metrics"]["supported_seasons"]
    assert (
        by_metric["Pressure and missed-tackle metrics"]["retrieval_timestamp"]
        == "MISSING"
    )
    assert (
        by_metric["Coverage, alignment, and defender assignments"][
            "availability_classification"
        ]
        == "MISSING"
    )
    assert len(matrix) == len(ADVANCED_METRIC_DEFINITIONS)
    assert {
        record["availability_classification"]
        for record in matrix
    }.issubset({"CONFIRMED", "ESTIMATED", "MISSING", "STALE", "CONFLICTED"})


def test_every_displayed_ngs_metric_has_a_documented_definition():
    for stat_type, columns in NGS_STAT_COLUMNS.items():
        for column in columns:
            assert any(
                row["dataset_name"] == f"nextgen_stats_{stat_type}"
                and column in row["required_columns"].split(", ")
                for row in ADVANCED_METRIC_DEFINITIONS
            )
