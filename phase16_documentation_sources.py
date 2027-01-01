from pathlib import Path
from datetime import datetime, timezone
import ast
import hashlib
import json
import sys
import importlib.metadata
import duckdb

ROOT = Path.cwd()

DB = Path(
    "data/nfl_intelligence.duckdb"
).resolve()

BASELINE = Path(
    "pre_phase18_research_database_baseline.json"
)

ACTIVATION = Path(
    "pre_phase18_database_activation.json"
)

def sha(path):

    with Path(path).open("rb") as f:

        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

def load(path):

    return json.loads(
        Path(path).read_text(
            encoding="utf-8-sig"
        )
    )

baseline = load(BASELINE)
activation = load(ACTIVATION)

before = sha(DB)

assert before == baseline[
    "database_sha256"
]

assert before == activation[
    "database_sha256_after"
]

assert activation[
    "candidate_activated"
]

assert activation[
    "activation_validation_passed"
]

assert baseline[
    "research_structural_baseline_approved"
]

assert sha(BASELINE) == activation[
    "baseline_sha256"
]

assert not Path(
    str(DB) + ".wal"
).exists()

for flag in (
    "training_authorized",
    "prediction_authorized",
    "forecast_generation_authorized",
    "production_authorized",
):

    assert baseline[flag] is False

print("=" * 75)
print("FINAL SYSTEM DOCUMENTATION SOURCE PACKAGE")
print("=" * 75)
print("Activated database fingerprint: PASS")
print("Research baseline approval: PASS")

print("\n1. SOURCE ARCHITECTURE")

modules = []
syntax_errors = []

for path in sorted(ROOT.glob("*.py")):

    try:

        source = path.read_text(
            encoding="utf-8-sig"
        )

        tree = ast.parse(source)

    except Exception as error:

        syntax_errors.append({
            "file": path.name,
            "error": repr(error),
        })

        continue

    functions = []
    classes = []
    imports = set()

    for node in tree.body:

        if isinstance(
            node,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
            ),
        ):

            functions.append({
                "name": node.name,
                "line": node.lineno,
                "signature": ast.unparse(
                    node.args
                ),
                "docstring":
                    ast.get_docstring(node),
            })

        elif isinstance(
            node,
            ast.ClassDef,
        ):

            classes.append({
                "name": node.name,
                "line": node.lineno,
                "docstring":
                    ast.get_docstring(node),
            })

        elif isinstance(node, ast.Import):

            imports.update(
                alias.name
                for alias in node.names
            )

        elif isinstance(
            node,
            ast.ImportFrom,
        ):

            if node.module:

                imports.add(node.module)

    modules.append({
        "file": path.name,
        "sha256": sha(path),
        "lines": len(source.splitlines()),
        "module_docstring":
            ast.get_docstring(tree),
        "functions": functions,
        "classes": classes,
        "imports": sorted(imports),
    })

print("Python modules:", len(modules))

print(
    "Top-level functions:",
    sum(
        len(item["functions"])
        for item in modules
    ),
)

print("Syntax errors:", len(syntax_errors))

assert not syntax_errors

print("\n2. DATABASE REFERENCE")

inventory = {}

