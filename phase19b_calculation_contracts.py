from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import ast
import socket

import duckdb
import pandas as pd

ROOT = Path.cwd()
DB = ROOT / "data/nfl_intelligence.duckdb"

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

def load(name):
    return json.loads(
        (ROOT / name).read_text(
            encoding="utf-8-sig"
        )
    )

def deny_network(*args, **kwargs):
    raise RuntimeError(
        "Network access prohibited"
    )

socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

print("=" * 75)
print("PHASE 19B.2B - CALCULATION ENGINE CONTRACTS")
print("=" * 75)

lineage = load(
    "phase19b_lineage_preparation.json"
)

screening = load(
    "phase19b_expanded_feature_screening.json"
)

before = sha(DB)

assert before == lineage["database_sha256"]
assert lineage["season"] == 2026
assert lineage["version1_preserved"]
assert lineage["reconstruction_candidates"] == 6564

assert lineage[
    "expanded_features_approved_for_training"
] == 0

assert not Path(str(DB) + ".wal").exists()

for flag in (
    "version2_training_executed",
    "prediction_authorized",
    "forecast_generation_authorized",
    "production_authorized",
):
    assert lineage[flag] is False

protected = screening["protected_files"]

for path, digest in protected.items():
    assert sha(path) == digest, path

for path, metadata in lineage["exports"].items():
    assert sha(path) == metadata["sha256"], path

candidate_path = (
    Path(lineage["output_directory"])
    / "reconstruction_candidates.csv"
)

candidates = pd.read_csv(
    candidate_path,
    low_memory=False,
)

assert len(candidates) == 6564

assert not candidates.duplicated([
    "position",
    "feature_name",
]).any()

print("\n1. DATABASE AND ARTIFACT PROTECTION: PASS")

print("\n2. CALCULATION ENGINE DISCOVERY")

prefixes = (
    "player_participation",
    "defensive_",
    "game_environment",
    "central_feature",
    "central_position",
    "central_dataset",
)

excluded_terms = (
    "dashboard",
    "writer",
    "test_",
)

modules = {}

for path in sorted(ROOT.glob("*.py")):

    name = path.name.lower()

    if not name.startswith(prefixes):
        continue

    if any(
        term in name
        for term in excluded_terms
    ):
        continue

    source = path.read_text(
        encoding="utf-8-sig"
    )

    tree = ast.parse(source)

    functions = [
        node.name
        for node in tree.body
        if isinstance(
            node,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
            )
        )
    ]

    imports = []

    for node in ast.walk(tree):

        if isinstance(node, ast.ImportFrom):

            if node.module:
                imports.append(node.module)

        elif isinstance(node, ast.Import):

            imports.extend(
                alias.name
                for alias in node.names
            )

    modules[path.name] = {
        "sha256": sha(path),
        "functions": functions,
        "imports": sorted(set(imports)),
        "lines": len(source.splitlines()),
    }

assert modules

for name, item in modules.items():

    print(
        name,
        "| functions:", len(item["functions"]),
        "| lines:", item["lines"],
    )

print("\n3. LOCAL CALCULATION DEPENDENCIES")

dependencies = set()

for item in modules.values():

    for module in item["imports"]:

        path = ROOT / (
            module.replace(".", "/") + ".py"
        )

        if path.is_file():

            dependencies.add(
                str(path.relative_to(ROOT))
            )

for name in sorted(dependencies):

    if name in modules:
        continue

    path = ROOT / name

    source = path.read_text(
        encoding="utf-8-sig"
    )

    tree = ast.parse(source)

    modules[name] = {
        "sha256": sha(path),
        "functions": [
            node.name
            for node in tree.body
            if isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                )
            )
        ],
        "lines": len(source.splitlines()),
        "direct_dependency": True,
    }

print("Calculation and dependency modules:", len(modules))

print("\n4. READ-ONLY DATABASE CONTRACTS")

schemas = {}

