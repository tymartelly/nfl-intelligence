from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pickle
import socket
import gc
import duckdb

SEASON = 2026
GAME = "2026_14_PIT_JAX"

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

previous = json.loads(
    Path("pre_phase18_participation_rebuild.json")
    .read_text(encoding="utf-8-sig")
)

assert previous["participation_candidate_rebuilt"]
assert previous["live_database_unchanged"]
assert not previous["candidate_activated"]

CANDIDATE = Path(
    previous["candidate_path"]
).resolve()

BACKUP = Path(
    previous["backup_path"]
).resolve()

CACHE = CANDIDATE.parent / "calculation_checkpoints"
CACHE.mkdir(exist_ok=True)

def sha(path):
    with Path(path).open("rb") as f:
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

for path in (DB, CANDIDATE):
    assert not Path(str(path) + ".wal").exists()

print("=" * 75)
print("DEFENSE AND GAME ENVIRONMENT REBUILD")
print("=" * 75)
print("Live database protection: PASS")
print("Participation candidate: PASS")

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
        f"Unexpected database path: {path}"
    )

def checkpoint(name, builder, fingerprint_builder):

    fingerprint = fingerprint_builder(SEASON)

    path = CACHE / (name + "_v1.pkl")

    if path.exists():

        with path.open("rb") as f:
            saved = pickle.load(f)

        assert saved["candidate_sha256"] == candidate_before

        assert saved["fingerprint"] == (
            fingerprint["season_fingerprint"]
        )

        print("Checkpoint loaded:", name)

        return saved["tables"], fingerprint

    print("Calculating:", name, flush=True)

    tables = builder(SEASON)

    after = fingerprint_builder(SEASON)

    assert fingerprint["season_fingerprint"] == (
        after["season_fingerprint"]
    )

    temporary = path.with_suffix(".tmp")

    with temporary.open("wb") as f:

        pickle.dump(
            {
                "candidate_sha256": candidate_before,
                "fingerprint":
                    fingerprint["season_fingerprint"],
                "tables": tables,
            },
            f,
            protocol=pickle.HIGHEST_PROTOCOL,
        )

    temporary.replace(path)

    print("Checkpoint saved:", name)

    return tables, fingerprint

duckdb.connect = guarded_connect
socket.socket.connect = deny
socket.socket.connect_ex = deny
socket.getaddrinfo = deny

updated = {}
registry_checks = {}
fingerprints = {}

