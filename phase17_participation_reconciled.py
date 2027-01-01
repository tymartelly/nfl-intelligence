from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pickle
import socket
import duckdb

SEASON = 2026

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

ROOT = Path(
    "backups/phase17_remaining_rebuild_20261217_063758_939313"
).resolve()

BACKUP = ROOT / "original.duckdb"
CANDIDATE = ROOT / "candidate.duckdb"

CACHE = ROOT / "calculation_checkpoints"
CACHE.mkdir(exist_ok=True)

CHECKPOINT = CACHE / "participation_v2.pkl"

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

def q(name):
    return '"' + name.replace('"', '""') + '"'

previous = json.loads(
    Path("pre_phase18_player_rebuild.json")
    .read_text(encoding="utf-8-sig")
)

before = sha(DB)

assert before == previous["database_sha256_after"]
assert sha(BACKUP) == before
assert sha(CANDIDATE) == before

for path in (DB, CANDIDATE):
    assert not Path(str(path) + ".wal").exists()

print("=" * 75)
print("DIRECT 2026 PARTICIPATION REBUILD")
print("=" * 75)
print("Live database protection: PASS")
print("Candidate protection: PASS")

connect = duckdb.connect

original_socket = socket.socket.connect
original_socket_ex = socket.socket.connect_ex
original_dns = socket.getaddrinfo

blocked = []

def deny(*args, **kwargs):
    blocked.append("network")
    raise RuntimeError("External network disabled")

def guarded_connect(
    database=":memory:",
    *args,
    **kwargs,
):
    if str(database) == ":memory:":
        return connect(database, *args, **kwargs)

    path = Path(database).resolve()

    if path in (DB, CANDIDATE):
        return connect(
            str(CANDIDATE),
            *args,
            **kwargs,
        )

    raise RuntimeError(
        f"Unexpected database: {path}"
    )

duckdb.connect = guarded_connect
socket.socket.connect = deny
socket.socket.connect_ex = deny
socket.getaddrinfo = deny

