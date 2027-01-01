from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

ROOT = Path.cwd()
DOCS = ROOT / "docs"
DB = ROOT / "data" / "nfl_intelligence.duckdb"

ARCHITECTURE = ROOT / "phase16_final_documentation_architecture.json"
EVIDENCE = ROOT / "phase16_final_documentation_evidence.json"

STAMP = datetime.now(timezone.utc).strftime(
    "%Y%m%d_%H%M%S_%f"
)

BACKUP = ROOT / "backups" / (
    "phase16_documentation_" + STAMP
)

STAGING = BACKUP / "staged_documents"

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

def table(headers, rows):

    def clean(value):

        if value is None:
            return ""

        return str(value).replace(
            "|", "\\|"
        ).replace("\n", " ")

    result = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(
            ["---"] * len(headers)
        ) + " |",
    ]

    for row in rows:

        result.append(
            "| " + " | ".join(
                clean(value) for value in row
            ) + " |"
        )

    return "\n".join(result)

def section(title, body):

    return "\n## " + title + "\n\n" + body + "\n"

def report(name):

    return evidence[name]["content"]

def document(title, body):

    return (
        "# " + title + "\n\n"
        "**Project:** NFL Intelligence\n\n"
        "**Status:** Research-only structural baseline\n\n"
        "**Generated:** "
        + datetime.now(timezone.utc).isoformat()
        + "\n\n"
        "**Database SHA256:** `"
        + before
        + "`\n\n"
        + body
        + "\n"
    )

print("=" * 75)
print("FINAL SYSTEM DOCUMENTATION GENERATION")
print("=" * 75)

print("\n1. VERIFYING DOCUMENTATION EVIDENCE")

architecture = load(ARCHITECTURE)
evidence = load(EVIDENCE)

architecture_hash = sha(ARCHITECTURE)
evidence_hash = sha(EVIDENCE)

activation = report(
    "pre_phase18_database_activation.json"
)

baseline = report(
    "pre_phase18_research_database_baseline.json"
)

expanded = report(
    "pre_phase18_expanded_datasets.json"
)

audit = report(
    "pre_phase18_feature_temporal_audit.json"
)

reconstruction = report(
    "pre_phase18_independent_reconstruction.json"
)

acceptance = report(
    "pre_phase18_final_candidate_acceptance.json"
)

archive = report(
    "pre_phase18_archive_recovery.json"
)

regression = report(
    "phase16_targeted_final_regression.json"
)

previous_baseline = report(
    "phase16_database_baseline_review.json"
)

before = sha(DB)

assert before == architecture["database_sha256"]
assert before == baseline["database_sha256"]
assert before == activation["database_sha256_after"]

assert not Path(str(DB) + ".wal").exists()

assert len(evidence) == 18
assert architecture["python_modules"] == 270
assert not architecture["syntax_errors"]
assert not architecture["missing_optional_reports"]

assert activation["candidate_activated"]
assert activation["activation_validation_passed"]
assert activation["research_structural_baseline_approved"]

assert architecture["database_tables"] == 111
assert architecture["total_table_records"] == 4474454

assert activation["completed_games"] == 208
assert activation["player_records"] == 4725
assert activation["recovered_player_records"] == 23

assert reconstruction["independent_comparisons"] == 112728
assert reconstruction["comparison_mismatches"] == 0
assert reconstruction["position_specific_features"] == 95
assert reconstruction["unmatched_temporal_features"] == 5952

assert activation["approved_training_features"] == 0

for flag in (
    "training_authorized",
    "prediction_authorized",
    "forecast_generation_authorized",
    "production_authorized",
):

    assert activation[flag] is False
    assert baseline[flag] is False
    assert architecture[flag] is False

for name, item in evidence.items():

    path = ROOT / name

    assert path.exists(), name
    assert sha(path) == item["sha256"], name

print("Validation reports verified:", len(evidence))
print("Activated database fingerprint: PASS")
print("Research-only authorization: PASS")

print("\n2. VERIFYING SOURCE INVENTORY")

modules = architecture["modules"]

for module in modules:

    path = ROOT / module["file"]

    assert path.exists(), module["file"]
    assert sha(path) == module["sha256"], module["file"]

function_count = sum(
    len(module["functions"])
    for module in modules
)

assert function_count == 1289