try:

    from defensive_feature_dataset import (
        build_defensive_datasets,
    )

    from defensive_feature_storage import (
        prepare_defensive_storage,
        build_defensive_fingerprint,
        ACTUAL_TABLES as DEF_ACTUAL,
        HISTORY_TABLES as DEF_HISTORY,
    )

    from defensive_feature_writer import (
        table_keys as defense_keys,
        normalize_frame as normalize_defense,
    )

    from game_environment_history import (
        build_environment_datasets,
    )

    from game_environment_storage import (
        prepare_environment_storage,
        build_environment_fingerprint,
        ACTUAL_TABLES as ENV_ACTUAL,
        HISTORY_TABLES as ENV_HISTORY,
    )

    from game_environment_writer import (
        table_keys as environment_keys,
        normalize_frame as normalize_environment,
    )

    print("\nSTAGE 1/4 - DEFENSE CALCULATIONS")

    defense, fingerprints["defense"] = checkpoint(
        "defense",
        lambda season: prepare_defensive_storage(
            build_defensive_datasets(season)
        ),
        build_defensive_fingerprint,
    )

    print("\nSTAGE 2/4 - ENVIRONMENT CALCULATIONS")

    environment, fingerprints["environment"] = checkpoint(
        "environment",
        lambda season: prepare_environment_storage(
            build_environment_datasets(season)
        ),
        build_environment_fingerprint,
    )

    assert sha(DB) == before
    assert sha(CANDIDATE) == candidate_before
    assert not blocked

    print("\nSTAGE 3/4 - TRANSACTIONAL STORAGE")

    with connect(str(CANDIDATE)) as c:

        def execute(sql, params=None):

            return c.execute(
                sql,
                params or [],
            ).fetchall()

        def scalar(sql, params=None):

            return execute(sql, params)[0][0]

        def differences(left, right):

            return scalar(f"""
                SELECT COUNT(*) FROM (
                    ({left} EXCEPT ALL {right})
                    UNION ALL
                    ({right} EXCEPT ALL {left})
                )
            """)

        execute("BEGIN TRANSACTION")

        try:

            for family, tables, key_function, normalize in (
                (
                    "defense",
                    defense,
                    defense_keys,
                    lambda frame, table:
                        normalize_defense(frame),
                ),
                (
                    "environment",
                    environment,
                    environment_keys,
                    normalize_environment,
                ),
            ):

                print("\nFeature family:", family)

                for table, frame in tables.items():

                    print("Processing:", table)

                    frame = normalize(frame, table)

                    keys = key_function(table)

                    schema = execute(
                        f"DESCRIBE {q(table)}"
                    )

                    columns = [
                        row[0] for row in schema
                    ]

                    assert set(frame.columns) == set(
                        columns
                    ), (
                        table,
                        "Missing columns",
                        sorted(
                            set(columns)
                            - set(frame.columns)
                        ),
                        "Extra columns",
                        sorted(
                            set(frame.columns)
                            - set(columns)
                        ),
                    )

                    if "season" in columns:

                        assert frame.empty or (
                            frame["season"].eq(SEASON).all()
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

                    if frame.empty:

                        assert "season" in columns

                        assert scalar(f"""
                            SELECT COUNT(*)
                            FROM {q(table)}
                            WHERE season = 2026
                        """) == 0, table

                        updated[table] = 0

                        print("Unavailable: 0 records")
                        continue

                    c.register(
                        "incoming_recovery",
                        frame[columns],
                    )

                    try:

                        names = ", ".join(
                            q(x) for x in columns
                        )

                        if "season" not in columns:

                            # Registry is shared across seasons.
                            # Every incoming definition must
                            # match an existing definition.

                            mismatch = scalar(f"""
                                SELECT COUNT(*) FROM (
                                    SELECT {names}
                                    FROM incoming_recovery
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
                                    f"Registry mismatch: {table}; "
                                    f"review saved to {CACHE}"
                                )

                            registry_checks[table] = len(frame)

                            print(
                                "Registry definitions verified:",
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
                                FROM incoming_recovery
                            """)

                            count = scalar(f"""
                                SELECT COUNT(*)
                                FROM {q(table)}
                                WHERE season = 2026
                            """)

                            assert count == len(frame)

                            updated[table] = count

                            print("Stored records:", count)

                    finally:

                        c.unregister(
                            "incoming_recovery"
                        )

            expected_tables = (
                set(DEF_ACTUAL.values())
                | set(DEF_HISTORY.values())
                | set(ENV_ACTUAL.values())
                | set(ENV_HISTORY.values())
            )

            for table in expected_tables - set(updated):

                count = scalar(f"""
                    SELECT COUNT(*)
                    FROM {q(table)}
                    WHERE season = 2026
                """)

                assert count == 0, (
                    "Unexpected missing family",
                    table,
                    count,
                )

            print("\nSTAGE 4/4 - VALIDATION")

            for table in (
                "defense_feature_context",
                "environment_feature_context",
            ):

                rows = execute(f"""
                    SELECT
                        COUNT(*),
                        COUNT(DISTINCT game_id),
                        COUNT(*) FILTER (
                            WHERE game_id = ?
                        )
                    FROM {q(table)}
                    WHERE season = 2026
                """, [GAME])

                assert rows == [
                    (416, 208, 2)
                ], (table, rows)

                print(table, rows[0], "PASS")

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

            backup_path = str(BACKUP).replace(
                "\\", "/"
            ).replace("'", "''")

            execute(
                f"ATTACH '{backup_path}' "
                "AS original (READ_ONLY)"
            )

            names = [
                row[0] for row in execute("""
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_catalog = current_database()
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

                mismatch = differences(
                    f"SELECT {projection} "
                    f"FROM {current} {where}",
                    f"SELECT {projection} "
                    f"FROM {original} {where}",
                )

                assert mismatch == 0, (
                    "Historical preservation failure",
                    table,
                )

                preserved += 1

            assert sha(DB) == before
            assert sha(BACKUP) == before
            assert not blocked

            execute("COMMIT")

            print("Historical preservation: PASS")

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
        **registry_checks,
    },
    "participation_fingerprint":
        previous["participation_fingerprint"],
    "defense_fingerprint":
        fingerprints["defense"],
    "environment_fingerprint":
        fingerprints["environment"],
    "preservation_checks": preserved,
    "participation_candidate_rebuilt": True,
    "defense_candidate_rebuilt": True,
    "environment_candidate_rebuilt": True,
    "central_candidate_rebuilt": False,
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
    "pre_phase18_defense_environment_rebuild.json"
).write_text(
    json.dumps(report, indent=2, default=str),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("DEFENSE AND ENVIRONMENT REBUILD: PASS")
print("=" * 75)
print("Newly updated tables:", len(updated))
print("Registry checks:", len(registry_checks))
print("Preservation checks:", preserved)
print("Defense context records: 416")
print("Environment context records: 416")
print("Completed games: 208")
print("Live database unchanged: True")
print("Candidate activated: False")
print("Training executed: False")
print("Forecast generation: False")
print("Report: pre_phase18_defense_environment_rebuild.json")
