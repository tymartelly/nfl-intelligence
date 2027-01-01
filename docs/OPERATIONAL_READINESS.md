# Operational Readiness

**Project:** NFL Intelligence

**Status:** Historical research release; upcoming-game objective outstanding (operational authorization denied)

**Generated:** 2026-12-17T19:25:02.356235+00:00

**Database SHA256:** `6fb15b5fa5992dabc281d0de23ebf6c237144442e1a70aa639a949e6e0d4d461`


The approved baseline is structurally accepted for
research-only use.

It is not approved for model training, operational
prediction, forecast generation or production deployment.

## Current status (supersedes the baseline tables below where they differ)

Primary objective: estimates of individual player performance in upcoming
games. **Not met.** Operational authorization: denied
(`player_model_guard.require_prediction_authorization` raises
unconditionally). Release classification: historical research release with
operational objective outstanding.

Verified figures: 25 models (18 Poisson, 7 Ridge), 25/25 artifacts loadable;
11 beat the historical baseline, 14 baseline-only; 20 chronologically approved
features (8 used, 12 unused, 0 strictly point-in-time); 114,381 historical
walk-forward records, 872 players, 855 games; historical calibration 50/50
within band (not independent); 25/25 dashboard, dataset (schema 2.0.0) and
storage compatibility; 11/11 sources staged and verified (1 identical to the
archive, 7 content differs, 3 no archive copy); 63/63 games pass the
active-player roster check (59/63 strict); 3 prospective candidate snapshots,
0 outcomes evaluated. Roster identifier gaps: Al-Jay Henderson (NYJ, in 4
applicable games; unique players-master match HEN032810 recorded as evidence
only) and Spencer Triplett (LAC LS, CUT, week 3 only, no players-master
match, not on the latest roster; unresolved).

| ID | Phase | Location | Required condition | Observed | Software | Statistical | Remaining dependency | Immediate? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | 35 | `stage_current_sources.py` | Current sources staged and schema-compatible | 11/11 | Complete | Not authenticated | Publication-time authentication unavailable | No: external |
| R2 | 35 | `verify_prospective_snapshots.py` | Per-game roster identifiers present | 63/63 active, 59/63 strict; 2 null-id rows documented | Complete | Weekly roster only | Game-day participation at kickoff | No: time |
| R3 | 36 | `prospective_evidence_lifecycle.py`, `prospective_evaluation.py` | Game-completion verification, versioned outcome store, correction detection, evaluation scoring | Verified on historical fixtures only | Partial: software exists, never exercised on real prospective data | 0 prospective outcomes; 0 authenticated inputs | Games played after capture plus authenticated inputs | Partly: time |
| R4 | 37 | `player_dataset_config.py`, `player_prediction_storage_config.py` | Explicit schema version | 25 pairs at 2.0.0, 13 legacy at 1.0.0; callers explicit (AST test) | Complete | n/a | None | Yes |
| R5 | 38 | `research_monitoring.py` | Evidence-based metrics | Staged freshness, roster, model classification reported | Complete | n/a | None | Yes |
| R6 | 39 | `player_prediction_dashboard.py` | 25 targets, both modes | Real-browser check: QB 8, RB 7, WR 6, TE 4 | Complete | Estimates N/A in upcoming mode | None | Yes |
| R7 | 41-44 | calibration artifacts | Independent calibration | Historical only | Complete | Not established | Prospective outcomes | No: time |
| R8 | 45 | `player_model_guard.py`, `operational_authorization_assessment.py`, `authorization_decisions.py` | Fail-closed prerequisite assessment; denial persists because every prerequisite is unknown/unsatisfied and no human decision exists | Denies; reasons are now evidence-derived | Partial: assessment exists, no approval path has been exercised | Not authorized | Independent validation (needs sealed pre-event estimates) and a recorded human decision. Circular: validation needs estimates, estimates are denied; only a separately recorded non-operational `prospective_shadow_estimation` decision can break it, and that is a human decision | Partly: decision and time |

## Requirement matrix: 38-item directive (current status)

