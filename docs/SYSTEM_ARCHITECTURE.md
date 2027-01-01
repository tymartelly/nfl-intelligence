# System Architecture

**Project:** NFL Intelligence

**Status:** Research-only structural baseline

**Generated:** 2026-12-17T19:25:02.257045+00:00

**Database SHA256:** `6fb15b5fa5992dabc281d0de23ebf6c237144442e1a70aa639a949e6e0d4d461`


NFL Intelligence is a local Python and Streamlit football
research platform backed by DuckDB.

The historical archive covers 2016-2026. The current
player-performance model-development scope is restricted
to 2026 research data.

The activated baseline establishes structural integrity,
not predictive accuracy or production readiness.

## System inventory

| Metric | Value |
| --- | --- |
| Python modules | 270 |
| Top-level functions | 1289 |
| Database tables | 111 |
| Total table records | 4474454 |
| Database bytes | 1464872960 |
| Central feature definitions | 7296 |
| 2026 completed games | 208 |
| 2026 player-game records | 4725 |
| Recovered player-game records | 23 |
| Verified dataset exports | 60 |
| Independent comparisons | 112728 |
| Comparison mismatches | 0 |
| Approved training features | 0 |

## Architecture and data flow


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


## Software environment

| Package | Version |
| --- | --- |
| streamlit | 1.68.0 |
| duckdb | 2.0.1 |
| pandas | 3.1.2 |
| numpy | 2.5.5 |
| polars | 2.2.0 |
| nflreadpy | 0.1.5 |
| scikit-learn | 1.10.0 |
| scipy | 1.18.1 |
| pyarrow | 26.0.1 |
| plotly | 7.2.0 |
| pytest | 9.2.0 |

## Source module inventory

| Module | Lines | Functions | Classes |
| --- | --- | --- | --- |
| acquire_play_participation.py | 393 | 0 | 0 |
| acquire_player_injuries.py | 375 | 0 | 0 |
| acquire_player_participation.py | 514 | 1 | 0 |
| acquire_player_roles.py | 374 | 1 | 0 |
| advanced_stats.py | 133 | 2 | 0 |
| app.py | 1612 | 12 | 0 |
| bootstrap.py | 88 | 2 | 0 |
| central_category_catalog.py | 166 | 2 | 0 |
| central_dataset_safety.py | 201 | 2 | 0 |
| central_defensive_features.py | 615 | 5 | 0 |
| central_environment_features.py | 334 | 3 | 0 |
| central_feature_dashboard.py | 861 | 10 | 0 |
| central_feature_quality.py | 590 | 7 | 0 |
| central_feature_registry.py | 379 | 11 | 0 |
| central_feature_writer.py | 812 | 14 | 0 |
| central_matchup_spine.py | 453 | 9 | 0 |
| central_player_features.py | 488 | 7 | 0 |
| central_player_outcomes.py | 225 | 3 | 0 |
| central_position_dataset.py | 607 | 6 | 0 |
| central_quality_audit.py | 226 | 1 | 0 |
| central_source_fingerprint.py | 283 | 5 | 0 |
| central_temporal_validation.py | 469 | 8 | 0 |
| central_weather_features.py | 270 | 3 | 0 |
| charts.py | 129 | 3 | 0 |
| clean_historical.py | 99 | 1 | 0 |
| dashboard_research_cache.py | 241 | 11 | 0 |
| dashboard_shared_components.py | 191 | 4 | 0 |
| data_freshness.py | 464 | 9 | 0 |
| data_loader.py | 29 | 4 | 0 |
| data_quality.py | 84 | 1 | 0 |
| database.py | 304 | 13 | 0 |
| dataset_registry.py | 1071 | 7 | 0 |
| defense_efficiency.py | 473 | 12 | 0 |
| defense_game_context.py | 122 | 2 | 0 |
| defense_historical_trends.py | 480 | 4 | 0 |
| defense_historical_trends_backup.py | 418 | 3 | 0 |
| defense_opponent_adjustment.py | 129 | 2 | 0 |
| defense_play_source.py | 268 | 1 | 0 |
| defense_position.py | 241 | 3 | 0 |
| defense_stats.py | 38 | 1 | 0 |
| defensive_feature_dataset.py | 225 | 4 | 0 |
| defensive_feature_storage.py | 157 | 3 | 0 |
| defensive_feature_writer.py | 780 | 10 | 0 |
| defensive_matchup_dashboard.py | 725 | 10 | 0 |
| diagnose_headshots.py | 31 | 0 | 0 |
| diagnose_players.py | 67 | 0 | 0 |
| efficiency_dashboard.py | 444 | 5 | 0 |
| efficiency_provider.py | 486 | 12 | 0 |
| efficiency_stats.py | 343 | 14 | 0 |
| forecast_dashboard.py | 410 | 10 | 0 |
| game_center.py | 106 | 4 | 0 |
| game_environment_dashboard.py | 830 | 12 | 0 |
| game_environment_external.py | 513 | 7 | 0 |
| game_environment_history.py | 540 | 8 | 0 |
| game_environment_metrics.py | 516 | 12 | 0 |
| game_environment_source.py | 256 | 4 | 0 |
| game_environment_storage.py | 314 | 5 | 0 |
| game_environment_writer.py | 876 | 10 | 0 |
| historical_completion_evidence.py | 157 | 4 | 0 |
| historical_eligibility_report.py | 311 | 6 | 0 |
| historical_evidence_audit.py | 278 | 5 | 0 |
| historical_evidence_registry.py | 129 | 4 | 1 |
| historical_feature_dependencies.py | 146 | 3 | 0 |
| historical_game_center.py | 349 | 7 | 0 |
| historical_observation_lineage.py | 183 | 2 | 0 |
| historical_player_data.py | 265 | 6 | 0 |
| historical_player_population.py | 177 | 2 | 0 |
| historical_population_validation.py | 123 | 3 | 0 |
| historical_publication_evidence.py | 162 | 3 | 0 |
| historical_source_policy.py | 185 | 4 | 0 |
| individual_player_availability.py | 532 | 5 | 0 |
| individual_player_comparisons.py | 619 | 7 | 0 |
| individual_player_config.py | 118 | 4 | 0 |
| individual_player_consistency.py | 373 | 6 | 0 |
| individual_player_dashboard.py | 465 | 1 | 0 |
| individual_player_directory.py | 235 | 3 | 0 |
| individual_player_environment.py | 521 | 5 | 0 |
| individual_player_opponents.py | 382 | 3 | 0 |
| individual_player_performance.py | 272 | 4 | 0 |
| individual_player_provenance.py | 300 | 3 | 0 |
| individual_player_usage.py | 426 | 4 | 0 |
| matchup_breakdown.py | 2191 | 45 | 0 |
| matchup_calculations.py | 1580 | 16 | 0 |
| matchup_data.py | 476 | 8 | 3 |
| ngs_stats.py | 359 | 8 | 0 |
| pbp_supplement_archive.py | 321 | 8 | 3 |
| pbp_supplement_rearchive.py | 357 | 7 | 4 |
| phase12_readiness_report.py | 359 | 6 | 0 |
| phase13_readiness_report.py | 149 | 4 | 0 |
| phase16_documentation_sources.py | 466 | 2 | 0 |
| phase17_central_rebuild.py | 702 | 4 | 0 |
| phase17_database_activation.py | 821 | 6 | 0 |
| phase17_defense_environment_rebuild.py | 668 | 5 | 0 |
| phase17_defense_storage.py | 568 | 4 | 0 |
| phase17_environment_rebuild.py | 660 | 4 | 0 |
| phase17_expanded_datasets.py | 815 | 5 | 0 |
| phase17_feature_temporal_audit.py | 477 | 1 | 0 |
| phase17_final_candidate_acceptance.py | 522 | 2 | 0 |
| phase17_independent_reconstruction.py | 733 | 1 | 0 |
| phase17_independent_reconstruction_corrected.py | 733 | 1 | 0 |
| phase17_manifest_reconciliation.py | 829 | 12 | 0 |
| phase17_participation_rebuild.py | 485 | 4 | 0 |
| phase17_participation_reconciled.py | 603 | 4 | 0 |
| player_advanced_context.py | 507 | 5 | 0 |
| player_availability.py | 395 | 6 | 0 |
| player_baseline_config.py | 86 | 3 | 1 |
| player_baseline_engine.py | 136 | 4 | 0 |
| player_baseline_statistics.py | 210 | 6 | 0 |
| player_dashboard_config.py | 108 | 3 | 0 |
| player_dashboard_defense.py | 180 | 2 | 0 |
| player_dashboard_distributions.py | 150 | 2 | 0 |
| player_dashboard_environment.py | 184 | 2 | 0 |
| player_dashboard_games.py | 163 | 4 | 0 |
| player_dashboard_outputs.py | 160 | 4 | 0 |
| player_dashboard_participation.py | 212 | 2 | 0 |
| player_dashboard_performance.py | 442 | 4 | 0 |
| player_dashboard_players.py | 184 | 2 | 0 |
| player_dashboard_provenance.py | 232 | 3 | 0 |
| player_dashboard_quality.py | 255 | 1 | 0 |
| player_dashboard_research.py | 514 | 4 | 0 |
| player_dataset_config.py | 224 | 4 | 1 |
| player_dataset_fingerprint.py | 200 | 4 | 0 |
| player_dataset_partitions.py | 351 | 8 | 1 |
| player_dataset_pipeline.py | 124 | 2 | 0 |
| player_dataset_preprocessing.py | 395 | 10 | 0 |
| player_estimator_factory.py | 164 | 4 | 0 |
| player_estimator_registry.py | 151 | 4 | 1 |
| player_feature_availability.py | 275 | 3 | 0 |
| player_feature_base.py | 151 | 1 | 0 |
| player_feature_dataset.py | 197 | 2 | 0 |
| player_feature_eligibility.py | 364 | 6 | 0 |
| player_feature_reader.py | 380 | 3 | 0 |
| player_feature_registry.py | 308 | 4 | 0 |
| player_feature_selection.py | 233 | 3 | 0 |
| player_feature_source_manifest.py | 304 | 5 | 0 |
| player_feature_storage.py | 487 | 7 | 0 |
| player_feature_storage_config.py | 164 | 4 | 0 |
| player_game_completion.py | 271 | 4 | 0 |
| player_historical_dataset.py | 319 | 6 | 0 |
| player_identity.py | 215 | 4 | 0 |
| player_injuries.py | 504 | 7 | 0 |
| player_model_comparison.py | 120 | 2 | 0 |
| player_model_config.py | 70 | 0 | 0 |
| player_model_guard.py | 194 | 5 | 1 |
| player_model_lifecycle.py | 222 | 3 | 0 |
| player_model_metrics.py | 223 | 5 | 0 |
| player_model_registry.py | 150 | 5 | 1 |
| player_observation_lineage.py | 313 | 4 | 1 |
| player_opportunity.py | 325 | 3 | 0 |
| player_participation.py | 529 | 5 | 0 |
| player_participation_dashboard.py | 560 | 7 | 0 |
| player_participation_dataset.py | 138 | 2 | 0 |
| player_participation_fingerprint.py | 214 | 5 | 0 |
| player_participation_history.py | 220 | 3 | 0 |
| player_participation_registry.py | 110 | 3 | 0 |
| player_participation_storage.py | 98 | 1 | 0 |
| player_participation_writer.py | 403 | 7 | 0 |
| player_play_participation.py | 377 | 5 | 0 |
| player_population_bias.py | 297 | 7 | 0 |
| player_position_model_engine.py | 192 | 5 | 0 |
| player_position_profiles.py | 175 | 3 | 1 |
| player_prediction_dashboard.py | 355 | 1 | 0 |
| player_prediction_evaluation_records.py | 234 | 2 | 1 |
| player_prediction_identity.py | 167 | 5 | 0 |
| player_prediction_integrity.py | 478 | 4 | 0 |
| player_prediction_metadata.py | 177 | 3 | 0 |
| player_prediction_outcomes.py | 223 | 4 | 0 |
| player_prediction_provenance.py | 143 | 4 | 0 |
| player_prediction_reconciliation.py | 224 | 1 | 1 |
| player_prediction_records.py | 333 | 3 | 0 |
| player_prediction_schema.py | 196 | 2 | 0 |
| player_prediction_storage_config.py | 98 | 3 | 0 |
| player_prediction_store.py | 505 | 2 | 1 |
| player_probability_calibration.py | 171 | 4 | 0 |
| player_probability_config.py | 68 | 1 | 1 |
| player_probability_distributions.py | 160 | 7 | 0 |
| player_probability_engine.py | 157 | 3 | 0 |
| player_probability_uncertainty.py | 67 | 1 | 0 |
| player_publication_evidence.py | 309 | 5 | 0 |
| player_role_features.py | 514 | 7 | 0 |
| player_role_trends.py | 387 | 2 | 0 |
| player_roles.py | 327 | 5 | 0 |
| player_rolling_features.py | 296 | 3 | 0 |
| player_route_analysis.py | 187 | 2 | 0 |
| player_season_features.py | 355 | 2 | 0 |
| player_simulation_config.py | 90 | 1 | 1 |
| player_simulation_correlation.py | 157 | 3 | 0 |
| player_simulation_distributions.py | 202 | 3 | 0 |
| player_simulation_engine.py | 121 | 4 | 0 |
| player_simulation_uncertainty.py | 171 | 3 | 0 |
| player_situational_usage.py | 471 | 4 | 0 |
| player_source_fingerprint.py | 301 | 7 | 0 |
| player_stats.py | 451 | 6 | 0 |
| player_target_relevance.py | 175 | 2 | 0 |
| player_temporal_policy.py | 88 | 3 | 0 |
| player_usage.py | 352 | 4 | 0 |
| player_usage_dashboard.py | 799 | 7 | 0 |
| player_validation_experiments.py | 130 | 2 | 0 |
| player_validation_protocol.py | 83 | 2 | 0 |
| player_variability.py | 357 | 2 | 0 |
| player_weather_controls.py | 534 | 7 | 0 |
| player_weather_dashboard.py | 771 | 11 | 0 |
| player_weather_features.py | 242 | 5 | 0 |
| player_weather_sensitivity.py | 1215 | 12 | 0 |
| player_weather_usage.py | 489 | 5 | 0 |
| prediction_backtest.py | 1294 | 16 | 2 |
| prediction_features.py | 974 | 16 | 2 |
| prediction_forecast.py | 657 | 11 | 2 |
| prediction_market.py | 386 | 10 | 1 |
| prediction_pbp_archive.py | 776 | 11 | 4 |
| prediction_pipeline.py | 1373 | 25 | 2 |
| prospective_collection_audit.py | 99 | 2 | 0 |
| prospective_evidence_policy.py | 162 | 4 | 0 |
| prospective_snapshot.py | 140 | 5 | 0 |
| prospective_snapshot_storage.py | 160 | 1 | 1 |
| prospective_source_registry.py | 65 | 3 | 0 |
| quality_dashboard.py | 391 | 7 | 0 |
| research_matchup.py | 159 | 5 | 0 |
| research_metrics.py | 466 | 22 | 1 |
| research_pbp.py | 220 | 4 | 3 |
| research_reporting.py | 41 | 2 | 0 |
| research_tools_dashboard.py | 428 | 13 | 0 |
| research_tools_dashboard_pre_defense.py | 415 | 13 | 0 |
| research_tools_dashboard_pre_environment.py | 419 | 13 | 0 |
| retrospective_research_policy.py | 79 | 2 | 0 |
| roster_dashboard.py | 149 | 2 | 0 |
| roster_stats.py | 56 | 3 | 0 |
| run_forecasts.py | 125 | 4 | 0 |
| simulation_lab.py | 328 | 3 | 0 |
| stadium_registry.py | 266 | 7 | 0 |
| sync_all.py | 136 | 1 | 0 |
| sync_central_features.py | 198 | 4 | 0 |
| sync_current.py | 50 | 1 | 0 |
| sync_data.py | 41 | 1 | 0 |
| sync_defensive_features.py | 139 | 3 | 0 |
| sync_game_environment.py | 129 | 3 | 0 |
| sync_player_features.py | 129 | 1 | 0 |
| sync_player_features_incremental.py | 302 | 3 | 0 |
| sync_player_participation.py | 186 | 4 | 0 |
| sync_players.py | 55 | 1 | 0 |
| sync_rosters.py | 68 | 1 | 0 |
| sync_statistics.py | 52 | 1 | 0 |
| sync_weather_bulk.py | 258 | 3 | 0 |
| sync_weather_forecasts.py | 142 | 1 | 0 |
| sync_weather_historical_forecasts.py | 551 | 4 | 1 |
| sync_weather_history.py | 183 | 2 | 0 |
| system_research_integration.py | 396 | 8 | 0 |
| team_aliases.py | 16 | 0 | 0 |
| team_branding.py | 75 | 2 | 0 |
| team_identity.py | 79 | 4 | 0 |
| team_stats.py | 57 | 1 | 0 |
| upcoming_game_predictor.py | 195 | 3 | 0 |
| validate_data.py | 524 | 1 | 0 |
| validation_tier_audit.py | 117 | 1 | 0 |
| validation_tier_policy.py | 112 | 5 | 1 |
| verify_stadium_metadata.py | 287 | 7 | 0 |
| version.py | 3 | 0 | 0 |
| weather_archive.py | 218 | 3 | 0 |
| weather_features.py | 212 | 1 | 0 |
| weather_forecast.py | 213 | 3 | 0 |
| weather_forecast_eligibility.py | 255 | 2 | 0 |
| weather_forecast_features.py | 150 | 1 | 0 |
| weather_forecast_provider.py | 183 | 3 | 0 |
| weather_forecast_storage.py | 420 | 3 | 0 |
| weather_historical_eligibility.py | 426 | 6 | 0 |
| weather_historical_features.py | 357 | 2 | 0 |
| weather_historical_provider.py | 461 | 6 | 0 |
| weather_historical_storage.py | 606 | 6 | 0 |
| weather_provider.py | 223 | 3 | 0 |
| weather_storage.py | 370 | 3 | 0 |

## Module interfaces


The following inventory is extracted from top-level Python
definitions. Presence in the inventory does not establish
that a module is reachable from the website or authorized
for execution. Recovery scripts and historical source
copies may also appear.


### `acquire_play_participation.py`

Acquire and inspect nflverse play participation data.

Source SHA256: `376608d2e5b6a88c7ab86aaa23c1210358bd44c028a849b2e4512a382bdabd51`

Imports: datetime, duckdb, hashlib, json, nflreadpy, pathlib, polars, time


### `acquire_player_injuries.py`

Acquire and validate nflverse historical injury reports.

Source SHA256: `830279858a1013089baa5ddc3532b9564e9134854c0ecd6446b7ae4ad5361844`

Imports: datetime, duckdb, hashlib, json, nflreadpy, pandas, pathlib, polars, time


### `acquire_player_participation.py`

Source SHA256: `9fbfdc8419f813e52b45815a48a5ed5227173d6425dde7b3416bbaf4643d2091`

Imports: datetime, duckdb, hashlib, json, nflreadpy, pandas, pathlib, team_identity, time

| Function | Line | Signature |
| --- | --- | --- |
| save_dataset | 22 | frame, filename, source |

### `acquire_player_roles.py`

Acquire and inspect historical depth charts and weekly rosters.

Source SHA256: `01ebf011b1d6a27b874f30cffa62f83fc9d4e436213ee6bc5988b298b7591a96`

Imports: datetime, duckdb, hashlib, json, nflreadpy, pandas, pathlib, polars, time

| Function | Line | Signature |
| --- | --- | --- |
| inspect_dataset | 85 | frame, dataset, season |

### `advanced_stats.py`

Source SHA256: `2eedca37b70611532e46c0c7a9ec269e149c7f19e6232e35320d16ded60d2ba4`

Imports: database, team_aliases

| Function | Line | Signature |
| --- | --- | --- |
| get_advanced_statistics | 7 | season |
| get_yards_allowed | 72 | season |

### `app.py`

Source SHA256: `abac7fff8883ff71813f796131a876ecf0812f282fa6bb1d450f535c5a7eb831`

Imports: advanced_stats, charts, data_freshness, data_loader, database, defense_stats, efficiency_dashboard, efficiency_stats, forecast_dashboard, game_center, historical_game_center, historical_player_data, matchup_breakdown, ngs_stats, pandas, player_stats, polars, quality_dashboard, research_reporting, research_tools_dashboard, roster_dashboard, roster_stats, simulation_lab, streamlit, team_branding, team_stats, threading, upcoming_game_predictor, version

| Function | Line | Signature |
| --- | --- | --- |
| display_missing_values | 83 | data: pd.DataFrame |
| display_metric_value | 103 | value: object |
| get_local_ingestion_timestamp | 109 | table_name: str |
| _remember_selected_game | 121 | game_id: str |
| _completed_game | 127 | game: pd.Series |
| render_games_page | 133 | season: int |
| render_team_advanced_statistics | 484 | season: int |
| render_team_offense | 610 | season: int |
| render_team_defense | 682 | season: int |
| initialization_lock | 744 |  |
| missing_database_tables | 748 |  |
| initialize_application | 754 |  |

### `bootstrap.py`

Source SHA256: `9cf805011697b5bcf011b173d80fdb311ad168e4861ea3c64a9243758cb5a786`

Imports: clean_historical, database, prediction_pipeline, sync_data, sync_players, sync_rosters, sync_statistics, validate_data

| Function | Line | Signature |
| --- | --- | --- |
| database_ready | 26 |  |
| bootstrap_database | 54 |  |

### `central_category_catalog.py`

Standardized defensive research category catalog.

Source SHA256: `2acc41a1d5c57ad35d255c945613c2c76b9b1cb3623aa3c0ddac46b655a12d90`

Imports: central_defensive_features, central_feature_registry, central_player_features, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| build_central_category_catalog | 22 | registry=None |
| summarize_category_catalog | 143 | catalog |

### `central_dataset_safety.py`

Central research dataset safety gate.

Source SHA256: `9bb5b8dd7c746fffa8e89d8974b2b5729b453e7be6b19d4176dd31b95e3aeb06`

Imports: central_matchup_spine, central_temporal_validation

| Function | Line | Signature |
| --- | --- | --- |
| validate_research_dataset | 35 | dataset |
| request_training_dataset | 187 | dataset |

### `central_defensive_features.py`

Central defensive matchup research feature assembly.

Source SHA256: `2ba8038de15a6f1424ab05e015200b87845ff676759b3f5748216f6bc2176c2a`

Imports: central_feature_registry, central_matchup_spine, central_player_features, duckdb, hashlib, json, pandas

| Function | Line | Signature |
| --- | --- | --- |
| select_defensive_features | 48 | registry, *, families=None, feature_ids=None, include_categories=False |
| category_suffix | 111 | columns, values |
| load_defensive_block | 127 | connection, table, selected, family |
| expand_category_block | 190 | block, selected, family, max_columns |
| build_defensive_feature_matrix | 305 | season, *, positions=None, player_ids=None, game_ids=None, families=None, feature_ids=None, include_categories=False, registry=None, max_features=6000 |

### `central_environment_features.py`

Central game environment research feature assembly.

Source SHA256: `5a120cfbd9686d9b67cf560d83b22600630b505b26e5d4f33bfcfd02f2540864`

