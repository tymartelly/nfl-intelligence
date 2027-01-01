from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import ast
import shutil
import subprocess
import sys
import socket
import pandas as pd

ROOT = Path.cwd()
DB = ROOT / "data/nfl_intelligence.duckdb"

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def load(name):
    return json.loads(
        (ROOT / name).read_text(encoding="utf-8-sig")
    )

def deny_network(*args, **kwargs):
    raise RuntimeError("Network prohibited")

socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

print("=" * 75)
print("PHASE 19B - CONSOLIDATED FEATURE RECOVERY")
print("=" * 75)

screening = load(
    "phase19b_expanded_feature_screening.json"
)

previous = load(
    "phase19b_defense_environment_reconstruction.json"
)

participation = load(
    "phase19b_participation_reconstruction_corrected.json"
)

lineage = load(
    "phase19b_lineage_preparation.json"
)

before = sha(DB)

assert before == screening["database_sha256"]
assert before == previous["database_sha256"]
assert before == participation["database_sha256"]
assert before == lineage["database_sha256"]

assert previous["reconstruction_matches"] == 5000
assert participation["participation_reconstruction_matches"] == 484
assert not Path(str(DB) + ".wal").exists()

protected = screening["protected_files"]

def verify_integrity():

    assert sha(DB) == before
    assert not Path(str(DB) + ".wal").exists()

    for path, digest in protected.items():
        assert sha(path) == digest, path

    for report in (
        previous,
        participation,
        lineage,
    ):
        for path, item in report["exports"].items():
            assert sha(path) == item["sha256"], path

verify_integrity()

print("\n1. INTEGRITY VERIFICATION: PASS")

original = (
    ROOT /
    "phase19b_defense_environment_reconstruction.py"
)

corrected = (
    ROOT /
    "phase19b_weighted_feature_reconstruction.py"
)

original_report = (
    ROOT /
    "phase19b_defense_environment_reconstruction.json"
)

new_report = (
    ROOT /
    "phase19b_weighted_feature_reconstruction.json"
)

original_hash = sha(original)
original_report_hash = sha(original_report)

stamp = datetime.now(
    timezone.utc
).strftime("%Y%m%d_%H%M%S_%f")

print("\n2. WEIGHTED FEATURE RECOVERY")