print("Python modules verified:", len(modules))
print("Top-level functions:", function_count)

inventory = architecture["database_inventory"]

assert len(inventory) == 111

assert sum(
    item["records"]
    for item in inventory.values()
) == 4474454

registry = architecture["registry_summary"]
temporal = architecture["temporal_summary"]

assert sum(
    registry["source_engine"].values()
) == 7296

assert registry[
    "model_training_eligible"
]["False"] == 7296

assert registry[
    "pregame_feature_eligible"
]["False"] == 7296

print("Database inventory: PASS")
print("Feature registry: PASS")

print("\n3. PREPARING DOCUMENTATION")

documents = {}

restrictions = table(
    ["Capability", "Authorization"],
    [
        ["Historical descriptive research", "Allowed"],
        ["Read-only website inspection", "Allowed"],
        ["Model training", "Disabled"],
        ["Player prediction generation", "Disabled"],
        ["Forecast generation", "Disabled"],
        ["Production deployment", "Disabled"],
        ["External downloads", "Separate approval required"],
        ["Database maintenance", "Separate approval required"],
    ],
)

limitations = """
- Historical source publication timestamps remain unverified.
- Historical game completion timestamps remain unverified.
- The reference cutoff is 60 minutes before kickoff.
- A reference cutoff does not prove historical source availability.
- Independent reconstruction validates only the selected 95
  position-specific feature definitions.
- The complete expanded feature matrix has not received independent
  temporal equivalence validation.
- 5,952 position-feature definitions lack matching temporal catalog
  entries and remain quarantined.
- These consist of 192 explosive-defense and 1,296 situational-defense
  definitions per position.
- Advanced defensive coverage and front feature blocks are unavailable
  in the current expanded 2026 exports.
- Actual route participation and other unavailable observations must
  not be fabricated or replaced with misleading zero values.
- Historical player-game selection introduces participant-selection
  bias because actual participants are identified retrospectively.
- The 2026 research sample is small relative to the number of
  candidate feature definitions.
- No feature is approved for model training or pregame prediction.
- Historical reconstruction is not a calibrated predictive model.
- The earlier database fingerprint discrepancy was not independently
  resolved through complete original row-value equivalence.
- Manual website acceptance remains outstanding.
"""

system_metrics = table(
    ["Metric", "Value"],
    [
        ["Python modules", len(modules)],
        ["Top-level functions", function_count],
        ["Database tables", len(inventory)],
        ["Total table records", 4474454],
        ["Database bytes", architecture["database_size_bytes"]],
        ["Central feature definitions", 7296],
        ["2026 completed games", 208],
        ["2026 player-game records", 4725],
        ["Recovered player-game records", 23],
        ["Verified dataset exports", 60],
        ["Independent comparisons", 112728],
        ["Comparison mismatches", 0],
        ["Approved training features", 0],
    ],
)

evidence_index = table(
    ["Evidence file", "SHA256"],
    [
        [name, item["sha256"]]
        for name, item in evidence.items()
    ],
)

# -------------------------------------------------
# DOCUMENT 1: SYSTEM ARCHITECTURE
# -------------------------------------------------

body = """
NFL Intelligence is a local Python and Streamlit football
research platform backed by DuckDB.

The historical archive covers 2016-2026. The current
player-performance model-development scope is restricted
to 2026 research data.

The activated baseline establishes structural integrity,
not predictive accuracy or production readiness.
"""

body += section("System inventory", system_metrics)

body += section(
    "Architecture and data flow",
    """
```text
Local NFL source archives
          |
          v
Schedule and identity reconciliation
          |
          v
Player historical actuals
          |
          +--> Player performance features
          |
          +--> Participation and opportunity features
          |
          +--> Opponent-defense features
          |
          +--> Game-environment features
          |
          v
Central feature registry and matchup context
          |
          v
Temporal metadata and feature-quality audits
          |
          v
Position-specific research datasets
          |
          +--> Historical descriptive dashboards
          |
          +--> Independent reconstruction
          |
          v
Authorization boundary
          |
          +--> Model training: DISABLED
          +--> Prediction generation: DISABLED
          +--> Forecast generation: DISABLED
          +--> Production: DISABLED
```

The diagram represents logical dependencies rather than a
complete runtime call graph.
"""
)