Imports: central_feature_registry, central_matchup_spine, central_player_features, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| select_environment_features | 32 | registry, *, families=None, feature_ids=None |
| load_environment_block | 93 | connection, table, selected |
| build_environment_feature_matrix | 135 | season, *, positions=None, player_ids=None, game_ids=None, families=None, feature_ids=None, registry=None |

### `central_feature_dashboard.py`

Read-only Central Feature Engine research dashboard.

Source SHA256: `e049232c0bfdf30ea03a54a21b55df0a2223da975e8dbd1357c23ce90df4f9f1`

Imports: central_feature_registry, duckdb, pandas, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| query | 21 | sql, params=None |
| show_table | 34 | frame |
| overview | 51 | season |
| feature_explorer | 154 |  |
| position_datasets | 265 | season |
| feature_quality | 385 | season |
| redundancy_analysis | 535 | season |
| temporal_validation | 619 |  |
| synchronization | 708 |  |
| render_central_feature_engine | 803 | season |

### `central_feature_quality.py`

Central feature quality and missingness analysis.

Source SHA256: `072bf5c4ec1ba2887fbde112d02eab2a5a3bf1a96d8b4e141866b3a59dd8521c`

Imports: central_dataset_safety, central_matchup_spine, hashlib, numpy, pandas

| Function | Line | Signature |
| --- | --- | --- |
| classify_coverage | 30 | coverage |
| profile_feature | 55 | series |
| feature_digest | 185 | series |
| find_exact_duplicates | 205 | matrix, names |
| find_high_correlations | 271 | matrix, names, *, threshold=CORRELATION_THRESHOLD, min_sample=MIN_CORRELATION_SAMPLE |
| build_feature_quality_report | 372 | dataset, *, position=None, calculate_duplicates=True, calculate_correlations=False |
| summarize_quality | 547 | report |

### `central_feature_registry.py`

Central feature catalog and source mapping.

Source SHA256: `ad97709437fcdd7a6b5f885ec34f97e5e23a01762ca995c20cc5abad2e2fa3c2`

Imports: duckdb, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| query | 45 | sql, params=None |
| load_physical_schema | 58 |  |
| make_record | 76 | engine, family, feature, table, classification, *, candidate=True, current_game_excluded=None, source_version=None, join_keys=() |
| load_player_registry | 132 |  |
| load_participation_registry | 164 |  |
| load_defense_registry | 200 |  |
| load_environment_registry | 236 |  |
| build_central_registry | 267 |  |
| get_research_candidates | 359 | registry=None |
| get_approved_training_features | 372 |  |
| get_approved_pregame_features | 377 |  |

### `central_feature_writer.py`

Transactional central feature metadata storage.

Source SHA256: `88743a45d8f7a6edc233f2d561df9c5160c8beb599bebff182764160bf3f7551`

Imports: argparse, central_category_catalog, central_feature_quality, central_feature_registry, central_matchup_spine, central_player_features, central_player_outcomes, central_quality_audit, central_source_fingerprint, central_temporal_validation, datetime, duckdb, gc, hashlib, json, pandas, pathlib, uuid

| Function | Line | Signature |
| --- | --- | --- |
| utc_now | 104 |  |
| file_sha256 | 111 | path |
| verify_backup | 132 | backup_path |
| inspect_existing_tables | 173 |  |
| require_initial_build | 188 |  |
| build_outcome_registry | 207 |  |
| build_all_fingerprints | 233 | registry |
| prepare_quality_metadata | 254 | registry |
| prepare_metadata | 396 |  |
| validate_metadata | 469 | tables |
| normalize_frame | 516 | frame |
| attach_manifests | 533 | tables, fingerprints, backup |
| write_metadata | 604 | tables |
| main | 700 |  |

### `central_matchup_spine.py`

Historical player-game matchup identity spine.

Source SHA256: `a01e5ad927167bb5e277b43f5b7c18d677d9d98cc257cb6fb47d30d38b4fd60c`

Imports: central_feature_registry, pandas, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_player_context | 21 | season=None |
| load_player_availability | 48 | season=None |
| load_team_context | 77 | season=None |
| load_defense_context | 101 | season=None |
| validate_keys | 124 | frame, keys, label |
| normalize_team_values | 139 | series |
| attach_cutoff | 150 | frame |
| build_matchup_spine | 193 | season=None |
| summarize_matchup_spine | 431 | spine |

### `central_player_features.py`

Central player-level research feature assembly.

Source SHA256: `f2d231669eaab725802ec13bfd6168ff2712e812e2ba425d6fd5763629d31b04`

Imports: central_feature_registry, central_matchup_spine, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| quote | 31 | identifier |
| select_player_features | 38 | registry, *, feature_ids=None, families=None, engines=None, include_quarantined=False |
| select_spine | 120 | season, *, positions=None, player_ids=None, game_ids=None |
| load_feature_block | 175 | connection, table, selected |
| build_player_feature_matrix | 239 | season, *, positions=None, player_ids=None, game_ids=None, feature_ids=None, families=None, engines=None, include_quarantined=False, registry=None |
| summarize_feature_coverage | 426 | dataset |
| build_player_feature_inventory | 465 | registry=None |

### `central_player_outcomes.py`

Isolated historical player statistical outcomes.

Source SHA256: `3e9064a02798914568c4e5b202af45c795c20484f546dfca6e4d445cc6725a6d`

Imports: central_feature_registry, central_matchup_spine, central_player_features, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| get_position_outcomes | 63 | position |
| load_historical_outcomes | 76 | context, position |
| summarize_outcome_coverage | 197 | result |

### `central_position_dataset.py`

Unified position-specific historical research datasets.

Source SHA256: `be45902aac263503d7bde619eb35262d255d5c6bf1118aea7b78015f125fb932`

Imports: central_dataset_safety, central_defensive_features, central_environment_features, central_feature_registry, central_matchup_spine, central_player_features, central_player_outcomes, pandas

| Function | Line | Signature |
| --- | --- | --- |
| key_set | 48 | frame |
| validate_block_alignment | 58 | context, dataset |
| build_position_dataset | 78 | season, position, *, player_ids=None, game_ids=None, include_quarantined=True, include_defensive_categories=True, registry=None |
| validate_position_dataset | 344 | dataset |
| materialize_feature_matrix | 485 | dataset, *, feature_ids=None, feature_blocks=None, max_cells=MAX_MATRIX_CELLS |
| summarize_position_dataset | 590 | dataset |

### `central_quality_audit.py`

Position-specific central feature quality audit.

Source SHA256: `7bd4f7c82b5baffff2d289493187d226fa796a7b43b4023a8c22531a2d9b7972`

Imports: central_defensive_features, central_environment_features, central_feature_quality, central_feature_registry, central_player_features, pandas

| Function | Line | Signature |
| --- | --- | --- |
| build_position_quality_audit | 30 | season, position, *, include_quarantined=True, include_defensive_categories=True, registry=None |

### `central_source_fingerprint.py`

Central feature engine source fingerprints.

Source SHA256: `e51384f1a1e5612659e153d1db63432948b338eb494c8b1fd451fcdff5b3f40d`

Imports: central_feature_registry, duckdb, hashlib, json, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| quote | 56 | identifier |
| digest_json | 65 | payload |
| fingerprint_code | 80 |  |
| fingerprint_table | 106 | connection, table, season, *, hash_content=False |
| build_central_fingerprint | 198 | season, registry=None |

### `central_temporal_validation.py`

Central point-in-time and leakage validation.

Source SHA256: `5c9d8df15ff66a67266b9d46baaa7d3b6560f7d6d1bf94ceec0b1f26e5d9eb37`

Imports: central_feature_registry, pandas

| Function | Line | Signature |
| --- | --- | --- |
| parse_utc | 33 | value |
| explicitly_true | 54 | value |
| is_forbidden_source | 69 | table, column |
| assess_source_observation | 105 | reference_game_id, reference_kickoff_utc, observation |
| assess_feature_lineage | 234 | feature, reference, observations=None, *, lineage_complete=False |
| build_temporal_feature_catalog | 381 | registry=None |
| get_approved_feature_ids | 441 |  |
| require_training_approval | 446 | feature_ids |

### `central_weather_features.py`

Isolated weather research sources for the central engine.

Source SHA256: `399daa6b931822cf2c775315729d395c1131b6d79ef2ae56744e4f41229ad697`

Imports: central_feature_registry, central_matchup_spine, central_player_features, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| load_weather_source_catalog | 45 |  |
| load_weather_research_records | 103 | source, *, game_ids=None |
| build_player_weather_context | 187 | season, *, positions=None, player_ids=None, game_ids=None |

### `charts.py`

Source SHA256: `176bb79c20b849bc99fa5a2279f802cef648457b87ba1c146812a6020ba4b48c`

Imports: plotly.express

| Function | Line | Signature |
| --- | --- | --- |
| team_bar_chart | 5 | data, metric, title, ascending=False |
| player_line_chart | 35 | data, metric |
| team_scatter_chart | 101 | data |

### `clean_historical.py`

Source SHA256: `ae28a77824d6d58be0d936b83c948eb87eb317fb1fb5d03dc0f6ed8ebf086072`

Imports: database, datetime, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| clean_historical | 17 |  |

### `dashboard_research_cache.py`

Bounded, database-aware historical research caching.

Source SHA256: `6594235d72c156eb50417a092da9462cc9f6a1a0cc7404f6aa842df1c4c36a47`

Imports: individual_player_config, individual_player_directory, individual_player_performance, pathlib, streamlit, system_research_integration

| Function | Line | Signature |
| --- | --- | --- |
| database_cache_token | 31 | database_path=DB_PATH |
| _cached_directory | 60 | position, season, search, token |
| _cached_profile | 81 | player_id, token |
| _cached_game_logs | 98 | player_id, position, season, token |
| _cached_integrated_research | 119 | player_id, position, season, window, token |
| cached_player_directory | 136 | position=None, season=None, search=None, database_path=DB_PATH |
| cached_player_profile | 151 | player_id, database_path=DB_PATH |
| cached_player_game_logs | 162 | player_id, position, season=None, database_path=DB_PATH |
| cached_integrated_research | 177 | player_id, position, season=None, window=5, database_path=DB_PATH |
| clear_research_cache | 218 |  |
| get_cache_policy | 226 |  |

### `dashboard_shared_components.py`

Shared research dashboard presentation components.

Source SHA256: `c932f49e48a18ec5fb7fde329edd0fb7e7d516c4e004c45f9c25c326b89ab555`

Imports: dashboard_research_cache, streamlit, system_research_integration

| Function | Line | Signature |
| --- | --- | --- |
| render_research_notice | 21 |  |
| render_source_scope_notice | 30 |  |
| render_cache_controls | 47 | key_prefix |
| render_integrated_research_summary | 70 | player_id, position, season=None, key_prefix='integrated' |

### `data_freshness.py`

Source SHA256: `d07bbf1c094e8d999ba08f9078153a3298c3e3754155737fcba04ee76e3f9d84`

Imports: database, datetime, json, requests, zoneinfo

| Function | Line | Signature |
| --- | --- | --- |
| utc_now | 42 |  |
| parse_provider_timestamp | 46 | value |
| fetch_nflverse_workflow_status | 67 | session=None, timeout=15 |
| fetch_provider_update_timestamp | 121 | dataset_name, session=None, timeout=15 |
| classify_freshness | 160 | retrieval_timestamp, provider_timestamp, workflow_status, source_available=True, now=None |
| get_local_dataset_metadata | 198 |  |
| record_dataset_freshness | 261 | dataset_name, retrieval_timestamp, provider_timestamp=_UNSET, workflow_status=_UNSET, latest_season=None, latest_week=None, row_count=None, source_available=True, details=None |
| refresh_dataset_freshness | 331 | session=None |
| get_dataset_freshness | 403 | dataset_name=None |

### `data_loader.py`

Source SHA256: `0ba5fc6140e50994feb0f5a95886f4302ab16584fb6eb950123a0d598d17faf5`

Imports: database, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_teams | 13 |  |
| load_schedule | 18 | season |
| load_seasons | 23 |  |
| load_completed_games | 28 | season |

### `data_quality.py`

Source SHA256: `1eb4ffa9d3ca59e4bf7a09ea839e7c555e90a8c18d580997aeb6fd5db044759c`

Imports: logging, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| clean_player_statistics | 15 | dataframe, season |

### `database.py`

Source SHA256: `549b8363e8b4e2833c676f87d68429dd5ad9a7e2e2addfa6fcc75ae6f4f28dfd`

Imports: collections.abc, duckdb, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| get_connection | 15 |  |
| get_read_connection | 20 |  |
| initialize_database | 25 |  |
| save_dataset_availability | 73 | records: Iterable[Mapping[str, object]] |
| get_dataset_availability | 114 |  |
| save_table | 125 | table_name, dataframe |
| database_status | 160 |  |
| get_teams | 167 |  |
| get_available_seasons | 174 |  |
| get_schedule | 183 | season |
| get_completed_games | 193 | season |
| update_season_schedule | 205 | season, dataframe |
| update_season_statistics | 245 | table_name, season, dataframe |

### `dataset_registry.py`

Dataset source, availability, license, and provenance registry.

Source SHA256: `2be87da1e968b1122a791e11b1dbf2923910c6946d543de4da72462efa719f02`

Imports: __future__, data_freshness, database, typing

| Function | Line | Signature |
| --- | --- | --- |
| build_advanced_metric_availability | 516 | dataset_records: list[dict[str, Any]] |
| _weather_dataset_details | 561 |  |
| _local_dataset_details | 772 | table_name: str |
| _classify_availability | 837 | source_metadata: dict[str, Any] \| None, local_record_count: int \| None |
| refresh_dataset_registry | 856 |  |
| record_dataset_observation | 1007 | dataset_name: str, *, retrieved_at: str, latest_season: int \| None, latest_week: int \| None, row_count: int, workflow_status: str='Retrieved; provider workflow not checked' |
| dataset_registry_json | 1066 |  |

### `defense_efficiency.py`

Comprehensive historical defensive efficiency research.

Source SHA256: `2532d53ce6787617495f5ced474b456484ec2a77a9305532e2bb67e28cb9368b`

Imports: defense_play_source, pandas

| Function | Line | Signature |
| --- | --- | --- |
| add_flags | 25 | frame, family |
| summarize_plays | 42 | frame, extra_keys=None |
| summarize_metric | 71 | frame, source, name, keys |
| attach_metric | 88 | result, frame, source, name, keys |
| build_passing_defense | 102 | plays |
| build_rushing_defense | 158 | plays |
| build_explosive_defense | 181 | plays |
| build_coverage_defense | 244 | plays |
| build_front_defense | 300 | plays |
| build_situational_defense | 329 | plays |
| build_defensive_source_coverage | 367 | plays |
| build_defensive_efficiency | 435 | start_season=2016, end_season=2026 |

### `defense_game_context.py`

Completed-game defensive context.

Source SHA256: `d27cfce9f2d69a8b2cd1d77c98ca84efaec6f21956524c269ff41af4d2fab8dd`

Imports: duckdb, pandas, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_defensive_game_context | 17 |  |
| align_position_defense | 102 | position_defense |

### `defense_historical_trends.py`

Vectorized historical defensive trends.

Source SHA256: `a319b28fb1982b37fc2dc70a408396401a36bd3f548745ef065cc027668eed00`

Imports: defense_game_context, numpy, pandas

| Function | Line | Signature |
| --- | --- | --- |
| select_metrics | 51 | frame |
| grouped_window | 80 | frame, groups, window, operation |
| calculate_defensive_history | 112 | frame, family, metrics=None, context=None |
| build_defensive_historical_trends | 456 | datasets |

### `defense_historical_trends_backup.py`

Historical defensive trends and variability.

Source SHA256: `3194372d0f76b95ab155556106366ebf7906bfb4cb243d3fb739d7ca5aba08f5`

Imports: defense_game_context, numpy, pandas

| Function | Line | Signature |
| --- | --- | --- |
| select_metrics | 53 | frame |
| calculate_defensive_history | 75 | frame, family, metrics=None |
| build_defensive_historical_trends | 397 | datasets |

### `defense_opponent_adjustment.py`

Chronological opponent-adjusted defensive research.

Source SHA256: `10d4a6edc89e33ec21ccfe2aeebabb7eafcabb4d0ce033df2a25c97599fd2027`

Imports: defense_game_context, defense_position, pandas

| Function | Line | Signature |
| --- | --- | --- |
| calculate_opponent_adjustments | 28 | frame |
| build_opponent_adjusted_defense | 121 |  |

### `defense_play_source.py`

Shared defensive play-by-play research loader.

Source SHA256: `b557e17d31521b267455ae9ae18df6306083b0864f32623afe687cc2c80d39d8`

Imports: pandas, pathlib, research_pbp, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_defensive_plays | 57 | season |

### `defense_position.py`

Historical position-specific defensive performance.

Source SHA256: `63d8902233db674de96e1c30474578eb14e16c964e201208ceecf5bb549ca1ec`

Imports: numpy, pandas, player_usage, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| safe_ratio | 99 | numerator, denominator |
| calculate_position_defense | 106 | usage |
| build_position_defense | 226 |  |

### `defense_stats.py`

Source SHA256: `9f67d96a09c2a2e03c672a872c5381491dbe6add82227a18984ba909e9015f80`

Imports: team_stats

| Function | Line | Signature |
| --- | --- | --- |
| get_defensive_statistics | 5 | season |

### `defensive_feature_dataset.py`

Consolidated defensive research datasets.

Source SHA256: `649605ca01ef81476eab0b4735ca35f6da3eea21f4d27fd09047d3efe7be2132`

Imports: defense_efficiency, defense_game_context, defense_historical_trends, defense_opponent_adjustment, defense_position, pandas

| Function | Line | Signature |
| --- | --- | --- |
| build_defensive_datasets | 41 | season |
| build_defensive_registry | 110 | history |
| get_approved_defensive_features | 168 |  |
| validate_defensive_datasets | 173 | datasets |

### `defensive_feature_storage.py`

Defensive storage preparation and source fingerprints.

Source SHA256: `a7ba1cd26459c1e1f8c82a7dc90cb3682845ef2b253e3074fceff4c8cd3513a1`

Imports: defensive_feature_dataset, hashlib, json, pathlib, player_source_fingerprint

| Function | Line | Signature |
| --- | --- | --- |
| file_sha256 | 55 | path |
| build_defensive_fingerprint | 71 | season |
| prepare_defensive_storage | 123 | datasets |

### `defensive_feature_writer.py`

Permanent defensive research storage integration.

Source SHA256: `60c5e92700347cca5af4610dece20c905b87a9b86549de7eb2225d830419bfda`

Imports: argparse, datetime, defense_historical_trends, defensive_feature_dataset, defensive_feature_storage, duckdb, hashlib, json, os, pandas, pathlib, tempfile, time, uuid

| Function | Line | Signature |
| --- | --- | --- |
| utc_now | 45 |  |
| sha256_file | 52 | path |
| verify_backup | 68 | backup |
| table_keys | 96 | table |
| quote | 127 | identifier |
| normalize_frame | 134 | frame |
| stage_frame | 181 | connection, table, frame |
| validate_staged_table | 254 | connection, table |
| initialize_defensive_storage | 338 | *, allow_write=False, verified_backup=None |
| main | 755 |  |

### `defensive_matchup_dashboard.py`

Read-only defensive matchup research dashboard.

Source SHA256: `bb1b4170e3b3d03fbf3b7965f080723a8d5c73b1fa437d1edfaec5c1b4aa437a`

Imports: duckdb, pandas, pathlib, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| query | 87 | sql, params=None |
| load_defensive_table | 100 | season, family, layer='actual', team=None |
| format_name | 147 | value |
| select_categories | 154 | frame, family |
| filter_categories | 187 | frame, selected |
| metric_options | 200 | frame, family |
| show_data_quality | 245 | season |
| show_pressure | 381 | season, team |
| show_overview | 444 | season, team |
| render_defensive_matchups | 497 | season |

### `diagnose_headshots.py`

Source SHA256: `fc91459ffdc0693860d873482e599179f5b8c62383de511a4f8c7987c9ded3d3`

Imports: database


### `diagnose_players.py`

Source SHA256: `b65ba4f3297a3d72c65455bfaf91a12925828f5fc4d884030ac424d31e7e58de`

Imports: nflreadpy


### `efficiency_dashboard.py`

Streamlit interface for historical 2026 team efficiency.

Source SHA256: `55757db1e2e88bcd5e1009fc2235ee1cf0f48b3c58c9667f7d7ad02d52c9cd02`

Imports: data_freshness, datetime, efficiency_provider, efficiency_stats, pandas, polars, streamlit, team_branding

| Function | Line | Signature |
| --- | --- | --- |
| _format_timestamp | 129 | value: object |
| _display_value | 147 | value: object, precision: int=2 |
| _display_table | 155 | data: pl.DataFrame |
| _render_definitions | 162 |  |
| render_efficiency_dashboard | 178 | season: int=2026 |

### `efficiency_provider.py`

Source SHA256: `5b0edc2ec09a368daa54a7684378da1072d5d9f3e8033e68851bd3c9e1ef471d`

Imports: data_freshness, database, dataset_registry, datetime, nflreadpy, polars, streamlit, team_aliases

| Function | Line | Signature |
| --- | --- | --- |
| get_schedule_sync_version | 46 |  |
| get_completed_games | 86 | season: int=HISTORICAL_SEASON |
| get_completed_game_ids | 125 | season: int=HISTORICAL_SEASON |
| prepare_historical_plays | 133 | data: pl.DataFrame, season: int=HISTORICAL_SEASON |
| _load_season_pbp_data_cached | 241 | season: int, schedule_sync_version: str |
| load_season_pbp_data | 367 | season: int |
| _load_historical_plays_cached | 377 | season: int, schedule_sync_version: str |
| load_historical_plays | 389 | season: int=HISTORICAL_SEASON |
| clear_efficiency_cache | 400 |  |
| get_data_summary | 407 | plays: pl.DataFrame \| None=None |
| validate_historical_plays | 431 | season: int=HISTORICAL_SEASON |
| validate_game_coverage | 461 | season: int=HISTORICAL_SEASON |

### `efficiency_stats.py`

Historical efficiency statistics for completed 2026 regular-season games.

Source SHA256: `ec3bbb67745b61879c55492e41486bb556422aec8975149ee647ceb1d2f68efb`

Imports: efficiency_provider, polars

| Function | Line | Signature |
| --- | --- | --- |
| _resolve_plays | 31 | plays: pl.DataFrame \| None=None |
| _limit_to_week | 37 | plays: pl.DataFrame, through_week: int \| None |
| _stat_expressions | 48 |  |
| _aggregate_statistics | 118 | plays: pl.DataFrame, group_columns: list[str] |
| _team_side_statistics | 129 | plays: pl.DataFrame, team_column: str, side: str |
| get_historical_team_statistics | 144 | plays: pl.DataFrame \| None=None, through_week: int \| None=None |
| get_historical_passing_rushing_splits | 159 | plays: pl.DataFrame \| None=None, through_week: int \| None=None |
| get_completed_game_statistics | 187 | game_id: str, plays: pl.DataFrame \| None=None |
| get_completed_game_breakdown | 211 | game_id: str, plays: pl.DataFrame \| None=None |
| get_league_averages | 231 | plays: pl.DataFrame \| None=None, through_week: int \| None=None |
| get_sample_size_warnings | 259 | team_statistics: pl.DataFrame, team: str, minimum_plays: int=MIN_SAMPLE_PLAYS |
| _csv_with_season_metadata | 287 | statistics: pl.DataFrame, plays: pl.DataFrame |
| get_historical_team_statistics_csv | 313 | plays: pl.DataFrame \| None=None, through_week: int \| None=None |
| get_historical_passing_rushing_csv | 327 | plays: pl.DataFrame \| None=None, through_week: int \| None=None |