if not new_report.exists():

    backup = (
        ROOT /
        "backups" /
        ("phase19b_weighted_recovery_" + stamp)
    )

    backup.mkdir(
        parents=True,
        exist_ok=False,
    )

    shutil.copy2(
        original,
        backup / original.name,
    )

    shutil.copy2(
        original_report,
        backup / original_report.name,
    )

    source = original.read_text(
        encoding="utf-8-sig"
    )

    def replace_once(old, new):

        global source

        count = source.count(old)

        assert count == 1, (
            "Unexpected source contract",
            old,
            count,
        )

        source = source.replace(
            old,
            new,
            1,
        )

    replace_once(
        '(last_[358]|season)_(.+)_',
        '(last_[358]|season)_(.+?)_',
    )

    replace_once(
        'assert len(selected) == 5948',
        '''
assert len(selected) == 5948

previous = load(
    "phase19b_defense_environment_reconstruction.json"
)

assert previous["reconstruction_matches"] == 5000
assert previous["unmatched_definitions"] == 948
assert previous["database_sha256"] == before

for path, item in previous["exports"].items():
    assert sha(path) == item["sha256"]

previous_results = pd.read_csv(
    Path(previous["output_directory"])
    / "position_reconstruction_results.csv"
)

pending = previous_results.loc[
    previous_results["status"].ne(
        "reconstruction_match"
    ),
    ["position", "feature_name"],
]

assert len(pending) == 948

selected = selected.merge(
    pending,
    on=["position", "feature_name"],
    how="inner",
    validate="one_to_one",
)

assert len(selected) == 948
'''
    )

    replace_once(
        'history = frames[table].copy()\n\nkeys = [',
        'history = frames.get(table, pd.DataFrame()).copy()\n\nkeys = [',
    )

    replace_once(
        'assert not history.duplicated(keys).any()\n\n'
        'assert "opponent_team" in history.columns',
        '''
if opponent.empty:
    history = pd.DataFrame(
        columns=keys + ["opponent_team"]
    )

assert not history.duplicated(keys).any()
assert "opponent_team" in history.columns
'''
    )

    replace_once(
        'assert len(results) == 5948',
        'assert len(results) == 948',
    )

    replace_once(
        '"independent_reconstruction_" + stamp',
        '"weighted_reconstruction_" + stamp',
    )

    old_report_reference = '"phase19b_defense_environment_reconstruction.json"\n)'
    new_report_reference = '"phase19b_weighted_feature_reconstruction.json"\n)'

    assert source.count(old_report_reference) == 2

    # Preserve the previous report reference.
    # Replace only the final output report path.
    head, tail = source.rsplit(old_report_reference, 1)
    source = head + new_report_reference + tail

    assert source.count(old_report_reference) == 1
    assert source.count(new_report_reference) == 1

    replace_once(
        '"participation_candidates_pending": 616,',
        '''
    "previous_defense_environment_matches": 5000,
    "previous_participation_matches": 484,
    "combined_reconstruction_matches": 5484 + matched,
    "combined_pending_definitions": 1080 - matched,
    "participation_candidates_pending": 132,
'''
    )

    source = source.replace(
        "Participation candidates pending: 616",
        "Snap history candidates pending: 132",
    )

    source = source.replace(
        "PHASE 19B.2C.1",
        "PHASE 19B.2C.6",
    )

    replace_once(
        'stamp = datetime.now(\n    timezone.utc\n)',
        '''
for path, item in previous["exports"].items():
    assert sha(path) == item["sha256"]

stamp = datetime.now(
    timezone.utc
)'''
    )

    ast.parse(source)

    if corrected.exists():

        shutil.copy2(
            corrected,
            backup / corrected.name,
        )

    corrected.write_text(
        source,
        encoding="utf-8",
    )

    assert sha(original) == original_hash
    assert sha(original_report) == original_report_hash

    print("Weighted parser corrected.")
    print("Targeted definitions: 948")
    print("Previous results preserved.")

    subprocess.run(
        [
            sys.executable,
            "-u",
            str(corrected),
        ],
        cwd=str(ROOT),
        check=True,
    )

else:

    print(
        "Existing weighted reconstruction report found."
    )

weighted = load(
    "phase19b_weighted_feature_reconstruction.json"
)

assert weighted["database_sha256"] == before
assert weighted["database_unchanged"]
assert weighted["candidate_definitions"] == 948

for path, item in weighted["exports"].items():
    assert sha(path) == item["sha256"]

weighted_matches = int(
    weighted["reconstruction_matches"]
)

assert 0 <= weighted_matches <= 948

combined = 5484 + weighted_matches

print("\nWeighted matches:", weighted_matches)
print("Combined reconstruction matches:", combined)

print("\n3. RAW SNAP SOURCE PREPARATION")

snap_path = (
    ROOT /
    "data/participation/raw/snap_counts_2026.parquet"
)

assert snap_path.exists()

snap_hash = sha(snap_path)

snap = pd.read_parquet(snap_path)

print("Snap archive records:", len(snap))
print("Snap archive columns:", len(snap.columns))

if "season" in snap.columns:
    assert set(snap["season"].dropna().unique()) == {2026}

sections = [
    "PHASE 19B SNAP AND PLAYER SOURCE REVIEW",
    "",
    "RAW SNAP ARCHIVE",
    str(snap_path),
    "SHA256: " + snap_hash,
    "Records: " + str(len(snap)),
    "",
    "COLUMN TYPES",
    snap.dtypes.to_string(),
    "",
    "MISSING VALUES",
    snap.isna().sum().to_string(),
]

if "week" in snap.columns:

    sections.extend([
        "",
        "WEEK COVERAGE",
        snap["week"]
        .value_counts()
        .sort_index()
        .to_string(),
    ])

print("\n4. EXPANDED PLAYER CALCULATION CONTRACTS")

modules = [
    "player_feature_base.py",
    "player_rolling_features.py",
    "player_season_features.py",
    "player_variability.py",
    "player_role_features.py",
    "player_role_trends.py",
    "player_baseline_statistics.py",
]

selected_modules = set()

for name in modules:

    path = ROOT / name

    if path.exists():
        selected_modules.add(path)

