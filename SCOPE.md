# Project Scope

The original objective of NFL Intelligence is a statistical system that estimates individual NFL player performance in upcoming games. Historical research, backtesting, feature engineering and calibration support that objective; they do not replace it. **The objective is not yet met.**

- **V1 - Historical Research:** Complete supporting component.
- **V2 - Advanced Research:** Complete supporting component (25 historical models, chronological features, historical evaluation and dashboard).
- **V3 - Calibrated Research:** Calibration software complete; historical acceptance 50/50 evaluations within band, but on previously examined data. Independent calibration is not established.
- **V4 - Operational upcoming-game estimates:** **Outstanding.** Not authorized, and blocked by the evidence requirements below. It is not out of scope.

Current engineering status: 25/25 dashboard, dataset and storage compatibility; 11/11 sources staged and verified; 63/63 games pass the active-player roster check; schema versions selected explicitly. Release classification: historical research release, operational objective outstanding. Detailed requirement matrix: `docs/OPERATIONAL_READINESS.md`.

Authorization status: denied. The guard is a fail-closed assessment (evidence
prerequisites plus a recorded human decision); no decision exists and
independent prospective validation has 0 eligible records.

## Outstanding V4 requirements

| Requirement | Kind |
| --- | --- |
| Independent evaluation on genuine prospective observations (none evaluated yet) | External evidence; accrues only as games are played |
| Authenticated pregame source evidence: nflverse distributes files that are updated in place, so the publication state of a historical file cannot be authenticated retroactively and the strict point-in-time tier is unachievable retrospectively | External evidence; only prospective capture can satisfy it |
| Verified current rosters and active status for each game | Engineering plus external evidence |
| Evidence-based operational authorization (`require_prediction_authorization` denies unconditionally) | Decision after the evidence above exists |

Prospective capture is implemented: `capture_prospective_snapshot.py` stores immutable, versioned snapshots under `data/prospective_snapshots/` with retrieval timestamp, source version, SHA-256 and applicable game IDs. Capture timestamps come from the local clock and are not authenticated publication evidence.

Engineering completion and statistical validation are tracked separately. No further development phases are opened; remaining work falls within existing Phases 35-45.