### `forecast_dashboard.py`

Read-only Streamlit views for locally logged forecast records.

Source SHA256: `9a26e1d0f84b5bf5b4bd514fe9280b9b9b933574c4d71aa5b2d1978a65b94d6d`

Imports: __future__, database, datetime, json, pandas, streamlit, typing, zoneinfo

| Function | Line | Signature |
| --- | --- | --- |
| load_forecast_data | 64 |  |
| _select_available | 97 | connection: Any, table: str, required: tuple[str, ...], optional: tuple[str, ...], order_by: str |
| _payload_for | 127 | row: Mapping[str, Any] |
| _timestamp | 143 | value: object, *, field_name: str |
| _team_names | 159 | payload: Mapping[str, Any] |
| _format_et | 173 | value: object, *, field_name: str |
| latest_upcoming_forecasts | 180 | forecasts: pd.DataFrame, *, now_utc: datetime \| None=None |
| _display_or_unavailable | 253 | value: object |
| graded_past_forecasts | 259 | forecasts: pd.DataFrame, grades: pd.DataFrame, *, now_utc: datetime \| None=None |
| render_forecasts_section | 345 |  |

### `game_center.py`

Source SHA256: `485dc748dd37afaae999c280f508a6c8b6a7d141f35cef129fe7381e9fdb2967`

Imports: database

| Function | Line | Signature |
| --- | --- | --- |
| get_game_weeks | 6 | season |
| get_weekly_games | 19 | season, week |
| get_game_team_stats | 42 | game_id |
| get_game_player_stats | 69 | game_id |

### `game_environment_dashboard.py`

Read-only Game Environment Intelligence dashboard.

Source SHA256: `b3e627fb39589f02b9a010e12dd73227d26bc2d868ab9f871def49bbf1a20541`

Imports: duckdb, game_environment_storage, pandas, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| query | 97 | sql, params=None |
| pretty | 110 | name |
| load_context | 122 | season |
| load_family | 132 | table, season, team |
| attach_context | 153 | frame, context |
| numeric_metrics | 179 | frame |
| display_value | 198 | value |
| render_overview | 206 | season, team, context |
| render_actual_family | 322 | family, season, team, context |
| render_opponent | 520 | season, team, context |
| render_quality | 608 | season |
| render_game_environment | 735 | season |

### `game_environment_external.py`

External game environment research features.

Source SHA256: `b690dbe6e0b12a397df843f1f7ffeba5d3989bd07078b2fbe6fe05b764939147`

Imports: duckdb, game_environment_source, numpy, pandas, pathlib, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| query | 21 | sql, params=None |
| add_flags | 34 | frame, family |
| load_schedule_environment | 48 | season |
| load_weather_environment | 207 | season |
| load_offensive_line_environment | 302 | season |
| load_personnel_environment | 378 | season |
| build_external_environment | 498 | season |

### `game_environment_history.py`

Vectorized historical game environment features.

Source SHA256: `326929ae53f9d782aecb4bc34c10518525a87d590c342df122c632dfc0d49ac1`

Imports: game_environment_external, game_environment_metrics, game_environment_source, numpy, pandas

| Function | Line | Signature |
| --- | --- | --- |
| add_flags | 80 | frame, family |
| select_metrics | 98 | frame |
| grouped_window | 125 | values, groups, window, operation |
| calculate_environment_history | 165 | actuals, context, family |
| build_opponent_environment | 376 | context, history |
| build_environment_registry | 448 | history |
| get_approved_environment_features | 493 |  |
| build_environment_datasets | 498 | season |

### `game_environment_metrics.py`

Historical game environment statistics.

Source SHA256: `6750deaf8eacc145befdbc614723a5b249692b90bfe01b0ecb6813a190516d59`

Imports: game_environment_source, numpy, pandas

| Function | Line | Signature |
| --- | --- | --- |
| safe_ratio | 15 | numerator, denominator |
| summarize_plays | 22 | frame |
| attach_mean | 35 | result, frame, source, metric |
| attach_count | 73 | result, frame, source, metric |
| add_flags | 113 | frame, family |
| build_offensive_volume | 127 | full, filtered |
| build_offensive_pace | 185 | full |
| build_offensive_tendencies | 252 | filtered |
| build_game_script | 308 | full |
| build_offensive_efficiency | 374 | filtered |
| build_scoring_environment | 448 | context |
| build_game_environment | 478 | season |

### `game_environment_source.py`

Shared game environment research data loader.

Source SHA256: `d61cb0db26e13b7cb1d6686a9b0848b033d6808b1943377c1de5dfb906d7ff35`

Imports: duckdb, pandas, pathlib, prediction_features, research_pbp, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_environment_context | 68 | season |
| load_full_game_plays | 115 | season |
| prepare_environment_plays | 154 | frame |
| load_environment_plays | 233 | season |

### `game_environment_storage.py`

Game environment storage preparation and lineage.

Source SHA256: `9051759ee0804703467c88daf0247f9ec9f5f7fd0400ca21bd90194e117d97c3`

Imports: duckdb, game_environment_source, hashlib, json, pathlib, player_source_fingerprint

| Function | Line | Signature |
| --- | --- | --- |
| file_sha256 | 71 | path |
| hash_dependency_table | 87 | connection, table, season |
| build_environment_fingerprint | 141 | season |
| validate_environment_datasets | 192 | datasets |
| prepare_environment_storage | 282 | datasets |

### `game_environment_writer.py`

Permanent game environment storage initialization.

Source SHA256: `b860faf98bdd4c303282cbd19058c489502946bea145233943200e2393e618f9`

Imports: argparse, datetime, duckdb, game_environment_history, game_environment_source, game_environment_storage, json, os, pandas, pathlib, shutil, tempfile, time, uuid

| Function | Line | Signature |
| --- | --- | --- |
| utc_now | 53 |  |
| quote | 60 | identifier |
| verify_backup | 67 | backup |
| table_keys | 100 | table |
| normalize_frame | 120 | frame, table |
| stage_frame | 198 | connection, table, frame |
| validate_table | 301 | connection, table |
| validate_relationships | 385 | connection |
| initialize_environment_storage | 440 | *, allow_write=False, verified_backup=None |
| main | 851 |  |

### `historical_completion_evidence.py`

Historical game completion evidence classification.

Source SHA256: `fdd36b46dd77f25a29c0dad7ae26f18ce20a09ac979ae981b78fe4e03aad7840`

Imports: datetime, pandas

| Function | Line | Signature |
| --- | --- | --- |
| parse_aware_utc | 20 | value |
| derive_completion_timestamp | 39 | actual_start, duration_minutes |
| assess_completion_evidence | 59 | game_id, evidence_type, completion_timestamp=None, source_id=None, evidence_record_id=None |
| assess_completion_before_cutoff | 118 | completion_timestamp, reference_kickoff, cutoff_minutes=60 |

### `historical_eligibility_report.py`

Unified historical feature eligibility reassessment.

Source SHA256: `9feacea33d637e7a556031dfa8f841b3c56b54c5548c68ac63842d5af234327f`

Imports: duckdb, historical_feature_dependencies, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| load_eligibility_inputs | 25 | database_path=DB_PATH |
| build_historical_eligibility_report | 51 | database_path=DB_PATH |
| summarize_historical_eligibility | 240 | features |
| build_eligibility_blockers | 268 | features |
| get_approved_historical_features | 302 |  |
| require_historical_training_authorization | 307 |  |

### `historical_evidence_audit.py`

Read-only historical evidence audit.

Source SHA256: `21d5b10480a3d8fb8ae3ebc241386c33a35e9ebb92f69ec33c96b0fb85a89c39`

Imports: duckdb, historical_evidence_registry, historical_source_policy, pandas, pathlib, re

| Function | Line | Signature |
| --- | --- | --- |
| is_timestamp_field | 78 | column_name, data_type |
| classify_timestamp_field | 100 | column_name |
| quote | 153 | identifier |
| build_timestamp_inventory | 160 | database_path=DB_PATH |
| build_historical_evidence_audit | 252 | database_path=DB_PATH |

### `historical_evidence_registry.py`

Historical evidence source registry.

Source SHA256: `50227702d186085be09f57c71de35e4f4f31835df680134b4c673ac4c41f3b7b`

Imports: dataclasses, pandas

| Function | Line | Signature |
| --- | --- | --- |
| build_evidence_registry | 96 |  |
| get_evidence_source | 108 | source_id |
| get_verified_evidence_sources | 118 |  |
| require_acquisition_authorization | 123 | source_id |

Classes: EvidenceSource

### `historical_feature_dependencies.py`

Conservative historical feature dependency registry.

Source SHA256: `f95ad0f07a0340854c6f0aadf048072ca8faa8395b8ca3da2f148960c1ec6797`

Imports: historical_source_policy, pandas

| Function | Line | Signature |
| --- | --- | --- |
| get_candidate_dependencies | 68 | engine, family |
| assess_feature_dependencies | 86 | engine, family, season |
| build_feature_dependency_catalog | 124 | registry |

### `historical_game_center.py`

Completed-game play-by-play summaries and research exports.

Source SHA256: `d19ba852c14f832f351ee27535495a95f4a1302328902aa00e5610a6467e3348`

Imports: __future__, database, efficiency_provider, json, pandas, polars, typing

| Function | Line | Signature |
| --- | --- | --- |
| get_completed_game | 34 | game_id: str |
| get_completed_game_plays | 75 | game_id: str, season: int \| None=None |
| get_quarter_scores | 110 | plays: pl.DataFrame, home_score: int, away_score: int |
| get_scoring_drives | 211 | plays: pl.DataFrame |
| play_by_play_table | 300 | plays: pl.DataFrame |
| records_to_json | 312 | records: pd.DataFrame |
| historical_game_json | 318 | game: dict[str, Any], quarter_scores: pd.DataFrame, scoring_drives: pd.DataFrame, play_by_play: pd.DataFrame, retrieval_timestamp: str \| None, team_box_score: pd.DataFrame \| None=None, player_box_score: pd.DataFrame \| None=None, missing_fields: list[str] \| None=None |

### `historical_observation_lineage.py`

Candidate historical observation relationships.

Source SHA256: `7c37d8ccd5e07f629e639bf6940eaae1210a5d5bb4947c0c4e2eb71f1f864b5a`

Imports: duckdb, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| build_candidate_lineage | 15 | season, window=8, database_path=DB_PATH |
| summarize_candidate_lineage | 150 | lineage |

### `historical_player_data.py`

On-demand historical snap-count and participation records.

Source SHA256: `a40f132b6fdd0873fc0c05126bf433b735e5d0f120fe8c5b447af584d025318b`

Imports: __future__, data_freshness, database, dataset_registry, datetime, efficiency_provider, nflreadpy, polars, re, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_historical_rosters | 43 | season: int |
| load_historical_snap_counts | 55 | season: int |
| get_player_snap_counts | 107 | player_id: str, season: int |
| load_historical_participation | 159 | season: int |
| _player_ids | 223 | value: object |
| get_player_participation | 232 | player_id: str, season: int |

### `historical_player_population.py`

Historical player population research.

Source SHA256: `1ab5f7a1939d746071b926746ca5585b6c1c86ad18d30351234c3bfefeebb9aa`

Imports: duckdb, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| build_historical_player_population | 20 | season, database_path=DB_PATH |
| summarize_historical_population | 142 | population |

### `historical_population_validation.py`

Historical population validation diagnostics.

Source SHA256: `33d628e9e9cfe57528597ebcc82250f7653c14a94c193cd24f1eae78a27c31f8`

Imports: historical_player_population, pandas

| Function | Line | Signature |
| --- | --- | --- |
| validate_population_structure | 13 | population |
| build_population_validation_report | 58 | population |
| require_verified_population | 119 | *args, **kwargs |

### `historical_publication_evidence.py`

Historical publication evidence classification.

Source SHA256: `4aafc45046e9a9e162eb0441e01f8e3f2b86817dc5e7925f6e6a590f6aea387f`

Imports: datetime, historical_completion_evidence

| Function | Line | Signature |
| --- | --- | --- |
| assess_publication_evidence | 29 | source_id, source_version, evidence_type, publication_timestamp=None, evidence_record_id=None |
| assess_publication_chronology | 83 | source_game_id, reference_game_id, completion_timestamp, publication_timestamp, reference_kickoff, cutoff_minutes=60 |
| require_verified_publication | 158 | *args, **kwargs |

### `historical_source_policy.py`

Dataset-specific historical source policies.

Source SHA256: `6160733e6939982900a6bb38ba157e6d72368a1dd564a8175eb7aa82c5b3656f`

Imports: pandas

| Function | Line | Signature |
| --- | --- | --- |
| assess_source_policy | 76 | dataset, season |
| assess_source_dependencies | 133 | datasets, season |
| build_source_policy_catalog | 170 |  |
| get_approved_source_policies | 183 |  |

### `individual_player_availability.py`

Source SHA256: `0f6d1c14a5276400286436780dcb2270d9d2bf3c59983e3552cbf395fb11882f`

Imports: duckdb, individual_player_config, numpy, pandas, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_availability_family | 141 | logs, family, database_path=DB_PATH |
| load_roster_availability_history | 239 | player_id, seasons, database_path=DB_PATH |
| summarize_availability | 311 | records |
| summarize_family_coverage | 331 | records, family |
| render_individual_availability | 358 | logs, position |

### `individual_player_comparisons.py`

Source SHA256: `eaeef63f138b293f8a722faff7380eed399bbfede5950e72994ea999ed9fd591`

Imports: altair, individual_player_config, individual_player_consistency, individual_player_directory, individual_player_environment, individual_player_performance, individual_player_usage, numpy, pandas, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| select_comparison_window | 43 | logs, position, window=None |
| load_comparison_records | 91 | player_ids, position, season=None, window=None |
| summarize_player_comparison | 156 | players, position |
| build_comparison_distribution | 217 | players, metric |
| summarize_comparison_usage | 250 | players, position, window=3 |
| summarize_comparison_environment | 312 | players, category, metric |
| render_individual_comparisons | 361 | logs, position |

### `individual_player_config.py`

Source SHA256: `6f34b200d3ede4b8321be0d4cd52c4336a9a9b73fa038809b15edc286aecca90`

Imports: pathlib, player_dashboard_config

| Function | Line | Signature |
| --- | --- | --- |
| get_position_metrics | 68 | position |
| get_individual_analysis_policy | 78 |  |
| validate_season | 98 | season |
| validate_position | 111 | position |

### `individual_player_consistency.py`

Source SHA256: `9622d51bd8e074b4df2b4a610ce5c14fd2e2c92d8d8bf6f02d72260ca4114f11`

Imports: individual_player_config, numpy, pandas, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| get_valid_values | 23 | logs, metric |
| summarize_consistency | 34 | logs, metric |
| build_historical_histogram | 101 | logs, metric |
| build_rolling_variability | 141 | logs, metric |
| display_number | 202 | value |
| render_individual_consistency | 211 | logs, position |

### `individual_player_dashboard.py`

Source SHA256: `19e3a5f3abdb6bc1cdb2731d7d85aa97f03d5838a174169a7c8dbca2d6767e2a`

Imports: dashboard_research_cache, dashboard_shared_components, individual_player_availability, individual_player_comparisons, individual_player_config, individual_player_consistency, individual_player_directory, individual_player_environment, individual_player_opponents, individual_player_performance, individual_player_provenance, individual_player_usage, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| render_individual_player_analysis | 73 |  |

### `individual_player_directory.py`

Source SHA256: `68207cb69595f4a57fb671809578d84d10de2a84b480bec85f3a8a59fa6a85ef`

Imports: duckdb, individual_player_config, pandas

| Function | Line | Signature |
| --- | --- | --- |
| load_player_directory | 11 | position=None, season=None, search=None, database_path=DB_PATH |
| select_directory_player | 143 | directory, player_id |
| load_player_career_profile | 157 | player_id, database_path=DB_PATH |

### `individual_player_environment.py`

Source SHA256: `0b71dab1313584d898187ca947bf11dc7f9111f654e3d0684571f97d8d79ba5c`

Imports: duckdb, individual_player_config, numpy, pandas, streamlit, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| numeric_values | 41 | values |
| categorize_environment | 52 | records |
| load_individual_environment | 221 | logs, database_path=DB_PATH |
| summarize_environment | 308 | records, category, metric |
| render_individual_environment | 370 | logs, position |

### `individual_player_opponents.py`

Source SHA256: `49f6f1966a842e14fca7d672bb67b6f399d9e4414544473f5282437defa2ed22`

Imports: duckdb, individual_player_config, numpy, pandas, streamlit, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| summarize_opponent_performance | 47 | logs, metric |
| load_opponent_defensive_context | 109 | logs, position, window=5, database_path=DB_PATH |
| render_individual_opponents | 251 | logs, position |

### `individual_player_performance.py`

Source SHA256: `71e509f3932d810cecfbf5f71675d002700878cefa0dae2545fddd0513ec4979`

Imports: duckdb, individual_player_config, numpy, pandas, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_individual_game_logs | 15 | player_id, position, season=None, database_path=DB_PATH |
| summarize_individual_performance | 133 | logs, position |
| summarize_season_performance | 175 | logs, position |
| build_rolling_performance | 210 | logs, position, metric |

### `individual_player_provenance.py`

Source SHA256: `5e126390bbb884b75b04a682fc26a4ad4b7662f7a7c71bf72b79eaad2f60f59d`

Imports: duckdb, individual_player_config, pandas, phase12_readiness_report, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_individual_source_catalog | 96 | database_path=DB_PATH |
| build_selected_metric_coverage | 164 | logs, position |
| render_individual_provenance | 197 | logs, position |

### `individual_player_usage.py`

Source SHA256: `4e1565493a1f4f30db6e8e2c5660d3afde274b4a7ed99886235b395aef735241`

Imports: duckdb, individual_player_config, numpy, pandas, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_usage_family | 87 | logs, table, columns, database_path=DB_PATH |
| load_individual_usage | 196 | logs, position, window=3, database_path=DB_PATH |
| summarize_usage_family | 280 | records, columns |
| render_individual_usage | 308 | logs, position |

### `matchup_breakdown.py`

Streamlit components for the historical Matchup Breakdown.

Source SHA256: `4bc760a6c34bf07ed74ff012273a77b4d079f5c5e2fda9befd53be853d1db069`

Imports: PIL, __future__, collections.abc, datetime, io, json, matchup_calculations, matchup_data, math, pandas, polars, streamlit, team_aliases, textwrap, typing

| Function | Line | Signature |
| --- | --- | --- |
| _number | 56 | value: object |
| _sum_value | 66 | frame: pd.DataFrame, column: str |
| _safe_share | 75 | numerator: float \| None, denominator: float \| None |
| _display | 83 | value: object, unit: str='', precision: int=1 |
| _normalize_player_teams | 93 | frame: pd.DataFrame |
| _team_records | 102 | schedule: pd.DataFrame, team: str |
| _team_identity | 131 | teams: pd.DataFrame, team_abbr: str |
| _player_totals | 155 | player_stats: pd.DataFrame, team: str |
| _team_stat_total | 225 | team_stats: pd.DataFrame, team: str, column: str |
| _play_rows | 238 | plays: pl.DataFrame, *, team: str, column: str, player_id: str \| None=None |
| _player_play_counts | 270 | plays: pl.DataFrame, team: str, player_id: str, *, kind: str |
| _team_play_denominators | 320 | plays: pl.DataFrame, team: str, *, kind: str |
| _injuries_for_team | 365 | injuries: pd.DataFrame, team: str, week: int |
| _rank_value | 389 | rankings: pd.DataFrame, team: str, metric_key: str |
| _build_personnel | 405 | snapshot: MatchupSnapshot, team: str, opponent: str, rankings: pd.DataFrame, qb: dict[str, Any] |
| _build_qb_profile | 549 | snapshot: MatchupSnapshot, team: str, opponent: str, rankings: pd.DataFrame, qb: dict[str, Any] |
| _records_for_report | 709 | snapshot: MatchupSnapshot, rankings: pd.DataFrame |
| _kickoff_timestamp | 798 | game_date: str, kickoff: str |
| _metric_table | 817 | rankings: pd.DataFrame |
| _format_percent | 879 | value: object |
| _pass_catcher_table | 885 | records: list[dict[str, Any]] |
| _backfield_table | 906 | records: list[dict[str, Any]] |
| _qb_table | 933 | qb: dict[str, Any] |
| _source_caption | 951 | snapshot: MatchupSnapshot |
| _efficiency_value | 971 | record: Mapping[str, Any], metric_key: str |
| _passing_cell_text | 1011 | cell: Mapping[str, Any] |
| _render_passing_distribution | 1028 | title: str, distribution: Mapping[str, Any] |
| _league_average_table | 1122 | league_averages: Mapping[str, Mapping[str, Any]] |
| _comparison_export_csv | 1155 | payload: Mapping[str, Any] |
| _matchup_png_lines | 1221 | payload: Mapping[str, Any] |
| _display_team_header | 1256 | team_report: dict[str, Any] |
| _render_rankings_page | 1281 | header: dict[str, Any], team_reports: dict[str, dict[str, Any]] |
| _render_efficiency_card | 1347 | snapshot: MatchupSnapshot, header: dict[str, Any] |
| _render_matchup_exports | 1494 | header: dict[str, Any], snapshot: MatchupSnapshot |
| _render_injuries | 1552 | snapshot: MatchupSnapshot, report: dict[str, Any] |
| _render_team_personnel | 1604 | snapshot: MatchupSnapshot, report: dict[str, Any] |
| _json_safe | 1710 | value: Any |
| _export_personnel_rows | 1733 | team_reports: dict[str, dict[str, Any]] |
| _report_payload | 1765 | header: dict[str, Any], team_reports: dict[str, dict[str, Any]], rank_export: pd.DataFrame, snapshot: MatchupSnapshot |
| _report_lines | 1833 | header: dict[str, Any], team_reports: dict[str, dict[str, Any]] |
| _render_image | 1934 | lines: Sequence[str] |
| _image_bytes | 1963 | image: Image.Image, format_name: str |
| _export_controls | 1971 | header: dict[str, Any], team_reports: dict[str, dict[str, Any]], rank_export: pd.DataFrame, snapshot: MatchupSnapshot |
| _render_print_styles | 2060 |  |
| render_matchup_breakdown | 2085 | game_id: str, season: int=2026 |

### `matchup_calculations.py`

Reproducible calculations for the historical NFL matchup breakdown.

Source SHA256: `c87747b7149d61f143945b477b96605c292fc4e500805ef8331ce6fa701ee1f2`

Imports: __future__, collections.abc, efficiency_stats, math, pandas, polars, team_aliases, typing