for path in sorted(
    ROOT.glob("player_participation*.py")
):

    if any(
        word in path.stem
        for word in (
            "dashboard",
            "writer",
            "registry",
        )
    ):
        continue

    source = path.read_text(
        encoding="utf-8-sig"
    )

    tree = ast.parse(source)

    functions = [
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
    ]

    if any(
        "snap" in name.lower()
        for name in functions
    ):
        selected_modules.add(path)

module_hashes = {}

for path in sorted(selected_modules):

    source = path.read_text(
        encoding="utf-8-sig"
    )

    ast.parse(source)

    digest = sha(path)

    module_hashes[str(path)] = digest

    sections.extend([
        "",
        "=" * 75,
        "MODULE: " + path.name,
        "SHA256: " + digest,
        "=" * 75,
        source,
    ])

    print("Captured:", path.name)

print("\n5. CONSOLIDATE RECONSTRUCTION RESULTS")

candidates = pd.read_csv(
    Path(lineage["output_directory"])
    / "reconstruction_candidates.csv",
    low_memory=False,
)

assert len(candidates) == 6564

result_sources = [
    (
        previous,
        "position_reconstruction_results.csv",
    ),
    (
        participation,
        "participation_position_results.csv",
    ),
    (
        weighted,
        "position_reconstruction_results.csv",
    ),
]

frames = []

for report, filename in result_sources:

    path = (
        Path(report["output_directory"])
        / filename
    )

    frame = pd.read_csv(
        path,
        low_memory=False,
    )

    frames.append(frame)

all_results = pd.concat(
    frames,
    ignore_index=True,
)

# A successful weighted reconstruction supersedes
# its earlier unresolved result.

all_results["match_priority"] = (
    all_results["status"]
    .eq("reconstruction_match")
    .astype(int)
)

all_results = (
    all_results
    .sort_values(
        "match_priority",
        ascending=False,
        kind="stable",
    )
    .drop_duplicates(
        ["position", "feature_name"],
        keep="first",
    )
    .drop(columns=["match_priority"])
    .reset_index(drop=True)
)

assert len(all_results) == 6564

keys = ["position", "feature_name"]

assert set(
    all_results[keys].itertuples(
        index=False,
        name=None,
    )
) == set(
    candidates[keys].itertuples(
        index=False,
        name=None,
    )
)

matched = all_results.loc[
    all_results["status"].eq(
        "reconstruction_match"
    )
].copy()

pending = all_results.loc[
    all_results["status"].ne(
        "reconstruction_match"
    )
].copy()

assert len(matched) == combined

assert matched["mismatches"].eq(0).all()

all_results["training_approved"] = False

print("\nReconstruction coverage by feature block:")

print(
    all_results.groupby([
        "feature_block",
        "status",
    ]).size().to_string()
)

print("\nReconstruction coverage by position:")

print(
    matched.groupby([
        "position",
        "feature_block",
    ]).size().to_string()
)

print("\n6. PREPARE EXPANDED PLAYER CANDIDATES")

numeric_screen = pd.read_csv(
    Path(screening["output_directory"])
    / "expanded_numeric_screening.csv",
    low_memory=False,
)

assert len(numeric_screen) == 31920

assert "status" in numeric_screen.columns or (
    "screening_status" in numeric_screen.columns
)

status_column = (
    "screening_status"
    if "screening_status" in numeric_screen.columns
    else "status"
)

player_candidates = numeric_screen.loc[
    numeric_screen["feature_block"].eq("player")
    & numeric_screen[status_column].eq(
        "numeric_screen_pass"
    )
].copy()

print(
    "Expanded player numeric candidates:",
    len(player_candidates),
)

assert len(player_candidates) == 2983

player_candidates["training_approved"] = False
player_candidates["lineage_review_status"] = (
    "independent_reconstruction_pending"
)

sections.extend([
    "",
    "=" * 75,
    "EXPANDED PLAYER CANDIDATE SUMMARY",
    "=" * 75,
    player_candidates.groupby(
        "position"
    ).size().to_string(),
    "",
    "CANDIDATE COLUMNS",
    ", ".join(player_candidates.columns),
])

print("\n7. FINAL CONSOLIDATED VALIDATION")

verify_integrity()

assert sha(original) == original_hash
assert sha(original_report) == original_report_hash
assert sha(snap_path) == snap_hash

