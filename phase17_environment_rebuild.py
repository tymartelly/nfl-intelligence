from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pickle
import socket
import duckdb

SEASON = 2026
GAME = "2026_14_PIT_JAX"

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

previous = json.loads(
    Path("pre_phase18_defense_rebuild.json")
    .read_text(encoding="utf-8-sig")
)

correction = json.loads(
    Path("pre_phase18_environment_loader_correction.json")
    .read_text(encoding="utf-8-sig")
)

assert previous["participation_candidate_rebuilt"]
assert correction["environment_loader_corrected"]
assert correction["defense_checkpoint_preserved"]

CANDIDATE = Path(
    previous["candidate_path"]
).resolve()

BACKUP = Path(
    previous["backup_path"]
).resolve()

CACHE = CANDIDATE.parent / "calculation_checkpoints"

CHECKPOINT = CACHE / "environment_v2.pkl"

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

def q(name):
    return '"' + name.replace('"', '""') + '"'

before = sha(DB)
candidate_before = sha(CANDIDATE)

assert before == previous["live_database_sha256"]
assert candidate_before == previous["candidate_sha256"]
assert sha(BACKUP) == before

assert sha(Path(correction["source_file"])) == (
    correction["source_sha256_after"]
)

for path in (DB, CANDIDATE):
    assert not Path(str(path) + ".wal").exists()

print("=" * 75)
print("2026 GAME ENVIRONMENT REBUILD")
print("=" * 75)
print("Live database protection: PASS")
print("Defense and participation candidate: PASS")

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

    assert path in (DB, CANDIDATE)
    assert kwargs.get("read_only") is True

    return connect(
        str(CANDIDATE),
        *args,
        **kwargs,
    )

duckdb.connect = guarded_connect
socket.socket.connect = deny
socket.socket.connect_ex = deny
socket.getaddrinfo = deny

updated = {}
registries = {}

