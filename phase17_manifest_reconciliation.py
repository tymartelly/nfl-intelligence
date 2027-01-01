from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import socket
import uuid
import duckdb

SEASON = 2026

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

previous = json.loads(
    Path("pre_phase18_central_rebuild.json")
    .read_text(encoding="utf-8-sig")
)

plan = json.loads(
    Path("pre_phase18_manifest_reconciliation_plan.json")
    .read_text(encoding="utf-8-sig")
)

assert plan["manifest_reconciliation_ready"]
assert previous["central_candidate_rebuilt"]
assert not previous["candidate_activated"]

CANDIDATE = Path(
    previous["candidate_path"]
).resolve()

BACKUP = Path(
    previous["backup_path"]
).resolve()

WORK = CANDIDATE.parent / (
    "manifest_candidate_"
    + datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )
    + ".duckdb"
)

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

def q(name):
    return '"' + name.replace('"', '""') + '"'

def utc():
    return datetime.now(
        timezone.utc
    ).isoformat()

def encode(value):
    return json.dumps(
        value,
        sort_keys=True,
        default=str,
    )

before = sha(DB)
candidate_before = sha(CANDIDATE)

assert before == previous["live_database_sha256"]
assert before == plan["live_database_sha256"]
assert candidate_before == previous["candidate_sha256"]
assert candidate_before == plan["candidate_sha256"]
assert sha(BACKUP) == before

for path in (DB, CANDIDATE, BACKUP):
    assert not Path(str(path) + ".wal").exists()

print("=" * 75)
print("2026 SOURCE MANIFEST RECONCILIATION")
print("=" * 75)
print("Live database protection: PASS")
print("Rebuilt candidate protection: PASS")
print("Original backup protection: PASS")

print("\n1. CREATING RECONCILIATION CANDIDATE")

assert not WORK.exists()

shutil.copy2(CANDIDATE, WORK)

assert sha(WORK) == candidate_before

print("Reconciliation candidate:", WORK)
print("Candidate copy verification: PASS")

connect = duckdb.connect

original_socket = socket.socket.connect
original_socket_ex = socket.socket.connect_ex
original_dns = socket.getaddrinfo

blocked = []

def deny(*args, **kwargs):
    blocked.append("network")
    raise RuntimeError(
        "External network disabled"
    )

def guarded_connect(
    database=":memory:",
    *args,
    **kwargs,
):

    if str(database) == ":memory:":
        return connect(database, *args, **kwargs)

    path = Path(database).resolve()

    assert path in (
        DB,
        CANDIDATE,
        WORK,
    ), path

    assert kwargs.get("read_only") is True

    return connect(
        str(WORK),
        *args,
        **kwargs,
    )

duckdb.connect = guarded_connect
socket.socket.connect = deny
socket.socket.connect_ex = deny
socket.getaddrinfo = deny

contracts = plan["manifest_contracts"]

build_ids = {}
manifest_records = {}
fingerprints = {}
manifest_counts = {}

families = (
    "participation",
    "defense",
    "environment",
    "central",
)

def execute(c, sql, params=None):
    return c.execute(
        sql,
        params or [],
    ).fetchall()

def scalar(c, sql, params=None):
    return execute(c, sql, params)[0][0]

def difference(c, left, right):
    return scalar(c, f"""
        SELECT COUNT(*) FROM (
            ({left} EXCEPT ALL {right})
            UNION ALL
            ({right} EXCEPT ALL {left})
        )
    """)

def insert_record(c, table, record):

    schema = execute(
        c,
        f"DESCRIBE {q(table)}",
    )

    assert [
        list(row) for row in schema
    ] == contracts[table]["schema"], table

    columns = [
        row[0] for row in schema
    ]

    assert set(columns) == set(record), table

    for flag in (
        "publication_time_verified",
        "source_lineage_verified",
        "pregame_feature_eligible",
        "model_training_eligible",
    ):

        if flag in record:
            assert record[flag] is False

    if "research_only" in record:
        assert record["research_only"] is True

    names = ", ".join(
        q(column) for column in columns
    )

    placeholders = ", ".join(
        "?" for _ in columns
    )

    execute(
        c,
        f"""
        INSERT INTO {q(table)} ({names})
        VALUES ({placeholders})
        """,
        [record[column] for column in columns],
    )

    manifest_records[table] = record