for path, digest in module_hashes.items():
    assert sha(path) == digest

for path, item in weighted["exports"].items():
    assert sha(path) == item["sha256"]

OUT = (
    Path(lineage["output_directory"])
    / ("consolidated_reconstruction_" + stamp)
)

OUT.mkdir(
    parents=True,
    exist_ok=False,
)

results_path = (
    OUT /
    "consolidated_reconstruction_results.csv"
)

pending_path = (
    OUT /
    "unresolved_reconstruction_features.csv"
)

player_path = (
    OUT /
    "expanded_player_candidates.csv"
)

review_path = (
    OUT /
    "phase19b_snap_player_source_review.txt"
)

all_results.to_csv(
    results_path,
    index=False,
)

pending.to_csv(
    pending_path,
    index=False,
)

player_candidates.to_csv(
    player_path,
    index=False,
)

review_path.write_text(
    "\n".join(sections),
    encoding="utf-8",
)

report = {
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "season": 2026,
    "database_sha256": before,
    "database_unchanged": True,
    "version1_preserved": True,
    "protected_files_verified": len(protected),
    "original_lineage_candidates": 6564,
    "previous_reconstruction_matches": 5484,
    "weighted_candidates_reviewed": 948,
    "weighted_reconstruction_matches": weighted_matches,
    "combined_reconstruction_matches": combined,
    "combined_pending_definitions": 6564 - combined,
    "reconstruction_coverage_pct": (
        100 * combined / 6564
    ),
    "snap_candidates_pending": 132,
    "raw_snap_archive": str(snap_path),
    "raw_snap_archive_sha256": snap_hash,
    "raw_snap_records": len(snap),
    "expanded_player_candidates": len(
        player_candidates
    ),
    "source_modules_captured": len(module_hashes),
    "source_module_hashes": module_hashes,
    "successful_player_level_comparisons": int(
        matched["comparisons"].sum()
    ),
    "successful_player_level_mismatches": int(
        matched["mismatches"].sum()
    ),
    "status_counts": {
        str(k): int(v)
        for k, v in all_results[
            "status"
        ].value_counts().items()
    },
    "output_directory": str(OUT.resolve()),
    "exports": {
        str(path.resolve()): {
            "sha256": sha(path),
            "size_bytes": path.stat().st_size,
        }
        for path in (
            results_path,
            pending_path,
            player_path,
            review_path,
        )
    },
    "weighted_reconstruction_completed": True,
    "snap_source_preparation_completed": True,
    "expanded_player_preparation_completed": True,
    "raw_observation_lineage_fully_verified": False,
    "historical_publication_verified": False,
    "historical_completion_verified": False,
    "participant_selection_bias_resolved": False,
    "strict_temporal_validation_passed": False,
    "fresh_holdout_available": False,
    "expanded_features_approved_for_training": 0,
    "version2_training_executed": False,
    "prediction_authorized": False,
    "forecast_generation_authorized": False,
    "production_authorized": False,
    "upcoming_forecasts_generated": False,
}

report_path = (
    OUT /
    "phase19b_consolidated_reconstruction.json"
)

report_path.write_text(
    json.dumps(
        report,
        indent=2,
        allow_nan=False,
    ),
    encoding="utf-8",
)

print("\n" + "=" * 75)
print("CONSOLIDATED FEATURE RECOVERY COMPLETE")
print("=" * 75)

print("Original lineage candidates: 6564")
print("Previously reconstructed: 5484")
print("Weighted features recovered:", weighted_matches)
print("Total reconstructed:", combined)
print("Remaining unresolved:", 6564 - combined)

print(
    "Reconstruction coverage:",
    round(100 * combined / 6564, 2),
    "%",
)

print(
    "Successful player-level comparisons:",
    report["successful_player_level_comparisons"],
)

print(
    "Successful player-level mismatches:",
    report["successful_player_level_mismatches"],
)

print("Raw snap records:", len(snap))
print("Expanded player candidates:", len(player_candidates))
print("Protected files:", len(protected))
print("Database unchanged: True")
print("Version 1 preserved: True")
print("Additional training features approved: 0")
print("Version 2 training executed: False")
print("Production authorized: False")
print("Report:", report_path)
print("Source review:", review_path)
print("Output directory:", OUT)