with duckdb.connect(
    str(DB),
    read_only=True,
) as connection:

    tables = {
        row[0]
        for row in connection.execute(
            "SHOW TABLES"
        ).fetchall()
    }

    assert set(
        lineage["source_tables"]
    ).issubset(tables)

    relevant = sorted(
        table for table in tables
        if table.startswith((
            "defense_actual_",
            "defense_history_",
            "environment_actual_",
            "environment_history_",
            "participation_",
        ))
        or table in {
            "schedules",
            "player_historical_actuals",
            "player_stats",
            "central_feature_context",
            "central_feature_registry",
            "central_feature_availability",
            "game_weather_history",
            "prediction_pbp_archive_manifest",
        }
    )

    for table in relevant:

        assert table.replace("_", "").isalnum()

        description = connection.execute(
            f'DESCRIBE "{table}"'
        ).fetchall()

        columns = [
            {
                "name": row[0],
                "type": row[1],
                "nullable": row[2],
            }
            for row in description
        ]

        names = {
            item["name"]
            for item in columns
        }

        count = None

        if "season" in names:

            count = connection.execute(
                f'''
                SELECT COUNT(*)
                FROM "{table}"
                WHERE season = ?
                ''',
                [2026],
            ).fetchall()[0][0]

        schemas[table] = {
            "columns": columns,
            "records_2026": count,
        }

        print(
            table,
            "| columns:", len(columns),
            "| 2026 records:", count,
        )

print("\n5. CANDIDATE SOURCE COLUMN VALIDATION")

contracts = []

for table, group in candidates.groupby(
    "source_table"
):

    available = {
        item["name"]
        for item in schemas[table]["columns"]
    }

    requested = set(
        group["source_feature_name"]
    )

    missing = sorted(
        requested - available
    )

    join_keys = set()

    for value in group["join_keys"].unique():

        join_keys.update(
            key.strip()
            for key in value.split(",")
        )

    missing_keys = sorted(
        join_keys - available
    )

    assert not missing, (table, missing)
    assert not missing_keys, (table, missing_keys)

    contracts.append({
        "source_table": table,
        "candidate_definitions": len(group),
        "unique_physical_features": len(requested),
        "join_keys": sorted(join_keys),
        "physical_features": sorted(requested),
        "physical_columns_verified": True,
    })

    print(
        table,
        "| candidates:", len(group),
        "| physical columns:", len(requested),
        "| PASS",
    )

print("\n6. FINAL PROTECTION VERIFICATION")

assert sha(DB) == before
assert not Path(str(DB) + ".wal").exists()

for path, digest in protected.items():
    assert sha(path) == digest, path

for path, metadata in lineage["exports"].items():
    assert sha(path) == metadata["sha256"], path

for name, item in modules.items():
    assert sha(ROOT / name) == item["sha256"]

print("Database unchanged: True")
print("Version 1 preserved: True")
print("Source modules unchanged: True")

print("\n7. WRITE CALCULATION REVIEW PACKAGE")

source_path = (
    ROOT /
    "phase19b_calculation_engine_review.txt"
)

report_path = (
    ROOT /
    "phase19b_calculation_contracts.json"
)

assert not source_path.exists()
assert not report_path.exists()

with source_path.open(
    "w",
    encoding="utf-8",
) as f:

    f.write(
        "PHASE 19B.2B CALCULATION ENGINE REVIEW\n"
        "2026 RETROSPECTIVE RESEARCH ONLY\n\n"
    )

    for name, item in sorted(modules.items()):

        f.write("\n" + "=" * 80 + "\n")
        f.write("FILE: " + name + "\n")

        f.write(
            json.dumps(
                item,
                indent=2,
            )
        )

        f.write("\n" + "=" * 80 + "\n")

        f.write(
            (ROOT / name).read_text(
                encoding="utf-8-sig"
            )
        )

        f.write("\n")

result = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "database_sha256": before,
    "database_unchanged": True,
    "version1_preserved": True,
    "protected_files_verified": len(protected),
    "candidate_definitions": len(candidates),
    "source_tables_verified": len(contracts),
    "calculation_modules": modules,
    "database_schemas": schemas,
    "candidate_contracts": contracts,
    "source_review_path": str(source_path),
    "source_review_sha256": sha(source_path),
    "calculation_contracts_completed": True,
    "independent_reconstruction_completed": False,
    "expanded_features_approved_for_training": 0,
    "version2_training_executed": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "strict_temporal_validation_passed": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "upcoming_forecasts_generated": False,
}

report_path.write_text(
    json.dumps(
        result,
        indent=2,
        allow_nan=False,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("PHASE 19B.2B - CALCULATION CONTRACTS: PASS")
print("=" * 75)
print("Candidate definitions:", len(candidates))
print("Source tables verified:", len(contracts))
print("Database schemas captured:", len(schemas))
print("Calculation modules captured:", len(modules))
print("Protected files:", len(protected))
print("Version 1 preserved: True")
print("Database unchanged: True")
print("Additional training features approved: 0")
print("Version 2 training executed: False")
print("Upcoming forecasts generated: False")
print("Production authorized: False")
print("Source review:", source_path)
print("Report:", report_path)