try:

    from game_environment_storage import (
        build_environment_fingerprint,
        ACTUAL_TABLES,
        HISTORY_TABLES,
        CONTEXT_TABLE,
        REGISTRY_TABLE,
    )

    from game_environment_writer import (
        table_keys,
        normalize_frame,
    )

    from game_environment_history import (
        build_environment_datasets,
    )

    from game_environment_storage import (
        prepare_environment_storage,
    )

    fingerprint = build_environment_fingerprint(
        SEASON
    )

    if CHECKPOINT.exists():

        with CHECKPOINT.open("rb") as f:
            saved = pickle.load(f)

        assert saved["candidate_sha256"] == (
            candidate_before
        )

        assert saved["fingerprint"] == (
            fingerprint["season_fingerprint"]
        )

        tables = saved["tables"]

        print("Environment checkpoint loaded: PASS")

    else:

        print(
            "Calculating environment features...",
            flush=True,
        )

        datasets = build_environment_datasets(
            SEASON
        )

        tables = prepare_environment_storage(
            datasets
        )

        after = build_environment_fingerprint(
            SEASON
        )

        assert fingerprint["season_fingerprint"] == (
            after["season_fingerprint"]
        )

        assert sha(DB) == before
        assert sha(CANDIDATE) == candidate_before
        assert not blocked

        temporary = CHECKPOINT.with_suffix(".tmp")

        with temporary.open("wb") as f:

            pickle.dump(
                {
                    "candidate_sha256":
                        candidate_before,
                    "fingerprint":
                        fingerprint["season_fingerprint"],
                    "tables": tables,
                },
                f,
                protocol=pickle.HIGHEST_PROTOCOL,
            )

        temporary.replace(CHECKPOINT)

        print("Environment checkpoint saved: PASS")

    print("Environment fingerprint: PASS")

    with connect(
        str(CANDIDATE),
        read_only=True,
    ) as dependency:

        rows = dependency.execute("""
            SELECT
                COUNT(*),
                COUNT(DISTINCT game_id),
                COUNT(*) FILTER (
                    WHERE game_id = '2026_14_PIT_JAX'
                )
            FROM defense_feature_context
            WHERE season = 2026
        """).fetchall()

        assert rows == [(416, 208, 2)], rows

    print("Rebuilt defensive dependency: PASS")

    expected = (
        set(ACTUAL_TABLES.values())
        | set(HISTORY_TABLES.values())
        | {CONTEXT_TABLE, REGISTRY_TABLE}
    )

    assert set(tables).issubset(expected)

    print("\n1. TRANSACTIONAL ENVIRONMENT STORAGE")

    with connect(str(CANDIDATE)) as c:

        def execute(sql, params=None):
            return c.execute(
                sql,
                params or [],
            ).fetchall()

        def scalar(sql, params=None):
            return execute(sql, params)[0][0]

        def difference(left, right):
            return scalar(f"""
                SELECT COUNT(*) FROM (
                    ({left} EXCEPT ALL {right})
                    UNION ALL
                    ({right} EXCEPT ALL {left})
                )
            """)

        backup_path = str(BACKUP).replace(
            "\\", "/"
        ).replace("'", "''")

        execute(
            f"ATTACH '{backup_path}' "
            "AS original (READ_ONLY)"
        )

        execute("BEGIN TRANSACTION")

        try:

            for table, frame in tables.items():

                print("\nProcessing:", table)

                frame = normalize_frame(frame, table)

                keys = table_keys(table)

                columns = [
                    row[0] for row in execute(
                        f"DESCRIBE {q(table)}"
                    )
                ]

                assert set(frame.columns) == set(
                    columns
                ), table

                assert not frame[keys].isna().any().any()
                assert not frame.duplicated(keys).any()

                for flag in (
                    "publication_time_verified",
                    "pregame_feature_eligible",
                    "model_training_eligible",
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

                if "season" in columns:

                    assert frame["season"].eq(
                        SEASON
                    ).all(), table

                if frame.empty:

                    assert "season" in columns

                    assert scalar(f"""
                        SELECT COUNT(*)
                        FROM {q(table)}
                        WHERE season = 2026
                    """) == 0, table

                    updated[table] = 0

                    continue

                c.register(
                    "environment_incoming",
                    frame[columns],
                )

                try:

                    names = ", ".join(
                        q(x) for x in columns
                    )

                    if table == REGISTRY_TABLE:

                        mismatch = scalar(f"""
                            SELECT COUNT(*) FROM (
                                SELECT {names}
                                FROM environment_incoming
                                EXCEPT ALL
                                SELECT {names}
                                FROM {q(table)}
                            )
                        """)

                        if mismatch:

                            existing = c.execute(
                                f"SELECT * FROM {q(table)}"
                            ).fetchdf()

                            review = frame.merge(
                                existing,
                                on=keys,
                                how="outer",
                                suffixes=(
                                    "_rebuilt",
                                    "_existing",
                                ),
                                indicator=True,
                            )

                            review.to_csv(
                                CACHE / (
                                    table + "_review.csv"
                                ),
                                index=False,
                            )

                            raise AssertionError(
                                f"Registry mismatch: {table}"
                            )

                        registries[table] = len(frame)

                        print(
                            "Registry definitions verified:",
                            len(frame),
                        )

                    else:

                        assert "season" in columns

                        execute(f"""
                            DELETE FROM {q(table)}
                            WHERE season = 2026
                        """)

                        execute(f"""
                            INSERT INTO {q(table)} ({names})
                            SELECT {names}
                            FROM environment_incoming
                        """)

                        count = scalar(f"""
                            SELECT COUNT(*)
                            FROM {q(table)}
                            WHERE season = 2026
                        """)

                        assert count == len(frame)

                        key_sql = ", ".join(
                            q(key) for key in keys
                        )

                        assert scalar(f"""
                            SELECT COUNT(*) FROM (
                                SELECT {key_sql}
                                FROM {q(table)}
                                WHERE season = 2026
                                GROUP BY {key_sql}
                                HAVING COUNT(*) > 1
                            )
                        """) == 0

                        updated[table] = count

                        print("Stored records:", count)

                finally:

                    c.unregister("environment_incoming")

            for table in expected - set(tables):

                assert table not in (
                    CONTEXT_TABLE,
                    REGISTRY_TABLE,
                )

                assert scalar(f"""
                    SELECT COUNT(*)
                    FROM {q(table)}
                    WHERE season = 2026
                """) == 0, table

                print("Unavailable family:", table)

            print("\n2. ENVIRONMENT CONTEXT VALIDATION")

            rows = execute(f"""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT game_id),
                    COUNT(*) FILTER (
                        WHERE game_id = ?
                    )
                FROM {q(CONTEXT_TABLE)}
                WHERE season = 2026
            """, [GAME])

            assert rows == [
                (416, 208, 2)
            ], rows

            print(
                "Environment context:",
                rows[0],
                "PASS",
            )

            defense_rows = execute("""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT game_id)
                FROM defense_feature_context
                WHERE season = 2026
            """)

            assert defense_rows == [(416, 208)]

            print("Defense context preserved: PASS")

            for table in (
                "player_historical_actuals",
                "participation_snap_history",
                "participation_lagged_features",
            ):

                rows = execute(f"""
                    SELECT
                        COUNT(*),
                        COUNT(DISTINCT game_id)
                    FROM {q(table)}
                    WHERE season = 2026
                """)

                assert rows == [
                    (4725, 208)
                ], (table, rows)

                print(table, rows[0], "PASS")

            print("\n3. HISTORICAL PRESERVATION")

            names = [
                row[0] for row in execute("""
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
                row[0] for row in execute("""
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

            allowed = (
                set(previous["updated_tables"])
                | set(updated)
            )

            preserved = 0

            for table in names:

                current = f"main.{q(table)}"
                original = f"original.main.{q(table)}"

                assert execute(
                    f"DESCRIBE {current}"
                ) == execute(
                    f"DESCRIBE {original}"
                ), table

                where = (
                    "WHERE season IS DISTINCT FROM 2026"
                    if table in allowed
                    else ""
                )

                projection = "*"

                if table == "participation_feature_registry":

                    projection = (
                        "* EXCLUDE "
                        "(nonmissing_records, total_records)"
                    )

                assert difference(
                    f"SELECT {projection} "
                    f"FROM {current} {where}",
                    f"SELECT {projection} "
                    f"FROM {original} {where}",
                ) == 0, (
                    "Preservation failure",
                    table,
                )

                preserved += 1

            assert sha(DB) == before
            assert sha(BACKUP) == before
            assert not blocked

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

for path in (DB, CANDIDATE):
    assert not Path(str(path) + ".wal").exists()

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": SEASON,
    "candidate_path": str(CANDIDATE),
    "candidate_sha256": sha(CANDIDATE),
    "backup_path": str(BACKUP),
    "live_database_sha256": before,
    "updated_tables": {
        **previous["updated_tables"],
        **updated,
    },
    "newly_updated_tables": updated,
    "registry_checks": {
        **previous["registry_checks"],
        **registries,
    },
    "participation_fingerprint":
        previous["participation_fingerprint"],
    "defense_fingerprint":
        previous["defense_fingerprint"],
    "environment_fingerprint": fingerprint,
    "preservation_checks": preserved,
    "participation_candidate_rebuilt": True,
    "defense_candidate_rebuilt": True,
    "environment_candidate_rebuilt": True,
    "central_candidate_rebuilt": False,
    "environment_loader_corrected": True,
    "source_manifests_refreshed": False,
    "candidate_activated": False,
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
    "pre_phase18_environment_rebuild.json"
).write_text(
    json.dumps(report, indent=2, default=str),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("2026 ENVIRONMENT CANDIDATE REBUILD: PASS")
print("=" * 75)
print("Updated environment tables:", len(updated))
print("Registry checks:", len(registries))
print("Preservation checks:", preserved)
print("Environment context records: 416")
print("Completed games: 208")
print("Recovered game team records: 2")
print("Environment calculations: COMPLETE")
print("Live database unchanged: True")
print("Candidate activated: False")
print("Training executed: False")
print("Report: pre_phase18_environment_rebuild.json")
