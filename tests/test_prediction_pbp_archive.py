"""Tests for the memory-bounded raw PBP archive."""

from datetime import datetime, timezone

import duckdb
import pytest

from prediction_pbp_archive import (
    PBP_PROJECTION_COLUMNS,
    RequiredPbpSchemaError,
    archive_pbp_file,
    feature_filter_version,
    is_garbage_time_play,
)


def _write_source(path, *, omit=()):
    connection = duckdb.connect()
    columns = [
        column for column in PBP_PROJECTION_COLUMNS if column not in omit
    ]
    expressions = []
    for column in columns:
        if column in {
            "season_type",
            "game_id",
            "game_date",
            "home_team",
            "away_team",
            "posteam",
            "defteam",
            "posteam_type",
            "play_type",
            "passer_player_id",
            "receiver_player_id",
            "rusher_player_id",
            "pass_location",
        }:
            value = (
                "'2018_01_PIT_JAX'"
                if column == "game_id"
                else "'REG'"
                if column == "season_type"
                else "'run'"
                if column == "play_type"
                else "'2018-09-06'"
                if column == "game_date"
                else "'PIT'"
                if column in {"home_team", "posteam"}
                else "'JAX'"
                if column in {"away_team", "defteam"}
                else "'home'"
                if column == "posteam_type"
                else "'player'"
                if column.endswith("_player_id")
                else "'left'"
            )
            expressions.append(f"{value} AS \"{column}\"")
        elif column == "season":
            expressions.append(f"2018 AS \"{column}\"")
        elif column == "week":
            expressions.append(f"1 AS \"{column}\"")
        elif column == "play_id":
            expressions.append(f"1 AS \"{column}\"")
        elif column == "qtr":
            expressions.append(f"3 AS \"{column}\"")
        elif column == "wp":
            expressions.append(f"0.95 AS \"{column}\"")
        elif column in {"qb_kneel", "qb_spike", "play_deleted", "penalty"}:
            expressions.append(f"0.0 AS \"{column}\"")
        elif column in {"epa", "success", "yards_gained"}:
            expressions.append(f"1.0 AS \"{column}\"")
        else:
            expressions.append(f"NULL::DOUBLE AS \"{column}\"")
    connection.execute(
        "CREATE TABLE source AS SELECT " + ", ".join(expressions)
    )
    connection.execute(
        f"COPY source TO '{str(path).replace(chr(39), chr(39) * 2)}' "
        "(FORMAT PARQUET)"
    )
    connection.close()


def test_archive_checks_physical_schema_and_keeps_raw_rows(tmp_path):
    source = tmp_path / "play_by_play_2018.parquet"
    _write_source(source)
    database_path = tmp_path / "archive.duckdb"
    common = {
        "source_version": "nflverse-data:pbp/play_by_play_2018.parquet",
        "retrieved_at_utc": "2026-12-15T12:00:00+00:00",
        "database_path": database_path,
        "memory_limit": "128MB",
        "temp_directory": tmp_path / "duckdb_tmp",
    }

    result = archive_pbp_file(source, 2018, **common)
    assert result.created is True
    assert result.source_row_count == result.archived_row_count == 1
    assert result.source_file_sha256
    assert "vegas_wp" not in PBP_PROJECTION_COLUMNS
    assert {"wp", "two_point_attempt", "play_deleted", "penalty"} <= {
        name for name, _ in result.physical_schema
    }
    assert not {
        "vegas_wp",
        "vegas_home_wp",
        "spread_line",
        "total_line",
        "home_moneyline",
        "away_moneyline",
    } & {name for name, _ in result.physical_schema}

    repeated = archive_pbp_file(source, 2018, **common)
    assert repeated.created is False
    assert repeated.archived_row_count == 1

    with duckdb.connect(str(database_path), read_only=True) as connection:
        assert connection.execute(
            "SELECT COUNT(*) FROM prediction_pbp_archive"
        ).fetchone()[0] == 1
        assert connection.execute(
            "SELECT wp FROM prediction_pbp_archive"
        ).fetchone()[0] == 0.95
        assert connection.execute(
            "SELECT COUNT(*) FROM prediction_pbp_archive_manifest"
        ).fetchone()[0] == 1
        assert "vegas_wp" not in {
            row[0]
            for row in connection.execute(
                "DESCRIBE prediction_pbp_archive"
            ).fetchall()
        }


def test_missing_required_column_stops_before_archive_creation(tmp_path):
    source = tmp_path / "missing_wp.parquet"
    _write_source(source, omit={"wp"})
    database_path = tmp_path / "archive.duckdb"

    with pytest.raises(RequiredPbpSchemaError, match="wp"):
        archive_pbp_file(
            source,
            2018,
            source_version="test-source",
            retrieved_at_utc=datetime.now(timezone.utc).isoformat(),
            database_path=database_path,
            memory_limit="128MB",
            temp_directory=tmp_path / "duckdb_tmp",
        )
    if database_path.exists():
        with duckdb.connect(str(database_path), read_only=True) as connection:
            assert connection.execute(
                """
                SELECT COUNT(*)
                FROM information_schema.tables
                WHERE table_name = 'prediction_pbp_archive'
                """
            ).fetchone()[0] == 0


@pytest.mark.parametrize(
    ("quarter", "wp", "expected"),
    [
        (2, 0.99, False),
        (3, 0.09, True),
        (4, 0.91, True),
        (5, 0.01, False),
        (3, None, False),
        (4, float("nan"), False),
        (4, 0.10, False),
        (4, 0.90, False),
    ],
)
def test_garbage_time_rule_boundaries(quarter, wp, expected):
    assert is_garbage_time_play(quarter, wp) is expected
    assert feature_filter_version() == "q3-q4-wp-outside-0.10-0.90-v1"
