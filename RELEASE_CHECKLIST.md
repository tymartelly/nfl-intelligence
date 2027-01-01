# Release Checklist

## Pre-release

- Run `python -m pytest -q`.
- Compile application source files, excluding virtual environments.
- Run `git diff --check`.
- Verify no credentials, generated databases, logs, reports, or quarantine
  files are tracked.
- Verify `requirements.txt` is sufficient for Streamlit Cloud.
- Verify the app starts with a populated database and an isolated database.
- Verify the Data Quality Center, roster, historical, efficiency, and
  simulation dashboards.
- Verify the Games page's 2026 Matchup Breakdown with PIT @ JAX, including
  32-team ranks, data-availability notes, selected-week injuries, QB depth,
  source timestamps, and CSV/JSON/PNG/PDF exports.
- Switch to another 2026 game and confirm the matchup header, team panels,
  rankings, and player data update without changing the selected week.
- Verify text and JSON simulation exports.
- In an isolated database, verify `python -m prediction_forecast` without
  `--generate` writes nothing; the opt-in command logs timestamped forecasts
  with model/data versions, marks them preliminary, and creates a CSV only
  when `--save-csv PATH` is supplied.
- In the app, open Statistics → Forecasts and verify the preliminary banner,
  empty-log instructions, latest-week table, completed graded results, and
  separate 2025 holdout tab; confirm opening the page writes no forecasts.

## Deployment

- Set the Streamlit entry point to `app.py`.
- Use Python 3.12 for Streamlit Cloud deployment.
- Verify dependency compatibility with Python 3.12.
- Treat the cloud filesystem as nonpersistent.
- Verify database recovery following application restarts.
- Keep secrets out of source control.
- Initialize or synchronize the database after deployment.
- Monitor provider workflow status and source timestamp metadata.

## Known release limitation

An empty deployment database may require network access to nflverse during
bootstrap. Without reachable sources or valid provider data, the app reports
initialization failure rather than deleting valid existing records.

## Final release status (verified)

- V1 Historical Research: complete.
- V2 Advanced Research: complete (25 loadable model artifacts; 11
  independently validated, 14 baseline-only; 20 chronologically approved
  features, 8 used, 12 approved but unused, 0 strictly point-in-time).
- V3 calibration software: complete. Historical calibration: 50/50
  evaluations within the 75-85% band after the integer-support correction
  (originally 19 within, 31 above). Independent calibration: not established;
  the evaluation seasons were previously examined and no prospective
  observations exist.
- V4 operational upcoming-game estimates: outstanding (the original project
  objective, not out of scope); authorization remains denied. See
  `SCOPE.md` for the requirements.
- The wagering/contract calculator was removed from the Upcoming Game
  Predictor; the project is research-only.

## Operational readiness matrix

Software status is engineering completion; statistical status is evidence.
"Immediate" means resolvable now without waiting for future games.

| Requirement | Implementation | Evidence | Software | Statistical | Remaining dependency | Immediate? |
| --- | --- | --- | --- | --- | --- | --- |
| Model artifacts | 25 joblib artifacts, hash-audited | 25/25 SHA-256 match; holdout MAE reproduces (delta 0.0) | Complete | 11 beat baseline, 14 baseline-only | None for loading | Yes |
| Historical inference | `historical_research_inference.py` | 25/25 deterministic; 25/25 reject missing features | Complete | Retrospective only | None | Yes |
| Calibration | integer-support 80% intervals | 50/50 within band; 2023 in-sample, 2024-25 previously examined | Complete | Not independent | Prospective outcomes | No: needs future games |
| Current sources | nflverse schedules, injuries, weekly rosters captured; all 11 sources staged by `stage_current_sources.py` | 3 snapshots SHA-256 verified; 11/11 staged and verified (1 identical to archive, 7 content differs, 3 no archive copy); provider timestamps not authenticated | Complete | Not authenticated | Authentication of publication time is unavailable from nflverse | No: external |
| Prospective snapshots | `PermanentSnapshotStore`, `capture_prospective_snapshot.py` | 3 snapshots: hashes recomputed and match; structurally valid; 0 authenticated; 0 outcomes evaluated | Partial: candidates only | No authenticated evidence | Games must be played after capture; authenticated publication evidence unavailable | No: time and external |
| Current roster / active status | Roster snapshot stored; `verify_prospective_snapshots.py` per-game check | 63/63 games consistent for active players (59/63 strict; one NYJ practice-squad row without gsis_id, matched uniquely in players master as HEN032810, not written into any snapshot); weekly roster, not game-day participation | Complete | Weekly consistency only | Game-day participation at kickoff | No: time |
| Authorization | `require_prediction_authorization` denies unconditionally | Tests assert denial | Complete (deny) | Not authorized | Evidence above plus explicit decision | No |
| Upcoming-game estimates | Dashboard shows N/A and unresolved requirements | No estimates produced | Not started by design | None | All of the above | No |
| Monitoring | `research_monitoring.py` | Freshness, artifact hashes, calibration, duplicates, snapshots | Complete | n/a | None | Yes |
| Strict point-in-time tier | Policy framework | 0 features qualify | Complete | Unachievable retrospectively | Prospective capture only | No: external |

Dashboard registry gap resolved: `player_dashboard_config.py` and
`player_model_registry.py` now expose all 25 position-targets (QB 8, RB 7,
WR 6, TE 4). Storage and dataset configs (`player_dataset_config.py`, `player_prediction_storage_config.py`) now support all 25 pairs under target schema 2.0.0; the original 13 remain the default 1.0.0 legacy schema.

## Backup and rollback

- Production database: `data/nfl_intelligence.duckdb`, expected SHA-256
  `6fb15b5fa5992dabc281d0de23ebf6c237144442e1a70aa639a949e6e0d4d461`.
  Copies exist under `data/` and `research_models/phase24d_staging/*/`.
  Verify with `Get-FileHash data\nfl_intelligence.duckdb -Algorithm SHA256`.
- Roll back by closing the app and copying a verified backup over the
  database file; confirm the hash afterwards. No `.wal` file should exist.
- Databases, parquet files, model binaries and `backups/` are git-ignored and
  need separate backup (about 6.8 GB of `.duckdb` files in `data/`).
- Release commit (review `git status` first; do not use `git add -A`):
  `git add .gitignore README.md CHANGELOG.md SCOPE.md pytest.ini requirements.lock.txt *.py tests docs`
  then `git commit -m "Historical research release"`. Add a private remote
  and push only after reviewing the staged list with `git diff --cached --stat`.
