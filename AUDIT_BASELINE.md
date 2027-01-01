# Read-Only Repository Baseline Audit

Scope: root Python files and imports, requested CSV artifacts, and root Git status. No database commands were run. No `phase*_report.json` or `*_audit_report.json` files were read. Import reachability and purpose evidence below are based on `rg` (ripgrep) output for static imports and top-level definitions/comments; runtime/dynamic behavior is not inferred.

## 1. Root Python inventory and `app.py` reachability

Root `.py` files found: **318**. Grep-visible direct imports from `app.py`: **25**; transitive imports: **37**; not reached by this static import graph: **255**.

Each purpose entry is limited to grep-visible top-level function/class names or a top-level comment. `UNKNOWN` means grep did not provide enough such evidence.

| Root file | What grep indicates | `app.py` reachability |
|---|---|---|
| `acquire_play_participation.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | not at all |
| `acquire_player_injuries.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | not at all |
| `acquire_player_participation.py` | Appears to provide: `save_dataset` | not at all |
| `acquire_player_roles.py` | Appears to provide: `Verify loaders before downloading.`, `inspect_dataset` | not at all |
| `advanced_stats.py` | Appears to provide: `get_advanced_statistics`, `get_yards_allowed` | direct |
| `app.py` | Appears to provide: `display_missing_values`, `display_metric_value`, `get_local_ingestion_timestamp`, `_remember_selected_game` | transitive |
| `bootstrap.py` | Appears to provide: `database_ready`, `bootstrap_database` | not at all |
| `central_category_catalog.py` | Appears to provide: `build_central_category_catalog`, `summarize_category_catalog` | not at all |
| `central_dataset_safety.py` | Appears to provide: `validate_research_dataset`, `request_training_dataset` | not at all |
| `central_defensive_features.py` | Appears to provide: `select_defensive_features`, `category_suffix`, `load_defensive_block`, `expand_category_block` | not at all |
| `central_environment_features.py` | Appears to provide: `select_environment_features`, `load_environment_block`, `build_environment_feature_matrix` | not at all |
| `central_feature_dashboard.py` | Appears to provide: `query`, `show_table`, `overview`, `feature_explorer` | not at all |
| `central_feature_quality.py` | Appears to provide: `classify_coverage`, `profile_feature`, `feature_digest`, `find_exact_duplicates` | not at all |
| `central_feature_registry.py` | Appears to provide: `query`, `load_physical_schema`, `make_record`, `load_player_registry` | not at all |
| `central_feature_writer.py` | Appears to provide: `utc_now`, `file_sha256`, `verify_backup`, `inspect_existing_tables` | not at all |
| `central_matchup_spine.py` | Appears to provide: `load_player_context`, `load_player_availability`, `load_team_context`, `load_defense_context` | not at all |
| `central_player_features.py` | Appears to provide: `quote`, `select_player_features`, `select_spine`, `load_feature_block` | not at all |
| `central_player_outcomes.py` | Appears to provide: `get_position_outcomes`, `load_historical_outcomes`, `summarize_outcome_coverage` | not at all |
| `central_position_dataset.py` | Appears to provide: `key_set`, `validate_block_alignment`, `build_position_dataset`, `validate_position_dataset` | not at all |
| `central_quality_audit.py` | Appears to provide: `build_position_quality_audit` | not at all |
| `central_source_fingerprint.py` | Appears to provide: `quote`, `digest_json`, `fingerprint_code`, `fingerprint_table` | not at all |
| `central_temporal_validation.py` | Appears to provide: `parse_utc`, `explicitly_true`, `is_forbidden_source`, `assess_source_observation` | not at all |
| `central_weather_features.py` | Appears to provide: `load_weather_source_catalog`, `load_weather_research_records`, `build_player_weather_context` | not at all |
| `charts.py` | Appears to provide: `team_bar_chart`, `player_line_chart`, `team_scatter_chart` | direct |
| `clean_historical.py` | Appears to provide: `clean_historical` | not at all |
| `dashboard_research_cache.py` | Appears to provide: `database_cache_token`, `_cached_directory`, `_cached_profile`, `_cached_game_logs` | not at all |
| `dashboard_shared_components.py` | Appears to provide: `render_research_notice`, `render_source_scope_notice`, `render_cache_controls`, `render_integrated_research_summary` | not at all |
| `data_freshness.py` | Appears to provide: `utc_now`, `parse_provider_timestamp`, `fetch_nflverse_workflow_status`, `fetch_provider_update_timestamp` | direct |
| `data_loader.py` | Appears to provide: `load_teams`, `load_schedule`, `load_seasons`, `load_completed_games` | direct |
| `data_quality.py` | Appears to provide: `clean_player_statistics` | not at all |
| `database.py` | Appears to provide: `get_connection`, `get_read_connection`, `initialize_database`, `save_dataset_availability` | direct |
| `dataset_registry.py` | Appears to provide: `build_advanced_metric_availability`, `_weather_dataset_details`, `_local_dataset_details`, `_classify_availability` | transitive |
| `dataset_temporal_validation.py` | Appears to provide: `DatasetValidationResult`, `validate_dataset_manifest` | not at all |
| `defense_efficiency.py` | Appears to provide: `add_flags`, `summarize_plays`, `summarize_metric`, `attach_metric` | not at all |
| `defense_game_context.py` | Appears to provide: `load_defensive_game_context`, `align_position_defense` | not at all |
| `defense_historical_trends.py` | Appears to provide: `select_metrics`, `grouped_window`, `calculate_defensive_history`, `build_defensive_historical_trends` | not at all |
| `defense_historical_trends_backup.py` | Appears to provide: `select_metrics`, `calculate_defensive_history`, `build_defensive_historical_trends` | not at all |
| `defense_opponent_adjustment.py` | Appears to provide: `calculate_opponent_adjustments`, `build_opponent_adjusted_defense` | not at all |
| `defense_play_source.py` | Appears to provide: `load_defensive_plays` | not at all |
| `defense_position.py` | Appears to provide: `safe_ratio`, `calculate_position_defense`, `build_position_defense` | not at all |
| `defense_stats.py` | Appears to provide: `get_defensive_statistics` | direct |
| `defensive_feature_dataset.py` | Appears to provide: `build_defensive_datasets`, `build_defensive_registry`, `get_approved_defensive_features`, `validate_defensive_datasets` | not at all |
| `defensive_feature_storage.py` | Appears to provide: `file_sha256`, `build_defensive_fingerprint`, `prepare_defensive_storage` | not at all |
| `defensive_feature_writer.py` | Appears to provide: `utc_now`, `sha256_file`, `verify_backup`, `table_keys` | not at all |
| `defensive_matchup_dashboard.py` | Appears to provide: `query`, `load_defensive_table`, `format_name`, `select_categories` | transitive |
| `diagnose_headshots.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | not at all |
| `diagnose_players.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | not at all |
| `dual_validation_tiers.py` | Appears to provide: `normalize_validation_tier`, `classify_feature_approval` | not at all |
| `efficiency_dashboard.py` | Appears to provide: `_format_timestamp`, `_display_value`, `_display_table`, `_render_definitions` | direct |
| `efficiency_provider.py` | Appears to provide: `get_schedule_sync_version`, `get_completed_games`, `get_completed_game_ids`, `prepare_historical_plays` | transitive |
| `efficiency_stats.py` | Appears to provide: `_resolve_plays`, `_limit_to_week`, `_stat_expressions`, `_aggregate_statistics` | direct |
| `forecast_dashboard.py` | Appears to provide: `load_forecast_data`, `_select_available`, `_payload_for`, `_timestamp` | direct |
| `game_center.py` | Appears to provide: `get_game_weeks`, `get_weekly_games`, `get_game_team_stats`, `get_game_player_stats` | direct |
| `game_environment_dashboard.py` | Appears to provide: `query`, `pretty`, `load_context`, `load_family` | transitive |
| `game_environment_external.py` | Appears to provide: `query`, `add_flags`, `load_schedule_environment`, `load_weather_environment` | not at all |
| `game_environment_history.py` | Appears to provide: `add_flags`, `select_metrics`, `grouped_window`, `calculate_environment_history` | not at all |
| `game_environment_metrics.py` | Appears to provide: `safe_ratio`, `summarize_plays`, `attach_mean`, `attach_count` | not at all |
| `game_environment_source.py` | Appears to provide: `load_environment_context`, `load_full_game_plays`, `prepare_environment_plays`, `load_environment_plays` | transitive |
| `game_environment_storage.py` | Appears to provide: `file_sha256`, `hash_dependency_table`, `build_environment_fingerprint`, `validate_environment_datasets` | transitive |
| `game_environment_writer.py` | Appears to provide: `utc_now`, `quote`, `verify_backup`, `table_keys` | not at all |
| `historical_completion_evidence.py` | Appears to provide: `parse_aware_utc`, `derive_completion_timestamp`, `assess_completion_evidence`, `assess_completion_before_cutoff` | not at all |
| `historical_eligibility_report.py` | Appears to provide: `load_eligibility_inputs`, `build_historical_eligibility_report`, `summarize_historical_eligibility`, `build_eligibility_blockers` | not at all |
| `historical_evidence_audit.py` | Appears to provide: `is_timestamp_field`, `classify_timestamp_field`, `quote`, `build_timestamp_inventory` | not at all |
| `historical_evidence_registry.py` | Appears to provide: `EvidenceSource`, `build_evidence_registry`, `get_evidence_source`, `get_verified_evidence_sources` | not at all |
| `historical_feature_dependencies.py` | Appears to provide: `get_candidate_dependencies`, `assess_feature_dependencies`, `build_feature_dependency_catalog` | not at all |
| `historical_game_center.py` | Appears to provide: `get_completed_game`, `get_completed_game_plays`, `get_quarter_scores`, `get_scoring_drives` | direct |
| `historical_observation_lineage.py` | Appears to provide: `build_candidate_lineage`, `summarize_candidate_lineage` | not at all |
| `historical_player_data.py` | Appears to provide: `load_historical_rosters`, `load_historical_snap_counts`, `get_player_snap_counts`, `load_historical_participation` | direct |
| `historical_player_population.py` | Appears to provide: `build_historical_player_population`, `summarize_historical_population` | not at all |
| `historical_population_validation.py` | Appears to provide: `validate_population_structure`, `build_population_validation_report`, `require_verified_population` | not at all |
| `historical_publication_evidence.py` | Appears to provide: `assess_publication_evidence`, `assess_publication_chronology`, `require_verified_publication` | not at all |
| `historical_research_inference.py` | Appears to provide: `HistoricalInferenceError`, `find_latest_directory`, `infer_historical_research` | not at all |
| `historical_source_policy.py` | Appears to provide: `assess_source_policy`, `assess_source_dependencies`, `build_source_policy_catalog`, `get_approved_source_policies` | not at all |
| `individual_player_availability.py` | Appears to provide: `load_availability_family`, `load_roster_availability_history`, `summarize_availability`, `summarize_family_coverage` | not at all |
| `individual_player_comparisons.py` | Appears to provide: `select_comparison_window`, `load_comparison_records`, `summarize_player_comparison`, `build_comparison_distribution` | not at all |
| `individual_player_config.py` | Appears to provide: `get_position_metrics`, `get_individual_analysis_policy`, `validate_season`, `validate_position` | not at all |
| `individual_player_consistency.py` | Appears to provide: `get_valid_values`, `summarize_consistency`, `build_historical_histogram`, `build_rolling_variability` | not at all |
| `individual_player_dashboard.py` | Appears to provide: `render_individual_player_analysis` | not at all |
| `individual_player_directory.py` | Appears to provide: `load_player_directory`, `select_directory_player`, `load_player_career_profile` | not at all |
| `individual_player_environment.py` | Appears to provide: `numeric_values`, `categorize_environment`, `load_individual_environment`, `summarize_environment` | not at all |
| `individual_player_opponents.py` | Appears to provide: `summarize_opponent_performance`, `load_opponent_defensive_context`, `render_individual_opponents` | not at all |
| `individual_player_performance.py` | Appears to provide: `load_individual_game_logs`, `summarize_individual_performance`, `summarize_season_performance`, `build_rolling_performance` | not at all |
| `individual_player_provenance.py` | Appears to provide: `load_individual_source_catalog`, `build_selected_metric_coverage`, `render_individual_provenance` | not at all |
| `individual_player_usage.py` | Appears to provide: `load_usage_family`, `load_individual_usage`, `summarize_usage_family`, `render_individual_usage` | not at all |
| `matchup_breakdown.py` | Appears to provide: `_number`, `_sum_value`, `_safe_share`, `_display` | direct |
| `matchup_calculations.py` | Appears to provide: `_finite_number`, `_sum_column`, `_ratio`, `_passer_rating` | transitive |
| `matchup_data.py` | Appears to provide: `MatchupSnapshot`, `MatchupDataProvider`, `_utc_timestamp`, `_cache_token` | transitive |
| `ngs_stats.py` | Appears to provide: `_schedule_team_weeks`, `prepare_2026_ngs_stats`, `_load_completed_schedule`, `_load_2026_ngs_stats_cached` | direct |
| `pbp_supplement_archive.py` | Appears to provide: `SupplementSchemaError`, `MemoryCeilingError`, `memory_used_percent`, `check_memory` | not at all |
| `pbp_supplement_rearchive.py` | Appears to provide: `RearchiveConfig`, `load_config`, `physical_memory_percent`, `RearchivePaused` | not at all |
| `phase12_readiness_report.py` | Appears to provide: `build_phase12_milestone_registry`, `build_operational_blocker_registry`, `build_phase13_handoff`, `build_phase12_readiness_report` | not at all |
| `phase13_readiness_report.py` | Appears to provide: `build_phase13_milestone_registry`, `build_phase14_handoff`, `build_phase13_readiness_report`, `require_phase14_execution` | not at all |
| `phase16_documentation_sources.py` | Appears to provide: `sha`, `load` | not at all |
| `phase16_generate_final_documentation.py` | Appears to provide: `sha`, `load`, `table`, `section` | not at all |
| `phase17_central_rebuild.py` | Appears to provide: `sha`, `q`, `deny`, `guarded_connect` | not at all |
| `phase17_database_activation.py` | Appears to provide: `sha`, `utc_now`, `verify_no_wal`, `write_json_atomic` | not at all |
| `phase17_defense_environment_rebuild.py` | Appears to provide: `sha`, `q`, `deny`, `guarded_connect` | not at all |
| `phase17_defense_storage.py` | Appears to provide: `sha`, `q`, `deny`, `guarded_connect` | not at all |
| `phase17_environment_rebuild.py` | Appears to provide: `sha`, `q`, `deny`, `guarded_connect` | not at all |
| `phase17_expanded_datasets.py` | Appears to provide: `sha`, `deny`, `guarded_connect`, `export` | not at all |
| `phase17_feature_temporal_audit.py` | Appears to provide: `sha` | not at all |
| `phase17_final_candidate_acceptance.py` | Appears to provide: `load`, `sha` | not at all |
| `phase17_independent_reconstruction.py` | Appears to provide: `sha` | not at all |
| `phase17_independent_reconstruction_corrected.py` | Appears to provide: `sha` | not at all |
| `phase17_manifest_reconciliation.py` | Appears to provide: `sha`, `q`, `utc`, `encode` | not at all |
| `phase17_participation_rebuild.py` | Appears to provide: `sha`, `q`, `deny`, `guarded_connect` | not at all |
| `phase17_participation_reconciled.py` | Appears to provide: `sha`, `q`, `deny`, `guarded_connect` | not at all |
| `phase18_feature_eligibility_review.py` | Appears to provide: `sha`, `load` | not at all |
| `phase18_retrospective_model_development.py` | Appears to provide: `sha`, `load`, `save_json`, `deny_network` | not at all |
| `phase19_reserved_evaluation.py` | Appears to provide: `sha`, `load`, `save_json`, `deny_network` | not at all |
| `phase19b_calculation_contracts.py` | Appears to provide: `sha`, `load`, `deny_network` | not at all |
| `phase19b_consolidated_feature_recovery.py` | Appears to provide: `sha`, `load`, `deny_network`, `verify_integrity` | not at all |
| `phase19b_consolidated_feature_recovery_corrected.py` | Appears to provide: `sha`, `load`, `deny_network`, `verify_integrity` | not at all |
| `phase19b_defense_environment_reconstruction.py` | Appears to provide: `sha`, `load`, `deny_network`, `parse_feature` | not at all |
| `phase19b_expanded_feature_screening.py` | Appears to provide: `sha`, `load`, `save_json`, `deny_network` | not at all |
| `phase19b_expanded_feature_screening_corrected.py` | Appears to provide: `sha`, `load`, `save_json`, `deny_network` | not at all |
| `phase19b_expanded_feature_screening_v3.py` | Appears to provide: `sha`, `load`, `save_json`, `deny_network` | not at all |
| `phase19b_lineage_preparation.py` | Appears to provide: `sha`, `load`, `deny_network`, `true` | not at all |
| `phase19b_participation_reconstruction.py` | Appears to provide: `sha`, `load`, `deny_network`, `verify_integrity` | not at all |
| `phase19b_participation_reconstruction_corrected.py` | Appears to provide: `sha`, `load`, `deny_network`, `verify_integrity` | not at all |
| `phase19b_weighted_feature_reconstruction.py` | Appears to provide: `sha`, `load`, `deny_network`, `parse_feature` | not at all |
| `phase20_player_participation_usage_audit.py` | Appears to provide: `sha256`, `deny_network`, `table_exists` | not at all |
| `phase21_defensive_matchup_intelligence_audit.py` | Appears to provide: `sha256`, `deny_network` | not at all |
| `phase22_game_environment_intelligence_audit.py` | Appears to provide: `sha256`, `deny_network` | not at all |
| `phase23_centralized_feature_integration_audit.py` | Appears to provide: `sha256`, `deny_network` | not at all |
| `phase24_strict_temporal_validation_audit.py` | Appears to provide: `sha256`, `deny_network` | not at all |
| `phase24a_strict_temporal_root_cause.py` | Appears to provide: `sha256`, `deny_network`, `infer_formula`, `classify` | not at all |
| `phase24b_independent_temporal_validation.py` | Appears to provide: `sha256`, `deny_network` | not at all |
| `phase24d_staging_validation.py` | Appears to provide: `sha256`, `deny_network` | not at all |
| `phase24e_acquire_historical_evidence.py` | Appears to provide: `utc_now`, `sha256`, `get_json`, `download` | not at all |
| `phase24e_master_status.py` | Appears to provide: `sha256` | not at all |
| `phase24h25_chronological_research_models.py` | Appears to provide: `deny_network`, `sha256` | not at all |
| `phase25b_independent_model_audit.py` | Appears to provide: `deny_network`, `sha256` | not at all |
| `phase25c_feature_expansion_audit.py` | Appears to provide: `deny_network` | not at all |
| `phase25d_feature_set_comparison.py` | Appears to provide: `deny_network`, `find_dataset` | not at all |
| `phase25d_feature_usage_report.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | not at all |
| `phase25e_complete_wr_rushing_models.py` | Appears to provide: `deny_network`, `sha256` | not at all |
| `phase26_28_uncertainty_calibration.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | not at all |
| `phase27_walkforward_evaluation.py` | Appears to provide: `deny_network` | not at all |
| `phase27b_record_level_walkforward.py` | Appears to provide: `deny_network` | not at all |
| `phase28b_formal_calibration.py` | Appears to provide: `deny_network` | not at all |
| `phase28c_calibration_diagnosis.py` | Appears to provide: `deny_network`, `diagnose` | not at all |
| `phase32_independent_model_accuracy.py` | Appears to provide: `deny_network`, `sha256`, `latest_directory` | not at all |
| `phase35_36_current_source_infrastructure.py` | Appears to provide: `deny_network` | not at all |
| `phase41_45_authorization_audit.py` | Appears to provide: `deny_network`, `sha256`, `latest_directory`, `find_line` | not at all |
| `phase41_source_verification.py` | Appears to provide: `deny_network`, `sha256` | not at all |
| `phase42_authoritative_calibration_report.py` | Appears to provide: `deny_network`, `latest_directory` | not at all |
| `phase43_genuine_snapshot_inventory.py` | Appears to provide: `deny_network`, `sha256` | not at all |
| `phase45_authorization_release.py` | Appears to provide: `deny_network`, `sha256` | not at all |
| `player_advanced_context.py` | Appears to provide: `build_teammate_context`, `build_opportunity_context`, `build_offensive_line_context`, `build_advanced_player_context` | not at all |
| `player_availability.py` | Appears to provide: `load_completed_team_games`, `build_roster_game_universe`, `attach_participation`, `attach_injury_context` | not at all |
| `player_baseline_config.py` | Appears to provide: `BaselineDefinition`, `build_baseline_registry`, `get_baseline_definition`, `export_baseline_registry` | not at all |
| `player_baseline_engine.py` | Appears to provide: `build_baseline_target_registry`, `calculate_synthetic_baseline`, `request_historical_baseline_execution`, `request_baseline_prediction` | not at all |
| `player_baseline_statistics.py` | Appears to provide: `normalize_observations`, `validate_minimum`, `historical_mean`, `rolling_mean` | not at all |
| `player_chronological_model_status.py` | Appears to provide: `load_latest_chronological_models`, `load_latest_record_level_summary`, `load_latest_calibration_results`, `render_chronological_model_status` | not at all |
| `player_dashboard_config.py` | Appears to provide: `get_position_targets`, `get_dashboard_authorization`, `require_real_dashboard_output` | not at all |
| `player_dashboard_defense.py` | Appears to provide: `load_defensive_matchup`, `render_defensive_matchup` | not at all |
| `player_dashboard_distributions.py` | Appears to provide: `build_distribution_display`, `render_distribution_section` | not at all |
| `player_dashboard_environment.py` | Appears to provide: `load_environment_research`, `render_game_environment` | not at all |
| `player_dashboard_games.py` | Appears to provide: `load_dashboard_games`, `get_available_weeks`, `select_week_games`, `select_dashboard_game` | not at all |
| `player_dashboard_outputs.py` | Appears to provide: `build_output_availability`, `build_synthetic_display_fixture`, `render_statistical_overview`, `render_synthetic_output_fixture` | not at all |
| `player_dashboard_participation.py` | Appears to provide: `load_participation_research`, `render_participation_research` | not at all |
| `player_dashboard_performance.py` | Appears to provide: `load_player_performance_history`, `summarize_player_performance`, `summarize_player_opportunities`, `render_player_performance` | not at all |
| `player_dashboard_players.py` | Appears to provide: `load_dashboard_players`, `select_dashboard_player` | not at all |
| `player_dashboard_provenance.py` | Appears to provide: `load_dashboard_provenance`, `load_selected_context`, `build_dashboard_readiness` | not at all |
| `player_dashboard_quality.py` | Appears to provide: `render_dashboard_provenance` | not at all |
| `player_dashboard_research.py` | Appears to provide: `get_matchup_teams`, `unavailable_result`, `load_research_reference`, `build_metric_table` | not at all |
| `player_dataset_config.py` | Appears to provide: `SeasonPartition`, `get_position_targets`, `validate_partitions`, `get_season_partition` | not at all |
| `player_dataset_fingerprint.py` | Appears to provide: `hash_json`, `fingerprint_frame`, `fingerprint_dataset_code`, `build_dataset_fingerprint` | not at all |
| `player_dataset_partitions.py` | Appears to provide: `ChronologicalFold`, `build_expanding_window_folds`, `validate_fold`, `validate_partition_context` | not at all |
| `player_dataset_pipeline.py` | Appears to provide: `build_research_pipeline`, `request_training_pipeline` | not at all |
| `player_dataset_preprocessing.py` | Appears to provide: `validate_feature_block`, `normalize_numeric_feature`, `classify_feature_coverage`, `profile_feature` | not at all |
| `player_estimator_factory.py` | Appears to provide: `construct_unfitted_estimator`, `inspect_estimator_configuration`, `request_estimator_training`, `request_estimator_prediction` | not at all |
| `player_estimator_registry.py` | Appears to provide: `EstimatorDefinition`, `build_estimator_registry`, `get_estimator_definition`, `package_available` | not at all |
| `player_feature_availability.py` | Appears to provide: `get_player_feature_cutoff`, `validate_timestamp`, `assess_player_feature_availability` | not at all |
| `player_feature_base.py` | Appears to provide: `build_player_feature_base` | transitive |
| `player_feature_dataset.py` | Appears to provide: `partition_player_dataset`, `build_partitioned_player_dataset` | transitive |
| `player_feature_eligibility.py` | Appears to provide: `is_verified`, `classify_feature`, `build_feature_eligibility_catalog`, `summarize_eligibility` | not at all |
| `player_feature_reader.py` | Appears to provide: `quote_identifier`, `load_feature_catalog`, `load_player_features` | transitive |
| `player_feature_registry.py` | Appears to provide: `build_candidate_allowlist`, `build_feature_registry`, `get_candidate_feature_columns`, `get_approved_pregame_columns` | transitive |
| `player_feature_selection.py` | Appears to provide: `build_feature_selection`, `summarize_feature_selection`, `get_training_feature_selection` | not at all |
| `player_feature_source_manifest.py` | Appears to provide: `create_source_manifest`, `validate_fingerprint`, `record_source_fingerprint`, `get_latest_build_fingerprint` | not at all |
| `player_feature_storage.py` | Appears to provide: `quote_identifier`, `table_exists`, `prepare_storage_frames`, `create_manifest_table` | not at all |
| `player_feature_storage_config.py` | Appears to provide: `build_storage_column_map`, `get_storage_table_names`, `get_feature_storage_table`, `build_storage_plan` | transitive |
| `player_game_completion.py` | Appears to provide: `discover_completion_fields`, `build_game_completion_inventory`, `summarize_game_completion`, `get_verified_completion_records` | not at all |
| `player_historical_dataset.py` | Appears to provide: `validate_identity`, `identity_set`, `validate_alignment`, `build_historical_dataset` | not at all |
| `player_identity.py` | Appears to provide: `normalize_position`, `load_player_game_identities`, `load_player_directory`, `load_player_game_history` | transitive |
| `player_injuries.py` | Appears to provide: `clean_text`, `load_injury_reports`, `resolve_weekly_reports`, `calculate_report_history` | not at all |
| `player_model_comparison.py` | Appears to provide: `compare_synthetic_methods`, `request_historical_comparison` | not at all |
| `player_model_config.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | not at all |
| `player_model_guard.py` | Appears to provide: `ModelAuthorizationError`, `assess_feature_request`, `assess_model_request`, `require_training_authorization` | not at all |
| `player_model_lifecycle.py` | Appears to provide: `build_unified_model_registry`, `build_model_readiness_report`, `request_lifecycle_promotion` | not at all |
| `player_model_metrics.py` | Appears to provide: `as_vector`, `paired_values`, `evaluate_point_metrics`, `pinball_loss` | not at all |
| `player_model_registry.py` | Appears to provide: `ModelDefinition`, `build_model_registry`, `get_model_definition`, `export_model_registry` | not at all |
| `player_observation_lineage.py` | Appears to provide: `ObservationLineage`, `parse_utc`, `build_lineage_id`, `assess_observation` | not at all |
| `player_opportunity.py` | Appears to provide: `load_team_opportunity_totals`, `calculate_opportunity_shares`, `build_player_opportunity` | transitive |
| `player_participation.py` | Appears to provide: `load_snap_counts`, `calculate_participation_features`, `build_player_participation`, `align_player_participation` | not at all |
| `player_participation_dashboard.py` | Appears to provide: `query`, `load_player_directory`, `load_player_records`, `show_metric_history` | transitive |
| `player_participation_dataset.py` | Appears to provide: `select_family`, `build_consolidated_participation` | not at all |
| `player_participation_fingerprint.py` | Appears to provide: `sha256_file`, `hash_payload`, `describe_file`, `build_shared_fingerprint` | not at all |
| `player_participation_history.py` | Appears to provide: `load_game_chronology`, `calculate_lagged_participation`, `build_lagged_participation` | not at all |
| `player_participation_registry.py` | Appears to provide: `classify_feature`, `build_participation_registry`, `get_approved_participation_features` | not at all |
| `player_participation_storage.py` | Appears to provide: `prepare_participation_storage` | not at all |
| `player_participation_writer.py` | Appears to provide: `quote_identifier`, `get_table_keys`, `table_names`, `capture_fingerprints` | not at all |
| `player_play_participation.py` | Appears to provide: `safe_divide`, `load_aligned_plays`, `calculate_team_coverage`, `calculate_player_participation` | not at all |
| `player_population_bias.py` | Appears to provide: `validate_population_keys`, `load_historical_population`, `load_participation_population`, `build_population_assessment` | not at all |
| `player_position_model_engine.py` | Appears to provide: `build_model_method_catalog`, `build_position_model_plan`, `summarize_model_catalog`, `request_position_model_training` | not at all |
| `player_position_profiles.py` | Appears to provide: `PositionModelProfile`, `build_position_profiles`, `get_position_profile`, `export_position_profiles` | not at all |
| `player_prediction_dashboard.py` | Appears to provide: `render_player_prediction_dashboard` | not at all |
| `player_prediction_evaluation_records.py` | Appears to provide: `build_synthetic_evaluation`, `SyntheticEvaluationStore`, `require_real_evaluation_execution` | not at all |
| `player_prediction_identity.py` | Appears to provide: `stable_identifier`, `require_text`, `build_logical_record_id`, `build_versioned_record_id` | not at all |
| `player_prediction_integrity.py` | Appears to provide: `require_synthetic_store`, `audit_storage_integrity`, `require_storage_integrity`, `require_production_storage` | not at all |
| `player_prediction_metadata.py` | Appears to provide: `build_synthetic_model_metadata`, `build_synthetic_run_metadata`, `validate_metadata_alignment` | not at all |
| `player_prediction_outcomes.py` | Appears to provide: `build_outcome_id`, `build_synthetic_outcome`, `validate_outcome_history`, `require_real_outcome_storage` | not at all |
| `player_prediction_provenance.py` | Appears to provide: `require_synthetic_identifier`, `build_feature_provenance`, `build_evidence_links`, `summarize_provenance` | not at all |
| `player_prediction_reconciliation.py` | Appears to provide: `assess_outcome_reconciliation`, `SyntheticOutcomeStore` | not at all |
| `player_prediction_records.py` | Appears to provide: `finite_number`, `validate_distribution`, `build_synthetic_output_record` | not at all |
| `player_prediction_schema.py` | Appears to provide: `get_schema_definitions`, `create_synthetic_database` | not at all |
| `player_prediction_storage_config.py` | Appears to provide: `get_storage_policy`, `require_permanent_storage`, `require_real_output_storage` | not at all |
| `player_prediction_store.py` | Appears to provide: `normalize_row`, `SyntheticPredictionStore`, `require_real_storage_execution` | not at all |
| `player_probability_calibration.py` | Appears to provide: `validate_calibration_inputs`, `build_reliability_table`, `evaluate_synthetic_calibration`, `request_nfl_calibration` | not at all |
| `player_probability_config.py` | Appears to provide: `ProbabilityConfig`, `export_probability_config` | not at all |
| `player_probability_distributions.py` | Appears to provide: `validate_observations`, `validate_value`, `empirical_cdf`, `empirical_quantile` | not at all |
| `player_probability_engine.py` | Appears to provide: `summarize_synthetic_distribution`, `inspect_synthetic_cdf`, `request_nfl_probability_execution` | not at all |
| `player_probability_uncertainty.py` | Appears to provide: `wilson_interval` | not at all |
| `player_publication_evidence.py` | Appears to provide: `classify_timestamp_field`, `discover_publication_fields`, `build_source_publication_inventory`, `summarize_publication_inventory` | not at all |
| `player_role_features.py` | Appears to provide: `load_role_game_context`, `align_weekly_rosters`, `align_depth_assignments`, `summarize_depth_assignments` | not at all |
| `player_role_trends.py` | Appears to provide: `calculate_role_trends`, `build_player_role_trends` | transitive |
| `player_roles.py` | Appears to provide: `clean_text`, `normalize_position`, `load_depth_charts`, `load_weekly_rosters` | not at all |
| `player_rolling_features.py` | Appears to provide: `get_rolling_metrics`, `calculate_rolling_features`, `build_player_rolling_features` | transitive |
| `player_route_analysis.py` | Appears to provide: `build_season_route_analysis`, `build_player_route_analysis` | not at all |
| `player_season_features.py` | Appears to provide: `calculate_season_features`, `build_player_season_features` | transitive |
| `player_simulation_config.py` | Appears to provide: `SimulationConfig`, `export_simulation_config` | not at all |
| `player_simulation_correlation.py` | Appears to provide: `validate_correlation_matrix`, `sample_synthetic_correlated_normal`, `summarize_sample_correlation` | not at all |
| `player_simulation_distributions.py` | Appears to provide: `finite_number`, `sample_synthetic_distribution`, `request_nfl_distribution_sampling` | not at all |
| `player_simulation_engine.py` | Appears to provide: `fingerprint_samples`, `run_synthetic_simulation`, `request_nfl_simulation`, `request_simulation_prediction` | not at all |
| `player_simulation_uncertainty.py` | Appears to provide: `validate_samples`, `summarize_simulation`, `build_convergence_report` | not at all |
| `player_situational_usage.py` | Appears to provide: `prepare_plays`, `aggregate_events`, `build_season_situational_usage`, `build_player_situational_usage` | transitive |
| `player_source_fingerprint.py` | Appears to provide: `canonical_json`, `sha256_json`, `quote_identifier`, `get_feature_code_fingerprint` | transitive |
| `player_stats.py` | Appears to provide: `get_positions`, `get_players`, `get_player_game_logs`, `get_player_season_stats` | direct |
| `player_target_relevance.py` | Appears to provide: `identify_feature_groups`, `build_target_relevance_catalog` | not at all |
| `player_temporal_policy.py` | Appears to provide: `classify_evidence`, `get_temporal_policy`, `get_approved_features` | not at all |
| `player_usage.py` | Appears to provide: `safe_divide`, `load_player_usage_source`, `calculate_player_usage`, `build_player_game_usage` | transitive |
| `player_usage_dashboard.py` | Appears to provide: `format_metric`, `display_value`, `display_table`, `load_player_directory` | transitive |
| `player_validation_experiments.py` | Appears to provide: `build_experiment_registry`, `summarize_experiments` | not at all |
| `player_validation_protocol.py` | Appears to provide: `build_validation_protocol`, `require_validation_execution` | not at all |
| `player_variability.py` | Appears to provide: `calculate_variability_features`, `build_player_variability` | transitive |
| `player_weather_controls.py` | Appears to provide: `classify_controlled_reliability`, `prepare_controlled_sample`, `calculate_clustered_difference`, `summarize_controlled_weather` | transitive |
| `player_weather_dashboard.py` | Appears to provide: `metric_label`, `load_dashboard_weather`, `display_table`, `select_weather_dimension` | transitive |
| `player_weather_features.py` | Appears to provide: `load_game_weather_features`, `load_player_weather_features`, `build_weather_feature_catalog`, `get_approved_weather_features` | not at all |
| `player_weather_sensitivity.py` | Appears to provide: `classify_weather`, `load_player_weather_dataset`, `summarize_weather_conditions`, `classify_sample_size` | transitive |
| `player_weather_usage.py` | Appears to provide: `Numerator, denominator, scaling factor.`, `load_player_weather_usage`, `summarize_metric`, `get_sample_label` | transitive |
| `prediction_backtest.py` | Appears to provide: `EloConfig`, `BacktestResult`, `_validate_games`, `calibration_table` | not at all |
| `prediction_features.py` | Appears to provide: `_feature_play_base_sql`, `_garbage_time_keep_sql`, `TeamFeatureConfig`, `PbpDiagnostics` | transitive |
| `prediction_forecast.py` | Appears to provide: `NoUpcomingGamesError`, `ForecastBatch`, `_utc_datetime`, `_home_field` | not at all |
| `prediction_market.py` | Appears to provide: `_price`, `_timestamp`, `midpoint`, `no_vig_home_probability` | not at all |
| `prediction_pbp_archive.py` | Appears to provide: `RequiredPbpSchemaError`, `PbpDownload`, `PbpArchiveResult`, `PbpSeasonRunResult` | transitive |
| `prediction_pipeline.py` | Appears to provide: `SnapshotResult`, `ForecastingDisabledError`, `_utc_datetime`, `parse_kickoff_utc` | transitive |
| `prospective_collection_audit.py` | Appears to provide: `audit_snapshot_store`, `build_collection_readiness_report` | not at all |
| `prospective_evidence_policy.py` | Appears to provide: `calculate_content_sha256`, `assess_prospective_snapshot`, `require_prospective_acquisition`, `require_prospective_storage` | not at all |
| `prospective_snapshot.py` | Appears to provide: `canonical_json`, `calculate_manifest_sha256`, `build_synthetic_snapshot`, `verify_snapshot_package` | not at all |
| `prospective_snapshot_storage.py` | Appears to provide: `SyntheticSnapshotStore`, `require_permanent_snapshot_storage` | not at all |
| `prospective_source_registry.py` | Appears to provide: `build_prospective_source_registry`, `get_prospective_source`, `require_source_acquisition` | not at all |
| `quality_dashboard.py` | Appears to provide: `load_validation_report`, `_render_data_sources`, `_render_availability`, `_render_freshness` | direct |
| `research_matchup.py` | Appears to provide: `team_profile`, `zone_table`, `player_game_values`, `hit_rate` | transitive |
| `research_metrics.py` | Appears to provide: `MetricUnavailable`, `add_rank`, `_ratio`, `_dropbacks` | transitive |
| `research_monitoring.py` | Appears to provide: `sha256`, `latest_directory`, `build_research_monitoring_status` | not at all |
| `research_pbp.py` | Appears to provide: `Needed for PROE and the QB-hit pressure proxy; stored in the supplemental`, `SourceInfo`, `FilterDiagnostics`, `FilteredPlays` | transitive |
| `research_reporting.py` | Appears to provide: `frame_records`, `historical_research_json` | direct |
| `research_tools_dashboard.py` | Appears to provide: `_load`, `_load_players`, `_training_plays`, `provenance_caption` | direct |
| `research_tools_dashboard_pre_defense.py` | Appears to provide: `_load`, `_load_players`, `_training_plays`, `provenance_caption` | not at all |
| `research_tools_dashboard_pre_environment.py` | Appears to provide: `_load`, `_load_players`, `_training_plays`, `provenance_caption` | not at all |
| `retrospective_research_policy.py` | Appears to provide: `assess_retrospective_request`, `require_retrospective_execution` | not at all |
| `roster_dashboard.py` | Appears to provide: `_open_player_statistics`, `render_roster_dashboard` | direct |
| `roster_stats.py` | Appears to provide: `get_roster_teams`, `get_team_roster`, `get_player_bio` | direct |
| `run_forecasts.py` | Appears to provide: `_schedule_age_warning`, `_append_log`, `run`, `main` | not at all |
| `simulation_lab.py` | Appears to provide: `render_simulation_experiment`, `render_synthetic_game`, `render_simulation_lab` | direct |
| `stadium_registry.py` | Appears to provide: `classify_roof`, `load_stadium_inventory`, `load_stadium_metadata`, `resolve_stadium` | not at all |
| `sync_all.py` | Appears to provide: `sync_all` | not at all |
| `sync_central_features.py` | Appears to provide: `load_previous_fingerprints`, `assess_update`, `build_sync_plan`, `main` | not at all |
| `sync_current.py` | Appears to provide: `sync_current` | not at all |
| `sync_data.py` | Appears to provide: `sync_data` | not at all |
| `sync_defensive_features.py` | Appears to provide: `load_previous_fingerprints`, `build_sync_plan`, `main` | not at all |
| `sync_game_environment.py` | Appears to provide: `load_previous_fingerprints`, `build_sync_plan`, `main` | not at all |
| `sync_player_features.py` | Appears to provide: `main` | not at all |
| `sync_player_features_incremental.py` | Appears to provide: `assess_update`, `synchronize_season`, `main` | not at all |
| `sync_player_participation.py` | Appears to provide: `load_previous_fingerprints`, `assess_update`, `build_sync_plan`, `main` | not at all |
| `sync_players.py` | Appears to provide: `sync_players` | not at all |
| `sync_rosters.py` | Appears to provide: `sync_rosters` | not at all |
| `sync_statistics.py` | Appears to provide: `sync_statistics` | not at all |
| `sync_weather_bulk.py` | Appears to provide: `load_pending_games`, `build_batches`, `sync_bulk_weather` | not at all |
| `sync_weather_forecasts.py` | Appears to provide: `sync_weather_forecasts` | not at all |
| `sync_weather_historical_forecasts.py` | Appears to provide: `load_historical_forecast_candidates`, `load_existing_forecast_keys`, `build_sync_plan`, `NoRedirect` | not at all |
| `sync_weather_history.py` | Appears to provide: `load_archived_game_ids`, `sync_historical_weather` | not at all |
| `system_research_integration.py` | Appears to provide: `validate_identity`, `identity_index`, `validate_alignment`, `build_metric_coverage` | not at all |
| `team_aliases.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | transitive |
| `team_branding.py` | Appears to provide: `get_team_branding`, `render_team_branding` | direct |
| `team_identity.py` | Appears to provide: `normalize_team`, `normalize_team_columns`, `same_franchise`, `normalized_team_sql` | transitive |
| `team_stats.py` | Appears to provide: `get_team_statistics` | direct |
| `upcoming_game_predictor.py` | Appears to provide: `next_scheduled_week`, `manual_contract`, `render_upcoming_game_predictor` | direct |
| `validate_data.py` | Appears to provide: `validate_data` | transitive |
| `validation_tier_audit.py` | Appears to provide: `build_validation_tier_audit` | not at all |
| `validation_tier_policy.py` | Appears to provide: `ValidationTier`, `get_validation_tier`, `build_validation_tier_registry`, `require_training_authorization` | not at all |
| `verify_stadium_metadata.py` | Appears to provide: `distance_m`, `validate_timezone`, `load_venues`, `build_overpass_query` | not at all |
| `version.py` | UNKNOWN (no grep-visible top-level function, class, or comment) | direct |
| `weather_archive.py` | Appears to provide: `load_historical_games`, `add_game_weather_windows`, `prepare_historical_weather_games` | not at all |
| `weather_features.py` | Appears to provide: `aggregate_game_weather` | not at all |
| `weather_forecast.py` | Appears to provide: `load_upcoming_games`, `determine_forecast_status`, `load_forecast_ready_games` | not at all |
| `weather_forecast_eligibility.py` | Appears to provide: `evaluate_forecast_eligibility`, `load_latest_eligible_forecasts` | not at all |
| `weather_forecast_features.py` | Appears to provide: `aggregate_forecast_weather` | not at all |
| `weather_forecast_provider.py` | Appears to provide: `build_forecast_url`, `parse_forecast_response`, `fetch_weather_forecast` | not at all |
| `weather_forecast_storage.py` | Appears to provide: `initialize_forecast_storage`, `get_forecast_storage_summary`, `insert_weather_forecast` | not at all |
| `weather_historical_eligibility.py` | Appears to provide: `parse_utc_timestamp`, `get_prediction_cutoff`, `get_game_weather_window`, `estimate_publication_time` | not at all |
| `weather_historical_features.py` | Appears to provide: `calculate_grid_distance_km`, `aggregate_historical_forecast` | not at all |
| `weather_historical_provider.py` | Appears to provide: `utc_now`, `validate_coordinates`, `build_historical_forecast_request`, `parse_provider_timestamp` | not at all |
| `weather_historical_storage.py` | Appears to provide: `serialize_json`, `create_forecast_id`, `create_storage_tables`, `insert_frame` | not at all |
| `weather_provider.py` | Appears to provide: `build_archive_url`, `parse_archive_response`, `fetch_historical_weather` | not at all |
| `weather_storage.py` | Appears to provide: `initialize_weather_storage`, `get_weather_storage_summary`, `insert_weather_archive` | not at all |