with duckdb.connect(
    str(DB),
    read_only=True,
) as c:

    tables = c.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_catalog =
            current_database()
          AND table_schema = 'main'
          AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """).fetchall()

    assert len(tables) == 111

    for (table,) in tables:

        quoted = (
            '"' + table.replace('"', '""') + '"'
        )

        schema = c.execute(
            f"DESCRIBE {quoted}"
        ).fetchall()

        records = c.execute(
            f"SELECT COUNT(*) FROM {quoted}"
        ).fetchall()[0][0]

        inventory[table] = {
            "records": records,
            "schema": schema,
        }

    registry = c.execute("""
        SELECT *
        FROM central_feature_registry
    """).df()

    temporal = c.execute("""
        SELECT *
        FROM central_temporal_catalog
    """).df()

assert len(registry) == 7296
assert len(temporal) == 7296

total_records = sum(
    item["records"]
    for item in inventory.values()
)

assert total_records == 4474454

assert json.loads(
    json.dumps(inventory)
) == baseline["table_inventory"]

print("Database tables:", len(inventory))
print("Total table records:", total_records)
print("Registry definitions:", len(registry))
print("Baseline inventory alignment: PASS")

print("\n3. VALIDATION EVIDENCE")

report_names = [
    "phase16_local_pbp_integration.json",
    "phase16_targeted_final_regression.json",
    "phase16_database_baseline_review.json",
    "phase17_2026_final_acceptance.json",
    "pre_phase18_archive_recovery.json",
    "pre_phase18_player_rebuild.json",
    "pre_phase18_participation_rebuild.json",
    "pre_phase18_environment_loader_correction.json",
    "pre_phase18_defense_rebuild.json",
    "pre_phase18_environment_rebuild.json",
    "pre_phase18_central_rebuild.json",
    "pre_phase18_consolidated_rebuild.json",
    "pre_phase18_expanded_datasets.json",
    "pre_phase18_feature_temporal_audit.json",
    "pre_phase18_independent_reconstruction.json",
    "pre_phase18_final_candidate_acceptance.json",
    "pre_phase18_database_activation.json",
    "pre_phase18_research_database_baseline.json",
]

reports = {}
missing_reports = []

for name in report_names:

    path = Path(name)

    if not path.exists():

        missing_reports.append(name)
        continue

    reports[name] = {
        "sha256": sha(path),
        "content": load(path),
    }

print("Validation reports collected:", len(reports))
print("Missing optional reports:", missing_reports)

print("\n4. FEATURE REGISTRY SUMMARY")

registry_summary = {}

for column in (
    "source_engine",
    "feature_family",
    "source_classification",
    "integration_status",
    "candidate_feature",
    "current_game_excluded",
    "research_only",
    "pregame_feature_eligible",
    "model_training_eligible",
):

    if column in registry.columns:

        registry_summary[column] = {
            str(key): int(value)
            for key, value in registry[
                column
            ].value_counts(
                dropna=False
            ).items()
        }

temporal_summary = {}

for column in (
    "temporal_validation_status",
    "physical_column_resolved",
    "forbidden_direct_source",
    "lagged_source_indicated",
    "lineage_verified",
    "source_completion_verified",
    "source_publication_verified",
):

    if column in temporal.columns:

        temporal_summary[column] = {
            str(key): int(value)
            for key, value in temporal[
                column
            ].value_counts(
                dropna=False
            ).items()
        }

print(
    json.dumps(
        registry_summary,
        indent=2,
    )
)

print("\n5. SOFTWARE ENVIRONMENT")

packages = {}

for package in (
    "streamlit",
    "duckdb",
    "pandas",
    "numpy",
    "polars",
    "nflreadpy",
    "scikit-learn",
    "scipy",
    "pyarrow",
    "plotly",
    "pytest",
):

    try:

        packages[package] = (
            importlib.metadata.version(
                package
            )
        )

    except importlib.metadata.PackageNotFoundError:

        packages[package] = "not installed"

print("Python:", sys.version)

for name, version in packages.items():

    print(name, version)

print("\n6. DOCUMENTATION SOURCE EXPORT")

architecture = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "project_directory": str(ROOT),
    "python_version": sys.version,
    "packages": packages,
    "database_sha256": before,
    "database_tables": len(inventory),
    "database_size_bytes": DB.stat().st_size,
    "total_table_records": total_records,
    "database_inventory": inventory,
    "python_modules": len(modules),
    "modules": modules,
    "syntax_errors": syntax_errors,
    "registry_summary": registry_summary,
    "temporal_summary": temporal_summary,
    "missing_optional_reports": missing_reports,
    "research_only": True,
    "training_authorized": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
}

architecture_path = Path(
    "phase16_final_documentation_architecture.json"
)

architecture_path.write_text(
    json.dumps(
        architecture,
        indent=2,
        default=str,
    ),
    encoding="utf-8",
)

evidence_path = Path(
    "phase16_final_documentation_evidence.json"
)

evidence_path.write_text(
    json.dumps(
        reports,
        indent=2,
        default=str,
    ),
    encoding="utf-8",
)

assert sha(DB) == before

assert not Path(
    str(DB) + ".wal"
).exists()

print("\n" + "=" * 75)
print("DOCUMENTATION SOURCE PACKAGE: PASS")
print("=" * 75)
print("Database tables:", len(inventory))
print("Total table records:", total_records)
print("Python modules:", len(modules))
print("Syntax errors:", len(syntax_errors))
print("Validation reports:", len(reports))
print("Registry definitions: 7296")
print("Live database unchanged: True")
print("Training executed: False")
print("Forecast generation executed: False")
print("Architecture file:", architecture_path)
print("Evidence file:", evidence_path)