body += section(
    "Software environment",
    table(
        ["Package", "Version"],
        architecture["packages"].items(),
    ),
)

body += section(
    "Source module inventory",
    table(
        ["Module", "Lines", "Functions", "Classes"],
        [
            [
                module["file"],
                module["lines"],
                len(module["functions"]),
                len(module["classes"]),
            ]
            for module in modules
        ],
    ),
)

body += section(
    "Module interfaces",
    """
The following inventory is extracted from top-level Python
definitions. Presence in the inventory does not establish
that a module is reachable from the website or authorized
for execution. Recovery scripts and historical source
copies may also appear.
"""
)

for module in modules:

    body += "\n### `" + module["file"] + "`\n\n"

    if module["module_docstring"]:

        body += module["module_docstring"] + "\n\n"

    body += (
        "Source SHA256: `"
        + module["sha256"]
        + "`\n\n"
    )

    body += (
        "Imports: "
        + ", ".join(module["imports"])
        + "\n\n"
    )

    if module["functions"]:

        body += table(
            ["Function", "Line", "Signature"],
            [
                [
                    function["name"],
                    function["line"],
                    function["signature"],
                ]
                for function in module["functions"]
            ],
        )

        body += "\n"

    if module["classes"]:

        body += "\nClasses: " + ", ".join(
            item["name"]
            for item in module["classes"]
        ) + "\n"

body += section("Authorization boundary", restrictions)

documents["SYSTEM_ARCHITECTURE.md"] = document(
    "System Architecture",
    body,
)

# -------------------------------------------------
# DOCUMENT 2: INTEGRATED TOOLS
# -------------------------------------------------

body = """
This document describes implemented research capabilities
and identifies restricted statistical-model infrastructure.

Implemented code is not equivalent to verified live
website functionality. Interactive acceptance is pending.
"""

body += section(
    "Statistical engines",
    table(
        ["Engine", "Registry definitions", "Research scope"],
        [
            [
                "Player performance",
                registry["source_engine"]["player"],
                "Production, rolling history, variability, role",
            ],
            [
                "Player participation",
                registry["source_engine"]["participation"],
                "Snaps, depth, injuries, opportunity, lagged context",
            ],
            [
                "Opponent defense",
                registry["source_engine"]["defense"],
                "Position matchups, efficiency, explosive and situational",
            ],
            [
                "Game environment",
                registry["source_engine"]["environment"],
                "Pace, volume, tendencies, schedule, personnel, weather",
            ],
        ],
    ),
)

body += section(
    "Website navigation acceptance scope",
    table(
        ["Page or section", "Intended capability"],
        [
            ["Games", "Schedules and completed-game information"],
            ["Statistics - Teams", "Team statistical research"],
            ["Statistics - Players", "Player statistical research"],
            ["Statistics - Game Efficiency", "Historical efficiency"],
            ["Statistics - Forecasts", "Restricted forecast interface"],
            ["Statistics - Research Tools", "Historical research metrics"],
            ["Rosters", "Local roster information"],
            ["Research Lab", "Research and simulation interfaces"],
            ["Data Quality", "Coverage and integrity information"],
            ["Upcoming Game Predictor", "Restricted upcoming-game interface"],
            ["Player Prediction Dashboard", "Research and eligibility information"],
            ["Individual Player Analysis", "Historical player analysis"],
        ],
    ),
)

body += section(
    "Research and dashboard module catalog",
    table(
        ["Module", "Functions", "Module description"],
        [
            [
                module["file"],
                len(module["functions"]),
                module["module_docstring"] or "",
            ]
            for module in modules
            if any(
                token in module["file"]
                for token in (
                    "dashboard",
                    "research",
                    "efficiency",
                    "matchup",
                    "simulation",
                    "probability",
                    "prediction",
                )
            )
        ],
    ),
)

body += section(
    "Restricted infrastructure",
    """
Position-specific model definitions, historical evaluation,
simulation, distribution, uncertainty, probability and
prediction-storage infrastructure may exist in source code.

No trained or calibrated player prediction model has been
accepted under this baseline. No operational forecast
generation is authorized.
"""
)

body += section("Known limitations", limitations)

documents["INTEGRATED_TOOLS.md"] = document(
    "Integrated Tools",
    body,
)

# -------------------------------------------------
# DOCUMENT 3: DATABASE REFERENCE
# -------------------------------------------------