try:

    from player_participation_storage import (
        prepare_participation_storage,
    )

    from player_participation_writer import (
        get_table_keys,
    )

    from player_participation_fingerprint import (
        build_participation_fingerprint,
    )

    fingerprint = build_participation_fingerprint(
        SEASON
    )

    print("\n1. PARTICIPATION CALCULATIONS")

    if CHECKPOINT.exists():

        with CHECKPOINT.open("rb") as f:
            saved = pickle.load(f)

        assert saved["database_sha256"] == before

        assert saved["fingerprint"] == (
            fingerprint["season_fingerprint"]
        )

        tables = saved["tables"]

        print("Existing checkpoint loaded.")

    else:

        tables = prepare_participation_storage()

        after_fingerprint = (
            build_participation_fingerprint(SEASON)
        )

        assert fingerprint["season_fingerprint"] == (
            after_fingerprint["season_fingerprint"]
        )

        temporary = CHECKPOINT.with_suffix(".tmp")

        with temporary.open("wb") as f:

            pickle.dump(
                {
                    "database_sha256": before,
                    "fingerprint":
                        fingerprint["season_fingerprint"],
                    "tables": tables,
                },
                f,
                protocol=pickle.HIGHEST_PROTOCOL,
            )

        temporary.replace(CHECKPOINT)

        print("Calculation checkpoint saved.")

    assert sha(DB) == before
    assert not blocked

    print("\n2. VALIDATING AND STORING 2026 RECORDS")

    updated = {}
    registries = {}

    with connect(str(CANDIDATE)) as c:

        def execute(sql, params=None):
            return c.execute(
                sql,
                params or [],
            ).fetchall()

        execute("BEGIN TRANSACTION")

        try:

            for table, frame in tables.items():

                print("\nProcessing:", table)

                keys = get_table_keys(table)

                schema = execute(
                    f"DESCRIBE {q(table)}"
                )

                columns = [
                    row[0] for row in schema
                ]

                assert set(frame.columns) == set(
                    columns
                ), f"Schema mismatch: {table}"

                if "season" in columns:

                    frame = frame.loc[
                        frame["season"].eq(SEASON)
                    ].copy()

                assert not frame[keys].isna().any().any()
                assert not frame.duplicated(keys).any()

                for flag in (
                    "pregame_feature_eligible",
                    "model_training_eligible",
                    "publication_time_verified",
                    "source_lineage_verified",
                ):

                    if flag in frame.columns:

                        assert frame[flag].eq(
                            False
                        ).fillna(False).all(), (
                            table, flag
                        )

                if "research_only" in frame.columns:

                    assert frame["research_only"].eq(
                        True
                    ).fillna(False).all(), table

                if frame.empty:

                    assert "season" in columns

                    existing = execute(f"""
                        SELECT COUNT(*)
                        FROM {q(table)}
                        WHERE season = 2026
                    """)[0][0]

                    assert existing == 0, table

                    updated[table] = 0

                    print("Unavailable: 0 records")
                    continue

                c.register(
                    "participation_incoming",
                    frame[columns],
                )

                try:

                    names = ", ".join(
                        q(x) for x in columns
                    )

                    if "season" not in columns:

                        differences = execute(f"""
                            SELECT COUNT(*) FROM (
                                SELECT {names}
                                FROM participation_incoming
                                EXCEPT
                                SELECT {names}
                                FROM {q(table)}
                            )
                        """)[0][0]

                        if differences:

                            assert table == (
                                "participation_feature_registry"
                            )

                            mutable = {
                                "nonmissing_records",
                                "total_records",
                            }

                            assert mutable.issubset(columns)

                            stable = ", ".join(
                                q(x) for x in columns
                                if x not in mutable
                            )

                            stable_differences = execute(f"""
                                SELECT COUNT(*) FROM (
                                    (
                                        SELECT {stable}
                                        FROM participation_incoming
                                        EXCEPT ALL
                                        SELECT {stable}
                                        FROM {q(table)}
                                    )
                                    UNION ALL
                                    (
                                        SELECT {stable}
                                        FROM {q(table)}
                                        EXCEPT ALL
                                        SELECT {stable}
                                        FROM participation_incoming
                                    )
                                )
                            """)[0][0]

                            assert stable_differences == 0, (
                                "Unexpected feature definition changes"
                            )

                            invalid = execute("""
                                SELECT COUNT(*)
                                FROM participation_incoming
                                WHERE nonmissing_records IS NULL
                                   OR total_records IS NULL
                                   OR nonmissing_records < 0
                                   OR total_records < 0
                                   OR nonmissing_records > total_records
                            """)[0][0]

                            assert invalid == 0

                            unexpected = execute(f"""
                                SELECT COUNT(*)
                                FROM participation_incoming i
                                JOIN {q(table)} r
                                  ON i.feature_name = r.feature_name
                                WHERE
                                    i.total_records - r.total_records
                                    NOT IN (0, 23)
                            """)[0][0]

                            assert unexpected == 0

                            execute(f"""
                                UPDATE {q(table)} AS r
                                SET
                                    nonmissing_records =
                                        i.nonmissing_records,
                                    total_records =
                                        i.total_records
                                FROM participation_incoming AS i
                                WHERE r.feature_name = i.feature_name
                            """)

                            remaining = execute(f"""
                                SELECT COUNT(*) FROM (
                                    (
                                        SELECT {names}
                                        FROM participation_incoming
                                        EXCEPT ALL
                                        SELECT {names}
                                        FROM {q(table)}
                                    )
                                    UNION ALL
                                    (
                                        SELECT {names}
                                        FROM {q(table)}
                                        EXCEPT ALL
                                        SELECT {names}
                                        FROM participation_incoming
                                    )
                                )
                            """)[0][0]

                            assert remaining == 0

                            print(
                                "Registry coverage counts refreshed: PASS"
                            )

                            print(
                                "Feature definitions preserved: PASS"
                            )

                        registries[table] = len(frame)

                        print(
                            "Existing registry verified:",
                            len(frame),
                        )

                    else:

                        execute(f"""
                            DELETE FROM {q(table)}
                            WHERE season = 2026
                        """)

                        execute(f"""
                            INSERT INTO {q(table)} ({names})
                            SELECT {names}
                            FROM participation_incoming
                        """)

                        count = execute(f"""
                            SELECT COUNT(*)
                            FROM {q(table)}
                            WHERE season = 2026
                        """)[0][0]

                        assert count == len(frame)

                        updated[table] = count

                        print("Stored records:", count)

                finally:

                    c.unregister(
                        "participation_incoming"
                    )

            print("\n3. VALIDATING RECOVERED GAME")

            for table in (
                "participation_snap_history",
                "participation_lagged_features",
                "participation_depth_roles",
                "participation_injury_reports",
                "participation_advanced_actuals",
            ):

                rows = execute(f"""
                    SELECT
                        COUNT(*),
                        COUNT(DISTINCT game_id),
                        COUNT(*) FILTER (
                            WHERE game_id =
                            '2026_14_PIT_JAX'
                        )
                    FROM {q(table)}
                    WHERE season = 2026
                """)

                assert rows == [
                    (4725, 208, 23)
                ], (table, rows)

                print(table, rows[0], "PASS")

            execute("COMMIT")

        except BaseException:

            execute("ROLLBACK")
            raise