| Function | Line | Signature |
| --- | --- | --- |
| _finite_number | 396 | value: object |
| _sum_column | 406 | frame: pd.DataFrame, column: str |
| _ratio | 417 | numerator: float \| None, denominator: float \| None, multiplier: float=1.0 |
| _passer_rating | 430 | completions: float \| None, attempts: float \| None, yards: float \| None, touchdowns: float \| None, interceptions: float \| None |
| filter_2026_completed_records | 457 | data: pl.DataFrame, completed_game_ids: Sequence[str] \| set[str], before_week: int |
| rank_teams | 544 | teams: Sequence[str], values: Mapping[str, object], sample_sizes: Mapping[str, int], *, lower_is_better: bool, minimum_sample: int=MIN_TEAM_SAMPLE |
| build_team_rankings | 594 | team_stats: pd.DataFrame, plays: pl.DataFrame \| None, teams: Sequence[str], *, minimum_sample: int=MIN_TEAM_SAMPLE |
| _output_number | 851 | value: object |
| _efficiency_metric_record | 860 | row: Mapping[str, Any] \| None, definition: Mapping[str, Any], rank: int \| None |
| _unavailable_passing_distribution | 900 | reason: str |
| build_passing_distributions | 935 | plays: pl.DataFrame, teams: Sequence[str] |
| build_matchup_efficiency_data | 1137 | plays: pl.DataFrame, teams: Sequence[str], away_team: str, home_team: str, selected_week: int |
| build_matchup_export_payload | 1348 | game: Mapping[str, Any], efficiency_data: Mapping[str, Any], retrieved_at: str \| None |
| grade_for_rank | 1393 | rank: int \| None |
| estimate_research_line | 1417 | per_game_average: object, games_played: int, defense_rank: int \| None, *, minimum_games: int=MIN_PLAYER_GAMES |
| resolve_starting_qb | 1445 | depth_chart: pd.DataFrame, injuries: pd.DataFrame, team: str, game_week: int, kickoff: object |

### `matchup_data.py`

Swappable, cached data providers for 2026 matchup research.

Source SHA256: `8d67966aa454bf7d341918357d5c95155be8a9b06beb1d5cb559e5e81604887e`

Imports: __future__, data_freshness, database, dataclasses, dataset_registry, datetime, efficiency_provider, matchup_calculations, nflreadpy, pandas, polars, streamlit, team_aliases, typing

| Function | Line | Signature |
| --- | --- | --- |
| _utc_timestamp | 78 |  |
| _cache_token | 84 |  |
| _load_selected_game | 99 | game_id: str |
| _load_local_records | 121 | cache_token: str, before_week: int |
| _load_pregame_plays_cached | 228 | cache_token: str, before_week: int, completed_game_ids: tuple[str, ...] |
| _load_processed_matchup_tables | 244 | cache_token: str, before_week: int, completed_game_ids: tuple[str, ...], team_list: tuple[str, ...], away_team: str, home_team: str |
| _load_2026_injuries | 279 |  |
| _load_2026_depth_chart | 329 |  |

Classes: MatchupSnapshot, MatchupDataProvider, NflVerseMatchupProvider

### `ngs_stats.py`

Verified 2026 Next Gen Stats player records for completed regular-season games.

Source SHA256: `bf39672a72d07cda8e12f836a9bd56fd159d923d7c48caf8171284f48cbd185a`

Imports: __future__, data_freshness, database, dataset_registry, datetime, efficiency_provider, nflreadpy, polars, streamlit, team_aliases, typing

| Function | Line | Signature |
| --- | --- | --- |
| _schedule_team_weeks | 101 | completed_schedule: pl.DataFrame |
| prepare_2026_ngs_stats | 163 | data: pl.DataFrame, completed_schedule: pl.DataFrame |
| _load_completed_schedule | 225 | season: int |
| _load_2026_ngs_stats_cached | 246 | stat_type: NgsStatType, schedule_sync_version: str |
| load_2026_ngs_stats | 315 | stat_type: NgsStatType |
| get_player_ngs_stats | 326 | player_id: str, stat_type: NgsStatType |
| build_ngs_player_export | 339 | records: pl.DataFrame, player_id: str, stat_type: NgsStatType, retrieved_at: str |
| get_ngs_types_for_position | 356 | position: str |

### `pbp_supplement_archive.py`

Resumable, idempotent archive of supplemental nflverse play-by-play columns.

The frozen ``prediction_pbp_archive`` is left untouched so forecast data
versions do not change. The extra raw columns are stored, unfiltered, in
``prediction_pbp_supplement`` keyed by ``(season, game_id, play_id)`` with its
own manifest. One season is processed per call, one request per season.

Source SHA256: `7aea7d4490fad1c8db48a8081e72c89c773497ed29b2e701f74d488f9efe3e3e`

Imports: __future__, argparse, ctypes, dataclasses, datetime, duckdb, json, pathlib, prediction_pbp_archive, typing

| Function | Line | Signature |
| --- | --- | --- |
| memory_used_percent | 47 |  |
| check_memory | 68 | ceiling: float=RAM_CEILING_PERCENT, reader=memory_used_percent |
| _create_tables | 94 | connection: Any, columns: tuple[str, ...] |
| verify_physical_schema | 117 | connection: Any, source_path: Path |
| archive_supplement_file | 143 | source_path: Path, season: int, *, source_version: str, retrieved_at_utc: str, database_path: Path, temp_directory: Path, memory_limit: str='256MB' |
| season_already_archived | 243 | database_path: Path, season: int |
| run_season | 260 | season: int, *, staging_directory: Path, database_path: Path, temp_directory: Path, ceiling: float=RAM_CEILING_PERCENT, memory_reader=memory_used_percent, downloader=download_pbp_season |
| _main | 294 |  |

Classes: SupplementSchemaError, MemoryCeilingError, SupplementResult

### `pbp_supplement_rearchive.py`

Task-specific, checkpointed supplemental PBP re-archive.

The settings in config/pbp_supplement_rearchive.json apply only to this
runner. The normal supplemental archive's 60% guard is unchanged.
Committed chunks and their offsets are recorded together; a pause retains
them, while the hard stop removes the incomplete season's rows and progress.
Staged source files and their metadata are never removed by this runner.

Source SHA256: `9e37040f40cd5db6f741f4cb5c6244a93914a7c9c962d0323829238cd3945adc`

Imports: __future__, ctypes, dataclasses, datetime, duckdb, json, pathlib, pbp_supplement_archive, prediction_pbp_archive, time, typing

| Function | Line | Signature |
| --- | --- | --- |
| load_config | 51 | path: Path=CONFIG_PATH |
| physical_memory_percent | 56 |  |
| _rollback_partial | 99 | connection: Any, season: int, source_hash: str |
| _rollback_saved_partial | 117 | database_path: Path, temp_directory: Path, config: RearchiveConfig, season: int |
| _completed_season | 140 | database_path: Path, staging_directory: Path, config: RearchiveConfig, season: int |
| archive_file | 170 | source_path: Path, season: int, source_version: str, retrieved_at_utc: str, expected_hash: str, expected_size: int, database_path: Path, temp_directory: Path, config: RearchiveConfig, guard: MemoryGuard |
| run_season | 308 | season: int, database_path: Path, staging_directory: Path, temp_directory: Path, config: RearchiveConfig, reader: Callable[[], float]=physical_memory_percent |

Classes: RearchiveConfig, RearchivePaused, RearchiveHardStop, MemoryGuard

### `phase12_readiness_report.py`

Unified Phase 12 validation readiness reporting.

Source SHA256: `de8b47bae2962a0b8359f62769d9c71eff09f50531e8fbdea985142c4dee56b9`

Imports: historical_eligibility_report, pandas, pathlib, player_model_guard, player_model_lifecycle, prospective_source_registry, validation_tier_audit

| Function | Line | Signature |
| --- | --- | --- |
| build_phase12_milestone_registry | 46 |  |
| build_operational_blocker_registry | 65 |  |
| build_phase13_handoff | 166 |  |
| build_phase12_readiness_report | 184 | database_path=DB_PATH |
| require_operational_validation | 348 |  |
| require_phase13_execution | 355 |  |

### `phase13_readiness_report.py`

Phase 13 storage architecture readiness reporting.

Source SHA256: `331bec97f285a0b602cbe5582d12463aa0d83b147fbc864a19a96d0db3738203`

Imports: phase12_readiness_report, player_model_guard, player_prediction_integrity, player_prediction_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| build_phase13_milestone_registry | 35 |  |
| build_phase14_handoff | 52 |  |
| build_phase13_readiness_report | 72 | store |
| require_phase14_execution | 145 |  |

### `phase16_documentation_sources.py`

Source SHA256: `507acc07c526ef6c33725129b5b1f1541486cce0a6b5a347288beccd49573155`

Imports: ast, datetime, duckdb, hashlib, importlib.metadata, json, pathlib, sys

| Function | Line | Signature |
| --- | --- | --- |
| sha | 24 | path |
| load | 32 | path |

### `phase17_central_rebuild.py`

Source SHA256: `b20388ab490fa89778b2fb4bf9837f4b1c2e6444e9b2842960967c21265f2b0f`

Imports: datetime, duckdb, hashlib, json, pathlib, pickle, socket

| Function | Line | Signature |
| --- | --- | --- |
| sha | 43 | path |
| q | 49 | name |
| deny | 76 | *args, **kwargs |
| guarded_connect | 80 | database=':memory:', *args, **kwargs |

### `phase17_database_activation.py`

Source SHA256: `525036fb54f5109d12ed41b12878acafc84d423f298772c7bc820b64a639285c`

Imports: datetime, duckdb, hashlib, json, os, pathlib, shutil

| Function | Line | Signature |
| --- | --- | --- |
| sha | 27 | path |
| utc_now | 35 |  |
| verify_no_wal | 41 | *paths |
| write_json_atomic | 51 | path, data |
| quote | 310 | name |
| validate_database | 316 | path, verbose=True |

### `phase17_defense_environment_rebuild.py`

Source SHA256: `d8403a2daa9491a49608a0a867008d2a5ac00027b58c6f0ec1c22c4230e05fd9`

Imports: datetime, duckdb, gc, hashlib, json, pathlib, pickle, socket

| Function | Line | Signature |
| --- | --- | --- |
| sha | 37 | path |
| q | 43 | name |
| deny | 70 | *args, **kwargs |
| guarded_connect | 74 | database=':memory:', *args, **kwargs |
| checkpoint | 96 | name, builder, fingerprint_builder |

### `phase17_defense_storage.py`

Source SHA256: `5e7f0e3d22a411d2280469168c94d540483a054dd59d7d052008713cf3fcd1dc`

Imports: datetime, duckdb, hashlib, json, pathlib, pickle, socket

| Function | Line | Signature |
| --- | --- | --- |
| sha | 42 | path |
| q | 48 | name |
| deny | 89 | *args, **kwargs |
| guarded_connect | 93 | database=':memory:', *args, **kwargs |

### `phase17_environment_rebuild.py`

Source SHA256: `9084690c6fcdb3562a8ef2c852ac2e926f662716e625b0f1526308bbf1f63c5c`

Imports: datetime, duckdb, hashlib, json, pathlib, pickle, socket

| Function | Line | Signature |
| --- | --- | --- |
| sha | 42 | path |
| q | 48 | name |
| deny | 79 | *args, **kwargs |
| guarded_connect | 83 | database=':memory:', *args, **kwargs |

### `phase17_expanded_datasets.py`

Source SHA256: `7453c1bd96687d3a9e4f2500f417adf5cec7e3ed6f9b851b1cd7a211824cf582`

Imports: datetime, duckdb, gc, hashlib, json, pandas, pathlib, socket

| Function | Line | Signature |
| --- | --- | --- |
| sha | 45 | path |
| deny | 82 | *args, **kwargs |
| guarded_connect | 88 | database=':memory:', *args, **kwargs |
| export | 166 | frame, directory, name |
| partition | 191 | week |

### `phase17_feature_temporal_audit.py`

Source SHA256: `c3aa7b9932d25c096d4c223e62b1e15e99204c59b129f16a961e851b146d86e3`

Imports: datetime, duckdb, gc, hashlib, json, numpy, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| sha | 31 | path |

### `phase17_final_candidate_acceptance.py`

Source SHA256: `0424c8f615dcd65c4fd88054a488a49a2db622d210ff19f4e4e99092b991ba5d`

Imports: datetime, duckdb, hashlib, json, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| load | 11 | name |
| sha | 19 | path |

### `phase17_independent_reconstruction.py`

Source SHA256: `15ee4c42ec3628d57777631291e56ce0e9600036fbe3644c9f6da92381867d01`

Imports: datetime, hashlib, json, numpy, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| sha | 74 | path |

### `phase17_independent_reconstruction_corrected.py`

Source SHA256: `2da2c3161b6cac2896282ac202cfb1915a4f7a81a9d3fe943d2c3e1e9ed52740`

Imports: datetime, hashlib, json, numpy, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| sha | 74 | path |

### `phase17_manifest_reconciliation.py`

Source SHA256: `f150760918a7182f1a2e84f9fc84adbeec097ef0011db1556b53c05b05587dc7`

Imports: datetime, duckdb, hashlib, json, pathlib, shutil, socket, uuid

| Function | Line | Signature |
| --- | --- | --- |
| sha | 46 | path |
| q | 52 | name |
| utc | 55 |  |
| encode | 60 | value |
| deny | 105 | *args, **kwargs |
| guarded_connect | 111 | database=':memory:', *args, **kwargs |
| execute | 155 | c, sql, params=None |
| scalar | 161 | c, sql, params=None |
| difference | 164 | c, left, right |
| insert_record | 173 | c, table, record |
| prepare_records | 222 | family, fingerprint |
| write_records | 393 | records |

### `phase17_participation_rebuild.py`

Source SHA256: `1de1bbd131d493fa072e3f81951bbd2cc4914d73f9da08b806e8082cf9e8368a`

Imports: datetime, duckdb, hashlib, json, pathlib, pickle, socket

| Function | Line | Signature |
| --- | --- | --- |
| sha | 27 | path |
| q | 33 | name |
| deny | 64 | *args, **kwargs |
| guarded_connect | 68 | database=':memory:', *args, **kwargs |

### `phase17_participation_reconciled.py`

Source SHA256: `94efc84d0c657f12cc6634d0b04b3d90b25d0407dbdc42391589c684873d3fb6`

Imports: datetime, duckdb, hashlib, json, pathlib, pickle, socket

| Function | Line | Signature |
| --- | --- | --- |
| sha | 27 | path |
| q | 33 | name |
| deny | 64 | *args, **kwargs |
| guarded_connect | 68 | database=':memory:', *args, **kwargs |

### `player_advanced_context.py`

Historical teammate and offensive line context.

Source SHA256: `09d9ba8c39014596efccd2a9c501c19037e4c00925efc31ff2c66865dc434258`

Imports: numpy, pandas, player_availability, player_opportunity, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| build_teammate_context | 41 | availability |
| build_opportunity_context | 119 | opportunity, availability |
| build_offensive_line_context | 263 | availability |
| build_advanced_player_context | 433 |  |
| build_advanced_context_catalog | 489 | frame |

### `player_availability.py`

Historical roster, injury and participation research.

Source SHA256: `07d4a96a064e997e335424cff2755ecca8ba8256b1da4653e5c5917fcef8217e`

Imports: duckdb, pandas, player_injuries, player_participation, player_roles, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_completed_team_games | 34 |  |
| build_roster_game_universe | 102 |  |
| attach_participation | 151 | frame |
| attach_injury_context | 232 | frame |
| calculate_return_history | 284 | frame |
| build_historical_availability | 387 |  |

### `player_baseline_config.py`

Configuration for player statistical baseline research.

Source SHA256: `f35669983e7f12620fa4614b3c7bc8bd99dc40230482ac0e1e212877bb4fe8a5`

Imports: dataclasses

| Function | Line | Signature |
| --- | --- | --- |
| build_baseline_registry | 35 |  |
| get_baseline_definition | 68 | baseline_id |
| export_baseline_registry | 81 |  |

Classes: BaselineDefinition

### `player_baseline_engine.py`

Unified baseline research interface.

Source SHA256: `3c25220d5b5177cada34c4e31c282cd9e1ab17182ba8142f04534ade6add43a9`

Imports: player_baseline_config, player_baseline_statistics, player_model_registry

| Function | Line | Signature |
| --- | --- | --- |
| build_baseline_target_registry | 23 |  |
| calculate_synthetic_baseline | 56 | baseline_id, values |
| request_historical_baseline_execution | 107 | position, outcome, baseline_id |
| request_baseline_prediction | 128 | *args, **kwargs |

### `player_baseline_statistics.py`

Pure statistical functions for baseline research.

Source SHA256: `d88fbb6487c4fe7692728c08c134531d7d41e8e34891aa5811d87a1f063fdd60`

Imports: numpy, pandas, player_baseline_config

| Function | Line | Signature |
| --- | --- | --- |
| normalize_observations | 14 | values |
| validate_minimum | 27 | minimum_observations |
| historical_mean | 39 | values, minimum_observations=MINIMUM_OBSERVATIONS |
| rolling_mean | 57 | values, window, minimum_observations=MINIMUM_OBSERVATIONS |
| weighted_rolling_mean | 83 | values, window, decay=0.85, minimum_observations=MINIMUM_OBSERVATIONS |
| summarize_distribution | 138 | values |

### `player_dashboard_config.py`

Player prediction dashboard configuration.

Source SHA256: `2338176b2bdba7ac427f306c691373a12c518ab25b3cc3e44696d953e3e48b24`

Imports: pathlib, player_model_guard

| Function | Line | Signature |
| --- | --- | --- |
| get_position_targets | 71 | position |
| get_dashboard_authorization | 82 |  |
| require_real_dashboard_output | 104 |  |

### `player_dashboard_defense.py`

Opponent defensive matchup research dashboard.

Source SHA256: `590d0917646799cc65cc9b88b539e9e1af03cfee9935835e894133101b62aa75`

Imports: player_dashboard_research, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_defensive_matchup | 26 | season, game, player, position, family |
| render_defensive_matchup | 66 | season, game, player, position |

### `player_dashboard_distributions.py`

Synthetic distribution visualization contracts.

Source SHA256: `afa33aa3daeaafd1332e3d902f0b8fd37f4128a25b864c6d206bf5d67debdae2`

Imports: pandas, player_dashboard_outputs, player_prediction_records, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| build_distribution_display | 17 | package |
| render_distribution_section | 105 |  |

### `player_dashboard_environment.py`

Game environment research dashboard.

Source SHA256: `8b9af06d2bce36c9bd85625d3257650d1b5a19c14146694477c43670717b247f`

Imports: player_dashboard_research, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_environment_research | 27 | season, game, player, family, side='Player Team' |
| render_game_environment | 74 | season, game, player |

### `player_dashboard_games.py`

Read-only dashboard schedule and matchup selection.

Source SHA256: `c19b638b1b2980e377bc3e480b902467914d18f24b5de21236dfd377747ef0c6`

Imports: duckdb, pandas, player_dashboard_config

| Function | Line | Signature |
| --- | --- | --- |
| load_dashboard_games | 16 | season, mode='Historical Research', database_path=DB_PATH |
| get_available_weeks | 132 | games |
| select_week_games | 140 | games, week |
| select_dashboard_game | 151 | games, game_id |

### `player_dashboard_outputs.py`

Statistical output presentation for the player dashboard.

Source SHA256: `335914c36bf21048a48f69eca6c83bbb0a94bc352a1fe93dfa690434d9edd552`

Imports: player_dashboard_config, player_prediction_records, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| build_output_availability | 17 | position, target |
| build_synthetic_display_fixture | 41 |  |
| render_statistical_overview | 68 | position, target |
| render_synthetic_output_fixture | 126 |  |

### `player_dashboard_participation.py`

Player participation and availability research.

Source SHA256: `3906e76485af40ecb27f488fa4f1a76b9068c76c8e0fa8a6dbefa02432cc9c8e`

Imports: player_dashboard_research, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_participation_research | 69 | season, game, player, family |
| render_participation_research | 107 | season, game, player |

### `player_dashboard_performance.py`

Read-only historical player performance research.

Source SHA256: `5bec7e3f5f0ac04bace41dbc061e7995c80501ed2d90a868ced996d84279bb67`

Imports: duckdb, pandas, player_dashboard_config, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| load_player_performance_history | 35 | season, game, player, database_path=DB_PATH |
| summarize_player_performance | 162 | history, position, target |
| summarize_player_opportunities | 234 | history |
| render_player_performance | 260 | season, game, player, position, target |

### `player_dashboard_players.py`

Read-only dashboard player selection.

Source SHA256: `def6e644aeaf28cdf91eb0baacda42e0db404ca43bc40f273d2feb2fdc2c1ffa`

Imports: duckdb, player_dashboard_config, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_dashboard_players | 16 | season, game, position, mode='Historical Research', database_path=DB_PATH |
| select_dashboard_player | 172 | players, player_id |

### `player_dashboard_provenance.py`

Source SHA256: `fe997b17e94d07ac18a64af72d14800d06d70080c8b55e771369c96fc9f8ff7b`

Imports: duckdb, pathlib, phase12_readiness_report, player_dashboard_config

| Function | Line | Signature |
| --- | --- | --- |
| load_dashboard_provenance | 18 | season, position, database_path=DB_PATH |
| load_selected_context | 143 | season, game, player, database_path=DB_PATH |
| build_dashboard_readiness | 215 |  |

### `player_dashboard_quality.py`

Source SHA256: `886b6c84d5a2c69626ddf61071fccded06dfd2b6ad6e7bb37229496117acda38`

Imports: player_dashboard_provenance, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| render_dashboard_provenance | 10 | season, game, player, position |

### `player_dashboard_research.py`

Shared read-only player dashboard research adapter.

Source SHA256: `9878b429139140316cb817385a93afd8799a11a14e7e80b4c29cac844324bd81`

Imports: duckdb, pandas, player_dashboard_config, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| get_matchup_teams | 63 | game, player |
| unavailable_result | 91 | table, reason |
| load_research_reference | 107 | table, season, game, team=None, player_id=None, position=None, prior_only=False, database_path=DB_PATH |
| build_metric_table | 462 | result, prefixes=(), explicit_columns=() |

### `player_dataset_config.py`

Historical player research dataset configuration.

Source SHA256: `e7cf8737854dfb04341fbc22d0e73bdda621bba15f8fc2ce7744534b3144eb61`

Imports: dataclasses

| Function | Line | Signature |
| --- | --- | --- |
| get_position_targets | 115 | position |
| validate_partitions | 128 | partitions=DEFAULT_PARTITIONS |
| get_season_partition | 188 | season, partitions=DEFAULT_PARTITIONS |
| get_dataset_config | 206 |  |

Classes: SeasonPartition

### `player_dataset_fingerprint.py`

Content fingerprints for historical research datasets.

Source SHA256: `7d70f9d8ce0024217737ffc4170c240b7b665daa3379e57487fdb9d760d320a7`

Imports: hashlib, json, pandas, pathlib, player_dataset_config

| Function | Line | Signature |
| --- | --- | --- |
| hash_json | 28 | value |
| fingerprint_frame | 42 | frame |
| fingerprint_dataset_code | 111 |  |
| build_dataset_fingerprint | 133 | dataset, selection=None |

### `player_dataset_partitions.py`

Chronological historical research dataset partitions.

Source SHA256: `9a6f866f79a28d5c20fff0cbfddeb24ab356ffa998998511ca25f65cce0f364e`

Imports: dataclasses, pandas, player_dataset_config