### Reachability method and limits

The direct set comes from grep-visible `import`/`from ... import` statements in `app.py`; transitive reachability follows the same grep-visible local root-module imports recursively. A static-import grep does not establish runtime reachability for dynamic imports, entry-point execution, or imports hidden behind conditions. Grep found `__import__` calls in `phase24e_acquire_historical_evidence.py`, `phase45_authorization_release.py`, and test files; those phase scripts are not in the `app.py` static import graph.

## 2. Requested CSV artifacts

All matching versions found under the repository are included below. Row count means data rows (header excluded). ?Populated? counts non-empty data cells; explicit values such as `unresolved` and `False` are reported as data/status values, not silently treated as placeholders. Empty-cell columns are listed. No CSV was treated as verified solely because it had rows.

### `audits\phase41_45\20261218_002332_623089\authorization_requirements_matrix.csv`

- Data rows: **8**; headers: **15**; populated data cells: **118/120**.
- Headers: `requirement_id`, `requirement_name`, `source_file`, `function_name`, `line_number`, `conditional_expression`, `required_value`, `actual_value`, `status`, `failure_reason`, `dependency`, `evidence_artifact`, `requirement_scope`, `blocker_classification`, `resolution_description`
- Cell assessment: blank cells by column: `{'failure_reason': 2}`; the remaining cells contain values/statuses.
- `status` counts: `{'pass': 2, 'blocked': 6}`.

