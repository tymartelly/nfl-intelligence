# Integrated Tools

**Project:** NFL Intelligence

**Status:** Research-only structural baseline

**Generated:** 2026-12-17T19:25:02.258349+00:00

**Database SHA256:** `6fb15b5fa5992dabc281d0de23ebf6c237144442e1a70aa639a949e6e0d4d461`


This document describes implemented research capabilities
and identifies restricted statistical-model infrastructure.

Implemented code is not equivalent to verified live
website functionality. Interactive acceptance is pending.

## Statistical engines

| Engine | Registry definitions | Research scope |
| --- | --- | --- |
| Player performance | 2677 | Production, rolling history, variability, role |
| Player participation | 599 | Snaps, depth, injuries, opportunity, lagged context |
| Opponent defense | 1724 | Position matchups, efficiency, explosive and situational |
| Game environment | 2296 | Pace, volume, tendencies, schedule, personnel, weather |

## Website navigation acceptance scope

| Page or section | Intended capability |
| --- | --- |
| Games | Schedules and completed-game information |
| Statistics - Teams | Team statistical research |
| Statistics - Players | Player statistical research |
| Statistics - Game Efficiency | Historical efficiency |
| Statistics - Forecasts | Restricted forecast interface |
| Statistics - Research Tools | Historical research metrics |
| Rosters | Local roster information |
| Research Lab | Research and simulation interfaces |
| Data Quality | Coverage and integrity information |
| Upcoming Game Predictor | Restricted upcoming-game interface |
| Player Prediction Dashboard | Research and eligibility information |
| Individual Player Analysis | Historical player analysis |

## Research and dashboard module catalog

