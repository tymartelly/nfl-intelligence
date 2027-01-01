# Changelog

All notable changes to NFL Intelligence are documented here.

## Unreleased - evidence and authorization hardening

### Fixed (player prediction activation integration)
- Restored the legacy rolling-feature exports (`calculate_rolling_features`,
  `get_rolling_metrics`) and preserved `build_rolling_features()`.
- Added cutoff-based pregame feature construction from prior player observations
  in the mutable current database.
- Reconciled the existing prospective-shadow consent with the executable
  authorization decision mechanism, for `prospective_shadow_estimation` only.
- Added guarded prospective-shadow inference and dashboard unavailable-result
  handling. Operational production remains denied and no estimate is stored
  unless evidence prerequisites are satisfied.
- Verified the upcoming dashboard workflow in a real browser: unavailable
  estimates report missing evidence and source-freshness prerequisites.

### Fixed (production database write path)
- Writable connections reject the archive; `sync_all.py` writes only to `data/current/nfl_current.duckdb`. Several tests had opened the archive writable and now use read connections. The archive was restored from a verified backup.
- Tests assert the production database is unmodified (`tests/conftest.py`, `tests/test_database_write_protection.py`).

### Fixed (prospective evidence and evaluation defects)
- Game completion no longer inferred from scores plus elapsed time; an explicit
  final status and both scores are required.
- Attestations: caller-supplied `verified` flags and verifier names no longer
  authenticate; only verifiers registered in code can (none are registered).
- `OutcomeEvidenceStore`: temp-file + fsync + exclusive publish with the
  manifest written last; orphans, temp files, incomplete or unreadable
  manifests, missing content and hash mismatches are detected and exclude the
  store from evaluation; stricter identifier validation; game metadata must
  match; `version_as_of` preserves the version originally used.
- `prospective_evaluation.py` 2.0.0: duplicate and conflicting records cannot
  inflate sample size; calibration needs in-band coverage plus sample adequacy
  (250 records, 30 games, 30 players); provenance verified against the outcome
  store and known artifact fingerprints.
- `authorization_decisions.py`: decisions need an id, evidence references, a
  non-future date and no expiry.
- Monitoring and the dashboard operational panel report structural vs
  authenticated snapshots and authorization prerequisite state.
- Added the 38-item requirement matrix to `docs/OPERATIONAL_READINESS.md`.

## Unreleased - final completion (earlier entries)

### Changed (authorization and prospective evaluation)
- `player_model_guard.py` now derives denial from `operational_authorization_assessment.py`
  (fail-closed prerequisites plus a recorded human decision via
  `authorization_decisions.py`) instead of unconditional raises. Nothing is
  authorized; no decision file exists.
- `prospective_evidence_policy.py`: added `assess_evidence_decision` separating
  structural validity from externally attested authentication.
- `prospective_evidence_lifecycle.py`: added game-completion verification, an
  append-only `OutcomeEvidenceStore` preserving content, and a duplicate-aware
  `detect_source_correction`. `prospective_evaluation.py` scores sealed
  estimates; fixtures never count as independent calibration.
- Corrected R3 and R8 in `docs/OPERATIONAL_READINESS.md` to Partial.