### `audits\phase41_45\20261218_002332_623089\complete_25_model_accuracy.csv`

- Data rows: **25**; headers: **14**; populated data cells: **350/350**.
- Headers: `dataset_id`, `position`, `target`, `model_family`, `holdout_records`, `unique_players`, `unique_games`, `stored_holdout_mae`, `reproduced_holdout_mae`, `stored_mae_delta`, `reproduced_holdout_rmse`, `reproduced_mean_signed_error`, `reproduced_baseline_mae`, `classification`
- Cell assessment: all data cells are populated; no blank-cell placeholders found.
- `classification` counts: `{'retained_independently_validated': 11, 'retained_baseline_only': 14}`.

### `research_models\chronological_research\20261217_225114_395660\chronological_model_results.csv`

- Data rows: **23**; headers: **27**; populated data cells: **621/621**.
- Headers: `dataset_id`, `validation_tier`, `position`, `target`, `source_column`, `model_family`, `feature_manifest`, `dataset_fingerprint`, `development_period`, `validation_period`, `final_holdout_period`, `development_records`, `validation_records`, `holdout_records`, `baseline_validation_mae`, `candidate_validation_mae`, `holdout_mae`, `holdout_rmse`, `holdout_mean_bias`, `baseline_holdout_mae`, `interval_coverage_80pct_proxy`, `mean_interval_width`, `historical_authentication_status`, `strict_point_in_time_eligible`, `training_authorized`, `prediction_authorized`, `model_artifact_present`
- Cell assessment: all data cells are populated; no blank-cell placeholders found.
- `historical_authentication_status` counts: `{'unresolved': 23}`.
- `strict_point_in_time_eligible` counts: `{'False': 23}`.
- `training_authorized` counts: `{'True': 23}`.
- `prediction_authorized` counts: `{'False': 23}`.