def prepare_records(family, fingerprint):

    build_table = family + "_build_manifest"
    source_table = family + "_source_manifest"

    build = dict(
        contracts[build_table]["latest_record"]
    )

    source = dict(
        contracts[source_table]["latest_record"]
    )

    build_id = str(uuid.uuid4())
    captured = utc()

    build_ids[family] = build_id

    expected_tables = set(
        json.loads(build["row_counts_json"])
    )

    counts = {}

    with connect(
        str(WORK),
        read_only=True,
    ) as c:

        for table in sorted(expected_tables):

            schema = execute(
                c,
                f"DESCRIBE {q(table)}",
            )

            columns = [
                row[0] for row in schema
            ]

            partition = (
                "audit_season"
                if "audit_season" in columns
                else "season"
                if "season" in columns
                else None
            )

            where = (
                f"WHERE {q(partition)} = 2026"
                if partition
                else ""
            )

            count = scalar(
                c,
                f"""
                SELECT COUNT(*)
                FROM {q(table)}
                {where}
                """,
            )

            planned = plan[
                "feature_table_counts"
            ][family][table]

            expected = (
                planned["2026_records"]
                if partition
                else planned["total_records"]
            )

            assert count == expected, (
                table,
                count,
                expected,
            )

            counts[table] = count

    manifest_counts[family] = counts

    build["build_id"] = build_id
    build["captured_at_utc"] = captured
    build["row_counts_json"] = encode(counts)

    if "seasons_json" in build:
        build["seasons_json"] = encode([SEASON])

    if "start_season" in build:
        build["start_season"] = SEASON

    if "end_season" in build:
        build["end_season"] = SEASON

    if "season_count" in build:
        build["season_count"] = 1

    if "table_count" in build:

        build["table_count"] = (
            len(counts) + 2
            if family == "central"
            else len(counts)
        )

    if "data_table_count" in build:
        build["data_table_count"] = len(counts)

    if "total_records" in build:
        build["total_records"] = sum(
            counts.values()
        )

    if "backup_path" in build:
        build["backup_path"] = str(BACKUP)

    if "backup_sha256" in build:
        build["backup_sha256"] = before

    source["build_id"] = build_id
    source["season"] = SEASON
    source["captured_at_utc"] = captured

    source["season_fingerprint"] = (
        fingerprint["season_fingerprint"]
    )

    source["fingerprint_version"] = (
        fingerprint["fingerprint_version"]
    )

    if family == "central":

        source["code_sha256"] = (
            fingerprint["code_sha256"]
        )

        source["source_details_json"] = (
            encode(fingerprint)
        )

    else:

        source["source_details_json"] = (
            encode(
                fingerprint["source_details"]
            )
        )

    for record in (build, source):

        for flag in (
            "publication_time_verified",
            "source_lineage_verified",
            "pregame_feature_eligible",
            "model_training_eligible",
        ):

            if flag in record:
                record[flag] = False

        if "research_only" in record:
            record["research_only"] = True

    return {
        build_table: build,
        source_table: source,
    }

def write_records(records):

    with connect(str(WORK)) as c:

        execute(c, "BEGIN TRANSACTION")

        try:

            for table, record in records.items():

                old_count = contracts[
                    table
                ]["total_records"]

                assert scalar(
                    c,
                    f"SELECT COUNT(*) FROM {q(table)}",
                ) == old_count

                insert_record(
                    c,
                    table,
                    record,
                )

                assert scalar(
                    c,
                    f"SELECT COUNT(*) FROM {q(table)}",
                ) == old_count + 1

                print(
                    table,
                    "| appended: 1 | PASS",
                )

            execute(c, "COMMIT")

        except BaseException:

            execute(c, "ROLLBACK")
            raise