### Changed
- Schema version is now selected explicitly by `player_dataset_pipeline.py`
  and `player_feature_selection.py` (legacy 1.0.0 / dataset's own version); an
  AST test prevents implicit fallback.
- `verify_prospective_snapshots.py` investigates every season roster row
  without `gsis_id`: Henderson resolved from the players master as evidence
  only; Spencer Triplett (LAC LS, CUT, week 3 only) has no match and stays
  unresolved.
- `research_monitoring.py` reports model classification counts, approved
  feature count, staged field-quality and unresolved roster identifiers.
- Operational readiness doc has a current requirement matrix.

### Fixed
- Dashboard and model registry now cover all 25 developed position-targets
  (previously 13); labels and observed-value mappings added.
- `historical_research_inference.py` now reads the dataset file from the same
  run directory as the selected model artifact (it previously took the oldest
  run's dataset).
- Formal calibration (`phase28b_formal_calibration.py`): count-target bounds
  were widened by outward integer rounding, producing 31 of 50 evaluations
  above the 75-85% band. Bounds are now `[ceil(lower), floor(upper)]`,
  giving 50 of 50 within band. The original artifact is preserved.
- `phase42_authoritative_calibration_report.py` recomputes all 50 evaluations
  from raw records and compares them with both artifacts.
- `app.py`: Individual Player Analysis and Player Prediction Dashboard run
  `initialize_application()` first; unsupported navigation values now show an
  explicit error instead of "under development".

- Storage and dataset configs support all 25 position-targets under target
  schema 2.0.0 (legacy 13-pair schema 1.0.0 remains the default);
  `player_stats`-sourced targets (attempts, completions, carries, targets) are
  read read-only.
- Model-output discrepancies: 23/23 explained (2023 identical; 2024/2025 differ
  by the expanding-window refit).

### Added
- `stage_current_sources.py`: stages all 11 nflverse sources with
  fingerprints and content comparison (11/11 verified; 1 identical to the
  archive, 7 content differs, 3 with no archive copy); monitoring reports
  staged freshness separately from archive freshness.
- Roster null-id investigation in `verify_prospective_snapshots.py`: 63/63
  games pass the active-player check (59/63 strict); Al-Jay Henderson (NYJ)
  has no source id, a unique players-master match exists and is recorded only
  as evidence.
- `prospective_evidence_lifecycle.py`: pre/post-event classification,
  append-only outcome log, correction detection, evaluation pairing.
- Dashboard operational status shows staged-source and roster consistency.
- `PermanentSnapshotStore` and `build_source_snapshot`: immutable, versioned
  snapshots of real source files; `capture_prospective_snapshot.py` captures
  nflverse schedules, injuries and weekly rosters before upcoming games.
- Monitoring now reports artifact hash checks, source freshness, calibration
  band counts, duplicates and prospective snapshot validity.
- Player Prediction Dashboard (Upcoming mode) lists unresolved operational
  requirements with real evidence counts; it shows no estimates.
- `verify_current_sources.py` and `verify_prospective_snapshots.py`: read-only
  evidence checks written to `data/source_verification/` (git-ignored).
- `tests/test_prospective_evidence.py`, `tests/test_registry_completeness.py`.

### Changed
- `SCOPE.md` and the release checklist no longer classify operational
  upcoming-game estimation as out of scope; it is the outstanding objective.

### Added (earlier in this release)
- `player_dashboard_historical.py`: Historical Research mode shows stored
  walk-forward estimates for the exact game, player and target, labelled as
  historical research estimates, not predictions; operational use is not
  authorized. Missing records are shown as unavailable.
- `requirements.lock.txt` (pinned `pip freeze`), `SCOPE.md`, `pytest.ini`.
- `tests/test_historical_dashboard.py`.

### Notes
- The manual contract/Kelly calculator and `manual_contract` were removed from
  the Upcoming Game Predictor (research-only scope).
- Replaced deprecated `use_container_width=True` with `width="stretch"` in
  five dashboard modules.
- Remaining test warnings (74) are one scikit-learn `LogisticRegression(C=)`
  FutureWarning in `prediction_backtest.py`; the replacement argument is not
  available in older scikit-learn releases, so it is documented, not
  suppressed.
- Calibration is in-sample on 2023 and evaluated on previously examined 2024
  and 2025 data with no prospective observations; V3 remains partial.

## 2.0.0 - 2026-12-13

### Added
- Dataset freshness and official nflverse workflow verification.
- Historical statistical verification for completed games and team aliases.
- Educational simulation validation, JSON export, reproducible seeds,
  clock transitions, and explicit sack accounting.
- Automated regression coverage for data reliability, statistics, and
  simulation behavior.

### Changed
- Updated team, player, and play-by-play calculations to exclude incomplete
  games and invalid source records.
- Added explicit gross, net, and sack-yards definitions to the simulation.
- Centralized the application version.

### Known limitations
- Source timestamp metadata may be unavailable and is reported as unverified.
- EPA and efficiency values are unadjusted and are not official DVOA.
- The educational simulator uses simplified rules and is not a forecast.
