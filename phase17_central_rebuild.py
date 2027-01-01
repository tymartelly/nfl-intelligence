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
    Path("pre_phase18_environment_rebuild.json")
    .read_text(encoding="utf-8-sig")
)

for flag in (
    "participation_candidate_rebuilt",
    "defense_candidate_rebuilt",
    "environment_candidate_rebuilt",
    "live_database_unchanged",
):
    assert previous[flag], flag

assert not previous["candidate_activated"]

CANDIDATE = Path(
    previous["candidate_path"]
).resolve()

BACKUP = Path(
    previous["backup_path"]
).resolve()

CACHE = CANDIDATE.parent / "calculation_checkpoints"

CHECKPOINT = CACHE / "central_v1.pkl"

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

for path in (DB, CANDIDATE):
    assert not Path(str(path) + ".wal").exists()

print("=" * 75)
print("2026 CENTRAL FEATURE INTEGRATION")
print("=" * 75)
print("Live database protection: PASS")
print("Integrated feature candidate: PASS")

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

    import central_feature_writer as central

    central.SEASONS = (SEASON,)

    print("\n1. VALIDATING ENGINE DEPENDENCIES")

    with connect(
        str(CANDIDATE),
        read_only=True,
    ) as c:

        for table, expected in (
            ("player_historical_actuals", 4725),
            ("player_features_rolling", 4725),
            ("participation_snap_history", 4725),
            ("participation_lagged_features", 4725),
            ("defense_feature_context", 416),
            ("environment_feature_context", 416),
        ):

            rows = c.execute(f"""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT game_id)
                FROM {q(table)}
                WHERE season = 2026
            """).fetchall()

            assert rows == [
                (expected, 208)
            ], (table, rows)

            print(table, rows[0], "PASS")

    print("\n2. CENTRAL FEATURE CALCULATIONS")

    if CHECKPOINT.exists():

        with CHECKPOINT.open("rb") as f:
            saved = pickle.load(f)

        assert saved["candidate_sha256"] == (
            candidate_before
        )

        assert saved["writer_sha256"] == sha(
            Path("central_feature_writer.py")
        )

        tables = saved["tables"]

        print("Central checkpoint loaded: PASS")

    else:

        print(
            "Building central feature registry...",
            flush=True,
        )

        registry = central.build_central_registry()

        print(
            "Registry definitions:",
            len(registry),
        )

        print(
            "Building central matchup context...",
            flush=True,
        )

        context = central.build_matchup_spine()

        context = context.loc[
            context["season"].eq(SEASON)
        ].copy()

        assert len(context) == 4725

        assert context["game_id"].nunique() == 208

        assert context["matchup_identity_valid"].eq(
            True
        ).fillna(False).all()

        central.validate_keys(
            context,
            central.KEYS,
            "central context",
        )

        availability = context[
            central.KEYS + [
                "reference_cutoff_utc",
                "matchup_identity_valid",
                "schedule_publication_verified",
            ]
        ].copy()

        availability["research_only"] = True

        availability[
            "publication_time_verified"
        ] = False

        availability[
            "pregame_feature_eligible"
        ] = False

        availability[
            "model_training_eligible"
        ] = False

        availability[
            "availability_version"
        ] = central.VERSION

        print(
            "Building feature quality audits...",
            flush=True,
        )

        quality, duplicates, correlations = (
            central.prepare_quality_metadata(
                registry
            )
        )

        tables = {
            "central_feature_registry":
                registry,
            "central_feature_context":
                context,
            "central_feature_availability":
                availability,
            "central_temporal_catalog":
                central.build_temporal_feature_catalog(
                    registry
                ),
            "central_category_catalog":
                central.build_central_category_catalog(
                    registry
                ),
            "central_feature_quality":
                quality,
            "central_feature_duplicates":
                duplicates,
            "central_feature_correlations":
                correlations,
            "central_outcome_registry":
                central.build_outcome_registry(),
        }

        central.validate_metadata(tables)

        assert sha(DB) == before
        assert sha(CANDIDATE) == candidate_before
        assert not blocked

        temporary = CHECKPOINT.with_suffix(".tmp")

        with temporary.open("wb") as f:

            pickle.dump(
                {
                    "candidate_sha256":
                        candidate_before,
                    "writer_sha256": sha(
                        Path("central_feature_writer.py")
                    ),
                    "tables": tables,
                },
                f,
                protocol=pickle.HIGHEST_PROTOCOL,
            )

        temporary.replace(CHECKPOINT)

        print("Central checkpoint saved: PASS")

    central.validate_metadata(tables)

    print("\n3. TRANSACTIONAL CENTRAL STORAGE")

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

                frame = central.normalize_frame(
                    frame
                )

                keys = central.TABLE_KEYS[table]

                columns = [
                    row[0] for row in execute(
                        f"DESCRIBE {q(table)}"
                    )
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

                assert not frame[keys].isna().any().any()
                assert not frame.duplicated(keys).any()

                for flag in (
                    "publication_time_verified",
                    "pregame_feature_eligible",
                    "model_training_eligible",
                    "source_lineage_verified",
                    "schedule_publication_verified",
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

                season_column = None

                if "season" in columns:
                    season_column = "season"

                elif "audit_season" in columns:
                    season_column = "audit_season"

                if season_column:

                    assert frame[
                        season_column
                    ].eq(SEASON).all(), table

                c.register(
                    "central_incoming",
                    frame[columns],
                )

                try:

                    names = ", ".join(
                        q(x) for x in columns
                    )

                    if season_column is None:

                        mismatch = difference(
                            f"SELECT {names} "
                            "FROM central_incoming",
                            f"SELECT {names} "
                            f"FROM {q(table)}",
                        )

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
                                f"Metadata mismatch: {table}"
                            )

                        registries[table] = len(frame)

                        print(
                            "Shared metadata verified:",
                            len(frame),
                        )

                    else:

                        partition = q(season_column)

                        execute(f"""
                            DELETE FROM {q(table)}
                            WHERE {partition} = 2026
                        """)

                        execute(f"""
                            INSERT INTO {q(table)} ({names})
                            SELECT {names}
                            FROM central_incoming
                        """)

                        count = scalar(f"""
                            SELECT COUNT(*)
                            FROM {q(table)}
                            WHERE {partition} = 2026
                        """)

                        assert count == len(frame)

                        assert difference(
                            f"SELECT {names} "
                            f"FROM {q(table)} "
                            f"WHERE {partition} = 2026",
                            f"SELECT {names} "
                            "FROM central_incoming",
                        ) == 0, table

                        updated[table] = count

                        print("Stored records:", count)

                finally:

                    c.unregister("central_incoming")

            print("\n4. CENTRAL INTEGRATION VALIDATION")

            for table in (
                "central_feature_context",
                "central_feature_availability",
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
                    (4725, 208, 23)
                ], (table, rows)

                print(table, rows[0], "PASS")

            keys = ", ".join(
                q(x) for x in central.KEYS
            )

            assert difference(
                f"SELECT {keys} "
                "FROM central_feature_context "
                "WHERE season = 2026",
                f"SELECT {keys} "
                "FROM central_feature_availability "
                "WHERE season = 2026",
            ) == 0

            print("Central identity alignment: PASS")

            print("\n5. HISTORICAL PRESERVATION")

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

                schema = execute(
                    f"DESCRIBE {current}"
                )

                assert schema == execute(
                    f"DESCRIBE {original}"
                ), table

                columns = [
                    row[0] for row in schema
                ]

                where = ""

                if table in allowed:

                    partition = (
                        "audit_season"
                        if "audit_season" in columns
                        else "season"
                    )

                    assert partition in columns

                    where = (
                        f"WHERE {q(partition)} "
                        "IS DISTINCT FROM 2026"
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
    **previous,
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "candidate_sha256": sha(CANDIDATE),
    "updated_tables": {
        **previous["updated_tables"],
        **updated,
    },
    "newly_updated_tables": updated,
    "registry_checks": {
        **previous["registry_checks"],
        **registries,
    },
    "central_registry_definitions": len(
        tables["central_feature_registry"]
    ),
    "central_player_records": 4725,
    "central_completed_games": 208,
    "central_recovered_player_records": 23,
    "preservation_checks": preserved,
    "central_candidate_rebuilt": True,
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
    "pre_phase18_central_rebuild.json"
).write_text(
    json.dumps(report, indent=2, default=str),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("2026 CENTRAL CANDIDATE REBUILD: PASS")
print("=" * 75)
print("Updated central tables:", len(updated))
print("Shared metadata checks:", len(registries))
print("Registry definitions:",
      report["central_registry_definitions"])
print("Preservation checks:", preserved)
print("Player records: 4725")
print("Completed games: 208")
print("Recovered player records: 23")
print("Live database unchanged: True")
print("Candidate activated: False")
print("Training executed: False")
print("Report: pre_phase18_central_rebuild.json")