try:

    from player_participation_fingerprint import (
        build_participation_fingerprint,
    )

    from defensive_feature_storage import (
        build_defensive_fingerprint,
    )

    from game_environment_storage import (
        build_environment_fingerprint,
    )

    import central_feature_writer as central

    builders = {
        "participation":
            build_participation_fingerprint,
        "defense":
            build_defensive_fingerprint,
        "environment":
            build_environment_fingerprint,
    }

    print("\n2. VERIFYING UPSTREAM FINGERPRINTS")

    upstream_records = {}

    for family, builder in builders.items():

        fingerprint = builder(SEASON)

        assert fingerprint[
            "season_fingerprint"
        ] == plan["current_fingerprints"][
            family
        ]["season_fingerprint"], family

        fingerprints[family] = fingerprint

        upstream_records.update(
            prepare_records(
                family,
                fingerprint,
            )
        )

        print(
            family,
            "| fingerprint: PASS",
        )

    print("\n3. APPENDING UPSTREAM MANIFESTS")

    assert len(upstream_records) == 6

    write_records(upstream_records)

    print("\n4. REGENERATING CENTRAL FINGERPRINT")

    central.SEASONS = (SEASON,)

    registry = central.build_central_registry()

    assert len(registry) == 7296

    central_fingerprint = (
        central.build_all_fingerprints(
            registry
        )[SEASON]
    )

    old_central = plan[
        "current_fingerprints"
    ]["central_pre_manifest"][
        "season_fingerprint"
    ]

    assert central_fingerprint[
        "season_fingerprint"
    ] != old_central

    fingerprints["central"] = (
        central_fingerprint
    )

    print("Central dependency refresh: PASS")

    print("\n5. APPENDING CENTRAL MANIFESTS")

    central_records = prepare_records(
        "central",
        central_fingerprint,
    )

    write_records(central_records)

    print("\n6. FINAL FINGERPRINT VALIDATION")

    for family, builder in builders.items():

        current = builder(SEASON)

        assert current[
            "season_fingerprint"
        ] == fingerprints[family][
            "season_fingerprint"
        ], family

        print(
            family,
            "| final fingerprint: PASS",
        )

    final_central = (
        central.build_all_fingerprints(
            registry
        )[SEASON]
    )

    assert final_central[
        "season_fingerprint"
    ] == central_fingerprint[
        "season_fingerprint"
    ]

    print("Central final fingerprint: PASS")

    print("\n7. COMPLETE DATABASE PRESERVATION")

    with connect(
        str(WORK),
        read_only=True,
    ) as c:

        source_path = CANDIDATE.as_posix().replace(
            "'", "''"
        )

        execute(
            c,
            f"ATTACH '{source_path}' "
            "AS original (READ_ONLY)",
        )

        names = [
            row[0] for row in execute(c, """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_catalog =
                    current_database()
                  AND table_schema = 'main'
                  AND table_type = 'BASE TABLE'
                ORDER BY table_name
            """)
        ]

        original_names = [
            row[0] for row in execute(c, """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_catalog = 'original'
                  AND table_schema = 'main'
                  AND table_type = 'BASE TABLE'
                ORDER BY table_name
            """)
        ]

        assert names == original_names
        assert len(names) == 111

        preserved = 0
        appended = 0

        for table in names:

            current = f"main.{q(table)}"
            original = f"original.main.{q(table)}"

            assert execute(
                c,
                f"DESCRIBE {current}",
            ) == execute(
                c,
                f"DESCRIBE {original}",
            ), table

            if table in manifest_records:

                record = manifest_records[table]

                build_id = record["build_id"]

                old_rows = (
                    f"SELECT * FROM {current} "
                    f"WHERE build_id <> '{build_id}'"
                )

                assert difference(
                    c,
                    old_rows,
                    f"SELECT * FROM {original}",
                ) == 0, table

                new_rows = scalar(
                    c,
                    f"""
                    SELECT COUNT(*)
                    FROM {current}
                    WHERE build_id = ?
                    """,
                    [build_id],
                )

                assert new_rows == 1, table

                schema = execute(
                    c,
                    f"DESCRIBE {current}",
                )

                columns = [
                    row[0] for row in schema
                ]

                actual = execute(
                    c,
                    f"""
                    SELECT *
                    FROM {current}
                    WHERE build_id = ?
                    """,
                    [build_id],
                )[0]

                assert dict(
                    zip(columns, actual)
                ) == record, table

                appended += new_rows

            else:

                assert difference(
                    c,
                    f"SELECT * FROM {current}",
                    f"SELECT * FROM {original}",
                ) == 0, table

            preserved += 1

        assert preserved == 111
        assert appended == 8

        print("Preservation checks:", preserved)
        print("Original manifest rows preserved: PASS")
        print("New manifest records:", appended)

        print("\n8. INTEGRATED DATASET VALIDATION")

        for table, expected, recovered in (
            ("player_historical_actuals", 4725, 23),
            ("player_features_rolling", 4725, 23),
            ("participation_snap_history", 4725, 23),
            ("participation_lagged_features", 4725, 23),
            ("defense_feature_context", 416, 2),
            ("environment_feature_context", 416, 2),
            ("central_feature_context", 4725, 23),
            ("central_feature_availability", 4725, 23),
        ):

            result = execute(c, f"""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT game_id),
                    COUNT(*) FILTER (
                        WHERE game_id = ?
                    )
                FROM {q(table)}
                WHERE season = 2026
            """, ["2026_14_PIT_JAX"])

            assert result == [
                (expected, 208, recovered)
            ], (table, result)

            print(table, result[0], "PASS")

        for family in families:

            table = family + "_source_manifest"

            latest = execute(c, f"""
                SELECT
                    build_id,
                    season_fingerprint
                FROM {q(table)}
                WHERE season = 2026
                ORDER BY captured_at_utc DESC,
                         build_id DESC
                LIMIT 1
            """)

            assert latest == [(
                build_ids[family],
                fingerprints[family][
                    "season_fingerprint"
                ],
            )], family

        print("Latest manifest selection: PASS")