body = """
The database inventory below is derived from the verified
activated database snapshot.

Total table records include raw, derived, repeated,
historical and metadata records. They must not be
interpreted as independent model-training observations.
"""

body += section(
    "Database summary",
    system_metrics,
)

body += section(
    "Table inventory",
    table(
        ["Table", "Records", "Columns"],
        [
            [
                name,
                item["records"],
                len(item["schema"]),
            ]
            for name, item in inventory.items()
        ],
    ),
)

body += section(
    "Complete database schemas",
    "Column metadata is taken from DuckDB DESCRIBE output.",
)

for name, item in inventory.items():

    body += "\n### `" + name + "`\n\n"

    body += (
        "Records: "
        + str(item["records"])
        + "\n\n"
    )

    body += table(
        [
            "Column",
            "Data type",
            "Nullable",
            "Key",
            "Default",
            "Extra",
        ],
        item["schema"],
    )

    body += "\n"

body += section(
    "Identity and archive version rules",
    """
Player-game integration uses:

- season
- game_id
- player_id
- team_normalized

Archive consumers must select the accepted source version
rather than combine multiple versions of the same plays.

Supplemental play-by-play data must be aligned with the
selected primary source fingerprint.

Missing values must remain distinguishable from observed
zero values.
"""
)

documents["DATABASE_REFERENCE.md"] = document(
    "Database Reference",
    body,
)

# -------------------------------------------------
# DOCUMENT 4: FEATURE REGISTRY
# -------------------------------------------------

body = """
The central registry contains 7,296 definitions.
Of these, 6,836 are marked as candidate features.

Candidate status is not training approval.

The expanded research exports contain 7,980 feature
definitions per position because category-expanded
definitions differ from the central base registry.
"""

for name, counts in registry.items():

    body += section(
        name.replace("_", " ").title(),
        table(
            ["Classification", "Definitions"],
            counts.items(),
        ),
    )

body += section(
    "Temporal catalog summary",
    "The following counts describe recorded metadata, "
    "not independent proof of historical availability.",
)

for name, counts in temporal.items():

    body += "\n### " + name.replace(
        "_", " "
    ).title() + "\n\n"

    body += table(
        ["Classification", "Definitions"],
        counts.items(),
    )

    body += "\n"

body += section(
    "Expanded 2026 feature blocks",
    table(
        ["Feature block", "Definitions per position"],
        [
            ["Player", 2217],
            ["Participation", 599],
            ["Defense", 1380],
            ["Environment", 2296],
            ["Defense coverage", 0],
            ["Defense front", 0],
            ["Defense explosive", 192],
            ["Defense situational", 1296],
            ["Total", 7980],
        ],
    ),
)

body += section(
    "Position-specific feature coverage",
    table(
        [
            "Position",
            "Player-game records",
            "Observed definitions",
            "Entirely missing definitions",
            "Reconstructed definitions",
        ],
        [
            ["QB", 490, 7681, 299, 22],
            ["RB", 1254, 7715, 265, 29],
            ["WR", 1921, 7732, 248, 22],
            ["TE", 1060, 7618, 362, 22],
        ],
    ),
)

body += section(
    "Research dataset targets",
    table(
        ["Position", "Selected outcome targets"],
        [
            ["QB", "Passing yards, passing TDs, rushing yards"],
            ["RB", "Rushing yards, receiving yards, receptions, rushing TDs"],
            ["WR", "Receiving yards, receptions, receiving TDs"],
            ["TE", "Receiving yards, receptions, receiving TDs"],
        ],
    ),
)

body += section(
    "Chronological research partitions",
    table(
        ["Partition", "Weeks", "Player-game records"],
        [
            ["Initial history", "1-4", 1453],
            ["Development", "5-9", 1622],
            ["Validation", "10-12", 977],
            ["Reserved evaluation", "13-14", 673],
        ],
    ),
)

body += section(
    "Feature governance",
    """
- Preserve identity keys separately from statistical inputs.
- Preserve outcome labels separately from candidate features.
- Do not include current-game outcomes in historical inputs.
- Do not infer publication availability from game ordering.
- Do not use sportsbook prices, spreads, totals or vegas_wp
  as model inputs.
- Keep missing and quarantined features explicitly identified.
- Do not change eligibility flags without separate review.
- Fit future preprocessing only within authorized development
  partitions.
- Reserved evaluation data must not guide model selection.

The reserved partition designation does not independently
establish that its outcomes have never been inspected.
"""
)