### `research_models\chronological_research\20261217_225206_786066\chronological_model_results.csv`

- Data rows: **23**; headers: **27**; populated data cells: **621/621**.
- Headers: `dataset_id`, `validation_tier`, `position`, `target`, `source_column`, `model_family`, `feature_manifest`, `dataset_fingerprint`, `development_period`, `validation_period`, `final_holdout_period`, `development_records`, `validation_records`, `holdout_records`, `baseline_validation_mae`, `candidate_validation_mae`, `holdout_mae`, `holdout_rmse`, `holdout_mean_bias`, `baseline_holdout_mae`, `interval_coverage_80pct_proxy`, `mean_interval_width`, `historical_authentication_status`, `strict_point_in_time_eligible`, `training_authorized`, `prediction_authorized`, `model_artifact_present`
- Cell assessment: all data cells are populated; no blank-cell placeholders found.
- `historical_authentication_status` counts: `{'unresolved': 23}`.
- `strict_point_in_time_eligible` counts: `{'False': 23}`.
- `training_authorized` counts: `{'True': 23}`.
- `prediction_authorized` counts: `{'False': 23}`.

### `research_models\chronological_research\20261217_233537_009619\chronological_model_results.csv`

- Data rows: **25**; headers: **27**; populated data cells: **667/675**.
- Headers: `dataset_id`, `validation_tier`, `position`, `target`, `source_column`, `model_family`, `feature_manifest`, `dataset_fingerprint`, `development_period`, `validation_period`, `final_holdout_period`, `development_records`, `validation_records`, `holdout_records`, `baseline_validation_mae`, `candidate_validation_mae`, `holdout_mae`, `holdout_rmse`, `holdout_mean_bias`, `baseline_holdout_mae`, `interval_coverage_80pct_proxy`, `mean_interval_width`, `historical_authentication_status`, `strict_point_in_time_eligible`, `training_authorized`, `prediction_authorized`, `model_artifact_present`
- Cell assessment: blank cells by column: `{'baseline_validation_mae': 2, 'candidate_validation_mae': 2, 'interval_coverage_80pct_proxy': 2, 'mean_interval_width': 2}`; the remaining cells contain values/statuses.
- `historical_authentication_status` counts: `{'unresolved': 25}`.
- `strict_point_in_time_eligible` counts: `{'False': 25}`.
- `training_authorized` counts: `{'True': 25}`.
- `prediction_authorized` counts: `{'False': 25}`.