Classifications: CV = corrected and verified; PR = previously complete and
reverified; P = partially complete; BE = blocked by genuine external evidence;
BS = blocked by independent statistical validation; BA = blocked by
operational authorization. "Not re-derived" means the earlier result was kept
and not independently recomputed in this pass.

| Req | Result | Basis |
|---|---|---|
| 1 Source compatibility | PR | 11 sources staged and compared earlier; not re-derived |
| 2 Pregame feature compatibility | P | Verified with historical fixtures earlier; no per-model re-check of all 25 in this pass |
| 3 Strict point-in-time | BE | 0 features; requires authenticated publication state (unavailable from nflverse) |
| 4 Identifier integrity | PR | Henderson resolved as evidence only; Triplett quarantined (0 of 63 games) |
| 5 Availability / participation | P | Weekly roster consistency only; no game-day participation source |
| 6 Freshness | PR | Staged vs archive freshness separated; not re-derived |
| 7 Publication evidence | BE | No authenticated publication timestamps; retrieval/mtime never substituted |
| 8 Model freshness | PR | Artifacts trained 2016-2022; expanding-window refits explain differences; no new lifecycle record produced |
| 9 Baseline | PR | 11 beat baseline, 14 baseline-only; not re-derived |
| 10 Artifact compatibility | PR | 25 loadable, hashes match (monitoring); fixture inference re-check not repeated |
| 11 Approved but unused features | P | 20 approved; usage classification not re-derived |
| 12 Independent calibration | CV | Historical 50/50 kept separate; evaluation now rejects duplicates, unverified provenance and previously examined observations |
| 13 Uncertainty metrics | CV | Coverage, width, MAE, RMSE, signed error, missingness, per-model-version results; acceptance requires band + sample |
| 14 Snapshot authentication | BE | 3 snapshots: hash verified, structurally valid, 0 authenticated |
| 15 Attestations | CV | Caller-supplied `verified`/verifier names no longer authenticate; only verifiers registered in code (`TRUSTED_VERIFIERS`, empty) |
| 16 Snapshot integrity | CV | 3/3 content hashes recomputed and match manifests; 63 game ids each; 3 unique evidence ids |
| 17 Game completion | CV | Elapsed time removed; final needs explicit status and both scores |
| 18 Outcome storage | CV | Temp file, fsync, exclusive publish, manifest last; orphans, temp files, incomplete manifests, missing content, hash mismatch detected; `recover()` clears temp files only |
| 19 Identity validation | CV | Reserved names, traversal, leading/trailing dots, length; game metadata must match `game_id` |
| 20 Correction history | CV | Chain verified; `version_as_of` returns the version current at a time; evaluation records pin outcome sequence + hash |
| 21 Duplicate records | CV | Identity = player, game, target, model, artifact; exact duplicates collapse, conflicting copies excluded |
| 22 Calibration acceptance | CV | Coverage must lie in 75-85% and sample must be adequate |
| 23 Sample size | CV | 250 records (95% half-width within +/-5 points at 80%), 30 games, 30 players, <=5% missing; minimums, not proof |
| 24 Genuine observations | BE | 0 prospective outcomes; fixtures never classified as prospective |
| 25 Reproducibility | CV | Artifact fingerprint format and optional known-artifact match, outcome version in store |
| 26 Independent reliability | BS | No eligible evidence |
| 27 Authorization assessment | CV | Specific, reproducible reasons; fail-closed |
| 28 Decisions | CV | Requires id, scope, provenance, evidence references, not future-dated, not expired; none exists |
| 29 Circular dependency | BA | See below |
| 30 Authorization tests | CV | Individual prerequisite states, invalid decisions, tier, fixture cannot grant repository authorization |
| 31 Feasibility | BE | Authenticated historical publication time is not obtainable from nflverse (files updated in place) |
| 32 Monitoring | CV | Adds structural vs authenticated snapshots, outcome games, authorization prerequisite counts |
| 33 Dashboard | CV | Operational panel shows the same; 25 targets from earlier browser check |
| 34 Browser | Complete and verified (this pass) | Real browser: all 8 pages rendered with 0 exceptions; dashboard position targets QB 8, RB 7, WR 6, TE 4 = 25. Per-target result identity and status panel not individually re-inspected |
| 35 End to end | P | Fixture integration only; no live prediction |
| 36 Documentation | CV | This pass |
| 37 Regression | Complete and verified | 310 passed, 0 failed, 0 skipped; session fixture asserts the archive is not modified by tests |
| 38 Integrity | Complete and verified (restored) | Archive restored from an exact-match backup; SHA-256 `6fb15b5f...d461` re-verified after sync, tests and browser run; 147 protected files match; no WAL files |