| Function | Line | Signature |
| --- | --- | --- |
| build_expanding_window_folds | 36 |  |
| validate_fold | 58 | fold |
| validate_partition_context | 119 | context |
| validate_chronological_boundary | 197 | earlier, later |
| build_fixed_partition_index | 237 | context |
| build_fold_index | 291 | context, fold |
| summarize_fixed_partitions | 331 | index |
| export_fold_definitions | 346 |  |

Classes: ChronologicalFold

### `player_dataset_pipeline.py`

Integrated historical player research dataset pipeline.

Source SHA256: `c991c1e1cea3a3cf867ca19657c43d441b9809d9b8d4a5fde7a78139158d9e04`

Imports: player_dataset_config, player_dataset_fingerprint, player_dataset_preprocessing, player_feature_selection, player_historical_dataset, player_population_bias

| Function | Line | Signature |
| --- | --- | --- |
| build_research_pipeline | 32 | season, position, *, max_features=150, minimum_coverage=0.7, include_quarantined=False, include_defensive_categories=False |
| request_training_pipeline | 119 | *args, **kwargs |

### `player_dataset_preprocessing.py`

Missing-data preprocessing for historical player research.

Source SHA256: `a8398514c374534d58f90b0c88c8a6046f9696367c04b6a7304d25454f0ce13b`

Imports: numpy, pandas, pandas.api.types, player_dataset_config

| Function | Line | Signature |
| --- | --- | --- |
| validate_feature_block | 23 | frame |
| normalize_numeric_feature | 56 | series |
| classify_feature_coverage | 69 | coverage, minimum_coverage=DEFAULT_MIN_COVERAGE |
| profile_feature | 89 | series, minimum_coverage=DEFAULT_MIN_COVERAGE |
| build_missingness_profile | 188 | frame, minimum_coverage=DEFAULT_MIN_COVERAGE |
| build_missingness_indicators | 216 | frame, feature_ids |
| build_target_missingness_report | 278 | outcomes, target_names |
| build_preprocessing_plan | 318 | dataset, minimum_coverage=DEFAULT_MIN_COVERAGE |
| summarize_preprocessing_plan | 378 | plan |
| fit_preprocessor | 390 | *args, **kwargs |

### `player_estimator_factory.py`

Unfitted statistical estimator construction.

Source SHA256: `9db7de5c15f6ec50793af145995104d19dbab95a6129ab9185b8a93899f0be32`

Imports: player_estimator_registry

| Function | Line | Signature |
| --- | --- | --- |
| construct_unfitted_estimator | 11 | method, outcome_type, *, quantile=0.5 |
| inspect_estimator_configuration | 125 | method, outcome_type, *, quantile=0.5 |
| request_estimator_training | 153 | *args, **kwargs |
| request_estimator_prediction | 160 | *args, **kwargs |

### `player_estimator_registry.py`

Statistical estimator research specifications.

Source SHA256: `f5182d8bed4dfd5633a4205ac313e8c3fe06bfae5c0bf64d8494ac1e9d4db02c`

Imports: dataclasses, importlib.util

| Function | Line | Signature |
| --- | --- | --- |
| build_estimator_registry | 24 |  |
| get_estimator_definition | 109 | method |
| package_available | 122 | package |
| export_estimator_registry | 133 |  |

Classes: EstimatorDefinition

### `player_feature_availability.py`

Source SHA256: `a43f518693ce536cd38c7f55bda1503f411f3ccc8fc718c35682c58ccef7fd14`

Imports: datetime, prediction_pipeline

| Function | Line | Signature |
| --- | --- | --- |
| get_player_feature_cutoff | 23 | game |
| validate_timestamp | 33 | value, field_name |
| assess_player_feature_availability | 49 | game, source_evidence=None, historical_games=None, snapshot_captured_at=None |

### `player_feature_base.py`

Source SHA256: `c2c7167ea4c8e2fff043767441193a8f11abb08eeea4ef4e5de4d936f3ba98cf`

Imports: pandas, player_opportunity, player_situational_usage

| Function | Line | Signature |
| --- | --- | --- |
| build_player_feature_base | 14 | start_season=2016, end_season=2026 |

### `player_feature_dataset.py`

Source SHA256: `1125a897ce4f4d4a07c3d05de85da76082e9a8a3b68049d7e690bdc8389bc12a`

Imports: pandas, player_feature_registry, player_role_trends

| Function | Line | Signature |
| --- | --- | --- |
| partition_player_dataset | 35 | players |
| build_partitioned_player_dataset | 160 | start_season=2016, end_season=2026 |

### `player_feature_eligibility.py`

Unified temporal feature eligibility classifications.

Source SHA256: `6bd6b506e52edfebbb18b0ede34813e140792efe16ca104ca882634cc179750b`

Imports: central_feature_registry, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| is_verified | 24 | value |
| classify_feature | 31 | row |
| build_feature_eligibility_catalog | 159 | database_path=DB_PATH |
| summarize_eligibility | 237 | catalog |
| summarize_blockers | 256 | catalog |
| get_approved_feature_ids | 276 | database_path=DB_PATH |

### `player_feature_reader.py`

Source SHA256: `730b35fb0e46a92c1fa30d9203131a4c0df4b87b3e944d64517df16fb11ee8e9`

Imports: duckdb, pathlib, player_feature_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| quote_identifier | 24 | value |
| load_feature_catalog | 29 | database_path=DEFAULT_DB_PATH |
| load_player_features | 55 | feature_names, *, seasons=None, positions=None, player_ids=None, game_ids=None, database_path=DEFAULT_DB_PATH, max_rows=100000 |

### `player_feature_registry.py`

Source SHA256: `d6f2de105a3bf055de02aab0c5ff78165512dd09f956809ef6fa314810641470`

Imports: pandas, player_role_trends, player_rolling_features, player_season_features, player_variability

| Function | Line | Signature |
| --- | --- | --- |
| build_candidate_allowlist | 60 |  |
| build_feature_registry | 229 | columns |
| get_candidate_feature_columns | 292 | registry |
| get_approved_pregame_columns | 301 | registry |

### `player_feature_selection.py`

Position-specific research feature selection.

Source SHA256: `53d799e12345b327e697531d6996f52af4785eca6d3f63aedd3aae3471eb1eb0`

Imports: player_dataset_config, player_feature_eligibility

| Function | Line | Signature |
| --- | --- | --- |
| build_feature_selection | 29 | dataset, preprocessing_plan, *, max_features=DEFAULT_MAX_FEATURES |
| summarize_feature_selection | 205 | selection |
| get_training_feature_selection | 228 | *args, **kwargs |

### `player_feature_source_manifest.py`

Source SHA256: `a1e8ff6dfdb33ed4260e9fc2f2b918be7dccc6fcc4a8d2bca7c6d12439fbb1db`

Imports: datetime, player_feature_storage_config, player_source_fingerprint, re

| Function | Line | Signature |
| --- | --- | --- |
| create_source_manifest | 24 | connection |
| validate_fingerprint | 42 | fingerprint, season |
| record_source_fingerprint | 108 | connection, build_id, season, fingerprint |
| get_latest_build_fingerprint | 183 | connection, season |
| assess_season_update | 248 | connection, season, current_fingerprint |

### `player_feature_storage.py`

Source SHA256: `63fdf0ed0cb2672f16172bf68b4194df59911b315ce3cb07c3cdd1cee01a226e`

Imports: datetime, duckdb, json, pandas, pathlib, player_feature_source_manifest, player_feature_storage_config, uuid

| Function | Line | Signature |
| --- | --- | --- |
| quote_identifier | 24 | value |
| table_exists | 28 | connection, table |
| prepare_storage_frames | 40 | datasets |
| create_manifest_table | 128 | connection |
| create_or_validate_table | 147 | connection, table, frame, primary_keys |
| insert_frame | 216 | connection, table, frame |
| write_player_feature_season | 237 | datasets, season, database_path=DEFAULT_DB_PATH, *, allow_write=False, replace_existing=False, source_fingerprint=None |

### `player_feature_storage_config.py`

Source SHA256: `d0222f92d003629d60ebac1d4cdc9b67654a8f16c659fe8687d5d1910ed411b0`

Imports: pathlib, player_feature_dataset, player_feature_registry

| Function | Line | Signature |
| --- | --- | --- |
| build_storage_column_map | 59 |  |
| get_storage_table_names | 100 |  |
| get_feature_storage_table | 110 | feature |
| build_storage_plan | 123 |  |

### `player_game_completion.py`

Historical game completion evidence inventory.

Source SHA256: `2245dbd46be95162a95cf94dcc28e6e526ece4c7591980af793a7d723ce3d83e`

Imports: central_feature_registry, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| discover_completion_fields | 39 | database_path=DB_PATH |
| build_game_completion_inventory | 84 | database_path=DB_PATH |
| summarize_game_completion | 168 | inventory |
| get_verified_completion_records | 189 | database_path=DB_PATH |

### `player_historical_dataset.py`

Position-specific historical research dataset assembly.

Source SHA256: `86920c12dc9239b7a4e111b64ff1dc34aed7793fbd14d6a104735c8e86f3021e`

Imports: central_position_dataset, pandas, player_dataset_config

| Function | Line | Signature |
| --- | --- | --- |
| validate_identity | 23 | frame, label |
| identity_set | 46 | frame |
| validate_alignment | 56 | reference, frame, label |
| build_historical_dataset | 71 | season, position, *, player_ids=None, game_ids=None, include_quarantined=False, include_defensive_categories=False |
| summarize_historical_dataset | 279 | dataset |
| require_training_dataset | 314 | dataset |

### `player_identity.py`

Source SHA256: `080512b72ceb26e96d061d20c1613c4e9d07cab8f4f27c79fe52c664f25c0b3c`

Imports: duckdb, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| normalize_position | 29 | position |
| load_player_game_identities | 40 | database_path=DEFAULT_DB_PATH, start_season=2016, end_season=2026 |
| load_player_directory | 122 | database_path=DEFAULT_DB_PATH, start_season=2016, end_season=2026 |
| load_player_game_history | 203 | player_id, database_path=DEFAULT_DB_PATH |

### `player_injuries.py`

Historical NFL injury and availability research.

Source SHA256: `53e37e79ed096e151390036517d9a274609e8d0c47433681e782f391d5bdc66d`

Imports: pandas, pathlib, player_role_features, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| clean_text | 50 | values |
| load_injury_reports | 59 | start_season=2016, end_season=2026, raw_path=RAW_PATH |
| resolve_weekly_reports | 250 | reports |
| calculate_report_history | 292 | reports |
| align_injury_reports | 393 | context, reports |
| build_player_injury_features | 449 |  |
| build_injury_feature_catalog | 476 | frame |

### `player_model_comparison.py`

Common-population statistical comparison utilities.

Source SHA256: `eb40b149ac2ddf788871a7efd359adabbe058727e1454384cf718f6baf5ae776`

Imports: numpy, pandas, player_model_metrics

| Function | Line | Signature |
| --- | --- | --- |
| compare_synthetic_methods | 13 | actual, estimates, baseline_name |
| request_historical_comparison | 115 | *args, **kwargs |

### `player_model_config.py`

Shared configuration for player statistical research.

Source SHA256: `719ba7f38a84bc4deb82dd74078143401782a69695361af48ed4be139b48c89f`

Imports: 


### `player_model_guard.py`

Centralized statistical model authorization safeguards.

Source SHA256: `31a1d8390e3050012b4dbf2ee9e78c124e2627b3d63dd00b08f7e668f7ba42ee`

Imports: central_feature_registry, player_feature_eligibility, player_model_registry

| Function | Line | Signature |
| --- | --- | --- |
| assess_feature_request | 20 | feature_ids, database_path=DB_PATH |
| assess_model_request | 116 | position, outcome, feature_ids, database_path=DB_PATH |
| require_training_authorization | 140 | position, outcome, feature_ids, database_path=DB_PATH |
| require_prediction_authorization | 162 | *args, **kwargs |
| get_authorization_status | 172 | database_path=DB_PATH |

Classes: ModelAuthorizationError

### `player_model_lifecycle.py`

Unified statistical model registry and readiness.

Source SHA256: `c01da15bd35e56d52323487f17417c993f27ebd416bf63b269526886889189e6`

Imports: pandas, player_baseline_engine, player_model_guard, player_position_model_engine, player_position_profiles, player_validation_experiments

| Function | Line | Signature |
| --- | --- | --- |
| build_unified_model_registry | 38 |  |
| build_model_readiness_report | 133 |  |
| request_lifecycle_promotion | 217 | *args, **kwargs |

### `player_model_metrics.py`

Statistical evaluation metrics.

Source SHA256: `6794e1f7120db0505623d167b70eacb81f42b8a9d6e8d49d9e65425ea33ed057`

Imports: numpy

| Function | Line | Signature |
| --- | --- | --- |
| as_vector | 8 | values |
| paired_values | 24 | actual, estimated |
| evaluate_point_metrics | 47 | actual, estimated |
| pinball_loss | 109 | actual, estimated_quantile, quantile |
| evaluate_intervals | 142 | actual, lower, upper |

### `player_model_registry.py`

Position-specific statistical research architecture.

Source SHA256: `8dc74d4321031aa01b3d5793b99fc8804f438af3ec2d7ef0d57bcdef39ca1f89`

Imports: dataclasses

| Function | Line | Signature |
| --- | --- | --- |
| build_model_registry | 69 |  |
| get_model_definition | 111 | position, outcome |
| export_model_registry | 129 |  |
| require_training_authorization | 137 |  |
| require_prediction_authorization | 146 |  |

Classes: ModelDefinition

### `player_observation_lineage.py`

Observation-level lineage for historical player research.

Source SHA256: `4bf7929cf95c293c08f105e2f7b72e8e75096e26db007c1ed2e41b350d4279eb`

Imports: dataclasses, datetime, hashlib, json, player_temporal_policy

| Function | Line | Signature |
| --- | --- | --- |
| parse_utc | 43 | value |
| build_lineage_id | 64 | observation |
| assess_observation | 77 | observation |
| assess_feature_observations | 235 | observations, *, expected_observation_count |

Classes: ObservationLineage

### `player_opportunity.py`

Source SHA256: `117c4ceebf02cb03058ed4d907562ff4fbecb1e63aeceedf1ce746dfce26a0cf`

Imports: duckdb, pandas, pathlib, player_usage, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_team_opportunity_totals | 20 | database_path=DEFAULT_DB_PATH, start_season=2016, end_season=2026 |
| calculate_opportunity_shares | 182 | players |
| build_player_opportunity | 291 | database_path=DEFAULT_DB_PATH, start_season=2016, end_season=2026 |

### `player_participation.py`

Historical player snap participation and research features.

Source SHA256: `8e59f684e94b03f6fa80d58bcb76ec9ec932331e73c45d7d9038103cd3912d44`

Imports: duckdb, numpy, pandas, pathlib, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_snap_counts | 44 | start_season=2016, end_season=2026, raw_path=RAW_DATA_PATH, database_path=DEFAULT_DB_PATH |
| calculate_participation_features | 273 | snaps |
| build_player_participation | 425 | start_season=2016, end_season=2026, database_path=DEFAULT_DB_PATH, raw_path=RAW_DATA_PATH |
| align_player_participation | 444 | participation, start_season=2016, end_season=2026, database_path=DEFAULT_DB_PATH |
| build_participation_feature_catalog | 511 | frame |

### `player_participation_dashboard.py`

Player participation research dashboard.

Source SHA256: `ccea659848bc5784653f6f7b7a6a12a6080d9153018cc238f893ee9e74d92291`

Imports: duckdb, pandas, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| query | 35 | sql, parameters=None |
| load_player_directory | 48 | season |
| load_player_records | 72 | table, season, player_id |
| show_metric_history | 94 | frame, columns |
| render_routes | 144 | frame, season, player_id |
| render_quality | 203 | season |
| render_player_participation | 316 | season |

### `player_participation_dataset.py`

Consolidated Phase 5 historical participation dataset.

Source SHA256: `1324450df04a3ef3c95451a1d1a05f574b266e8577b893f135462afb89833d6a`

Imports: pandas, player_advanced_context, player_injuries, player_participation, player_play_participation, player_role_features

| Function | Line | Signature |
| --- | --- | --- |
| select_family | 36 | frame, prefix |
| build_consolidated_participation | 54 |  |

### `player_participation_fingerprint.py`

Phase 5 participation source fingerprints.

Source SHA256: `3918ed5cdbbb923cfb936e48f65a626599d5fcba5a79ad3b2943e6bbd251cc70`

Imports: datetime, hashlib, json, pathlib, player_source_fingerprint

| Function | Line | Signature |
| --- | --- | --- |
| sha256_file | 54 | path |
| hash_payload | 70 | payload |
| describe_file | 82 | path |
| build_shared_fingerprint | 101 |  |
| build_participation_fingerprint | 143 | season, shared=None |

### `player_participation_history.py`

Lagged historical participation research features.

Source SHA256: `5804f39cb3ef283d52fe7ab067c361e670ef40a2aeeed35b478811d5ff8ed9eb`

Imports: duckdb, pandas, player_participation_dataset

| Function | Line | Signature |
| --- | --- | --- |
| load_game_chronology | 49 |  |
| calculate_lagged_participation | 83 | frame |
| build_lagged_participation | 210 |  |

### `player_participation_registry.py`

Phase 5 participation feature registry.

Source SHA256: `4e7ce94356bf374fd486184c8372a95aecbd4cc755ab35e7eded77db7cec9a87`

Imports: pandas, player_participation_dataset

| Function | Line | Signature |
| --- | --- | --- |
| classify_feature | 26 | family, column |
| build_participation_registry | 52 | datasets |
| get_approved_participation_features | 104 | registry |

### `player_participation_storage.py`

Prepare Phase 5 partitioned research storage.

Source SHA256: `4be38aa4d1417efe2e79bb7e82b02df84eb8e5d33f08450ec90736e2ec99ad21`

Imports: player_availability, player_participation_dataset, player_participation_history, player_participation_registry, player_route_analysis

| Function | Line | Signature |
| --- | --- | --- |
| prepare_participation_storage | 27 |  |

### `player_participation_writer.py`

Transactional Phase 5 participation storage.

Source SHA256: `a97a0525f70bc1af9b047a17c3c3f13911db1165b6267a96b985aaf27430d175`

Imports: datetime, duckdb, json, pathlib, player_participation_dataset, player_participation_fingerprint, player_participation_storage, uuid

| Function | Line | Signature |
| --- | --- | --- |
| quote_identifier | 46 | value |
| get_table_keys | 51 | name |
| table_names | 64 | db |
| capture_fingerprints | 76 |  |
| create_manifest_tables | 99 | db |
| create_research_table | 131 | db, name, frame |
| initialize_participation_storage | 199 | *, allow_write=False, verified_backup=None |

### `player_play_participation.py`

Historical individual play participation research.

Source SHA256: `d0f6c27b0f1b8226015e860918a9183b512b2be3bacb5c00ff51d2d9464669c1`

Imports: pandas, pathlib, research_pbp, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| safe_divide | 40 | numerator, denominator |
| load_aligned_plays | 47 | season |
| calculate_team_coverage | 171 | plays |
| calculate_player_participation | 218 | plays |
| build_play_participation | 333 | start_season=2016, end_season=2025 |

### `player_population_bias.py`

Historical player population and selection bias assessment.

Source SHA256: `2e28e2d51499534867ea90d1f21d51bc4df1ee05dd1f15099dfe54971c3b94ba`

Imports: central_feature_registry, duckdb, pandas, player_dataset_config

| Function | Line | Signature |
| --- | --- | --- |
| validate_population_keys | 18 | frame, label |
| load_historical_population | 39 | season, database_path=DB_PATH |
| load_participation_population | 75 | season, database_path=DB_PATH |
| build_population_assessment | 110 | season, database_path=DB_PATH |
| summarize_population | 211 | population |
| summarize_position_coverage | 227 | population |
| build_selection_bias_report | 264 | population |

### `player_position_model_engine.py`

Integrated position-specific model research architecture.

Source SHA256: `9129454d4e9396a1dbff202f04036ea7b927648135f29c3ae400418ae1d54fd5`

Imports: pandas, player_baseline_config, player_estimator_registry, player_position_profiles, player_target_relevance

| Function | Line | Signature |
| --- | --- | --- |
| build_model_method_catalog | 32 |  |
| build_position_model_plan | 100 | registry, position, outcome |
| summarize_model_catalog | 153 | catalog |
| request_position_model_training | 174 | *args, **kwargs |
| request_position_model_prediction | 185 | *args, **kwargs |

### `player_position_profiles.py`

Position-specific statistical model research profiles.

Source SHA256: `2d9d8787e1c127f630b286c04d0473a7fad0a3fb731939bdb8843612ac542ae5`

Imports: dataclasses, player_model_registry

| Function | Line | Signature |
| --- | --- | --- |
| build_position_profiles | 120 |  |
| get_position_profile | 152 | position, outcome |
| export_position_profiles | 170 |  |

Classes: PositionModelProfile

### `player_prediction_dashboard.py`

Streamlit player prediction dashboard foundation.

Source SHA256: `110f8de68442c7ceb23d9cb12f09dccc923e5ab13ee94035024d403f0fef00c3`

Imports: dashboard_shared_components, player_dashboard_config, player_dashboard_defense, player_dashboard_distributions, player_dashboard_environment, player_dashboard_games, player_dashboard_outputs, player_dashboard_participation, player_dashboard_performance, player_dashboard_players, player_dashboard_quality, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| render_player_prediction_dashboard | 65 |  |

### `player_prediction_evaluation_records.py`

Synthetic evaluation record storage contracts.

Source SHA256: `dc2a6546e617e1d20bdfee7c7ebf63ca75eadf35d062395594ff2c2ddd6afaa9`

Imports: historical_completion_evidence, player_prediction_identity, player_prediction_reconciliation, player_prediction_records

| Function | Line | Signature |
| --- | --- | --- |
| build_synthetic_evaluation | 32 | *, record, outcome, metric_name, metric_value, evaluated_at_utc |
| require_real_evaluation_execution | 230 |  |

Classes: SyntheticEvaluationStore

### `player_prediction_identity.py`

Deterministic statistical output record identity.

Source SHA256: `1ae8521546ce520788e37aca369b34f01060cb9cb36cab04460af59dbdf916a4`

Imports: hashlib, json, player_prediction_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| stable_identifier | 14 | namespace, payload |
| require_text | 30 | value, field |
| build_logical_record_id | 45 | game_id, player_id, position, target_name, model_id, validation_tier |
| build_versioned_record_id | 87 | logical_record_id, record_version |
| validate_version_chain | 114 | records |

### `player_prediction_integrity.py`

Integrity auditing for synthetic statistical output storage.

Source SHA256: `4571ca52098ddde59c142669b095827deb7c233db12a9882748117408cb498b6`

Imports: collections, historical_completion_evidence, player_prediction_evaluation_records, player_prediction_identity, player_prediction_metadata, player_prediction_outcomes, player_prediction_provenance, player_prediction_reconciliation, player_prediction_records, player_prediction_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| require_synthetic_store | 48 | store |
| audit_storage_integrity | 62 | store |
| require_storage_integrity | 459 | store |
| require_production_storage | 474 |  |

### `player_prediction_metadata.py`

Synthetic model and execution metadata.