finally:

    duckdb.connect = connect
    socket.socket.connect = original_socket
    socket.socket.connect_ex = original_socket_ex
    socket.getaddrinfo = original_dns

assert sha(DB) == before
assert sha(BACKUP) == before
assert sha(CANDIDATE) == candidate_before
assert not blocked

for path in (
    DB,
    BACKUP,
    CANDIDATE,
    WORK,
):

    assert not Path(
        str(path) + ".wal"
    ).exists()

report = {
    **previous,
    "created_at_utc": utc(),
    "previous_candidate_path": str(CANDIDATE),
    "previous_candidate_sha256": candidate_before,
    "candidate_path": str(WORK),
    "candidate_sha256": sha(WORK),
    "manifest_build_ids": build_ids,
    "manifest_row_counts": manifest_counts,
    "source_fingerprints": fingerprints,
    "manifest_tables_updated": 8,
    "manifest_records_appended": 8,
    "original_manifest_records_preserved": True,
    "preservation_checks": preserved,
    "source_manifests_refreshed": True,
    "central_fingerprint_refreshed": True,
    "integrated_candidate_validated": True,
    "candidate_activated": False,
    "original_candidate_unchanged": True,
    "live_database_unchanged": True,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "training_authorized": False,
    "prediction_authorized": False,
    "model_training_executed": False,
    "forecast_generation_executed": False,
    "blocked_network_calls": len(blocked),
}

Path(
    "pre_phase18_consolidated_rebuild.json"
).write_text(
    json.dumps(
        report,
        indent=2,
        default=str,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("CONSOLIDATED FEATURE REBUILD: PASS")
print("=" * 75)
print("Feature engines reconciled: 4")
print("Manifest tables updated: 8")
print("Manifest records appended: 8")
print("Original manifest records preserved: True")
print("Central fingerprint refreshed: True")
print("Preservation checks:", preserved)
print("Player records: 4725")
print("Completed games: 208")
print("Recovered player records: 23")
print("Integrated candidate validated: True")
print("Original candidate unchanged: True")
print("Live database unchanged: True")
print("Candidate activated: False")
print("Training executed: False")
print("Forecast generation: False")
print("Report: pre_phase18_consolidated_rebuild.json")