### `research_models\formal_calibration\20261217_232235_487537\formal_calibration_results.csv`

- Data rows: **46**; headers: **14**; populated data cells: **644/644**.
- Headers: `dataset_id`, `position`, `target`, `calibration_season`, `calibration_records`, `evaluation_season`, `evaluation_records`, `empirical_80pct_coverage`, `mean_interval_width`, `residual_lower_quantile`, `residual_upper_quantile`, `calibration_status`, `prediction_authorized`, `validation_tier`
- Cell assessment: all data cells are populated; no blank-cell placeholders found.
- `calibration_status` counts: `{'validated': 38, 'not_well_calibrated': 8}`.

### `research_models\formal_calibration\20261217_233649_973346\formal_calibration_results.csv`

- Data rows: **50**; headers: **14**; populated data cells: **700/700**.
- Headers: `dataset_id`, `position`, `target`, `calibration_season`, `calibration_records`, `evaluation_season`, `evaluation_records`, `empirical_80pct_coverage`, `mean_interval_width`, `residual_lower_quantile`, `residual_upper_quantile`, `calibration_status`, `prediction_authorized`, `validation_tier`
- Cell assessment: all data cells are populated; no blank-cell placeholders found.
- `calibration_status` counts: `{'validated': 38, 'not_well_calibrated': 12}`.