body += section("Known limitations", limitations)

documents["FEATURE_REGISTRY.md"] = document(
    "Feature Registry",
    body,
)

# -------------------------------------------------
# DOCUMENT 5: OPERATING GUIDE
# -------------------------------------------------

body = """
The website currently operates under a research-only
structural baseline.

The following startup instructions are reserved for the
approved manual website acceptance procedure.
"""

body += section(
    "Local environment",
    """
```powershell
Set-Location "$HOME\\nfl-intelligence"
.\\.venv\\Scripts\\Activate.ps1
```

Use the existing virtual environment. Do not reinstall
packages or refresh external data automatically.
"""
)

body += section(
    "Verify database fingerprint",
    """
```powershell
Get-FileHash .\\data\\nfl_intelligence.duckdb -Algorithm SHA256
Test-Path .\\data\\nfl_intelligence.duckdb.wal
```

The fingerprint must match the approved baseline.
The WAL existence check must return False before startup.
"""
)

body += section(
    "Start the local website",
    """
Disconnect external internet access for the protected
manual acceptance session.

```powershell
python -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open:

http://127.0.0.1:8501

Use only descriptive research and inspection controls.
Do not invoke training, forecast, refresh or maintenance
actions during acceptance.
"""
)

body += section(
    "Shutdown",
    """
Press Ctrl+C in the Streamlit terminal.

After shutdown, verify the database fingerprint again
and confirm no WAL file remains.

If the fingerprint changes unexpectedly, stop further
operation and investigate before approving a new baseline.
"""
)

body += section("Operating restrictions", restrictions)

documents["OPERATING_GUIDE.md"] = document(
    "Operating Guide",
    body,
)

# -------------------------------------------------
# DOCUMENT 6: MAINTENANCE GUIDE
# -------------------------------------------------

body = """
Maintenance is a separate, explicitly authorized activity.
Normal research operation must not perform database
rebuilds, ingestion or external downloads.
"""

body += section(
    "Approved database baseline",
    """
Database: `data/nfl_intelligence.duckdb`

Baseline evidence:
`pre_phase18_research_database_baseline.json`

Activation evidence:
`pre_phase18_database_activation.json`
"""
)

body += section(
    "Verified rollback backup",
    "Path: `" + activation["rollback_path"] + "`\n\n"
    "SHA256: `" + activation["rollback_sha256"] + "`\n\n"
    "The rollback copy predates final consolidated activation. "
    "Restoring it would also remove the final integrated "
    "participation, defense, environment and central updates "
    "from the live database."
)

body += section(
    "Maintenance procedure",
    """
1. Obtain explicit approval for the maintenance scope.
2. Stop Streamlit and other database users.
3. Verify the live database fingerprint and WAL status.
4. Create and verify a complete backup.
5. Perform changes on a separate candidate database.
6. Validate schemas, identity keys and record counts.
7. Validate unaffected historical partitions.
8. Refresh dependent source manifests and fingerprints.
9. Verify feature eligibility restrictions.
10. Obtain explicit approval before candidate activation.
11. Activate using a staged, validated database copy.
12. Verify the activated database and preserve rollback evidence.

Never overwrite the approved database simply because a
candidate build completed without an exception.
"""
)

body += section(
    "Dependency rebuild order",
    """
1. Primary source archive and schedule reconciliation.
2. Player historical actuals and performance features.
3. Participation and opportunity features.
4. Opponent-defense features.
5. Game-environment features.
6. Central feature context and registry metadata.
7. Source manifests and dependency fingerprints.
8. Position-specific research exports.
9. Structural and temporal evidence review.
"""
)

body += section(
    "Source archive recovery",
    table(
        ["Metric", "Value"],
        [
            ["Recovered game", archive["recovered_game"]],
            ["Recovered plays", archive["recovered_plays"]],
            ["Latest archive plays", archive["latest_archive_plays"]],
            ["Latest archive games", archive["latest_archive_games"]],
            ["Duplicate keys", archive["duplicate_keys"]],
            ["Missing scored games", archive["missing_scored_games"]],
        ],
    ),
)