Source SHA256: `f4d1c8be92b2127ecfd009a527ab0e070c0a89800a6be6fcb0a18f9a50e03f9b`

Imports: historical_completion_evidence, player_prediction_identity, player_prediction_provenance, player_prediction_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| build_synthetic_model_metadata | 23 | *, model_id, model_name, model_version, model_family='synthetic_fixture' |
| build_synthetic_run_metadata | 55 | *, run_id, created_at_utc, validation_tier |
| validate_metadata_alignment | 94 | package, model, run |

### `player_prediction_outcomes.py`

Synthetic observed outcome record contracts.

Source SHA256: `cf1fed7eabbdefa15d3acc4a2ea677802f759621f06dab8bbf54d03f7006616d`

Imports: historical_completion_evidence, player_prediction_identity, player_prediction_provenance, player_prediction_records, player_prediction_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| build_outcome_id | 34 | game_id, player_id, target_name, outcome_version |
| build_synthetic_outcome | 71 | *, game_id, player_id, target_name, observed_value, observed_at_utc, source_version, outcome_version=1 |
| validate_outcome_history | 137 | outcomes |
| require_real_outcome_storage | 219 |  |

### `player_prediction_provenance.py`

Synthetic statistical output provenance contracts.

Source SHA256: `1737d544bbd42a88777590802db9371ebde338e4c12812874ec31b68eb314beb`

Imports: player_prediction_identity

| Function | Line | Signature |
| --- | --- | --- |
| require_synthetic_identifier | 17 | value, field |
| build_feature_provenance | 30 | record_id, features |
| build_evidence_links | 78 | record_id, evidence |
| summarize_provenance | 127 | features, evidence |

### `player_prediction_reconciliation.py`

Synthetic outcome reconciliation and storage.

Source SHA256: `58254a33296a79bf76e691eff87f66f241f2ed266b080c1de176ae6a437e4a79`

Imports: historical_completion_evidence, player_prediction_outcomes, player_prediction_store

| Function | Line | Signature |
| --- | --- | --- |
| assess_outcome_reconciliation | 25 | record, outcome |

Classes: SyntheticOutcomeStore

### `player_prediction_records.py`

Synthetic statistical output record contracts.

Source SHA256: `8b463dbc8b9dd98fccfcc3346979ed6591bfb8407231bb0663760191a8232dfd`

Imports: datetime, historical_completion_evidence, math, numbers, player_prediction_identity, player_prediction_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| finite_number | 33 | value, field |
| validate_distribution | 52 | target_name, expected_value, median_value, standard_deviation, quantiles |
| build_synthetic_output_record | 161 | *, game_id, player_id, position, target_name, model_id, run_id, validation_tier, created_at_utc, reference_kickoff_utc, expected_value, median_value, standard_deviation, quantiles, record_version=1, previous_record=None |

### `player_prediction_schema.py`

Synthetic statistical output database schemas.

Source SHA256: `0a5255ef61bfb6ad2d493f2645e6c632366c27e02624cb0c112b542187f151ed`

Imports: duckdb, player_prediction_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| get_schema_definitions | 167 |  |
| create_synthetic_database | 177 |  |

### `player_prediction_storage_config.py`

Player statistical output storage configuration.

Source SHA256: `ecb72996f1e5f2df0382a3e82a52e84392554f01a86dcd8fd514a393d9aec4cd`

Imports: pathlib

| Function | Line | Signature |
| --- | --- | --- |
| get_storage_policy | 65 |  |
| require_permanent_storage | 87 |  |
| require_real_output_storage | 94 |  |

### `player_prediction_store.py`

Transactional in-memory synthetic output storage.

Source SHA256: `908091871452dc78a06e60bf8a5bc28fdd66af76141e6c60f6dc0b335d635f37`

Imports: historical_completion_evidence, player_prediction_identity, player_prediction_metadata, player_prediction_provenance, player_prediction_records, player_prediction_schema, player_prediction_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| normalize_row | 37 | row |
| require_real_storage_execution | 501 |  |

Classes: SyntheticPredictionStore

### `player_probability_calibration.py`

Synthetic probability calibration diagnostics.

Source SHA256: `23d133aafadf60708d28915e866b521d8fd740de05e02c5a935752eb04f4c7cd`

Imports: numpy, pandas

| Function | Line | Signature |
| --- | --- | --- |
| validate_calibration_inputs | 9 | observed, probabilities |
| build_reliability_table | 47 | observed, probabilities, bins=10 |
| evaluate_synthetic_calibration | 103 | observed, probabilities, bins=10 |
| request_nfl_calibration | 167 | *args, **kwargs |

### `player_probability_config.py`

Statistical probability research configuration.

Source SHA256: `d6c0fde9fcc2da19802ea6a778710736b6eea3918e967e1a758f26f30bdadb6b`

Imports: dataclasses

| Function | Line | Signature |
| --- | --- | --- |
| export_probability_config | 64 | config=None |

Classes: ProbabilityConfig

### `player_probability_distributions.py`

Empirical and analytical statistical distributions.

Source SHA256: `8f0d0f59b92db79bc30769c3fa2bf68272763e836a5835f366c4b778a6fea466`

Imports: numpy

| Function | Line | Signature |
| --- | --- | --- |
| validate_observations | 8 | samples |
| validate_value | 21 | value |
| empirical_cdf | 31 | samples, value |
| empirical_quantile | 39 | samples, probability |
| build_analytical_distribution | 55 | distribution, parameters |
| analytical_cdf | 123 | distribution, parameters, value |
| analytical_quantile | 144 | distribution, parameters, probability |

### `player_probability_engine.py`

Integrated synthetic probability research.

Source SHA256: `bef63392a16ab4612a2f6761e3ca764d3d65edc95a94e2233597f99500ba495a`

Imports: player_probability_config, player_probability_distributions, player_probability_uncertainty, player_simulation_config, player_simulation_engine

| Function | Line | Signature |
| --- | --- | --- |
| summarize_synthetic_distribution | 31 | samples, config=None |
| inspect_synthetic_cdf | 66 | distribution, parameters, value, simulation_config=None, probability_config=None |
| request_nfl_probability_execution | 150 | *args, **kwargs |

### `player_probability_uncertainty.py`

Statistical proportion uncertainty.

Source SHA256: `12b69adf53092aad9b7ecf900e3a09de3e00cf7aa1573605a1eeb15d3bbd803e`

Imports: numpy, scipy.stats

| Function | Line | Signature |
| --- | --- | --- |
| wilson_interval | 10 | observed_events, total_observations, confidence_level=0.95 |

### `player_publication_evidence.py`

Historical source publication evidence inventory.

Source SHA256: `24e598bcf69b301264b31599f0c744986f6c82764d97217c2e5391293f92a153`

Imports: central_feature_registry, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| classify_timestamp_field | 34 | column_name |
| discover_publication_fields | 81 | database_path=DB_PATH |
| build_source_publication_inventory | 124 | database_path=DB_PATH |
| summarize_publication_inventory | 215 | inventory |
| get_verified_publication_sources | 238 | database_path=DB_PATH |

### `player_role_features.py`

Historical player role and depth chart research features.

Source SHA256: `c878bbbcb8f0e8ee11c4220fa36c69799395902cb6fd75b000ba9ab8895cfb6c`

Imports: duckdb, numpy, pandas, pathlib, player_roles, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| load_role_game_context | 49 | database_path=DEFAULT_DB_PATH |
| align_weekly_rosters | 103 | context, rosters |
| align_depth_assignments | 172 | context, depth |
| summarize_depth_assignments | 315 | assignments |
| calculate_role_changes | 363 | frame |
| build_player_role_features | 437 | database_path=DEFAULT_DB_PATH |
| build_role_feature_catalog | 488 | frame |

### `player_role_trends.py`

Source SHA256: `d441bb01d3b643502f46b91badfa84846f51d8e68b985b695dc7a884e86631c8`

Imports: numpy, pandas, player_variability

| Function | Line | Signature |
| --- | --- | --- |
| calculate_role_trends | 66 | players |
| build_player_role_trends | 350 | start_season=2016, end_season=2026 |

### `player_roles.py`

Historical depth chart and roster normalization.

Source SHA256: `b48dee278b6385d55f690f4659d5c55b870ab81a92fa2baf618f9e66aabc4469`

Imports: numpy, pandas, pathlib, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| clean_text | 19 | values |
| normalize_position | 28 | values |
| load_depth_charts | 33 | start_season=2016, end_season=2026, raw_path=RAW_PATH |
| load_weekly_rosters | 204 | start_season=2016, end_season=2026, raw_path=RAW_PATH |
| summarize_role_coverage | 307 | depth, rosters |

### `player_rolling_features.py`

Source SHA256: `00917212be2ef4913431c952b25a3cc2084a3e03929a98b3350ea70f44962baa`

Imports: pandas, player_feature_base

| Function | Line | Signature |
| --- | --- | --- |
| get_rolling_metrics | 101 |  |
| calculate_rolling_features | 111 | players, windows=ROLLING_WINDOWS |
| build_player_rolling_features | 264 | start_season=2016, end_season=2026 |

### `player_route_analysis.py`

Historical primary receiver route research.

Source SHA256: `a7e7b5bf35d65c83ea916ddd8a7d8f7a09a5ca2deb88d893785558de2127f3e9`

Imports: pandas, player_play_participation

| Function | Line | Signature |
| --- | --- | --- |
| build_season_route_analysis | 14 | season |
| build_player_route_analysis | 153 | start_season=2016, end_season=2025 |

### `player_season_features.py`

Source SHA256: `ec5da5c8726a86fcf5b98fb9b2202503ad470111010d2feee6e287e304238a8a`

Imports: numpy, pandas, player_rolling_features, player_usage

| Function | Line | Signature |
| --- | --- | --- |
| calculate_season_features | 141 | players |
| build_player_season_features | 321 | start_season=2016, end_season=2026 |

### `player_simulation_config.py`

Statistical simulation research configuration.

Source SHA256: `3efc3cf96dde5853d0426e4c10ffcca00996cffbd4c38dc1b5607af0f9371c74`

Imports: dataclasses

| Function | Line | Signature |
| --- | --- | --- |
| export_simulation_config | 84 | config=None |

Classes: SimulationConfig

### `player_simulation_correlation.py`

Synthetic correlated statistical sampling.

Source SHA256: `01eb794ff859d7aa884e3f1845d61848fd703435992635396c23317293314e63`

Imports: numpy, pandas, player_simulation_config

| Function | Line | Signature |
| --- | --- | --- |
| validate_correlation_matrix | 13 | matrix |
| sample_synthetic_correlated_normal | 74 | variable_names, means, standard_deviations, correlation_matrix, config=None |
| summarize_sample_correlation | 153 | samples |

### `player_simulation_distributions.py`

Synthetic statistical distribution sampling.

Source SHA256: `9a9397f59b902e16da67498c7ad7051a74d1bf78fa83beadf9ae4a122f8fc0b2`

Imports: numpy, player_simulation_config

| Function | Line | Signature |
| --- | --- | --- |
| finite_number | 13 | value, label |
| sample_synthetic_distribution | 26 | distribution, parameters, config=None |
| request_nfl_distribution_sampling | 196 | *args, **kwargs |

### `player_simulation_engine.py`

Integrated synthetic simulation research engine.

Source SHA256: `647973d9808f91a8d238ca06c417b338d9e5bb505dc0823eb87a139c9c77ad9e`

Imports: hashlib, json, numpy, player_simulation_config, player_simulation_distributions, player_simulation_uncertainty

| Function | Line | Signature |
| --- | --- | --- |
| fingerprint_samples | 25 | samples |
| run_synthetic_simulation | 46 | distribution, parameters, config=None |
| request_nfl_simulation | 107 | *args, **kwargs |
| request_simulation_prediction | 115 | *args, **kwargs |

### `player_simulation_uncertainty.py`

Simulation uncertainty and convergence diagnostics.

Source SHA256: `420b117b24c1f0dc25d233137aa09b17feadffc67e4a26e098ff49031248f719`

Imports: numpy, pandas, player_simulation_config

| Function | Line | Signature |
| --- | --- | --- |
| validate_samples | 14 | samples |
| summarize_simulation | 36 | samples |
| build_convergence_report | 100 | samples, sample_sizes=CONVERGENCE_SAMPLE_SIZES |

### `player_situational_usage.py`

Source SHA256: `80071d21d379de75af5a2c1f002b3dbb58c04a5e8d14636bdc6c6084a9dcfa23`

Imports: pandas, player_usage, prediction_pbp_archive, research_pbp, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| prepare_plays | 44 | plays |
| aggregate_events | 118 | plays, player_column, event_mask, event_name, situations=() |
| build_season_situational_usage | 190 | season |
| build_player_situational_usage | 440 | start_season=2016, end_season=2026 |

### `player_source_fingerprint.py`

Source SHA256: `b6e258afe4a82c685ff254d47bb997270b1aaf61d2e9f744de5d9ccee1abb2d0`

Imports: duckdb, hashlib, json, pathlib, prediction_pbp_archive, re

| Function | Line | Signature |
| --- | --- | --- |
| canonical_json | 50 | value |
| sha256_json | 62 | value |
| quote_identifier | 69 | value |
| get_feature_code_fingerprint | 74 |  |
| get_latest_archive_hash | 99 | connection, manifest_table, season |
| fingerprint_source_table | 136 | connection, table, season |
| build_season_fingerprint | 238 | season, database_path=DEFAULT_DB_PATH |

### `player_stats.py`

Historical completed-game player statistics and descriptive summaries.

Source SHA256: `d98275ce5ef134b5e55d26104a9e4423ec06f9a608e99f300492b2b216d9dba4`

Imports: database, pandas, team_aliases, typing

| Function | Line | Signature |
| --- | --- | --- |
| get_positions | 176 | season: int |
| get_players | 195 | season: int, position: str |
| get_player_game_logs | 225 | player_id: str, season: int |
| get_player_season_stats | 322 | player_id: str, season: int |
| get_position_stat_columns | 378 | position: str |
| summarize_player_game_logs | 394 | logs: pd.DataFrame, metrics: Iterable[str] |

### `player_target_relevance.py`

Descriptive target-specific feature relevance.

Source SHA256: `f5035a534ea9c675ec6dcfaa17e4309a2d35169e1e9aabe2a40070b6b777685b`

Imports: pandas, player_position_profiles

| Function | Line | Signature |
| --- | --- | --- |
| identify_feature_groups | 78 | feature_name |
| build_target_relevance_catalog | 94 | registry, position, outcome |

### `player_temporal_policy.py`

Temporal evidence requirements for player statistical research.

Source SHA256: `81bb62d75917097f202886c1334e1e2094531d097f66663c8e21499b198e8cfa`

Imports: 

| Function | Line | Signature |
| --- | --- | --- |
| classify_evidence | 47 | evidence_type |
| get_temporal_policy | 55 |  |
| get_approved_features | 65 |  |

### `player_usage.py`

Source SHA256: `9b9d83406434ddc92ae5448941027893e2a0db585f97203c28c6abced67c457f`

Imports: duckdb, numpy, pandas, pathlib, player_identity

| Function | Line | Signature |
| --- | --- | --- |
| safe_divide | 54 | numerator, denominator |
| load_player_usage_source | 75 | database_path=DEFAULT_DB_PATH, start_season=2016, end_season=2026 |
| calculate_player_usage | 128 | players |
| build_player_game_usage | 297 | database_path=DEFAULT_DB_PATH, start_season=2016, end_season=2026 |

### `player_usage_dashboard.py`

Source SHA256: `58c16481b0ca2b5364f2848419095e62db9c1d210c94f9ac118d0a6e72c30b0f`

Imports: duckdb, pandas, player_feature_reader, player_feature_storage_config, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| format_metric | 97 | name |
| display_value | 102 | value |
| display_table | 116 | frame |
| load_player_directory | 143 | season, position |
| load_build_information | 178 | season |
| available_features | 211 | names, catalog |
| render_player_usage | 220 | season |

### `player_validation_experiments.py`

Historical validation experiment specifications.

Source SHA256: `25030f7dc84a80e0d4f846394efb4a3301bb7d9ca81278c97917387fd6ec99a9`

Imports: pandas, player_baseline_engine, player_position_model_engine, player_validation_protocol

| Function | Line | Signature |
| --- | --- | --- |
| build_experiment_registry | 20 |  |
| summarize_experiments | 112 | registry |

### `player_validation_protocol.py`

Chronological statistical model validation protocol.

Source SHA256: `9fa33853635939c4d31bbd309f4b9b526d277208d780fe582646689f360667aa`

Imports: player_dataset_partitions

| Function | Line | Signature |
| --- | --- | --- |
| build_validation_protocol | 44 |  |
| require_validation_execution | 78 | *args, **kwargs |

### `player_variability.py`

Source SHA256: `15abf7cc4a69841647987b3da50200d9b25d6b5fb60a2e94c415291d1e65d4f0`

Imports: numpy, pandas, player_season_features

| Function | Line | Signature |
| --- | --- | --- |
| calculate_variability_features | 90 | players |
| build_player_variability | 320 | start_season=2016, end_season=2026 |

### `player_weather_controls.py`

Controlled historical player weather research.

Source SHA256: `c75214aae4257583f862e0b62c4ff6df3778059cf84f04039869e9dc76a4f667`

Imports: numpy, pandas, player_weather_sensitivity, player_weather_usage

| Function | Line | Signature |
| --- | --- | --- |
| classify_controlled_reliability | 31 | matched_groups, condition_games, reference_games |
| prepare_controlled_sample | 58 | frame, position, weather_dimension, metric, condition, *, additional_controls=() |
| calculate_clustered_difference | 125 | sample, metric, keys |
| summarize_controlled_weather | 204 | frame, position, weather_dimension, metric, *, additional_controls=() |
| build_controlled_weather_analysis | 370 | frame, *, positions=None, dimensions=None, additional_controls=() |
| build_extended_weather_controls | 435 | frame, *, positions=None, dimensions=None, configurations=None |
| summarize_control_coverage | 502 | analysis |

### `player_weather_dashboard.py`

Read-only player weather research dashboard.

Source SHA256: `a695875b4a11f797ffd34fab31b0473970c17c678e1c4c7c17831c5e56059206`

Imports: pandas, player_weather_controls, player_weather_sensitivity, player_weather_usage, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| metric_label | 41 | value |
| load_dashboard_weather | 46 | start_season, end_season |
| display_table | 54 | frame, columns |
| select_weather_dimension | 72 | key |
| render_weather_overview | 86 | frame |
| render_position_weather | 162 | frame |
| render_individual_weather | 225 | frame |
| render_weather_usage | 373 | frame |
| render_weather_controls | 470 | frame |
| render_weather_quality | 566 | frame |
| render_player_weather | 694 | season |

### `player_weather_features.py`

Standardized research-only player weather features.

Source SHA256: `8c73e382d75985a3695831330b3526a6faa98fc6a5ab6a00dfb17e7b41b11603`

Imports: duckdb, pandas, player_weather_sensitivity

| Function | Line | Signature |
| --- | --- | --- |
| load_game_weather_features | 52 | *, start_season=2016, end_season=2026, database_path=DEFAULT_DB_PATH |
| load_player_weather_features | 109 | *, start_season=2016, end_season=2026, database_path=DEFAULT_DB_PATH |
| build_weather_feature_catalog | 179 |  |
| get_approved_weather_features | 202 |  |
| summarize_weather_feature_coverage | 213 | frame |

### `player_weather_sensitivity.py`

Historical player performance and weather research.

Source SHA256: `85329a888105ea4c3482f078f46749d3c4c56ee046f3593d6cee3e8ac3b8afd0`

Imports: duckdb, numpy, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| classify_weather | 62 | frame |
| load_player_weather_dataset | 199 | *, start_season=2016, end_season=2026, database_path=DEFAULT_DB_PATH |
| summarize_weather_conditions | 355 | frame |
| classify_sample_size | 459 | player_records, unique_games, unique_players |
| summarize_position_weather | 489 | frame, position, weather_dimension |
| build_position_weather_analysis | 734 | *, start_season=2016, end_season=2026, database_path=DEFAULT_DB_PATH |
| build_weather_player_directory | 779 | frame |
| search_weather_players | 818 | frame, query |
| classify_player_weather_sample | 846 | unique_games |
| load_individual_weather_history | 862 | frame, player_id, *, position=None, start_season=None, end_season=None |
| summarize_individual_weather | 917 | frame, player_id, weather_dimension, *, position=None, start_season=None, end_season=None |
| build_individual_weather_analysis | 1182 | frame, player_id, *, position=None, start_season=None, end_season=None |

### `player_weather_usage.py`

Historical weather usage and efficiency research.

Source SHA256: `8f8869ec4589cc6d88fa0af060e332037de4a08caebb321ad7fc9b4b07277f52`

Imports: numpy, pandas, player_usage, player_weather_sensitivity

| Function | Line | Signature |
| --- | --- | --- |
| load_player_weather_usage | 121 | *, start_season=2016, end_season=2026, database_path=DEFAULT_DB_PATH |
| summarize_metric | 208 | group, metric, metric_type |
| get_sample_label | 303 | summary, individual |
| summarize_weather_usage | 317 | frame, position, weather_dimension, *, player_id=None |
| build_weather_usage_analysis | 452 | frame, *, position=None, player_id=None |

### `prediction_backtest.py`

Leakage-aware walk-forward model evaluation for offline research.

Source SHA256: `08729b0f338b65c7bcc82932e38fba05a2a342361bb3fd5a8042f2eddc3c375d`

Imports: __future__, argparse, dataclasses, json, numpy, pandas, sklearn.ensemble, sklearn.impute, sklearn.linear_model, sklearn.metrics, sklearn.pipeline, sklearn.preprocessing, typing

| Function | Line | Signature |
| --- | --- | --- |
| _validate_games | 64 | games: pd.DataFrame, feature_groups: Mapping[str, Sequence[str]] |
| calibration_table | 138 | actual: Sequence[int], probabilities: Sequence[float], bins: int=5, minimum_bin_size: int=1 |
| probability_metrics | 219 | actual: Sequence[int], probabilities: Sequence[float], *, minimum_calibration_bin_size: int=1 |
| _new_logistic | 246 | c_value: float=1.0 |
| _fold_predictions | 263 | data: pd.DataFrame, train_seasons: Sequence[int], test_season: int, columns: Sequence[str], *, c_value: float=1.0 |
| _development_score | 305 | data: pd.DataFrame, tuning_seasons: Sequence[int], columns: Sequence[str], *, c_value: float=1.0 |
| _development_losses | 331 | data: pd.DataFrame, tuning_seasons: Sequence[int], columns: Sequence[str], *, c_value: float |
| _one_standard_error_choice | 361 | candidates: Sequence[Mapping[str, Any]], *, complexity_key: Any |
| expected_calibration_error | 392 | actual: Sequence[int], probabilities: Sequence[float], *, minimum_bin_size: int=20 |
| calibration_error_upper_bound | 417 | predictions: Sequence[Mapping[str, Any]], *, bootstrap_samples: int=1000, seed: int=0, model_version: str=MODEL_VERSION |
| elo_game_probabilities | 525 | games: pd.DataFrame, config: EloConfig |
| elo_walk_forward_predictions | 640 | games: pd.DataFrame, final_season: int \| None, config: EloConfig, *, seasons_to_score: Sequence[int] \| None=None |
| math_is_finite | 668 | value: float |
| run_walk_forward_backtest | 674 | games: pd.DataFrame, feature_groups: Mapping[str, Sequence[str]], elo_config: EloConfig, *, minimum_training_seasons: int=3, include_gradient_boosting: bool=False |
| run_archived_team_backtest | 872 | connection: Any, *, start_season: int=2016, final_season: int=2025, config_grid: Sequence[Any] \| None=None, elo_config_grid: Sequence[EloConfig] \| None=None |
| _main | 1273 |  |