finally:

    duckdb.connect = connect
    socket.socket.connect = original_socket
    socket.socket.connect_ex = original_socket_ex
    socket.getaddrinfo = original_dns

assert sha(DB) == before
assert sha(BACKUP) == before
assert not blocked
assert not Path(str(DB) + ".wal").exists()
assert not Path(str(CANDIDATE) + ".wal").exists()

print("\n4. VERIFYING HISTORICAL PRESERVATION")

with connect(
    str(CANDIDATE),
    read_only=True,
) as c:

    backup_path = str(BACKUP).replace(
        "\\", "/"
    ).replace("'", "''")

    c.execute(
        f"ATTACH '{backup_path}' "
        "AS original (READ_ONLY)"
    ).fetchall()

    tables = [
        row[0]
        for row in c.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_catalog = current_database()
              AND table_schema = 'main'
              AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """).fetchall()
    ]

    original_tables = [
        row[0]
        for row in c.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_catalog = 'original'
              AND table_schema = 'main'
              AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """).fetchall()
    ]

    assert tables == original_tables

    preserved = 0

    for table in tables:

        current = f"main.{q(table)}"
        original = f"original.main.{q(table)}"

        assert c.execute(
            f"DESCRIBE {current}"
        ).fetchall() == c.execute(
            f"DESCRIBE {original}"
        ).fetchall(), table

        where = (
            "WHERE season IS DISTINCT FROM 2026"
            if table in updated
            else ""
        )

        projection = "*"

        if table == "participation_feature_registry":

            projection = (
                "* EXCLUDE "
                "(nonmissing_records, total_records)"
            )

        differences = c.execute(f"""
            SELECT COUNT(*) FROM (
                (SELECT {projection} FROM {current} {where}
                 EXCEPT ALL
                 SELECT {projection} FROM {original} {where})
                UNION ALL
                (SELECT {projection} FROM {original} {where}
                 EXCEPT ALL
                 SELECT {projection} FROM {current} {where})
            )
        """).fetchall()[0][0]

        assert differences == 0, table

        preserved += 1

    c.execute("DETACH original").fetchall()

assert sha(DB) == before

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": SEASON,
    "candidate_path": str(CANDIDATE),
    "candidate_sha256": sha(CANDIDATE),
    "backup_path": str(BACKUP),
    "live_database_sha256": before,
    "updated_tables": updated,
    "registry_checks": registries,
    "registry_coverage_metadata_refreshed": True,
    "registry_definition_changes": 0,
    "allowed_registry_changes": [
        "nonmissing_records",
        "total_records",
    ],
    "preservation_checks": preserved,
    "participation_fingerprint": fingerprint,
    "participation_candidate_rebuilt": True,
    "defense_candidate_rebuilt": False,
    "environment_candidate_rebuilt": False,
    "central_candidate_rebuilt": False,
    "source_manifests_refreshed": False,
    "candidate_activated": False,
    "live_database_unchanged": True,
    "training_authorized": False,
    "prediction_authorized": False,
    "model_training_executed": False,
    "forecast_generation_executed": False,
    "blocked_network_calls": len(blocked),
}

Path(
    "pre_phase18_participation_rebuild.json"
).write_text(
    json.dumps(report, indent=2, default=str),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("2026 PARTICIPATION CANDIDATE REBUILD: PASS")
print("=" * 75)
print("Updated tables:", len(updated))
print("Registry checks:", len(registries))
print("Preservation checks:", preserved)
print("Player records: 4725")
print("Games covered: 208")
print("Recovered player records: 23")
print("Live database unchanged: True")
print("Candidate activated: False")
print("Training executed: False")
print("Report: pre_phase18_participation_rebuild.json")