body += section(
    "Shared statistical filtering",
    """
For research metrics governed by the shared garbage-time
policy, exclude fourth- and third-quarter plays with
win probability below 0.10 or above 0.90.

Include overtime and retain null win probability values
with appropriate coverage accounting.

Do not silently assume every historical feature engine
has been independently proven numerically equivalent
to the shared filter.
"""
)

body += section("Authorization restrictions", restrictions)

documents["MAINTENANCE_GUIDE.md"] = document(
    "Maintenance Guide",
    body,
)

# -------------------------------------------------
# DOCUMENT 7: PERFORMANCE REPORT
# -------------------------------------------------

body = """
This report distinguishes software validation from
statistical prediction performance.

No predictive-model accuracy results exist under the
approved research-only baseline.
"""

body += section(
    "Measured validation results",
    table(
        ["Measure", "Result"],
        [
            ["Targeted regression tests collected", regression["collected"]],
            ["Targeted regression tests passed", regression["passed"]],
            ["Targeted regression tests failed", regression["failed"]],
            ["Targeted regression elapsed seconds", regression["elapsed_seconds"]],
            ["Earlier website regression tests passed", regression["previous_website_tests_passed"]],
            ["Full test suite completed", regression["full_suite_completed"]],
            ["Database eligibility checks", activation["database_eligibility_checks"]],
            ["Independent feature comparisons", 112728],
            ["Independent comparison mismatches", 0],
            ["Syntax errors in source inventory", 0],
        ],
    ),
)

body += section(
    "Independent reconstruction by position",
    table(
        [
            "Position",
            "Records",
            "Features",
            "Comparisons",
            "Mismatches",
        ],
        [
            ["QB", 490, 22, 10780, 0],
            ["RB", 1254, 29, 36366, 0],
            ["WR", 1921, 22, 42262, 0],
            ["TE", 1060, 22, 23320, 0],
            ["Total", 4725, 95, 112728, 0],
        ],
    ),
)

body += section(
    "Regression evidence limitations",
    """
The 38 targeted regression tests and earlier 12 website
tests were performed before final consolidated activation.

They provide historical software validation evidence,
not a new full-suite result against the activated database.

No fresh interactive page latency measurements, memory
benchmarks or load-testing results are claimed.
"""
)

body += section(
    "Predictive performance",
    table(
        ["Metric", "Status"],
        [
            ["Mean absolute error", "Not evaluated"],
            ["Root mean squared error", "Not evaluated"],
            ["Out-of-sample bias", "Not evaluated"],
            ["Prediction interval coverage", "Not evaluated"],
            ["Probability calibration", "Not evaluated"],
            ["Production reliability", "Not evaluated"],
        ],
    ),
)

body += section("Outstanding limitations", limitations)

documents["PERFORMANCE_REPORT.md"] = document(
    "Performance Report",
    body,
)

# -------------------------------------------------
# DOCUMENT 8: OPERATIONAL READINESS
# -------------------------------------------------

body = """
The approved baseline is structurally accepted for
research-only use.

It is not approved for model training, operational
prediction, forecast generation or production deployment.
"""

body += section(
    "Readiness assessment",
    table(
        ["Component", "Status"],
        [
            ["Source archive recovery", "Complete"],
            ["Player feature rebuild", "Complete"],
            ["Participation rebuild", "Complete"],
            ["Defense rebuild", "Complete"],
            ["Environment rebuild", "Complete"],
            ["Central integration", "Complete"],
            ["Source manifest reconciliation", "Complete"],
            ["Expanded research exports", "Complete"],
            ["Feature metadata audit", "Complete"],
            ["Selected independent reconstruction", "Complete"],
            ["Structural candidate acceptance", "Complete"],
            ["Database activation", "Complete"],
            ["Research baseline approval", "Complete"],
            ["Historical temporal verification", "Unresolved"],
            ["Full expanded-feature equivalence", "Unverified"],
            ["Manual website acceptance", "Pending"],
            ["Approved training features", "0"],
            ["Model training", "Disabled"],
            ["Predictive evaluation", "Not started"],
            ["Production deployment", "Disabled"],
        ],
    ),
)

body += section("Scientific limitations", limitations)