Classes: EloConfig, BacktestResult

### `prediction_features.py`

Memory-bounded, as-of-week team features from archived nflverse PBP.

Source SHA256: `b82e2de0f4fc1e106061ece4c0ad8ae49b9794f51f5e3feb4296661173a787ab`

Imports: __future__, dataclasses, numpy, pandas, prediction_pbp_archive, prediction_pipeline, scipy.special, team_aliases, typing

| Function | Line | Signature |
| --- | --- | --- |
| _feature_play_base_sql | 17 | alias: str='' |
| _garbage_time_keep_sql | 31 | alias: str='' |
| _half_life_weights | 222 | weeks: pd.Series, target_week: int, half_life: float \| None |
| _fit_epa_effects | 231 | rows: pd.DataFrame, teams: list[str], prior_epa: float, offense_half_life: float \| None, defense_half_life: float \| None, target_week: int, shrinkage_team_games: float |
| _fit_logistic_block | 315 | matrix: np.ndarray, offset: np.ndarray, recency: np.ndarray, attempts: np.ndarray, successes: np.ndarray, penalty_mask: np.ndarray, ridge_lambda: float, initial: np.ndarray |
| _fit_success_effects | 353 | rows: pd.DataFrame, teams: list[str], prior_success: float, offense_half_life: float \| None, defense_half_life: float \| None, target_week: int, shrinkage_team_games: float |
| _league_prior | 438 | team_games: pd.DataFrame, before_season: int |
| _prior_team_summaries | 456 | team_games: pd.DataFrame, max_week: int=18 |
| _team_effects_for_week | 509 | team_games: pd.DataFrame, season: int, week: int, season_teams: list[str], config: TeamFeatureConfig, prior: tuple[float, float] \| None |
| _rate_differences | 590 | effects: Mapping[str, Mapping[str, float]] \| None, home_team: str, away_team: str |
| _source_versions | 621 | connection: Any, start_season: int, end_season: int |
| build_team_game_table | 641 | connection: Any, *, start_season: int=2016, end_season: int=2025 |
| build_historical_feature_rows_from_data | 758 | team_games: pd.DataFrame, schedules: pd.DataFrame, diagnostics: PbpDiagnostics, config: TeamFeatureConfig |
| build_historical_feature_rows | 906 | connection: Any, config: TeamFeatureConfig, *, start_season: int=2016, end_season: int=2025 |
| default_team_feature_groups | 948 |  |
| default_team_feature_config_grid | 964 |  |

Classes: TeamFeatureConfig, PbpDiagnostics

### `prediction_forecast.py`

Manual, local-only forecasts from the frozen Elo configuration.

Source SHA256: `40e021e967376155010efe9e76898b35a8b48a52540c5e0eba1540251c71c2d3`

Imports: __future__, argparse, csv, database, dataclasses, datetime, hashlib, json, pandas, pathlib, prediction_backtest, prediction_pipeline, typing, zoneinfo

| Function | Line | Signature |
| --- | --- | --- |
| _utc_datetime | 68 | value: object \| None |
| _home_field | 87 | location: object |
| _hash_json | 100 | value: object |
| _latest_pbp_versions | 113 | manifest_rows: Sequence[Sequence[object]], issued_at: datetime |
| _schedule_material | 146 | rows: Sequence[Mapping[str, Any]] |
| build_upcoming_week_forecasts | 184 | schedule_rows: Sequence[Mapping[str, Any]], *, issued_at_utc: object, snapshot_id: str, snapshot_source_hash: str, schedule_retrieved_at_utc: str, pbp_archive_versions: Mapping[int, Mapping[str, str]] |
| generate_upcoming_week_forecasts | 462 | issued_at_utc: object \| None=None, *, dry_run: bool=False |
| _csv_path | 534 | path: Path |
| save_forecasts_csv | 547 | forecasts: Sequence[Mapping[str, Any]], path: Path |
| _print_forecasts | 583 | batch: ForecastBatch |
| main | 617 | argv: Sequence[str] \| None=None |

Classes: NoUpcomingGamesError, ForecastBatch

### `prediction_market.py`

Source-separated market quotes and fee-aware research comparisons.

Source SHA256: `4e7082eac53e036b9eed28bd935090581b83a21947483753c1e1298e8b868989`

Imports: __future__, datetime, decimal, requests, typing, urllib.parse

| Function | Line | Signature |
| --- | --- | --- |
| _price | 17 | value: object, field: str |
| _timestamp | 31 | value: object, field: str |
| midpoint | 45 | bid: object, ask: object |
| no_vig_home_probability | 57 | home_yes_bid: object, home_yes_ask: object, away_yes_bid: object, away_yes_ask: object |
| last_snapshot_before_cutoff | 73 | snapshots: Sequence[Mapping[str, Any]], cutoff_utc: object |
| last_candle_before_cutoff | 95 | candles: Sequence[Mapping[str, Any]], cutoff_utc: object |
| kalshi_fee | 128 | contracts: int, price: object, *, fee_rate: Decimal \| str \| float, multiplier: Decimal \| str \| float=Decimal('1') |
| edge_threshold_status | 160 | edge: float, *, fee: float \| None, calibration_bound: float \| None, half_spread: float \| None=None, measured_against_midpoint: bool=False |
| validate_manual_fanduel_snapshot | 205 | snapshot: Mapping[str, Any] |
| validate_closing_quote_for_grade | 259 | quote: Mapping[str, Any] |

Classes: KalshiMarketProvider

### `prediction_pbp_archive.py`

Memory-bounded, versioned archive of projected nflverse play-by-play.

Source SHA256: `ad5f1bb5b55f5551430f8f2e2d9694a2312688971068b41655bb6e09cca8198e`

Imports: __future__, argparse, dataclasses, datetime, duckdb, hashlib, json, math, os, pathlib, requests, typing

| Function | Line | Signature |
| --- | --- | --- |
| _utc_timestamp | 158 | value: str |
| sha256_file | 167 | path: Path, chunk_size: int=1024 * 1024 |
| download_pbp_season | 182 | season: int, destination: Path, *, expected_size_bytes: int \| None=None, timeout_seconds: float=60.0 |
| _physical_schema | 298 | connection: Any, source_path: Path |
| _create_archive_tables | 337 | connection: Any |
| _validate_source_rows | 371 | connection: Any, source_path: Path, season: int |
| archive_pbp_file | 443 | source_path: Path, season: int, *, source_version: str, retrieved_at_utc: str, database_path: Path, memory_limit: str='128MB', temp_directory: Path |
| run_pbp_season_archive | 629 | season: int, *, expected_size_bytes: int, staging_directory: Path, database_path: Path, temp_directory: Path, memory_limit: str='128MB' |
| is_garbage_time_play | 702 | qtr: object, wp: object |
| feature_filter_version | 715 |  |
| _main | 721 |  |

Classes: RequiredPbpSchemaError, PbpDownload, PbpArchiveResult, PbpSeasonRunResult

### `prediction_pipeline.py`

Offline, as-of-kickoff NFL feature snapshots and provenance checks.

Source SHA256: `fce8eacddc85e282cc9dc56c3d0289937d10cfcd033b7b6434b514c2090d9b84`

Imports: __future__, database, dataclasses, datetime, hashlib, json, math, pandas, prediction_pbp_archive, team_aliases, typing, zoneinfo

| Function | Line | Signature |
| --- | --- | --- |
| _utc_datetime | 207 | value: object, *, field_name: str |
| parse_kickoff_utc | 225 | game: Mapping[str, Any] |
| home_win_target | 248 | home_score: object, away_score: object |
| assert_feature_timestamps_before_cutoff | 263 | feature_available_at: Mapping[str, object], feature_cutoff_utc: object |
| _source_timestamp | 286 | source_available_at: Mapping[str, object], source: str, cutoff: datetime |
| _numeric | 303 | value: object |
| _unavailable | 315 | reason: str, source: str \| None=None |
| _available | 326 | value: object, *, source: str, available_at: str, support: Mapping[str, int] \| None=None |
| _completed_games_before_cutoff | 344 | schedules: pd.DataFrame, season: int, cutoff: datetime |
| _turnovers_per_game | 381 | team_stats: pd.DataFrame, prior_games: pd.DataFrame, team: str, season: int |
| build_game_feature_row | 428 | game: Mapping[str, Any], schedules: pd.DataFrame, team_stats: pd.DataFrame, source_available_at: Mapping[str, object], *, captured_at_utc: object |
| _json_value | 610 | value: object |
| _json_dump | 624 | value: object |
| _create_prediction_tables | 636 | connection: Any |
| _read_freshness | 776 | connection: Any |
| _table_exists | 789 | connection: Any, table_name: str |
| _snapshot_week | 799 | captured_at: datetime |
| _key_for_record | 806 | columns: Sequence[str], row: Sequence[object], key_spec: str, row_number: int |
| _query_hash_and_count | 823 | connection: Any, query: str, dataset: str, digest: Any |
| _insert_query_records | 849 | connection: Any, snapshot_id: str, dataset: str, query: str, key_spec: str, source_timestamp: str \| None |
| _snapshot_current_features | 899 | connection: Any, snapshot_id: str, captured_at: datetime, source_timestamps: Mapping[str, str \| None] |
| capture_weekly_prediction_snapshot | 998 | captured_at_utc: object \| None=None, *, persist: bool=True |
| record_manual_forecasts | 1154 | forecasts: Sequence[Mapping[str, Any]], *, explicit_opt_in: bool=False |
| logged_forecast_game_ids | 1331 | forecasts: Sequence[Mapping[str, Any]] |
| record_forecast | 1367 | *_args: object, **_kwargs: object |

Classes: SnapshotResult, ForecastingDisabledError

### `prospective_collection_audit.py`

Prospective evidence collection integrity audit.

Source SHA256: `4772fe1ec3670e3b04114c4c08fb16c9e637f7ad64be1a2a91e723a9d0bcd1e3`

Imports: pandas, prospective_source_registry

| Function | Line | Signature |
| --- | --- | --- |
| audit_snapshot_store | 12 | store |
| build_collection_readiness_report | 69 | store |

### `prospective_evidence_policy.py`

Prospective point-in-time evidence policy.

Source SHA256: `07bdd96bd93e54188db5647d95db3e5a9db45ac198369b851c83912af88e7b5b`

Imports: datetime, hashlib, historical_completion_evidence

| Function | Line | Signature |
| --- | --- | --- |
| calculate_content_sha256 | 28 | content |
| assess_prospective_snapshot | 36 | metadata, content=None |
| require_prospective_acquisition | 151 | *args, **kwargs |
| require_prospective_storage | 158 | *args, **kwargs |

### `prospective_snapshot.py`

Prospective evidence snapshot packaging.

Source SHA256: `c02a198b1913778e5119da5fb84dd04039acbdce4e89920c3875d7dc5569505e`

Imports: hashlib, json, prospective_evidence_policy

| Function | Line | Signature |
| --- | --- | --- |
| canonical_json | 14 | value |
| calculate_manifest_sha256 | 25 | manifest |
| build_synthetic_snapshot | 32 | metadata, content |
| verify_snapshot_package | 81 | package |
| require_real_snapshot_creation | 136 | *args, **kwargs |

### `prospective_snapshot_storage.py`

Temporary synthetic evidence snapshot storage.

Source SHA256: `0664fe5982f429da9f78bfa4dc2a5c466835477485b7834f5240d461395c4432`

Imports: json, pathlib, prospective_snapshot, re, tempfile

| Function | Line | Signature |
| --- | --- | --- |
| require_permanent_snapshot_storage | 156 | *args, **kwargs |

Classes: SyntheticSnapshotStore

### `prospective_source_registry.py`

Prospective evidence source registry.

Source SHA256: `766996a875e16c5b5fec539023764af3db42fa1bc31b1b1818c35390ba7283af`

Imports: pandas

| Function | Line | Signature |
| --- | --- | --- |
| build_prospective_source_registry | 21 |  |
| get_prospective_source | 44 | source_id, dataset_id |
| require_source_acquisition | 61 | *args, **kwargs |

### `quality_dashboard.py`

Data source, freshness, availability, and validation views.

Source SHA256: `38d9cac6bd2a0fee625618d8afc36dff5a522400ad9ca9151b44f8750fe2f3de`

Imports: data_freshness, database, dataset_registry, json, pandas, pathlib, plotly.express, streamlit, validate_data

| Function | Line | Signature |
| --- | --- | --- |
| load_validation_report | 36 |  |
| _render_data_sources | 44 | dataset_registry: pd.DataFrame |
| _render_availability | 80 | dataset_registry: pd.DataFrame |
| _render_freshness | 116 |  |
| _render_validation | 162 | report: dict \| None |
| _render_database_status | 332 | report: dict \| None |
| render_quality_dashboard | 359 |  |

### `research_matchup.py`

Phase 2 research views: matchup sheet and consistency (hit-rate) sheet.

Pure functions over the shared filtered plays from ``research_pbp``. Lines are
typed by the user; no betting data is read or fetched.

Source SHA256: `d7f9c3ffa40350afb73e76b333d376b006751fa92889299bd125cc19b1778210`

Imports: __future__, numpy, pandas, research_metrics

| Function | Line | Signature |
| --- | --- | --- |
| team_profile | 28 | plays: pd.DataFrame |
| zone_table | 70 | plays: pd.DataFrame, team: str, side: str |
| player_game_values | 102 | plays: pd.DataFrame, player_id: str, stat: str |
| hit_rate | 123 | plays: pd.DataFrame, player_id: str, stat: str, line: float, last_n: int |
| player_options | 150 | plays: pd.DataFrame, stat: str, min_games: int=1 |

### `research_metrics.py`

Descriptive research metrics computed from filtered local play-by-play.

All functions take plays already filtered by ``research_pbp.load_filtered_plays``
and return plain DataFrames. Rank convention everywhere: **rank 1 is best**
(highest value for offense, lowest value allowed for defense), ties share the
lower rank. These are research displays and never feed the frozen Elo model.

Source SHA256: `82b08c4de30d49cf5e3ed7cb24647cf93e612454c0ebff5461a415749f0dfc8d`

Imports: __future__, json, numpy, pandas, pathlib, typing

| Function | Line | Signature |
| --- | --- | --- |
| add_rank | 33 | frame: pd.DataFrame, column: str, *, higher_is_better: bool, rank_column: str \| None=None |
| _ratio | 50 | numerator: pd.Series, denominator: pd.Series |
| _dropbacks | 54 | plays: pd.DataFrame |
| success_rate_by_game | 59 | plays: pd.DataFrame |
| success_rate_by_season | 79 | plays: pd.DataFrame |
| _cpoe_attempts | 103 | plays: pd.DataFrame |
| cpoe_by_team | 107 | plays: pd.DataFrame |
| cpoe_by_qb | 126 | plays: pd.DataFrame, *, min_dropbacks: int=MIN_QB_DROPBACKS |
| _adot_attempts | 151 | plays: pd.DataFrame |
| adot_by_team | 155 | plays: pd.DataFrame |
| adot_by_qb | 172 | plays: pd.DataFrame, *, min_dropbacks: int=MIN_QB_DROPBACKS |
| load_wepa_weights | 191 | path: Path=WEPA_CONFIG_PATH |
| _wepa_weight | 202 | plays: pd.DataFrame, weights: dict |
| wepa_style_by_team | 217 | plays: pd.DataFrame, weights: dict \| None=None |
| pressure_proxy_by_team | 251 | plays: pd.DataFrame |
| defense_vs_position | 296 | plays: pd.DataFrame, positions: pd.DataFrame, *, shrinkage_units: dict[str, float] \| None=None |
| _proe_design | 366 | plays: pd.DataFrame |
| _proe_usable | 380 | plays: pd.DataFrame |
| fit_expected_pass_model | 390 | train_plays: pd.DataFrame |
| proe_by_team | 404 | plays: pd.DataFrame, model, *, last_games: int=5 |
| proe_training_seasons | 444 | season: int, first_season: int=2016 |
| build_proe | 451 | season: int, plays: pd.DataFrame, load_training_plays: Callable[[int], pd.DataFrame] |

Classes: MetricUnavailable

### `research_pbp.py`

Filtered play loader for the Research Tools, read from the local PBP archive.

Every team and player research metric starts from :func:`load_filtered_plays`,
which applies the one shared scrimmage-play and garbage-time predicates used by
the prediction feature pipeline. Nothing here touches the network, and no
Vegas-derived column (``vegas_wp``, spreads, totals, moneylines) is selected.

Source SHA256: `559a2971b55d7a8d137f340c166eea00347f538e1e981c8ce2c092400f49fdd4`

Imports: __future__, database, dataclasses, json, pandas, prediction_features, prediction_pbp_archive, typing

| Function | Line | Signature |
| --- | --- | --- |
| _supplement_info | 72 | connection: Any, season: int |
| _archive_columns | 94 | connection: Any |
| get_source_info | 102 | connection: Any, season: int |
| load_filtered_plays | 124 | season: int, *, columns: tuple[str, ...] \| None=None |

Classes: SourceInfo, FilterDiagnostics, FilteredPlays

### `research_reporting.py`

Reusable exports for descriptive historical research records.

Source SHA256: `d971bdb73a88195a5b91d1dfae6da48b08def89050876b52450289c4f105a2a9`

Imports: __future__, json, pandas, typing

| Function | Line | Signature |
| --- | --- | --- |
| frame_records | 11 | frame: pd.DataFrame |
| historical_research_json | 17 | *, dataset: str, season: int, source: str, retrieval_timestamp: str \| None, latest_included_week: int \| None, records: pd.DataFrame, summary: pd.DataFrame \| None=None, missing_fields: list[str] \| None=None |

### `research_tools_dashboard.py`

Research Tools page: descriptive metrics from the local play-by-play archive.

Read-only. Every table comes from ``research_pbp.load_filtered_plays`` (shared
garbage-time filter) and nothing here feeds the frozen Elo model.

Source SHA256: `b266cc0d0002e7c8e06bec23e1da61c960b23944b0d4c60a3311e1e74a8ac4be`

Imports: __future__, database, defensive_matchup_dashboard, game_environment_dashboard, pandas, player_participation_dashboard, player_usage_dashboard, player_weather_dashboard, research_matchup, research_metrics, research_pbp, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| _load | 29 | season: int |
| _load_players | 34 |  |
| _training_plays | 52 | year: int |
| provenance_caption | 67 | source: research_pbp.SourceInfo |
| _with_names | 77 | table: pd.DataFrame, players: pd.DataFrame |
| _show | 82 | frame: pd.DataFrame, source: research_pbp.SourceInfo |
| _team_table | 87 | success: pd.DataFrame, cpoe: pd.DataFrame, adot: pd.DataFrame |
| render_research_tools | 95 | season: int |
| _render_proprietary_availability | 242 |  |
| _render_matchup_sheet | 255 | plays: pd.DataFrame, source: research_pbp.SourceInfo |
| _render_hit_rate | 330 | plays: pd.DataFrame, players: pd.DataFrame, source: research_pbp.SourceInfo |
| _render_proe | 372 | season: int, plays: pd.DataFrame, source: research_pbp.SourceInfo, missing: tuple[str, ...] |
| _render_proprietary_availability | 401 |  |

### `research_tools_dashboard_pre_defense.py`

Research Tools page: descriptive metrics from the local play-by-play archive.

Read-only. Every table comes from ``research_pbp.load_filtered_plays`` (shared
garbage-time filter) and nothing here feeds the frozen Elo model.

Source SHA256: `30f16ac945f032ad6cd527dbc775ffcc25cb2ae74f0a23b044328fa2e098c178`

Imports: __future__, database, pandas, player_participation_dashboard, player_usage_dashboard, player_weather_dashboard, research_matchup, research_metrics, research_pbp, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| _load | 27 | season: int |
| _load_players | 32 |  |
| _training_plays | 50 | year: int |
| provenance_caption | 65 | source: research_pbp.SourceInfo |
| _with_names | 75 | table: pd.DataFrame, players: pd.DataFrame |
| _show | 80 | frame: pd.DataFrame, source: research_pbp.SourceInfo |
| _team_table | 85 | success: pd.DataFrame, cpoe: pd.DataFrame, adot: pd.DataFrame |
| render_research_tools | 93 | season: int |
| _render_proprietary_availability | 229 |  |
| _render_matchup_sheet | 242 | plays: pd.DataFrame, source: research_pbp.SourceInfo |
| _render_hit_rate | 317 | plays: pd.DataFrame, players: pd.DataFrame, source: research_pbp.SourceInfo |
| _render_proe | 359 | season: int, plays: pd.DataFrame, source: research_pbp.SourceInfo, missing: tuple[str, ...] |
| _render_proprietary_availability | 388 |  |

### `research_tools_dashboard_pre_environment.py`

Research Tools page: descriptive metrics from the local play-by-play archive.

Read-only. Every table comes from ``research_pbp.load_filtered_plays`` (shared
garbage-time filter) and nothing here feeds the frozen Elo model.

Source SHA256: `4d4c8d5123248b6b23f7cc774f5c55a1e0ff07103a0335109ad917cfc1bd1d5d`

Imports: __future__, database, defensive_matchup_dashboard, pandas, player_participation_dashboard, player_usage_dashboard, player_weather_dashboard, research_matchup, research_metrics, research_pbp, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| _load | 28 | season: int |
| _load_players | 33 |  |
| _training_plays | 51 | year: int |
| provenance_caption | 66 | source: research_pbp.SourceInfo |
| _with_names | 76 | table: pd.DataFrame, players: pd.DataFrame |
| _show | 81 | frame: pd.DataFrame, source: research_pbp.SourceInfo |
| _team_table | 86 | success: pd.DataFrame, cpoe: pd.DataFrame, adot: pd.DataFrame |
| render_research_tools | 94 | season: int |
| _render_proprietary_availability | 233 |  |
| _render_matchup_sheet | 246 | plays: pd.DataFrame, source: research_pbp.SourceInfo |
| _render_hit_rate | 321 | plays: pd.DataFrame, players: pd.DataFrame, source: research_pbp.SourceInfo |
| _render_proe | 363 | season: int, plays: pd.DataFrame, source: research_pbp.SourceInfo, missing: tuple[str, ...] |
| _render_proprietary_availability | 392 |  |

### `retrospective_research_policy.py`

Retrospective statistical research policy.

Source SHA256: `171b53dcdabeada8d466fdeeb50e6114ba7c9d2197dc45410841e271a6987c75`

Imports: validation_tier_policy

| Function | Line | Signature |
| --- | --- | --- |
| assess_retrospective_request | 31 | task, season, current_game_excluded=False, chronological_separation_verified=False |
| require_retrospective_execution | 75 | *args, **kwargs |

### `roster_dashboard.py`

Source SHA256: `ea4d3ca84929c20257c3c2fbfa686401a1cc78a43de253aeffeb18aaafcdfabc`

Imports: roster_stats, streamlit, team_branding