### `research_models\formal_calibration\20261217_233722_818592\formal_calibration_results.csv`

- Data rows: **50**; headers: **14**; populated data cells: **700/700**.
- Headers: `dataset_id`, `position`, `target`, `calibration_season`, `calibration_records`, `evaluation_season`, `evaluation_records`, `empirical_80pct_coverage`, `mean_interval_width`, `residual_lower_quantile`, `residual_upper_quantile`, `calibration_status`, `prediction_authorized`, `validation_tier`
- Cell assessment: all data cells are populated; no blank-cell placeholders found.
- `calibration_status` counts: `{'validated': 19, 'not_well_calibrated': 31}`.

### `research_models\phase25c_feature_expansion\20261217_232257_947142\chronological_feature_approval_registry.csv`

- Data rows: **20**; headers: **11**; populated data cells: **180/220**.
- Headers: `central_feature_id`, `source_engine`, `feature_family`, `source_table`, `source_feature_name`, `disposition`, `root_cause`, `physical_column_resolved`, `missing_join_keys`, `historical_authentication_status`, `strict_point_in_time_eligible`
- Cell assessment: blank cells by column: `{'root_cause': 20, 'missing_join_keys': 20}`; the remaining cells contain values/statuses.
- `disposition` counts: `{'chronological_approved': 20}`.
- `strict_point_in_time_eligible` counts: `{'False': 20}`.
- `historical_authentication_status` counts: `{'unresolved': 20}`.

### `research_models\phase45_authorization\20261218_001111_732614\authorization_requirements_matrix.csv`