| Module | Functions | Module description |
| --- | --- | --- |
| central_feature_dashboard.py | 10 | Read-only Central Feature Engine research dashboard. |
| central_matchup_spine.py | 9 | Historical player-game matchup identity spine. |
| dashboard_research_cache.py | 11 | Bounded, database-aware historical research caching. |
| dashboard_shared_components.py | 4 | Shared research dashboard presentation components. |
| defense_efficiency.py | 12 | Comprehensive historical defensive efficiency research. |
| defensive_matchup_dashboard.py | 10 | Read-only defensive matchup research dashboard. |
| efficiency_dashboard.py | 5 | Streamlit interface for historical 2026 team efficiency. |
| efficiency_provider.py | 12 |  |
| efficiency_stats.py | 14 | Historical efficiency statistics for completed 2026 regular-season games. |
| forecast_dashboard.py | 10 | Read-only Streamlit views for locally logged forecast records. |
| game_environment_dashboard.py | 12 | Read-only Game Environment Intelligence dashboard. |
| individual_player_dashboard.py | 1 |  |
| matchup_breakdown.py | 45 | Streamlit components for the historical Matchup Breakdown. |
| matchup_calculations.py | 16 | Reproducible calculations for the historical NFL matchup breakdown. |
| matchup_data.py | 8 | Swappable, cached data providers for 2026 matchup research. |
| player_dashboard_config.py | 3 | Player prediction dashboard configuration. |
| player_dashboard_defense.py | 2 | Opponent defensive matchup research dashboard. |
| player_dashboard_distributions.py | 2 | Synthetic distribution visualization contracts. |
| player_dashboard_environment.py | 2 | Game environment research dashboard. |
| player_dashboard_games.py | 4 | Read-only dashboard schedule and matchup selection. |
| player_dashboard_outputs.py | 4 | Statistical output presentation for the player dashboard. |
| player_dashboard_participation.py | 2 | Player participation and availability research. |
| player_dashboard_performance.py | 4 | Read-only historical player performance research. |
| player_dashboard_players.py | 2 | Read-only dashboard player selection. |
| player_dashboard_provenance.py | 3 |  |
| player_dashboard_quality.py | 1 |  |
| player_dashboard_research.py | 4 | Shared read-only player dashboard research adapter. |
| player_participation_dashboard.py | 7 | Player participation research dashboard. |
| player_prediction_dashboard.py | 1 | Streamlit player prediction dashboard foundation. |
| player_prediction_evaluation_records.py | 2 | Synthetic evaluation record storage contracts. |
| player_prediction_identity.py | 5 | Deterministic statistical output record identity. |
| player_prediction_integrity.py | 4 | Integrity auditing for synthetic statistical output storage. |
| player_prediction_metadata.py | 3 | Synthetic model and execution metadata. |
| player_prediction_outcomes.py | 4 | Synthetic observed outcome record contracts. |
| player_prediction_provenance.py | 4 | Synthetic statistical output provenance contracts. |
| player_prediction_reconciliation.py | 1 | Synthetic outcome reconciliation and storage. |
| player_prediction_records.py | 3 | Synthetic statistical output record contracts. |
| player_prediction_schema.py | 2 | Synthetic statistical output database schemas. |
| player_prediction_storage_config.py | 3 | Player statistical output storage configuration. |
| player_prediction_store.py | 2 | Transactional in-memory synthetic output storage. |
| player_probability_calibration.py | 4 | Synthetic probability calibration diagnostics. |
| player_probability_config.py | 1 | Statistical probability research configuration. |
| player_probability_distributions.py | 7 | Empirical and analytical statistical distributions. |
| player_probability_engine.py | 3 | Integrated synthetic probability research. |
| player_probability_uncertainty.py | 1 | Statistical proportion uncertainty. |
| player_simulation_config.py | 1 | Statistical simulation research configuration. |
| player_simulation_correlation.py | 3 | Synthetic correlated statistical sampling. |
| player_simulation_distributions.py | 3 | Synthetic statistical distribution sampling. |
| player_simulation_engine.py | 4 | Integrated synthetic simulation research engine. |
| player_simulation_uncertainty.py | 3 | Simulation uncertainty and convergence diagnostics. |
| player_usage_dashboard.py | 7 |  |
| player_weather_dashboard.py | 11 | Read-only player weather research dashboard. |
| prediction_backtest.py | 16 | Leakage-aware walk-forward model evaluation for offline research. |
| prediction_features.py | 16 | Memory-bounded, as-of-week team features from archived nflverse PBP. |
| prediction_forecast.py | 11 | Manual, local-only forecasts from the frozen Elo configuration. |
| prediction_market.py | 10 | Source-separated market quotes and fee-aware research comparisons. |
| prediction_pbp_archive.py | 11 | Memory-bounded, versioned archive of projected nflverse play-by-play. |
| prediction_pipeline.py | 25 | Offline, as-of-kickoff NFL feature snapshots and provenance checks. |
| quality_dashboard.py | 7 | Data source, freshness, availability, and validation views. |
| research_matchup.py | 5 | Phase 2 research views: matchup sheet and consistency (hit-rate) sheet.  Pure functions over the shared filtered plays from ``research_pbp``. Lines are typed by the user; no betting data is read or fetched. |
| research_metrics.py | 22 | Descriptive research metrics computed from filtered local play-by-play.  All functions take plays already filtered by ``research_pbp.load_filtered_plays`` and return plain DataFrames. Rank convention everywhere: **rank 1 is best** (highest value for offense, lowest value allowed for defense), ties share the lower rank. These are research displays and never feed the frozen Elo model. |
| research_pbp.py | 4 | Filtered play loader for the Research Tools, read from the local PBP archive.  Every team and player research metric starts from :func:`load_filtered_plays`, which applies the one shared scrimmage-play and garbage-time predicates used by the prediction feature pipeline. Nothing here touches the network, and no Vegas-derived column (``vegas_wp``, spreads, totals, moneylines) is selected. |
| research_reporting.py | 2 | Reusable exports for descriptive historical research records. |
| research_tools_dashboard.py | 13 | Research Tools page: descriptive metrics from the local play-by-play archive.  Read-only. Every table comes from ``research_pbp.load_filtered_plays`` (shared garbage-time filter) and nothing here feeds the frozen Elo model. |
| research_tools_dashboard_pre_defense.py | 13 | Research Tools page: descriptive metrics from the local play-by-play archive.  Read-only. Every table comes from ``research_pbp.load_filtered_plays`` (shared garbage-time filter) and nothing here feeds the frozen Elo model. |
| research_tools_dashboard_pre_environment.py | 13 | Research Tools page: descriptive metrics from the local play-by-play archive.  Read-only. Every table comes from ``research_pbp.load_filtered_plays`` (shared garbage-time filter) and nothing here feeds the frozen Elo model. |
| retrospective_research_policy.py | 2 | Retrospective statistical research policy. |
| roster_dashboard.py | 2 |  |
| simulation_lab.py | 3 |  |
| system_research_integration.py | 8 | Read-only cross-engine historical research integration. |

## Restricted infrastructure


Position-specific model definitions, historical evaluation,
simulation, distribution, uncertainty, probability and
prediction-storage infrastructure may exist in source code.

No trained or calibrated player prediction model has been
accepted under this baseline. No operational forecast
generation is authorized.


## Known limitations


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