| Function | Line | Signature |
| --- | --- | --- |
| _open_player_statistics | 9 | season: int, player_id: str, position: str, player_name: str |
| render_roster_dashboard | 24 | season: int=2026 |

### `roster_stats.py`

Source SHA256: `ab5fd04a52100eec5c1403440fdfb2481d6c012861d4ec97f69ad0b43eb61d77`

Imports: database

| Function | Line | Signature |
| --- | --- | --- |
| get_roster_teams | 7 | season=CURRENT_SEASON |
| get_team_roster | 18 | team, season=CURRENT_SEASON |
| get_player_bio | 36 | player_id, season=CURRENT_SEASON |

### `run_forecasts.py`

Local scheduled wrapper for preliminary forecast logging.

Runs the existing generator against the local database only. It makes no
network requests and never publishes, commits, pushes, or deploys.

Source SHA256: `0ee0dd4ba28d05cb13b5e88fde0abf829fa2ad532495c82281da05355b16d817`

Imports: __future__, argparse, database, datetime, pathlib, prediction_forecast, sys, typing, warnings

| Function | Line | Signature |
| --- | --- | --- |
| _schedule_age_warning | 23 | now: datetime |
| _append_log | 50 | path: Path, lines: Sequence[str] |
| run | 58 | dry_run: bool=False, log_path: Path=LOG_PATH |
| main | 109 | argv: Sequence[str] \| None=None |

### `simulation_lab.py`

Source SHA256: `a2c8146f974685e832c49e94979ccb8e691bafcdd49cdfb9e38d4feb09411a48`

Imports: pandas, plotly.express, simulation.box_score, simulation.engine, simulation.experiment, simulation.statistics, streamlit

| Function | Line | Signature |
| --- | --- | --- |
| render_simulation_experiment | 18 |  |
| render_synthetic_game | 100 |  |
| render_simulation_lab | 314 |  |

### `stadium_registry.py`

Local NFL stadium inventory and roof classification.

Source SHA256: `96e3e9e01d38816ab9c72f40aee321e758029d440bd12b8156674a1e86420887`

Imports: duckdb, pandas, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| classify_roof | 20 | roof: str \| None |
| load_stadium_inventory | 32 | database_path: str \| Path=DEFAULT_DB_PATH |
| load_stadium_metadata | 109 | path: str \| Path=METADATA_PATH |
| resolve_stadium | 153 | stadium_id: str, stadium_name: str, metadata: pd.DataFrame \| None=None |
| resolve_weather_exposure | 175 | roof_type: str \| None, game_roof: str \| None=None |
| resolve_field_exposure | 210 | field_exposure: str \| None, game_roof: str \| None=None |
| load_research_stadium_metadata | 242 | path=RESEARCH_METADATA_PATH |

### `sync_all.py`

Source SHA256: `6ad7b2fa2ebdeafd1eb15722664e91e38698c16bbe41dccaf5268009b08e6f18`

Imports: data_freshness, data_quality, database, datetime, logging, nflreadpy, pathlib, prediction_pipeline, sync_rosters

| Function | Line | Signature |
| --- | --- | --- |
| sync_all | 37 |  |

### `sync_central_features.py`

Read-only central feature synchronization planning.

Source SHA256: `7ea8f8a38d4df1296c9a207a0e321a1703434f1cfb45b3493d30158c473c0d35`

Imports: argparse, central_feature_registry, central_source_fingerprint, duckdb, pandas

| Function | Line | Signature |
| --- | --- | --- |
| load_previous_fingerprints | 28 |  |
| assess_update | 67 | current, previous=None |
| build_sync_plan | 106 | seasons |
| main | 148 |  |

### `sync_current.py`

Source SHA256: `af5aeb10d868e427b6e48bfd0f9c99173ff26e849cb3dc88bf30f3396e172b2e`

Imports: database, datetime, nflreadpy

| Function | Line | Signature |
| --- | --- | --- |
| sync_current | 14 |  |

### `sync_data.py`

Source SHA256: `ee46f59f24937bdae67bd8f636cb46b5af60d9e8908489f8dc70b2aa923bb1ce`

Imports: data_freshness, database, datetime, nflreadpy

| Function | Line | Signature |
| --- | --- | --- |
| sync_data | 15 |  |

### `sync_defensive_features.py`

Read-only defensive incremental sync planner.

Source SHA256: `77e53e0a21bd046341ea11e4bc59e2509850c541f24373919d869533aeda93e1`

Imports: argparse, defensive_feature_storage, duckdb, pathlib

| Function | Line | Signature |
| --- | --- | --- |
| load_previous_fingerprints | 19 |  |
| build_sync_plan | 53 | seasons |
| main | 98 |  |

### `sync_game_environment.py`

Read-only game environment synchronization planner.

Source SHA256: `889d81807b9143751e9e827a72a3fedb0c86eeda27fa3cb460b0a31bf79da40f`

Imports: argparse, duckdb, game_environment_storage

| Function | Line | Signature |
| --- | --- | --- |
| load_previous_fingerprints | 14 |  |
| build_sync_plan | 47 | seasons |
| main | 90 |  |

### `sync_player_features.py`

Source SHA256: `990e9260361fc1a44d9b4c6b7ebe065db859202fec98b94bd1db25584fe65bfa`

Imports: argparse, json, pathlib, player_feature_dataset, player_feature_storage, player_feature_storage_config

| Function | Line | Signature |
| --- | --- | --- |
| main | 21 |  |

### `sync_player_features_incremental.py`

Source SHA256: `662e56a13545f3357350760bd074d979b504aa8022abe9cca39416370f785749`

Imports: argparse, duckdb, gc, player_feature_dataset, player_feature_source_manifest, player_feature_storage, player_source_fingerprint, time

| Function | Line | Signature |
| --- | --- | --- |
| assess_update | 26 | season, fingerprint |
| synchronize_season | 46 | season, allow_write=False, allow_baseline_rebuild=False |
| main | 200 |  |

### `sync_player_participation.py`

Read-only Phase 5 incremental synchronization planner.

Source SHA256: `75a1881cdbf3b5c4287358e8259491c6a96d1897797319c3fa1d3fdb442e21df`

Imports: argparse, duckdb, player_participation_fingerprint

| Function | Line | Signature |
| --- | --- | --- |
| load_previous_fingerprints | 18 |  |
| assess_update | 58 | current, previous |
| build_sync_plan | 81 | seasons |
| main | 116 |  |

### `sync_players.py`

Source SHA256: `f04317eb5eaf52a9f03cba9ea426657e2a3fbdd395e1a475178c90c2cb026140`

Imports: data_freshness, database, datetime, nflreadpy

| Function | Line | Signature |
| --- | --- | --- |
| sync_players | 15 |  |

### `sync_rosters.py`

Source SHA256: `a429650862da855bdc3d611a9e3e3a0423e7550744cb2215be6e8fe94b85fd8d`

Imports: data_freshness, database, datetime, nflreadpy

| Function | Line | Signature |
| --- | --- | --- |
| sync_rosters | 14 |  |

### `sync_statistics.py`

Source SHA256: `1ef684ef7a1ff4a3b3e5440fbd26d8e4c6e4efa1fe71743bc0b624ed218956f8`

Imports: data_freshness, database, datetime, nflreadpy

| Function | Line | Signature |
| --- | --- | --- |
| sync_statistics | 15 |  |

### `sync_weather_bulk.py`

Batched historical NFL weather ingestion.

Source SHA256: `b1320a4e269a4ddb0ba3812d40b1e0c901ac989bdfca83cc27b024ee7d13a410`

Imports: argparse, pandas, sync_weather_history, time, weather_archive, weather_provider, weather_storage

| Function | Line | Signature |
| --- | --- | --- |
| load_pending_games | 20 |  |
| build_batches | 48 | pending |
| sync_bulk_weather | 77 | limit_batches=5, allow_network=False, write_database=False |

### `sync_weather_forecasts.py`

Synchronize upcoming NFL game weather forecasts.

Source SHA256: `7a9b27ef4039d7202698fdbbe545d4385e9acda992e57e65f00fbb1af9d14b70`

Imports: argparse, time, weather_forecast, weather_forecast_provider, weather_forecast_storage

| Function | Line | Signature |
| --- | --- | --- |
| sync_weather_forecasts | 24 | limit=1, allow_network=False, write_database=False |

### `sync_weather_historical_forecasts.py`

Controlled synchronization of archived weather forecasts.

Source SHA256: `c89c5b140b986a56e399ea509ca451773955b626054448d2e6036607578059b1`

Imports: datetime, duckdb, hashlib, math, pandas, pathlib, time, urllib.request, weather_historical_eligibility, weather_historical_provider, weather_historical_storage

| Function | Line | Signature |
| --- | --- | --- |
| load_historical_forecast_candidates | 50 | season, *, database_path=DEFAULT_DB_PATH, metadata_path=DEFAULT_METADATA_PATH |
| load_existing_forecast_keys | 201 | database_path=DEFAULT_DB_PATH |
| build_sync_plan | 245 | season, *, model=DEFAULT_MODEL, database_path=DEFAULT_DB_PATH, metadata_path=DEFAULT_METADATA_PATH |
| synchronize_historical_forecasts | 334 | season, *, model=DEFAULT_MODEL, max_requests=1, request_interval_seconds=2.0, database_path=DEFAULT_DB_PATH, metadata_path=DEFAULT_METADATA_PATH, allow_network=False, allow_write=False |

Classes: NoRedirect

### `sync_weather_history.py`

Controlled historical NFL weather ingestion.

Source SHA256: `4ee62ceb0c2cd8cdf9c6896b10d40e2570231033dfa7fdb37cd3aa2b1e77c4e7`

Imports: argparse, duckdb, time, weather_archive, weather_provider, weather_storage

| Function | Line | Signature |
| --- | --- | --- |
| load_archived_game_ids | 23 |  |
| sync_historical_weather | 47 | stadium: str='Lambeau Field', limit: int=1, allow_network: bool=False, write_database: bool=False |

### `system_research_integration.py`

Read-only cross-engine historical research integration.

Source SHA256: `675ac5b139e63d6980b775619e9c126ec23a2a874b7f85fc8bfffed6f5443e05`

Imports: duckdb, individual_player_availability, individual_player_config, individual_player_environment, individual_player_opponents, individual_player_performance, individual_player_usage, pandas, team_identity

| Function | Line | Signature |
| --- | --- | --- |
| validate_identity | 50 | frame, keys |
| identity_index | 71 | frame, keys |
| validate_alignment | 83 | base, source, keys, require_complete=True |
| build_metric_coverage | 119 | frame, columns |
| load_integrated_player_research | 161 | player_id, position, season=None, window=5, database_path=DB_PATH |
| summarize_integration | 341 | result |
| summarize_integrated_coverage | 355 | result |
| get_integration_policy | 377 |  |

### `team_aliases.py`

Compatibility interface for canonical franchise identity.

Source SHA256: `f7ab34f4303b7cb9d3d88d00fd899c3d991b2f588fc61df5973e09cc06b6a70c`

Imports: team_identity


### `team_branding.py`

Reusable Streamlit presentation for NFL team identity and branding.

Source SHA256: `a54cbf8057aac92e3add87d74596abc689a794359f2e583413af70dfb8d0cdf3`

Imports: database, streamlit, typing

| Function | Line | Signature |
| --- | --- | --- |
| get_team_branding | 12 | team_abbr: str |
| render_team_branding | 43 | team_abbr: str |

### `team_identity.py`

Source SHA256: `af908ba217e8d53b260cd05f6675269bb9abd349655acdbbf219a1310e8f4a26`

Imports: pandas

| Function | Line | Signature |
| --- | --- | --- |
| normalize_team | 17 | team |
| normalize_team_columns | 31 | frame, columns=('team', 'opponent_team') |
| same_franchise | 50 | team_a, team_b |
| normalized_team_sql | 63 | column |

### `team_stats.py`

Source SHA256: `2f8414c2305522bbe02000e1e8e85aa94388f4d04002094025028d74314be742`

Imports: database, team_aliases

| Function | Line | Signature |
| --- | --- | --- |
| get_team_statistics | 7 | season |

### `upcoming_game_predictor.py`

Local-only predictor placeholder and independent manual decision tools.

The candidate stays disabled until an independently verified walk-forward
backtest can enforce the completed-game cutoff. No forecasts are generated.

Source SHA256: `81740ea28d25d8f00001402410d2232e9b834ef1820e064618af9fcf9b9ce547`

Imports: __future__, database, datetime, duckdb, forecast_dashboard, pandas, pathlib, prediction_pipeline, streamlit, zoneinfo

| Function | Line | Signature |
| --- | --- | --- |
| next_scheduled_week | 24 | database_path: Path, now: datetime |
| manual_contract | 72 | probability: float, price: float, fee: float, model_error: float, theme_cap: float, theme_exposure: float |
| render_upcoming_game_predictor | 104 |  |

### `validate_data.py`

Source SHA256: `d522e631461595fad3873c5d07ebeeb5d2aaee185075772994d8b0ff04df8070`

Imports: data_freshness, database, datetime, json, pathlib, team_aliases

| Function | Line | Signature |
| --- | --- | --- |
| validate_data | 287 |  |

### `validation_tier_audit.py`

Unified validation tier readiness audit.

Source SHA256: `1f671b5f43f3200f1517928fe04814c70fe1c52cf2fb3bbbb4713a619a85f38f`

Imports: historical_eligibility_report, pandas, pathlib, prospective_evidence_policy, retrospective_research_policy, validation_tier_policy

| Function | Line | Signature |
| --- | --- | --- |
| build_validation_tier_audit | 31 | database_path=DB_PATH |

### `validation_tier_policy.py`

Independent statistical validation tier policies.

Source SHA256: `fddfc7db6113bb0d25f7012d10db8d3f0ce4aef6d2e6642918eedb9e5b172290`

Imports: dataclasses, pandas

| Function | Line | Signature |
| --- | --- | --- |
| get_validation_tier | 70 | tier_id |
| build_validation_tier_registry | 80 |  |
| require_training_authorization | 88 | tier_id |
| require_prediction_authorization | 97 | tier_id |
| require_production_authorization | 106 | tier_id |

Classes: ValidationTier

### `verify_stadium_metadata.py`

Bulk stadium geographic verification using OpenStreetMap.

Source SHA256: `374fd05bda4250b9d9e669eaa4928256d92fd46a5e0e2b7ccc8dc31b503c6826`

Imports: argparse, datetime, json, math, pandas, pathlib, urllib.parse, urllib.request, zoneinfo

| Function | Line | Signature |
| --- | --- | --- |
| distance_m | 25 | lat1, lon1, lat2, lon2 |
| validate_timezone | 48 | name |
| load_venues | 57 |  |
| build_overpass_query | 101 | venues |
| fetch_osm_stadiums | 120 | query, allow_network=False |
| build_verification_report | 143 | venues, elements |
| main | 234 |  |

### `version.py`

Source SHA256: `0d09c72ad9ef2b4e626a8409bbc8d7bdec25b76b82b41b5b61c948df2179bacf`

Imports: 


### `weather_archive.py`

Historical NFL game weather archive.

Source SHA256: `b5f60f97bc3ac94f515935e606dfd17de8d3370d10c9afa8af11cdba49f817ce`

Imports: duckdb, pandas, pathlib, stadium_registry

| Function | Line | Signature |
| --- | --- | --- |
| load_historical_games | 21 | database_path: str \| Path=DEFAULT_DB_PATH, start_season: int=2016, end_season: int=2026, weather_ready_only: bool=True |
| add_game_weather_windows | 128 | games: pd.DataFrame |
| prepare_historical_weather_games | 203 | database_path: str \| Path=DEFAULT_DB_PATH, start_season: int=2016, end_season: int=2026, weather_ready_only: bool=True |

### `weather_features.py`

Historical game-level weather feature aggregation.

Source SHA256: `1401c585828d35b0da526109b98c22ad7486ae8060c929efa6bef88b435a508a`

Imports: pandas, weather_provider

| Function | Line | Signature |
| --- | --- | --- |
| aggregate_game_weather | 8 | hourly: pd.DataFrame, window_start, window_end |

### `weather_forecast.py`

Upcoming NFL game weather selection engine.

Source SHA256: `315e8e20f51eeb0310ef7bd8bf8bc0d1b6f50c110a54a66add2b016b92849cbe`

Imports: duckdb, pandas, pathlib, stadium_registry, weather_archive, weather_forecast_provider

| Function | Line | Signature |
| --- | --- | --- |
| load_upcoming_games | 29 | database_path=DEFAULT_DB_PATH, now=None |
| determine_forecast_status | 179 | game |
| load_forecast_ready_games | 202 | database_path=DEFAULT_DB_PATH, now=None |

### `weather_forecast_eligibility.py`

Pregame weather forecast eligibility enforcement.

Source SHA256: `3333a442382e40473a7173b111349551ac8ff214ef871fd41745eef02b9b4409`

Imports: duckdb, pandas, pathlib, weather_forecast

| Function | Line | Signature |
| --- | --- | --- |
| evaluate_forecast_eligibility | 17 | database_path=DEFAULT_DB_PATH, as_of=None |
| load_latest_eligible_forecasts | 232 | database_path=DEFAULT_DB_PATH, as_of=None |

### `weather_forecast_features.py`

Game-window aggregation for upcoming NFL weather forecasts.

Source SHA256: `87b4e8ca0e68326af751f53122943fef20f28aa3a84dd74b959d78dbaa16bc3e`

Imports: pandas, weather_features

| Function | Line | Signature |
| --- | --- | --- |
| aggregate_forecast_weather | 9 | game, hourly, provenance |

### `weather_forecast_provider.py`

Open-Meteo upcoming NFL game weather forecast provider.

Source SHA256: `5c32e486443e591384244ed1c0439e88ecf4cdd231605e80321e594c4c457881`

Imports: datetime, hashlib, json, math, pandas, urllib.parse, urllib.request, weather_provider

| Function | Line | Signature |
| --- | --- | --- |
| build_forecast_url | 27 | latitude, longitude |
| parse_forecast_response | 52 | payload |
| fetch_weather_forecast | 127 | latitude, longitude, *, allow_network=False, timeout=30 |

### `weather_forecast_storage.py`

Database storage for upcoming NFL weather forecasts.

Source SHA256: `360c8a471e983e00b9178aac1f76c705443611dfb1ffe92e0e919a9908594999`

Imports: duckdb, hashlib, json, pandas, pathlib, weather_forecast_features

| Function | Line | Signature |
| --- | --- | --- |
| initialize_forecast_storage | 14 | database_path=DEFAULT_DB_PATH |
| get_forecast_storage_summary | 144 | database_path=DEFAULT_DB_PATH |
| insert_weather_forecast | 190 | game, hourly, provenance, database_path=DEFAULT_DB_PATH |

### `weather_historical_eligibility.py`

Source SHA256: `1d70d1636c50748a4f6c85d52bbcd0f9b6ace30a783ac6318f8a6155868f78a8`

Imports: datetime

| Function | Line | Signature |
| --- | --- | --- |
| parse_utc_timestamp | 27 | value |
| get_prediction_cutoff | 54 | kickoff_utc |
| get_game_weather_window | 66 | kickoff_utc |
| estimate_publication_time | 81 | model_run_time_utc, buffer_hours=GLOBAL_PUBLICATION_BUFFER_HOURS |
| select_candidate_model_run | 103 | kickoff_utc, *, buffer_hours=GLOBAL_PUBLICATION_BUFFER_HOURS, cycle_hours=GLOBAL_MODEL_CYCLE_HOURS |
| assess_historical_forecast | 188 | *, kickoff_utc, model_run_time_utc=None, publication_time_utc=None, publication_evidence_verified=False, publication_evidence_reference=None, forecast_start_utc=None, forecast_end_utc=None, data_type='unknown', metadata_verified=False, buffer_hours=GLOBAL_PUBLICATION_BUFFER_HOURS |

### `weather_historical_features.py`

Game-window aggregation for archived weather forecasts.

Source SHA256: `1377bad6d90f43ebb3525349aeb3b09fd1fca7dd091387295dfa133d3a8d66b8`

Imports: math, pandas, weather_features, weather_historical_eligibility, weather_historical_provider

| Function | Line | Signature |
| --- | --- | --- |
| calculate_grid_distance_km | 28 | requested_latitude, requested_longitude, returned_latitude, returned_longitude |
| aggregate_historical_forecast | 77 | game, forecast, *, metadata_verified=False, max_grid_distance_km=MAX_GRID_DISTANCE_KM |

### `weather_historical_provider.py`

Source SHA256: `9ae8bb046e8fbab039c7f0e79d166e2745db2e0a29f77b5cac01c42e57c0cb8f`

Imports: datetime, hashlib, json, math, urllib.parse, urllib.request, weather_historical_eligibility

| Function | Line | Signature |
| --- | --- | --- |
| utc_now | 54 |  |
| validate_coordinates | 59 | latitude, longitude |
| build_historical_forecast_request | 79 | *, latitude, longitude, model, model_run_time_utc, kickoff_utc |
| parse_provider_timestamp | 168 | value |
| parse_historical_forecast_response | 189 | raw_response, request_details |
| retrieve_historical_forecast | 399 | *, latitude, longitude, model, model_run_time_utc, kickoff_utc, allow_network=False, timeout_seconds=30 |

### `weather_historical_storage.py`

Storage for archived historical weather model runs.

Source SHA256: `129cc6017b11b3270d7be149e63584712e44ada3156d6f5a88c9327048382aea`

Imports: datetime, duckdb, hashlib, json, pandas, pathlib, weather_historical_features, weather_historical_provider

| Function | Line | Signature |
| --- | --- | --- |
| serialize_json | 43 | value |
| create_forecast_id | 53 | game, forecast |
| create_storage_tables | 79 | con |
| insert_frame | 218 | con, table, frame |
| insert_historical_forecast | 245 | game, request_details, raw_response, retrieval_provenance, *, database_path=DEFAULT_DB_PATH, metadata_verified=False, allow_write=False |
| get_historical_storage_summary | 566 | database_path=DEFAULT_DB_PATH |

### `weather_provider.py`

Historical weather provider for NFL Intelligence.

Source SHA256: `bb19a440dee6a12a8d461316074c44ee80e6726f1281fd2da127b3f51c43ee82`

Imports: datetime, json, math, pandas, urllib.parse, urllib.request

| Function | Line | Signature |
| --- | --- | --- |
| build_archive_url | 50 | latitude: float, longitude: float, start_date: str, end_date: str |
| parse_archive_response | 89 | payload: dict |
| fetch_historical_weather | 167 | latitude: float, longitude: float, start_date: str, end_date: str, *, allow_network: bool=False, timeout: int=30 |

### `weather_storage.py`

Persistent historical weather storage.

Source SHA256: `35fa5c5a648053cdc7a1d5f5e299095bf397f82d15c2d2e909e5368e5f6612d6`

Imports: duckdb, hashlib, json, pandas, pathlib, weather_features, weather_provider

| Function | Line | Signature |
| --- | --- | --- |
| initialize_weather_storage | 20 | database_path: str \| Path=DEFAULT_DB_PATH |
| get_weather_storage_summary | 129 | database_path: str \| Path=DEFAULT_DB_PATH |
| insert_weather_archive | 158 | game, hourly: pd.DataFrame, provenance: dict, database_path: str \| Path=DEFAULT_DB_PATH |

## Authorization boundary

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