- Data rows: **7**; headers: **3**; populated data cells: **21/21**.
- Headers: `requirement`, `status`, `evidence`
- Cell assessment: all data cells are populated; no blank-cell placeholders found.
- `status` counts: `{'pass': 3, 'blocked': 3, 'disabled': 1}`.

### `research_models\phase45_authorization\20261218_001943_733448\authorization_requirements_matrix.csv`

- Data rows: **7**; headers: **3**; populated data cells: **21/21**.
- Headers: `requirement`, `status`, `evidence`
- Cell assessment: all data cells are populated; no blank-cell placeholders found.
- `status` counts: `{'pass': 3, 'blocked': 3, 'disabled': 1}`.

### Claim checks from the CSV contents

- `complete_25_model_accuracy.csv` has 25 data rows, but its `classification` column records **11 `retained_independently_validated`** and **14 `retained_baseline_only`**. It therefore contradicts a claim that all 25 are independently accuracy-verified.
- `chronological_feature_approval_registry.csv` has 20 rows marked `chronological_approved`, but all 20 have `strict_point_in_time_eligible=False` and `historical_authentication_status=unresolved`. It supports ?20 chronological approvals? but contradicts a claim that 20 are strict/formally approved training features.
- The latest `chronological_model_results.csv` has 25 rows, but all 25 have unresolved historical authentication and strict eligibility `False`; its `training_authorized=True` is explicitly under `chronological_research`, while `prediction_authorized=False`. Eight metric cells are blank (two each in four metric columns).
- The latest `formal_calibration_results.csv` has 50 populated rows: 19 `validated`, 31 `not_well_calibrated`; prediction authorization is `False` for all 50.
- The latest `authorization_requirements_matrix.csv` has 8 rows: 2 `pass`, 6 `blocked`; it explicitly records strict point-in-time approval as blocked with an empty strict allowlist, while chronological approval is separate.

## 3. Root Git status

Root `.git` directory: **EXISTS**.

Command: `git --no-pager status`