body += section(
    "Remaining development phases",
    table(
        ["Phase", "Scope"],
        [
            ["18", "Authorized statistical model development"],
            ["19", "Chronological predictive evaluation"],
            ["20", "Uncertainty and distribution validation"],
            ["21", "Upcoming player projection infrastructure"],
            ["22", "Prediction tracking and controlled updates"],
            ["23", "Final operational readiness and release review"],
        ],
    ),
)

body += section(
    "Required decisions before model development",
    """
Separate authorization is required for any model training.

Historical research with reconstructed lagged inputs must
remain distinct from strict historical pregame validation.

A retrospective research authorization would not establish
historical publication evidence or automatically authorize
live predictions.

Future model development must use a defensible feature
subset, appropriate sample-size controls, chronological
evaluation and explicit participant-selection limitations.
"""
)

body += section("Authorization restrictions", restrictions)

documents["OPERATIONAL_READINESS.md"] = document(
    "Operational Readiness",
    body,
)

# -------------------------------------------------
# DOCUMENT 9: FINAL ACCEPTANCE REPORT
# -------------------------------------------------

body = """
## Acceptance decision

The consolidated database was structurally accepted,
explicitly approved for activation and successfully
activated on December 17, 2026.

The acceptance scope is limited to the research-only
structural baseline.

Manual website acceptance and scientific temporal
verification are not included in this completed decision.
"""

body += section("Accepted system inventory", system_metrics)

body += section(
    "Recovery and activation results",
    table(
        ["Check", "Result"],
        [
            ["Completed 2026 games", "208"],
            ["Recovered player-game records", "23"],
            ["Expanded dataset exports", "52"],
            ["Independent baseline exports", "8"],
            ["Position-feature metadata definitions audited", "31,920"],
            ["Independent reconstructed features", "95"],
            ["Independent comparisons", "112,728"],
            ["Comparison mismatches", "0"],
            ["Database eligibility checks", "139"],
            ["Candidate activation", "PASS"],
            ["Research structural baseline approval", "PASS"],
            ["Original candidate preservation", "PASS"],
            ["Original backup preservation", "PASS"],
            ["Rollback backup verification", "PASS"],
            ["Rollback required", "No"],
            ["Outstanding WAL files at activation", "0"],
        ],
    ),
)

body += section(
    "Accepted database fingerprint",
    "`" + before + "`",
)

body += section(
    "Earlier baseline discrepancy",
    """
The earlier Phase 16 fingerprint discrepancy was not
independently resolved through full original row-value
equivalence.

The new baseline was approved after subsequent recovery,
structural validation, candidate preservation and explicit
activation approval. That approval does not retroactively
prove equivalence with the earlier original database.
"""
)

body += section("Outstanding limitations", limitations)

body += section("Authorization restrictions", restrictions)

body += section(
    "Validation evidence index",
    evidence_index,
)

body += section(
    "Acceptance conclusion",
    """
Structural database recovery and activation are accepted.

This documentation records the accepted baseline and
its restrictions. Final manual website acceptance remains
pending.

No claim of trained-model readiness, calibrated
probabilities, predictive accuracy or production
authorization is made.
"""
)

documents["FINAL_ACCEPTANCE_REPORT.md"] = document(
    "Final Acceptance Report",
    body,
)

# -------------------------------------------------
# STAGE AND VALIDATE ALL DOCUMENTS
# -------------------------------------------------

print("\n4. STAGING DOCUMENTATION")

assert len(documents) == 9

BACKUP.mkdir(
    parents=True,
    exist_ok=False,
)

STAGING.mkdir(
    parents=True,
    exist_ok=False,
)

DOCS.mkdir(
    parents=True,
    exist_ok=True,
)

originals = {}
manifest = {}

for name, content in documents.items():

    target = DOCS / name
    staged = STAGING / name

    assert content.startswith("# ")
    assert len(content) > 1000
    assert before in content

    if target.exists():

        saved = BACKUP / name

        shutil.copy2(
            target,
            saved,
        )

        assert sha(target) == sha(saved)

        originals[name] = sha(saved)

    staged.write_text(
        content,
        encoding="utf-8",
    )

    assert staged.read_text(
        encoding="utf-8"
    ) == content

    manifest[name] = {
        "sha256": sha(staged),
        "size_bytes": staged.stat().st_size,
        "lines": len(content.splitlines()),
    }

    print(
        name,
        "| lines:",
        manifest[name]["lines"],
        "| staged: PASS",
    )

