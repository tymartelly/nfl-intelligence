# Historical research requirements audit

This audit covers the historical/descriptive requirements requested for the
NFL Intelligence website and applicable requirements from Master Instructions
v2.1. It is not a claim that every section of the master document is
implemented. `IMPLEMENTED`, `PARTIALLY IMPLEMENTED`, `NOT IMPLEMENTED`,
`MISSING DATA`, and `NOT APPLICABLE` are used as requested.

## Requirements and findings

| Area | Classification | Evidence and limits |
|---|---|---|
| Streamlit, nflreadpy, Polars, DuckDB, existing sync pipeline, existing pages | IMPLEMENTED | Changes extend the current modules and preserve the existing data pipeline, branding, and navigation. The detailed historical game view is part of Game Center rather than a second game dashboard. |
| Completed regular-season historical team records | IMPLEMENTED | Existing team, defensive, and advanced-statistics pages use completed-game records; aliases are normalized and missing source values remain unavailable. |
| 2026 efficiency page: season-only filtering, completed games, postseason/preseason exclusion, kneel/spike exclusion, required identifiers, no previous-season fallback | IMPLEMENTED | The dedicated NFL Game Efficiency page uses the cached 2026 PBP provider, validates required data, and reports unavailable datasets rather than substituting another season. |
| Team efficiency metrics, passing/rushing splits, league references, sample sizes, statistical definitions, CSV exports | IMPLEMENTED | The historical Team Statistics view reuses the efficiency calculations across selected seasons; the dedicated efficiency page remains pinned to 2026. Denominators and thresholds are documented in the UI and README. |
| Player season totals, means, medians, minima/maxima, standard deviation, games, and completed-game logs with home/away/result | IMPLEMENTED | Player Statistics uses stable player IDs, completed-game schedule joins, position-specific recorded fields, and descriptive per-game summaries. Games are labeled as records rather than inferred participation. |
| Current-season 2026 Next Gen Stats player fields | PARTIALLY IMPLEMENTED | Passing, receiving, and rushing metrics load on demand for supported positions, use GSIS IDs, exclude week-zero season summaries, and join only completed regular-season team-weeks. The source update timestamp and original-source license terms remain unverified. |
| Historical snap counts | PARTIALLY IMPLEMENTED | PFR snap counts are loaded on demand and joined through unique PFR-to-GSIS IDs. Ambiguous/unmapped players and games are unavailable; dataset-specific license terms are unverified and external redistribution is not approved. |
| Historical participation | PARTIALLY IMPLEMENTED | NGS participation is supported for documented seasons 2016–2022. Post-2022 FTN participation is excluded by default; it is not substituted with NGS or inferred from another source. |
| Position-relevant offense, defense, kicking, punting, and return statistics | PARTIALLY IMPLEMENTED | Available source fields are displayed for supported position groups. No per-player line-play statistics are available, and position categories with no relevant recorded fields are not offered as if they had statistics. |
| Historical game center: final/quarter scores and team/player box scores | IMPLEMENTED | Existing Game Center has Quick and Detailed views. Final scores and box scores use local source records; quarter scoring is derived from cumulative play-by-play scores and reconciled to schedule totals. |
| Historical game center: play-by-play and scoring drives | PARTIALLY IMPLEMENTED | Regular-season PBP is loaded on demand. Scoring events are derived from PBP score changes and drive identifiers; this is not a separate authoritative full-drive dataset. Unsupported PBP columns are visibly marked missing. |
| Dataset availability, source, license/attribution, season/week coverage, retrieval time, workflow and missing fields | PARTIALLY IMPLEMENTED | Data Quality Center includes a metric-level advanced-statistics matrix and dataset registry with CSV/JSON exports. NGS retrieval time and workflow status are recorded, but a dataset-specific provider timestamp and original-source license terms remain unverified. |
| Default exclusion of FTN charting and post-2022 FTN participation | IMPLEMENTED | The registry marks both as excluded and the implementation does not invoke FTN loaders. |
| Data quality: duplicate IDs, missing IDs, invalid teams, season/week mismatch, completed-game coverage, missing fields, reconciliation, freshness, quarantine visibility | PARTIALLY IMPLEMENTED | Validation and Data Quality Center provide these checks and classifications. Cross-provider verification is explicitly `MISSING`; local reconciliation is not an independent provider comparison. Existing quarantine files are viewable, but there is no new comprehensive record-level quarantine workflow. |
| CONFIRMED, ESTIMATED, MISSING, STALE, CONFLICTED classifications | PARTIALLY IMPLEMENTED | The interface and report support the labels; confirmed, missing, stale, and conflicted findings are generated. No estimated research values are produced, so `ESTIMATED` currently has no generated records. |
| Preservation of prior valid data when synchronization fails | IMPLEMENTED | Existing database replacement helpers use transactional writes; synchronization failures do not replace a valid table with a failed/empty result. |
| Refresh of completed-game research after schedule synchronization | IMPLEMENTED | PBP and NGS cache keys include the committed schedule-update timestamp, so a successful schedule sync invalidates derived historical views. Data freshness coverage reports the latest completed regular-season week rather than future schedule or postseason weeks. |
| Educational fictional-team simulation: reproducible seed, count, distribution, summary, percentiles, Monte Carlo error, metadata, exports | IMPLEMENTED | Statistical and football simulations use synthetic inputs and reproducible seeds. CSV/JSON exports and a note distinguish numerical sampling precision from real-world accuracy. |
| Quick and Detailed historical research views and downloadable records | PARTIALLY IMPLEMENTED | Team/player reports provide Quick/Detailed views and game reports provide a detailed view; CSV and JSON exports include provenance when known. There is no generic report builder for every registry dataset. |
| DuckDB schemas, keys, units, nulls, lineage, update rules, transformation versions, snapshots | PARTIALLY IMPLEMENTED | `DATABASE_GOVERNANCE.md` records observed schema groups, natural keys, source lineage, null semantics, and updates. Upstream schemas are dynamic; immutable point-in-time database snapshots and per-row transformation-version fields are not implemented. |
| Theme, team branding, accessible tables/charts, loading states, errors, download controls | IMPLEMENTED | Existing theme and team branding are reused; the historical views use accessible labels and cached source access with visible errors. |
| Automated tests and full regression suite | IMPLEMENTED | Focused fixture/database tests and Streamlit AppTest coverage were added. Full-suite status is recorded in the completion report; fixture tests are not evidence of live provider availability. |
| Independent cross-source statistical reconciliation | MISSING DATA | No independent official NFL, ESPN, or Pro Football Reference game-stat feed is ingested for automated record-by-record comparisons. |
| Verified external redistribution rights for snap counts / original-source participation | MISSING DATA | Provider repository licensing does not by itself establish upstream rights. These datasets are labeled accordingly and should not be redistributed externally until terms are confirmed. |
| Historical quarter scoring in the schedule table | MISSING DATA | The local schedule schema has no quarter-by-quarter score columns. The game center derives quarter values only when play-by-play score fields are available and reconciles the final total. |
| Published historical official DVOA | NOT IMPLEMENTED | EPA-based statistics are not DVOA. No verified DVOA dataset and usage permissions were established; the dashboard does not present EPA as DVOA. |
| Injury, weather, line-play, and coverage-charting research | MISSING DATA | No approved, verified source workflow is integrated for these fields. FTN charting is excluded by default. These fields are displayed as unavailable rather than estimated. |
| Upcoming-game forecasts, predictive matchup scores, wagering, markets, recommendations, player props | NOT APPLICABLE | Explicitly excluded from the historical descriptive-research scope. The fictional simulation is not an NFL forecast or recommendation. |