```text
On branch release-2
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
	deleted:    simulation_lab.py.py

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   .streamlit/config.toml
	modified:   README.md
	modified:   advanced_stats.py
	modified:   app.py
	modified:   bootstrap.py
	modified:   data_freshness.py
	modified:   database.py
	modified:   efficiency_dashboard.py
	modified:   efficiency_provider.py
	modified:   efficiency_stats.py
	modified:   game_center.py
	modified:   player_stats.py
	modified:   quality_dashboard.py
	modified:   requirements.txt
	modified:   roster_dashboard.py
	modified:   roster_stats.py
	modified:   simulation/box_score.py
	modified:   simulation/engine.py
	modified:   simulation/models.py
	modified:   simulation_lab.py
	modified:   sync_all.py
	modified:   sync_data.py
	modified:   sync_players.py
	modified:   sync_statistics.py
	modified:   team_aliases.py
	modified:   team_stats.py
	modified:   tests/test_app.py
	modified:   tests/test_data_freshness.py
	modified:   tests/test_statistical_verification.py
	modified:   validate_data.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	ARCHITECTURE.md
	CHANGELOG.md
	DATABASE_GOVERNANCE.md
	HISTORICAL_RESEARCH_AUDIT.md
	RELEASE_CHECKLIST.md
	acquire_play_participation.py
	acquire_player_injuries.py
	acquire_player_participation.py
	acquire_player_roles.py
	audits/
	central_category_catalog.py
	central_dataset_safety.py
	central_defensive_features.py
	central_environment_features.py
	central_feature_dashboard.py
	central_feature_quality.py
	central_feature_registry.py
	central_feature_writer.py
	central_matchup_spine.py
	central_player_features.py
	central_player_outcomes.py
	central_position_dataset.py
	central_quality_audit.py
	central_source_fingerprint.py
	central_temporal_validation.py
	central_weather_features.py
	config/
	dashboard_research_cache.py
	dashboard_shared_components.py
	dataset_registry.py
	dataset_temporal_validation.py
	defense_efficiency.py
	defense_game_context.py
	defense_historical_trends.py
	defense_historical_trends_backup.py
	defense_opponent_adjustment.py
	defense_play_source.py
	defense_position.py
	defensive_feature_dataset.py
	defensive_feature_storage.py
	defensive_feature_writer.py
	defensive_matchup_dashboard.py
	docs/
	dual_validation_tiers.py
	forecast_dashboard.py
	game_environment_dashboard.py
	game_environment_external.py
	game_environment_history.py
	game_environment_metrics.py
	game_environment_source.py
	game_environment_storage.py
	game_environment_writer.py
	historical_completion_evidence.py
	historical_eligibility_report.py
	historical_evidence_audit.py
	historical_evidence_registry.py
	historical_feature_dependencies.py
	historical_game_center.py
	historical_observation_lineage.py
	historical_player_data.py
	historical_player_population.py
	historical_population_validation.py
	historical_publication_evidence.py
	historical_research_inference.py
	historical_source_policy.py
	individual_player_availability.py
	individual_player_comparisons.py
	individual_player_config.py
	individual_player_consistency.py
	individual_player_dashboard.py
	individual_player_directory.py
	individual_player_environment.py
	individual_player_opponents.py
	individual_player_performance.py
	individual_player_provenance.py
	individual_player_usage.py
	master_execution_manifest.json
	matchup_breakdown.py
	matchup_calculations.py
	matchup_data.py
	ngs_stats.py
	pbp_supplement_archive.py
	pbp_supplement_rearchive.py
	phase12_readiness_report.py
	phase13_readiness_report.py
	phase14_final_inspection.txt
	phase15_advanced_inspection.txt
	phase15_environment_availability_inspection.txt
	phase16_archive_compatibility.json
	phase16_combined_inspection.json
	phase16_connection_classification.json
	phase16_consolidated_regression_inventory.json
	phase16_conversion_compatibility.json
	phase16_data_integrity.json
	phase16_database_access_correction.json
	phase16_database_access_review.txt
	phase16_database_baseline_review.json
	phase16_database_discrepancy.json
	phase16_deferred_test_inventory.json
	phase16_deferred_test_review.txt
	phase16_dependency_audit.json
	phase16_documentation_sources.py
	phase16_final_deferred_source_review.txt
	phase16_final_documentation_architecture.json
	phase16_final_documentation_completion.json
	phase16_final_documentation_evidence.json
	phase16_final_regression.json
	phase16_final_system_inventory.json
	phase16_final_test_audit.txt
	phase16_final_test_manifest.json
	phase16_final_website_regression.json
	phase16_generate_final_documentation.py
	phase16_local_pbp_integration.json
	phase16_manual_website_session.json
	phase16_performance_baseline.json
	phase16_performance_optimized.json
	phase16_protected_database_validation.json
	phase16_protected_website_regression.json
	phase16_readonly_retrieval_correction.json
	phase16_regression_retest.json
	phase16_remaining_retrieval_review.txt
	phase16_system_inventory.json
	phase16_system_inventory.txt
	phase16_targeted_final_regression.json
	phase16_targeted_inspection.txt
	phase16_website_inspection.txt
	phase16_website_root_cause.txt
	phase16_website_runtime_preflight.txt
	phase17_2026_data_inventory.json
	phase17_2026_dataset_validation.json
	phase17_2026_final_acceptance.json
	phase17_2026_source_review.txt
	phase17_2026_statistical_feature_audit.json
	phase17_2026_temporal_audit.json
	phase17_central_rebuild.py
	phase17_database_activation.py
	phase17_defense_environment_rebuild.py
	phase17_defense_storage.py
	phase17_environment_rebuild.py
	phase17_expanded_datasets.py
	phase17_feature_temporal_audit.py
	phase17_final_candidate_acceptance.py
	phase17_independent_reconstruction.py
	phase17_independent_reconstruction_corrected.py
	phase17_manifest_reconciliation.py
	phase17_participation_rebuild.py
	phase17_participation_reconciled.py
	phase18_feature_eligibility_review.json
	phase18_feature_eligibility_review.py
	phase18_retrospective_model_development.json
	phase18_retrospective_model_development.py
	phase19_reserved_evaluation.json
	phase19_reserved_evaluation.py
	phase19b_calculation_contracts.json
	phase19b_calculation_contracts.py
	phase19b_calculation_engine_review.txt
	phase19b_consolidated_feature_recovery.py
	phase19b_consolidated_feature_recovery_corrected.py
	phase19b_defense_environment_reconstruction.json
	phase19b_defense_environment_reconstruction.py
	phase19b_expanded_feature_screening.json
	phase19b_expanded_feature_screening.py
	phase19b_expanded_feature_screening_corrected.py
	phase19b_expanded_feature_screening_v3.py
	phase19b_lineage_preparation.json
	phase19b_lineage_preparation.py
	phase19b_lineage_source_review.txt
	phase19b_participation_reconstruction.json
	phase19b_participation_reconstruction.py
	phase19b_participation_reconstruction_corrected.json
	phase19b_participation_reconstruction_corrected.py
	phase19b_weighted_feature_reconstruction.json
	phase19b_weighted_feature_reconstruction.py
	phase20_player_participation_usage_audit.py
	phase21_defensive_matchup_intelligence_audit.py
	phase22_game_environment_intelligence_audit.py
	phase23_centralized_feature_integration_audit.py
	phase24_strict_temporal_validation_audit.py
	phase24a_progress_manifest.json
	phase24a_strict_temporal_root_cause.py
	phase24b_independent_temporal_validation.py
	phase24b_progress_manifest.json
	phase24d_progress_manifest.json
	phase24d_staging_validation.py
	phase24e_acquire_historical_evidence.py
	phase24e_external_evidence_proposal.json
	phase24e_master_status.py
	phase24h25_chronological_research_models.py
	phase25b31b_final_report.json
	phase25b_independent_model_audit.py
	phase25c_feature_expansion_audit.py
	phase25d31c_final_report.json
	phase25d_feature_set_comparison.py
	phase25d_feature_usage_report.py
	phase25e_complete_wr_rushing_models.py
	phase26_28_uncertainty_calibration.py
	phase27_walkforward_evaluation.py
	phase27b_record_level_walkforward.py
	phase28b_formal_calibration.py
	phase28c_calibration_diagnosis.py
	phase31_final_project_report.json
	phase31_final_release_manifest.json
	phase32_40_final_report.json
	phase32_independent_model_accuracy.py
	phase35_36_current_source_infrastructure.py
	phase41_45_authorization_audit.py
	phase41_45_final_report.json
	phase41_source_verification.py
	phase42_authoritative_calibration_report.py
	phase43_genuine_snapshot_inventory.py
	phase45_authorization_release.py
	player_advanced_context.py
	player_availability.py
	player_baseline_config.py
	player_baseline_engine.py
	player_baseline_statistics.py
	player_chronological_model_status.py
	player_dashboard_config.py
	player_dashboard_defense.py
	player_dashboard_distributions.py
	player_dashboard_environment.py
	player_dashboard_games.py
	player_dashboard_outputs.py
	player_dashboard_participation.py
	player_dashboard_performance.py
	player_dashboard_players.py
	player_dashboard_provenance.py
	player_dashboard_quality.py
	player_dashboard_quality.py.warning_fix.bak
	player_dashboard_research.py
	player_dataset_config.py
	player_dataset_fingerprint.py
	player_dataset_partitions.py
	player_dataset_pipeline.py
	player_dataset_preprocessing.py
	player_estimator_factory.py
	player_estimator_registry.py
	player_feature_availability.py
	player_feature_base.py
	player_feature_dataset.py
	player_feature_eligibility.py
	player_feature_reader.py
	player_feature_registry.py
	player_feature_selection.py
	player_feature_source_manifest.py
	player_feature_storage.py
	player_feature_storage_config.py
	player_game_completion.py
	player_historical_dataset.py
	player_identity.py
	player_injuries.py
	player_model_comparison.py
	player_model_config.py
	player_model_guard.py
	player_model_lifecycle.py
	player_model_metrics.py
	player_model_registry.py
	player_observation_lineage.py
	player_opportunity.py
	player_participation.py
	player_participation.py.bak
	player_participation_dashboard.py
	player_participation_dataset.py
	player_participation_fingerprint.py
	player_participation_history.py
	player_participation_registry.py
	player_participation_storage.py
	player_participation_writer.py
	player_play_participation.py
	player_population_bias.py
	player_position_model_engine.py
	player_position_profiles.py
	player_prediction_dashboard.py
	player_prediction_dashboard.py.phase14abc.bak
	player_prediction_dashboard.py.phase14def.bak
	player_prediction_evaluation_records.py
	player_prediction_identity.py
	player_prediction_integrity.py
	player_prediction_metadata.py
	player_prediction_outcomes.py
	player_prediction_provenance.py
	player_prediction_reconciliation.py
	player_prediction_records.py
	player_prediction_schema.py
	player_prediction_storage_config.py
	player_prediction_store.py
	player_probability_calibration.py
	player_probability_config.py
	player_probability_distributions.py
	player_probability_engine.py
	player_probability_uncertainty.py
	player_publication_evidence.py
	player_role_features.py
	player_role_trends.py
	player_roles.py
	player_rolling_features.py
	player_route_analysis.py
	player_season_features.py
	player_simulation_config.py
	player_simulation_correlation.py
	player_simulation_distributions.py
	player_simulation_engine.py
	player_simulation_uncertainty.py
	player_situational_usage.py
	player_source_fingerprint.py
	player_target_relevance.py
	player_temporal_policy.py
	player_usage.py
	player_usage_dashboard.py
	player_validation_experiments.py
	player_validation_protocol.py
	player_variability.py
	player_weather_controls.py
	player_weather_dashboard.py
	player_weather_features.py
	player_weather_sensitivity.py
	player_weather_usage.py
	pre_phase18_archive_recovery.json
	pre_phase18_central_rebuild.json
	pre_phase18_consolidated_rebuild.json
	pre_phase18_database_activation.json
	pre_phase18_defense_rebuild.json
	pre_phase18_environment_loader_correction.json
	pre_phase18_environment_rebuild.json
	pre_phase18_expanded_datasets.json
	pre_phase18_feature_temporal_audit.json
	pre_phase18_final_candidate_acceptance.json
	pre_phase18_final_structural_acceptance.json
	pre_phase18_independent_reconstruction.json
	pre_phase18_local_source_validation.json
	pre_phase18_manifest_reconciliation_plan.json
	pre_phase18_manifest_writer_contracts.txt
	pre_phase18_participation_rebuild.json
	pre_phase18_participation_registry_review.json
	pre_phase18_player_rebuild.json
	pre_phase18_rebuild_source_review.txt
	pre_phase18_recovery_ready.json
	pre_phase18_research_database_baseline.json
	pre_phase18_source_recovery.json
	prediction_backtest.py
	prediction_features.py
	prediction_forecast.py
	prediction_market.py
	prediction_pbp_archive.py
	prediction_pipeline.py
	prospective_collection_audit.py
	prospective_evidence_policy.py
	prospective_snapshot.py
	prospective_snapshot_storage.py
	prospective_source_registry.py
	remaining_feature_rebuild_interfaces.json
	remaining_feature_rebuild_sources.txt
	research_datasets/
	research_evaluations/
	research_evidence/
	research_matchup.py
	research_metrics.py
	research_models/
	research_monitoring.py
	research_pbp.py
	research_reporting.py
	research_tools_dashboard.py
	research_tools_dashboard_pre_central.py.bak
	research_tools_dashboard_pre_defense.py
	research_tools_dashboard_pre_environment.py
	retrospective_research_policy.py
	run_forecasts.py
	simulation/experiment.py
	stadium_registry.py
	sync_central_features.py
	sync_defensive_features.py
	sync_game_environment.py
	sync_player_features.py
	sync_player_features_incremental.py
	sync_player_participation.py
	sync_weather_bulk.py
	sync_weather_forecasts.py
	sync_weather_historical_forecasts.py
	sync_weather_history.py
	system_research_integration.py
	team_branding.py
	team_identity.py
	tests/test_advanced_metric_availability.py
	tests/test_chronological_model_artifacts.py
	tests/test_dataset_temporal_validation.py
	tests/test_dual_validation_and_readonly_startup.py
	tests/test_efficiency_dashboard.py
	tests/test_forecast_dashboard.py
	tests/test_historical_research.py
	tests/test_matchup_breakdown.py
	tests/test_ngs_stats.py
	tests/test_pbp_supplement_archive.py
	tests/test_phase24a_temporal_validation.py
	tests/test_phase24b_independent_temporal.py
	tests/test_phase24d_staging_validation.py
	tests/test_phase25b31b_completion.py
	tests/test_phase25d25e_completion.py
	tests/test_phase32_40_infrastructure.py
	tests/test_player_prediction_dashboard.py
	tests/test_prediction_features.py
	tests/test_prediction_forecast.py
	tests/test_prediction_market.py
	tests/test_prediction_pbp_archive.py
	tests/test_prediction_pipeline.py
	tests/test_release_preparation.py
	tests/test_research_matchup.py
	tests/test_research_metrics.py
	tests/test_upcoming_game_predictor.py
	upcoming_game_predictor.py
	validation_tier_audit.py
	validation_tier_policy.py
	verify_stadium_metadata.py
	version.py
	weather_archive.py
	weather_features.py
	weather_forecast.py
	weather_forecast_eligibility.py
	weather_forecast_features.py
	weather_forecast_provider.py
	weather_forecast_storage.py
	weather_historical_eligibility.py
	weather_historical_features.py
	weather_historical_provider.py
	weather_historical_storage.py
	weather_provider.py
	weather_storage.py
```