assert sha(DB) == before
assert sha(ARCHITECTURE) == architecture_hash
assert sha(EVIDENCE) == evidence_hash

assert not Path(str(DB) + ".wal").exists()

# -------------------------------------------------
# PUBLISH DOCUMENTS WITH ROLLBACK
# -------------------------------------------------

print("\n5. INSTALLING DOCUMENTATION")

installed = []

try:

    for name in documents:

        staged = STAGING / name
        target = DOCS / name

        temporary = DOCS / (
            name + "." + STAMP + ".tmp"
        )

        shutil.copy2(
            staged,
            temporary,
        )

        assert sha(temporary) == manifest[name]["sha256"]

        temporary.replace(target)

        installed.append(name)

        assert sha(target) == manifest[name]["sha256"]

        print(name, "| PASS")

    assert len(installed) == 9

    assert sha(DB) == before
    assert sha(ARCHITECTURE) == architecture_hash
    assert sha(EVIDENCE) == evidence_hash

    assert not Path(str(DB) + ".wal").exists()

    for module in modules:

        assert sha(
            ROOT / module["file"]
        ) == module["sha256"]

    for name, item in evidence.items():

        assert sha(
            ROOT / name
        ) == item["sha256"]

    result = {
        "created_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "documentation_directory": str(
            DOCS.resolve()
        ),
        "documentation_backup": str(
            BACKUP.resolve()
        ),
        "documentation_files": manifest,
        "documents_created": len(installed),
        "previous_documents_preserved": originals,
        "architecture_source_sha256": architecture_hash,
        "evidence_source_sha256": evidence_hash,
        "validation_reports_verified": len(evidence),
        "source_modules_verified": len(modules),
        "top_level_functions": function_count,
        "database_tables": len(inventory),
        "total_table_records": 4474454,
        "database_sha256": before,
        "database_unchanged": True,
        "source_modules_unchanged": True,
        "validation_reports_unchanged": True,
        "wal_exists_after": False,
        "research_structural_baseline_approved": True,
        "phase16_documentation_completed": True,
        "manual_website_acceptance_confirmed": False,
        "strict_temporal_validation_passed": False,
        "historical_publication_verified": False,
        "historical_completion_verified": False,
        "approved_training_features": 0,
        "training_authorized": False,
        "prediction_authorized": False,
        "forecast_generation_authorized": False,
        "production_authorized": False,
        "model_training_executed": False,
        "forecast_generation_executed": False,
    }

    result_path = ROOT / (
        "phase16_final_documentation_completion.json"
    )

    temporary_report = ROOT / (
        "phase16_final_documentation_completion."
        + STAMP
        + ".tmp"
    )

    temporary_report.write_text(
        json.dumps(
            result,
            indent=2,
        ),
        encoding="utf-8",
    )

    temporary_report.replace(result_path)

except BaseException:

    print("\nDOCUMENTATION INSTALLATION FAILED")

    for name in reversed(installed):

        target = DOCS / name

        if name in originals:

            shutil.copy2(
                BACKUP / name,
                target,
            )

            assert sha(target) == originals[name]

        else:

            target.unlink(
                missing_ok=True
            )

    print("Installed documentation rollback: PASS")

    raise

print("\n" + "=" * 75)
print("FINAL SYSTEM DOCUMENTATION: PASS")
print("=" * 75)

print("Documentation files:", len(installed))
print("Validation reports verified:", len(evidence))
print("Python modules verified:", len(modules))
print("Database tables:", len(inventory))
print("Total table records: 4474454")
print("Central feature definitions: 7296")
print("Previous documentation preserved: True")
print("Source modules unchanged: True")
print("Validation reports unchanged: True")
print("Live database unchanged: True")
print("Outstanding WAL files: 0")
print("Phase 16 documentation completed: True")
print("Manual website acceptance completed: False")
print("Historical temporal verification: False")
print("Approved training features: 0")
print("Training authorized: False")
print("Prediction authorized: False")
print("Forecast generation authorized: False")
print("Production authorized: False")
print("Training executed: False")
print("Forecast generation executed: False")
print("Documentation directory:", DOCS.resolve())
print("Backup directory:", BACKUP.resolve())
print("Report:", result_path)