## Current-season 2026 update

- The installed `nflreadpy` NGS loader signatures and official data dictionary
  were checked. Live 2026 passing, receiving, and rushing datasets returned
  regular-season rows with GSIS player identifiers through week 14.
- NGS `week == 0` is the provider's full-season regular-season summary, not a
  game record; it is excluded. Rows are joined to completed games by team/week
  because the NGS source has no game ID.
- The latest live check found 207 completed regular-season games through week
  14. The app retained only those completed team-weeks. Provider attempt
  thresholds can omit players; such records are shown as missing, not zero.
- The NGS rows were retrieved and recorded locally, but the provider's
  dataset-specific update timestamp is not exposed by the documented loader.
  The metric matrix therefore shows availability separately from freshness.
- 2026 PFR advanced-stat loaders returned records during schema inspection,
  but these fields are not integrated or displayed because source-specific
  usage terms are unverified and the player keys are PFR IDs. FTN charting
  remains excluded.

## Reused implementation

- `efficiency_provider.py` and `efficiency_stats.py`: cached PBP retrieval,
  completed-game filtering, offense/defense statistics, denominators, and
  exports.
- `player_stats.py`: stable-ID completed-game joins and player summaries.
- `historical_player_data.py`: on-demand snap and pre-2023 NGS data handling.
- `historical_game_center.py`: completed-game PBP validation, quarter scores,
  score-change details, and JSON export.
- `database.py`, `data_freshness.py`, and `dataset_registry.py`: persistence,
  freshness, coverage, license, and source metadata.
- `validate_data.py` and `quality_dashboard.py`: existing validation and
  quality views, extended rather than duplicated.
- `simulation/` and `simulation_lab.py`: the existing fictional-team engine
  with additional reproducibility and experiment reporting.

## Verification boundaries

Automated fixture tests exercise deterministic filtering, calculation,
reconciliation, missing-data and export behavior. AppTest verifies local
navigation against the available DuckDB. Live nflverse requests, provider
workflow status, source-specific licensing, and independent source
reconciliation are separate from fixture verification and are reported
separately.