### Production database integrity incident (2026-12-18)

- Current SHA-256 `5a371d534cfce9a330309f3332641e9ee6864808046d767164dc78f2b6a4ff2a`, 1,490,825,216 bytes, last written 2026-12-18 08:23:39.
- Cause (supported by evidence): the Windows scheduled task "NFL Intelligence Sync" (`auto_sync.bat` -> `sync_all.py`, last run 08:21:13) rewrote 2026 rows. `logs/sync.log` records the run ending at 08:23:39,479, the same second as the file's last-write time, and its 14,476 player records equal 14,405 + the 71 rows added to `player_stats`.
- Logical comparison against the exact-match backup (read-only): 102 of 111 tables identical; 9 differ (`data_registry`, `dataset_freshness`, `player_stats`, `prediction_feature_snapshots`, `prediction_snapshot_manifest`, `prediction_snapshot_records`, `rosters`, `schedules`, `team_stats`), all differing rows in season 2026 only. No duplicates or null player ids introduced.
- Exact-match backups (SHA-256 equal to the expected value) exist: `research_models/phase24d_staging/20261217_212805_591755/` and `.../20261217_213639_028414/` (`nfl_intelligence_phase24d_production_backup.duckdb`) and `backups/phase17_remaining_rebuild_20261217_063758_939313/manifest_candidate_20261217_184403_160584.duckdb`.
- Forensic copy: `data/forensics/nfl_intelligence_changed_20261218.duckdb` (identical hash); candidate hashes in `data/forensics/candidate_fingerprints.csv`.
- Corrections: `database.get_connection()` now raises `PermissionError` for the archive (resolved path, `samefile`, aliases). `sync_all.py` calls `database.use_current_database()`, so scheduled and manual synchronization write only to `data/current/nfl_current.duckdb`, seeded once from the archive. Tests that opened the archive writable (`test_database.py`, `test_player_stats.py`, `test_rosters.py`, and an `initialize_database()` call in the read-only startup smoke test) now use read connections. `tests/conftest.py` fails a run that changes the archive; `tests/test_database_write_protection.py` covers the guard, aliases, redirect and read-only monitoring.
- Recovery performed (explicit directive): the forensic copy (hash verified `5a371d53...`) was kept; the archive was replaced by a copy of `research_models/phase24d_staging/20261217_212805_591755/...production_backup.duckdb` (all three backups re-hashed to the expected value). Result: SHA-256 `6fb15b5f...d461`, 1,464,872,960 bytes, 111 tables, no WAL.
- A controlled `sync_all.py` run wrote to `data/current/nfl_current.duckdb` (player_stats 196,516 rows, matching the forensic database) while the archive hash stayed unchanged. The newer 2026 data is therefore reconciled in the current-data database only.
- The scheduled task "NFL Intelligence Sync" could not be disabled (access denied, requires elevation) and remains Ready; it is now safe because it only writes to the current-data database.

### Circular validation dependency

Independent prospective validation needs estimates sealed before kickoff;
estimate generation is denied until validation exists. Historical research,
controlled fixtures and genuine source captures cover the software-level
requirements only. The existing policy has no approval path that is
scientifically defensible with the current source stack: strict point-in-time
evidence is unachievable (R3, R31). The only candidate route is a separately
recorded, explicitly non-operational `prospective_shadow_estimation` decision
made by a human, with estimates sealed before kickoff, and it would still
yield unauthenticated-input evidence. It is neither implemented nor assumed.

## Verification pass after database restoration (2026-12-18)

Verified directly in this pass:

- **Nine-table reconciliation** (`data/current/nfl_current.duckdb` vs the
  forensic copy, row-set EXCEPT/INTERSECT, schemas identical in all nine):
  `player_stats` (196,516) and `team_stats` (5,940) are row-identical. The
  other seven differ only in rows refreshed by the later controlled sync:
  `data_registry` 4, `dataset_freshness` 4, `prediction_feature_snapshots` 63,
  `prediction_snapshot_manifest` 1, `prediction_snapshot_records` 37,630,
  `rosters` 18 (same keys, changed ids/status/team columns), `schedules` 12
  (same keys, score/result/odds/weather columns filled in). No keys exist in
  only one database. This is consistent with in-place source updates, not
  with record loss.
- **Scheduled task** `NFL Intelligence Sync`: `cmd.exe /c
  "C:\Users\tyler\nfl-intelligence\auto_sync.bat"`, working directory the
  repo, daily trigger from 2026-12-13 06:59:59. It runs `sync_all.py`, which
  now targets only the current database. Disabling needs an elevated shell:
  `Disable-ScheduledTask -TaskName 'NFL Intelligence Sync'` (access denied
  without elevation; not bypassed). It is not required for archive safety.
- **Test count**: 310 collected and 310 passed. The 307 to 310 change comes
  from adding three tests in `tests/test_pregame_shadow_activation.py`.
- **Model artifacts** (chronological_research run `20261217_225114_395660`):
  23 artifacts, all SHA-256 fingerprinted, all load with joblib, and each
  artifact's `n_features_in_` equals its manifest feature count (23/23; QB/RB
  models use 5 features, WR/TE models 3). This run contains 23 datasets, not
  25; the registry's 25 targets include two without an artifact in this run.
- **Baseline classification**: the claimed 11 model / 14 baseline-only split
  is NOT reproduced as a 25-model figure. From the walk-forward summary,
  models beating baseline MAE per evaluation season are 11/23 (2023), 5/23
  (2024) and 14/23 (2025); the 2025 holdout in the results CSV gives 16/23.
  The earlier figure is unreconciled and must not be cited as verified.

Not done in this pass (remain "previously complete / partial", not
re-verified): the `build_pregame_features` shared interface and 500-record
parity test, per-source freshness reason codes, the three-tier authorization
refactor, 25-target result-level dashboard checks, and `docs/TIER2_CRITERIA.md`.
Authorization remains denied and the upcoming-game objective is not achieved.

## Baseline assessment (historical, retained for provenance)

| Component | Status |
| --- | --- |
| Source archive recovery | Complete |
| Player feature rebuild | Complete |
| Participation rebuild | Complete |
| Defense rebuild | Complete |
| Environment rebuild | Complete |
| Central integration | Complete |
| Source manifest reconciliation | Complete |
| Expanded research exports | Complete |
| Feature metadata audit | Complete |
| Selected independent reconstruction | Complete |
| Structural candidate acceptance | Complete |
| Database activation | Complete |
| Research baseline approval | Complete |
| Historical temporal verification | Unresolved |
| Full expanded-feature equivalence | Unverified |
| Manual website acceptance | Pending |
| Approved training features | 0 |
| Model training | Disabled |
| Predictive evaluation | Not started |
| Production deployment | Disabled |

## Scientific limitations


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


## Remaining development phases (historical list; no new phases are opened)

Phases 18-23 above were completed or absorbed into Phases 35-45; remaining
work is tracked in the current-status table above.

## Required decisions before model development


Separate authorization is required for any model training.

Historical research with reconstructed lagged inputs must
remain distinct from strict historical pregame validation.

A retrospective research authorization would not establish
historical publication evidence or automatically authorize
live predictions.

Future model development must use a defensible feature
subset, appropriate sample-size controls, chronological
evaluation and explicit participant-selection limitations.


## Authorization restrictions

| Capability | Authorization |
| --- | --- |
| Historical descriptive research | Allowed |
| Read-only website inspection | Allowed |
| Model training | Disabled |
| Player prediction generation | Disabled |
| Forecast generation | Disabled |
| Production deployment | Disabled |
| External downloads | Separate approval required |
| Database maintenance | Separate approval required |

