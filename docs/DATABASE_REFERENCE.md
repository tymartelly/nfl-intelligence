# Database Reference

**Project:** NFL Intelligence

**Status:** Research-only structural baseline

**Generated:** 2026-12-17T19:25:02.354829+00:00

**Database SHA256:** `6fb15b5fa5992dabc281d0de23ebf6c237144442e1a70aa639a949e6e0d4d461`


The database inventory below is derived from the verified
activated database snapshot.

Total table records include raw, derived, repeated,
historical and metadata records. They must not be
interpreted as independent model-training observations.

## Database summary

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

## Table inventory

| Table | Records | Columns |
| --- | --- | --- |
| central_build_manifest | 2 | 13 |
| central_category_catalog | 38 | 14 |
| central_feature_availability | 65129 | 12 |
| central_feature_context | 65129 | 40 |
| central_feature_correlations | 2024 | 11 |
| central_feature_duplicates | 124659 | 10 |
| central_feature_quality | 412048 | 49 |
| central_feature_registry | 7296 | 19 |
| central_outcome_registry | 26 | 8 |
| central_source_manifest | 12 | 11 |
| central_temporal_catalog | 7296 | 26 |
| data_registry | 5 | 3 |
| dataset_availability | 18 | 19 |
| dataset_freshness | 11 | 10 |
| defense_actual_adjusted | 23724 | 75 |
| defense_actual_coverage | 32367 | 27 |
| defense_actual_explosive | 22776 | 15 |
| defense_actual_front | 14463 | 18 |
| defense_actual_passing | 5694 | 41 |
| defense_actual_position | 23724 | 101 |
| defense_actual_rushing | 5694 | 23 |
| defense_actual_situational | 80335 | 19 |
| defense_actual_source_coverage | 5694 | 31 |
| defense_build_manifest | 2 | 13 |
| defense_feature_context | 5938 | 16 |
| defense_feature_registry | 1724 | 11 |
| defense_history_adjusted | 23752 | 252 |
| defense_history_coverage | 38860 | 165 |
| defense_history_explosive | 21368 | 60 |
| defense_history_front | 14702 | 84 |
| defense_history_passing | 5694 | 323 |
| defense_history_position | 23752 | 456 |
| defense_history_rushing | 5694 | 143 |
| defense_history_situational | 94001 | 85 |
| defense_history_source_coverage | 5694 | 263 |
| defense_source_manifest | 12 | 8 |
| environment_actual_efficiency | 5694 | 76 |
| environment_actual_offensive_line | 5938 | 21 |
| environment_actual_pace | 5694 | 15 |
| environment_actual_personnel | 5938 | 25 |
| environment_actual_schedule | 5938 | 28 |
| environment_actual_scoring | 5938 | 17 |
| environment_actual_script | 5694 | 36 |
| environment_actual_tendencies | 5694 | 38 |
| environment_actual_volume | 5694 | 24 |
| environment_actual_weather | 5938 | 32 |
| environment_build_manifest | 2 | 13 |
| environment_feature_context | 5938 | 13 |
| environment_feature_registry | 2296 | 9 |
| environment_history_efficiency | 5694 | 683 |
| environment_history_offensive_line | 5938 | 143 |
| environment_history_opponent | 5938 | 263 |
| environment_history_pace | 5694 | 63 |
| environment_history_personnel | 5938 | 119 |
| environment_history_schedule | 5938 | 107 |
| environment_history_scoring | 5938 | 95 |
| environment_history_script | 5694 | 283 |
| environment_history_tendencies | 5694 | 303 |
| environment_history_volume | 5694 | 131 |
| environment_history_weather | 5938 | 227 |
| environment_source_manifest | 12 | 8 |
| game_weather_forecast_hourly | 5 | 17 |
| game_weather_forecasts | 1 | 35 |
| game_weather_historical_forecast_hourly | 34 | 17 |
| game_weather_historical_forecasts | 6 | 45 |
| game_weather_history | 1820 | 31 |
| game_weather_hourly | 54096 | 17 |
| participation_advanced_actuals | 65129 | 51 |
| participation_availability | 499682 | 44 |
| participation_build_manifest | 2 | 9 |
| participation_depth_roles | 65129 | 38 |
| participation_feature_registry | 599 | 12 |
| participation_injury_reports | 65129 | 41 |
| participation_lagged_features | 65129 | 392 |
| participation_play_actuals | 93471 | 34 |
| participation_route_coverage | 39222 | 15 |
| participation_route_distribution | 98288 | 18 |
| participation_snap_history | 65129 | 91 |
| participation_source_manifest | 12 | 9 |
| player_feature_availability | 65129 | 9 |
| player_feature_context | 65129 | 10 |
| player_feature_manifest | 23 | 11 |
| player_feature_registry | 2677 | 8 |
| player_feature_source_manifest | 12 | 9 |
| player_features_coverage | 65129 | 593 |
| player_features_production | 65129 | 45 |
| player_features_role | 65129 | 124 |
| player_features_rolling | 65129 | 211 |
| player_features_season | 65129 | 80 |
| player_features_variability | 65129 | 1165 |
| player_features_weighted | 65129 | 27 |
| player_historical_actuals | 65129 | 14 |
| player_stats | 196445 | 150 |
| prediction_feature_snapshots | 256 | 5 |
| prediction_forecast_grades | 0 | 12 |
| prediction_forecast_log | 16 | 20 |
| prediction_market_snapshots | 0 | 26 |
| prediction_pbp_archive | 556553 | 54 |
| prediction_pbp_archive_manifest | 12 | 12 |
| prediction_pbp_supplement | 520482 | 13 |
| prediction_pbp_supplement_manifest | 11 | 11 |
| prediction_pbp_supplement_rearchive_progress | 0 | 3 |
| prediction_snapshot_manifest | 4 | 8 |
| prediction_snapshot_records | 149993 | 5 |
| rosters | 3100 | 36 |
| schedules | 3033 | 46 |
| team_stats | 5938 | 138 |
| teams | 36 | 16 |
| weather_archive_manifest | 1820 | 18 |
| weather_forecast_manifest | 1 | 24 |
| weather_historical_forecast_manifest | 6 | 31 |

## Complete database schemas

Column metadata is taken from DuckDB DESCRIBE output.

### `central_build_manifest`

Records: 2

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| captured_at_utc | VARCHAR | YES |  |  |  |
| build_version | VARCHAR | YES |  |  |  |
| start_season | BIGINT | YES |  |  |  |
| end_season | BIGINT | YES |  |  |  |
| season_count | BIGINT | YES |  |  |  |
| table_count | BIGINT | YES |  |  |  |
| row_counts_json | VARCHAR | YES |  |  |  |
| backup_path | VARCHAR | YES |  |  |  |
| backup_sha256 | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `central_category_catalog`

Records: 38

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| category_id | VARCHAR | NO | PRI |  |  |
| feature_family | VARCHAR | YES |  |  |  |
| source_table | VARCHAR | YES |  |  |  |
| category_suffix | VARCHAR | YES |  |  |  |
| category_definition | VARCHAR | YES |  |  |  |
| first_observed_season | BIGINT | YES |  |  |  |
| last_observed_season | BIGINT | YES |  |  |  |
| source_records | BIGINT | YES |  |  |  |
| base_feature_definitions | BIGINT | YES |  |  |  |
| catalog_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `central_feature_availability`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| reference_cutoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| matchup_identity_valid | BOOLEAN | YES |  |  |  |
| schedule_publication_verified | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| availability_version | VARCHAR | YES |  |  |  |

### `central_feature_context`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| week | INTEGER | YES |  |  |  |
| season_type | VARCHAR | YES |  |  |  |
| player_display_name | VARCHAR | YES |  |  |  |
| model_position | VARCHAR | YES |  |  |  |
| opponent_team | VARCHAR | YES |  |  |  |
| game_order_timestamp | TIMESTAMP | YES |  |  |  |
| source_pregame_eligible | BOOLEAN | YES |  |  |  |
| source_training_eligible | BOOLEAN | YES |  |  |  |
| source_availability_status | VARCHAR | YES |  |  |  |
| source_availability_reason | VARCHAR | YES |  |  |  |
| team_context_opponent | VARCHAR | YES |  |  |  |
| offense_home | BOOLEAN | YES |  |  |  |
| team_context_game_type | VARCHAR | YES |  |  |  |
| team_context_timestamp | TIMESTAMP | YES |  |  |  |
| defense_context_opponent | VARCHAR | YES |  |  |  |
| defense_context_game_type | VARCHAR | YES |  |  |  |
| defense_context_timestamp | TIMESTAMP | YES |  |  |  |
| availability_matched | BOOLEAN | YES |  |  |  |
| team_context_matched | BOOLEAN | YES |  |  |  |
| defense_context_matched | BOOLEAN | YES |  |  |  |
| team_opponent_consistent | BOOLEAN | YES |  |  |  |
| defense_opponent_consistent | BOOLEAN | YES |  |  |  |
| position_supported | BOOLEAN | YES |  |  |  |
| game_timestamp_consistent | BOOLEAN | YES |  |  |  |
| reference_kickoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| reference_cutoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| reference_timestamp_available | BOOLEAN | YES |  |  |  |
| schedule_publication_verified | BOOLEAN | YES |  |  |  |
| matchup_identity_valid | BOOLEAN | YES |  |  |  |
| central_schema_version | VARCHAR | YES |  |  |  |
| dataset_type | VARCHAR | YES |  |  |  |
| historical_participant_selected | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `central_feature_correlations`

Records: 2024

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| feature_a | VARCHAR | NO | PRI |  |  |
| feature_b | VARCHAR | NO | PRI |  |  |
| correlation | DOUBLE | YES |  |  |  |
| paired_observations | BIGINT | YES |  |  |  |
| relationship | VARCHAR | YES |  |  |  |
| feature_family | VARCHAR | YES |  |  |  |
| season | BIGINT | NO | PRI |  |  |
| position | VARCHAR | NO | PRI |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `central_feature_duplicates`

Records: 124659

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| feature_id | VARCHAR | NO | PRI |  |  |
| duplicate_of | VARCHAR | YES |  |  |  |
| relationship | VARCHAR | YES |  |  |  |
| observed_records | BIGINT | YES |  |  |  |
| season | BIGINT | NO | PRI |  |  |
| position | VARCHAR | NO | PRI |  |  |
| audit_block | VARCHAR | NO | PRI |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `central_feature_quality`

Records: 412048

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| central_feature_id | VARCHAR | NO | PRI |  |  |
| source_engine | VARCHAR | YES |  |  |  |
| feature_family | VARCHAR | YES |  |  |  |
| source_feature_name | VARCHAR | YES |  |  |  |
| source_table | VARCHAR | YES |  |  |  |
| source_classification | VARCHAR | YES |  |  |  |
| source_registry_version | VARCHAR | YES |  |  |  |
| join_keys | VARCHAR | YES |  |  |  |
| candidate_feature | BOOLEAN | YES |  |  |  |
| current_game_excluded | BOOLEAN | YES |  |  |  |
| integration_status | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| central_registry_version | VARCHAR | YES |  |  |  |
| physical_data_type | VARCHAR | YES |  |  |  |
| physical_column_resolved | BOOLEAN | YES |  |  |  |
| missing_source_join_keys | VARCHAR | YES |  |  |  |
| total_records | BIGINT | YES |  |  |  |
| observed_records | BIGINT | YES |  |  |  |
| missing_records | BIGINT | YES |  |  |  |
| coverage_pct | DOUBLE | YES |  |  |  |
| missing_pct | DOUBLE | YES |  |  |  |
| distinct_values | BIGINT | YES |  |  |  |
| coverage_class | VARCHAR | YES |  |  |  |
| numeric_feature | BOOLEAN | YES |  |  |  |
| constant_feature | BOOLEAN | YES |  |  |  |
| near_constant_feature | BOOLEAN | YES |  |  |  |
| dominant_value_share | DOUBLE | YES |  |  |  |
| nonfinite_records | BIGINT | YES |  |  |  |
| finite_records | BIGINT | YES |  |  |  |
| mean | DOUBLE | YES |  |  |  |
| standard_deviation | DOUBLE | YES |  |  |  |
| minimum | DOUBLE | YES |  |  |  |
| maximum | DOUBLE | YES |  |  |  |
| median | DOUBLE | YES |  |  |  |
| p25 | DOUBLE | YES |  |  |  |
| p75 | DOUBLE | YES |  |  |  |
| quality_status | VARCHAR | YES |  |  |  |
| model_position | VARCHAR | NO | PRI |  |  |
| exact_duplicate | BOOLEAN | YES |  |  |  |
| duplicate_of | VARCHAR | YES |  |  |  |
| quality_version | VARCHAR | YES |  |  |  |
| audit_season | BIGINT | NO | PRI |  |  |
| audit_block | VARCHAR | YES |  |  |  |
| parent_feature_id | VARCHAR | YES |  |  |  |
| category_definition | VARCHAR | YES |  |  |  |
| category_expanded | VARCHAR | YES |  |  |  |

### `central_feature_registry`

Records: 7296

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| central_feature_id | VARCHAR | NO | PRI |  |  |
| source_engine | VARCHAR | YES |  |  |  |
| feature_family | VARCHAR | YES |  |  |  |
| source_feature_name | VARCHAR | YES |  |  |  |
| source_table | VARCHAR | YES |  |  |  |
| source_classification | VARCHAR | YES |  |  |  |
| source_registry_version | VARCHAR | YES |  |  |  |
| join_keys | VARCHAR | YES |  |  |  |
| candidate_feature | BOOLEAN | YES |  |  |  |
| current_game_excluded | BOOLEAN | YES |  |  |  |
| integration_status | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| central_registry_version | VARCHAR | YES |  |  |  |
| physical_data_type | VARCHAR | YES |  |  |  |
| physical_column_resolved | BOOLEAN | YES |  |  |  |
| missing_source_join_keys | VARCHAR | YES |  |  |  |

### `central_outcome_registry`

Records: 26

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| model_position | VARCHAR | NO | PRI |  |  |
| outcome_name | VARCHAR | NO | PRI |  |  |
| source_table | VARCHAR | YES |  |  |  |
| outcome_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| registry_version | VARCHAR | YES |  |  |  |

### `central_source_manifest`

Records: 12

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| season | BIGINT | NO | PRI |  |  |
| captured_at_utc | VARCHAR | YES |  |  |  |
| season_fingerprint | VARCHAR | YES |  |  |  |
| fingerprint_version | VARCHAR | YES |  |  |  |
| code_sha256 | VARCHAR | YES |  |  |  |
| source_details_json | VARCHAR | YES |  |  |  |
| source_lineage_verified | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `central_temporal_catalog`

Records: 7296

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| central_feature_id | VARCHAR | NO | PRI |  |  |
| source_engine | VARCHAR | YES |  |  |  |
| feature_family | VARCHAR | YES |  |  |  |
| source_feature_name | VARCHAR | YES |  |  |  |
| source_table | VARCHAR | YES |  |  |  |
| source_classification | VARCHAR | YES |  |  |  |
| source_registry_version | VARCHAR | YES |  |  |  |
| join_keys | VARCHAR | YES |  |  |  |
| candidate_feature | BOOLEAN | YES |  |  |  |
| current_game_excluded | BOOLEAN | YES |  |  |  |
| integration_status | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| central_registry_version | VARCHAR | YES |  |  |  |
| physical_data_type | VARCHAR | YES |  |  |  |
| physical_column_resolved | BOOLEAN | YES |  |  |  |
| missing_source_join_keys | VARCHAR | YES |  |  |  |
| forbidden_direct_source | BOOLEAN | YES |  |  |  |
| lagged_source_indicated | BOOLEAN | YES |  |  |  |
| lineage_verified | BOOLEAN | YES |  |  |  |
| source_completion_verified | BOOLEAN | YES |  |  |  |
| source_publication_verified | BOOLEAN | YES |  |  |  |
| temporal_validation_status | VARCHAR | YES |  |  |  |
| temporal_validation_version | VARCHAR | YES |  |  |  |

### `data_registry`

Records: 5

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| table_name | VARCHAR | NO | PRI |  |  |
| row_count | BIGINT | YES |  |  |  |
| updated_at | TIMESTAMP | YES |  |  |  |

### `dataset_availability`

Records: 18

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| dataset_name | VARCHAR | NO | PRI |  |  |
| original_provider | VARCHAR | YES |  |  |  |
| license | VARCHAR | YES |  |  |  |
| attribution_requirements | VARCHAR | YES |  |  |  |
| commercial_use_restrictions | VARCHAR | YES |  |  |  |
| available_seasons | VARCHAR | YES |  |  |  |
| latest_available_week | INTEGER | YES |  |  |  |
| retrieval_timestamp | VARCHAR | YES |  |  |  |
| provider_updated_at | VARCHAR | YES |  |  |  |
| update_frequency | VARCHAR | YES |  |  |  |
| workflow_status | VARCHAR | YES |  |  |  |
| missing_fields | VARCHAR | YES |  |  |  |
| availability_classification | VARCHAR | YES |  |  |  |
| approved_fallback | VARCHAR | YES |  |  |  |
| blocked_components | VARCHAR | YES |  |  |  |
| source_url | VARCHAR | YES |  |  |  |
| license_review_status | VARCHAR | YES |  |  |  |
| local_record_count | BIGINT | YES |  |  |  |
| updated_at | TIMESTAMP | YES |  |  |  |

### `dataset_freshness`

Records: 11

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| dataset_name | VARCHAR | NO | PRI |  |  |
| retrieved_at | VARCHAR | YES |  |  |  |
| provider_updated_at | VARCHAR | YES |  |  |  |
| workflow_status | VARCHAR | YES |  |  |  |
| latest_season | INTEGER | YES |  |  |  |
| latest_week | INTEGER | YES |  |  |  |
| row_count | BIGINT | YES |  |  |  |
| classification | VARCHAR | YES |  |  |  |
| checked_at | VARCHAR | YES |  |  |  |
| details | VARCHAR | YES |  |  |  |

### `defense_actual_adjusted`

Records: 23724

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| model_position | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | YES |  |  |  |
| game_order_timestamp | TIMESTAMP | YES |  |  |  |
| defense_home | BOOLEAN | YES |  |  |  |
| game_type | VARCHAR | YES |  |  |  |
| opponent_prior_games | DOUBLE | YES |  |  |  |
| opp_prior_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_passing_attempts_allowed | DOUBLE | YES |  |  |  |
| opp_prior_completions_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_completions_allowed | DOUBLE | YES |  |  |  |
| opp_prior_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_passing_yards_allowed | DOUBLE | YES |  |  |  |
| opp_prior_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_passing_tds_allowed | DOUBLE | YES |  |  |  |
| opp_prior_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| opp_prior_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| adj_interceptions_recorded | DOUBLE | YES |  |  |  |
| opp_prior_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| opp_prior_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| adj_sacks_recorded | DOUBLE | YES |  |  |  |
| opp_prior_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_passing_air_yards_allowed | DOUBLE | YES |  |  |  |
| opp_prior_carries_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_carries_allowed | DOUBLE | YES |  |  |  |
| opp_prior_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_rushing_yards_allowed | DOUBLE | YES |  |  |  |
| opp_prior_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_rushing_tds_allowed | DOUBLE | YES |  |  |  |
| opp_prior_targets_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_targets_allowed | DOUBLE | YES |  |  |  |
| opp_prior_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_receptions_allowed | DOUBLE | YES |  |  |  |
| opp_prior_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_receiving_yards_allowed | DOUBLE | YES |  |  |  |
| opp_prior_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_receiving_tds_allowed | DOUBLE | YES |  |  |  |
| opp_prior_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_receiving_air_yards_allowed | DOUBLE | YES |  |  |  |
| opp_prior_yac_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_yac_allowed | DOUBLE | YES |  |  |  |
| opp_prior_touches_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_touches_allowed | DOUBLE | YES |  |  |  |
| opp_prior_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_opportunities_allowed | DOUBLE | YES |  |  |  |
| opp_prior_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_scrimmage_yards_allowed | DOUBLE | YES |  |  |  |
| opp_prior_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| opp_prior_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| adj_scrimmage_tds_allowed | DOUBLE | YES |  |  |  |
| adjustment_schema_version | VARCHAR | YES |  |  |  |
| adjustment_method | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_actual_coverage`

Records: 32367

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| coverage_label | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| epa_allowed | DOUBLE | YES |  |  |  |
| epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| success_rate_allowed | DOUBLE | YES |  |  |  |
| success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| yards_per_play_allowed | DOUBLE | YES |  |  |  |
| yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| completion_rate_allowed | DOUBLE | YES |  |  |  |
| completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| passing_yards_per_attempt | DOUBLE | YES |  |  |  |
| passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| passing_td_rate_allowed | DOUBLE | YES |  |  |  |
| passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| cpoe_allowed | DOUBLE | YES |  |  |  |
| cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| coverage_category | VARCHAR | NO | PRI |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_schema_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_actual_explosive`

Records: 22776

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| observed_plays | DOUBLE | YES |  |  |  |
| explosive_plays | DOUBLE | YES |  |  |  |
| explosive_rate | DOUBLE | YES |  |  |  |
| explosive_definition | VARCHAR | NO | PRI |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_schema_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_actual_front`

Records: 14463

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| box_category | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| epa_allowed | DOUBLE | YES |  |  |  |
| epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| success_rate_allowed | DOUBLE | YES |  |  |  |
| success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| yards_per_play_allowed | DOUBLE | YES |  |  |  |
| yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_schema_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_actual_passing`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| epa_allowed | DOUBLE | YES |  |  |  |
| epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| success_rate_allowed | DOUBLE | YES |  |  |  |
| success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| yards_per_play_allowed | DOUBLE | YES |  |  |  |
| yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| sack_rate | DOUBLE | YES |  |  |  |
| sack_rate_sample_count | DOUBLE | YES |  |  |  |
| qb_hit_rate | DOUBLE | YES |  |  |  |
| qb_hit_rate_sample_count | DOUBLE | YES |  |  |  |
| pressure_rate | DOUBLE | YES |  |  |  |
| pressure_rate_sample_count | DOUBLE | YES |  |  |  |
| mean_pass_rushers | DOUBLE | YES |  |  |  |
| mean_pass_rushers_sample_count | DOUBLE | YES |  |  |  |
| mean_time_to_throw | DOUBLE | YES |  |  |  |
| mean_time_to_throw_sample_count | DOUBLE | YES |  |  |  |
| completion_rate_allowed | DOUBLE | YES |  |  |  |
| completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| passing_yards_per_attempt | DOUBLE | YES |  |  |  |
| passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| passing_td_rate_allowed | DOUBLE | YES |  |  |  |
| passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| interception_rate | DOUBLE | YES |  |  |  |
| interception_rate_sample_count | DOUBLE | YES |  |  |  |
| cpoe_allowed | DOUBLE | YES |  |  |  |
| cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| adot_allowed | DOUBLE | YES |  |  |  |
| adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| yac_per_completion_allowed | DOUBLE | YES |  |  |  |
| yac_per_completion_allowed_sample_count | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_schema_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_actual_position`

Records: 23724

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| model_position | VARCHAR | NO | PRI |  |  |
| passing_attempts_allowed | DOUBLE | YES |  |  |  |
| completions_allowed | DOUBLE | YES |  |  |  |
| passing_yards_allowed | DOUBLE | YES |  |  |  |
| passing_tds_allowed | DOUBLE | YES |  |  |  |
| interceptions_recorded | DOUBLE | YES |  |  |  |
| sacks_recorded | DOUBLE | YES |  |  |  |
| passing_air_yards_allowed | DOUBLE | YES |  |  |  |
| carries_allowed | DOUBLE | YES |  |  |  |
| rushing_yards_allowed | DOUBLE | YES |  |  |  |
| rushing_tds_allowed | DOUBLE | YES |  |  |  |
| targets_allowed | DOUBLE | YES |  |  |  |
| receptions_allowed | DOUBLE | YES |  |  |  |
| receiving_yards_allowed | DOUBLE | YES |  |  |  |
| receiving_tds_allowed | DOUBLE | YES |  |  |  |
| receiving_air_yards_allowed | DOUBLE | YES |  |  |  |
| yac_allowed | DOUBLE | YES |  |  |  |
| touches_allowed | DOUBLE | YES |  |  |  |
| opportunities_allowed | DOUBLE | YES |  |  |  |
| scrimmage_yards_allowed | DOUBLE | YES |  |  |  |
| scrimmage_tds_allowed | DOUBLE | YES |  |  |  |
| offensive_player_records | DOUBLE | YES |  |  |  |
| offense_team | VARCHAR | YES |  |  |  |
| passing_attempts_allowed_known_records | DOUBLE | YES |  |  |  |
| passing_attempts_allowed_complete | BOOLEAN | YES |  |  |  |
| completions_allowed_known_records | DOUBLE | YES |  |  |  |
| completions_allowed_complete | BOOLEAN | YES |  |  |  |
| passing_yards_allowed_known_records | DOUBLE | YES |  |  |  |
| passing_yards_allowed_complete | BOOLEAN | YES |  |  |  |
| passing_tds_allowed_known_records | DOUBLE | YES |  |  |  |
| passing_tds_allowed_complete | BOOLEAN | YES |  |  |  |
| interceptions_recorded_known_records | DOUBLE | YES |  |  |  |
| interceptions_recorded_complete | BOOLEAN | YES |  |  |  |
| sacks_recorded_known_records | DOUBLE | YES |  |  |  |
| sacks_recorded_complete | BOOLEAN | YES |  |  |  |
| passing_air_yards_allowed_known_records | DOUBLE | YES |  |  |  |
| passing_air_yards_allowed_complete | BOOLEAN | YES |  |  |  |
| carries_allowed_known_records | DOUBLE | YES |  |  |  |
| carries_allowed_complete | BOOLEAN | YES |  |  |  |
| rushing_yards_allowed_known_records | DOUBLE | YES |  |  |  |
| rushing_yards_allowed_complete | BOOLEAN | YES |  |  |  |
| rushing_tds_allowed_known_records | DOUBLE | YES |  |  |  |
| rushing_tds_allowed_complete | BOOLEAN | YES |  |  |  |
| targets_allowed_known_records | DOUBLE | YES |  |  |  |
| targets_allowed_complete | BOOLEAN | YES |  |  |  |
| receptions_allowed_known_records | DOUBLE | YES |  |  |  |
| receptions_allowed_complete | BOOLEAN | YES |  |  |  |
| receiving_yards_allowed_known_records | DOUBLE | YES |  |  |  |
| receiving_yards_allowed_complete | BOOLEAN | YES |  |  |  |
| receiving_tds_allowed_known_records | DOUBLE | YES |  |  |  |
| receiving_tds_allowed_complete | BOOLEAN | YES |  |  |  |
| receiving_air_yards_allowed_known_records | DOUBLE | YES |  |  |  |
| receiving_air_yards_allowed_complete | BOOLEAN | YES |  |  |  |
| yac_allowed_known_records | DOUBLE | YES |  |  |  |
| yac_allowed_complete | BOOLEAN | YES |  |  |  |
| touches_allowed_known_records | DOUBLE | YES |  |  |  |
| touches_allowed_complete | BOOLEAN | YES |  |  |  |
| opportunities_allowed_known_records | DOUBLE | YES |  |  |  |
| opportunities_allowed_complete | BOOLEAN | YES |  |  |  |
| scrimmage_yards_allowed_known_records | DOUBLE | YES |  |  |  |
| scrimmage_yards_allowed_complete | BOOLEAN | YES |  |  |  |
| scrimmage_tds_allowed_known_records | DOUBLE | YES |  |  |  |
| scrimmage_tds_allowed_complete | BOOLEAN | YES |  |  |  |
| completion_rate_allowed | DOUBLE | YES |  |  |  |
| passing_yards_per_attempt_allowed | DOUBLE | YES |  |  |  |
| passing_td_rate_allowed | DOUBLE | YES |  |  |  |
| interception_rate | DOUBLE | YES |  |  |  |
| rushing_yards_per_carry_allowed | DOUBLE | YES |  |  |  |
| rushing_td_rate_allowed | DOUBLE | YES |  |  |  |
| catch_rate_allowed | DOUBLE | YES |  |  |  |
| receiving_yards_per_target_allowed | DOUBLE | YES |  |  |  |
| receiving_yards_per_reception_allowed | DOUBLE | YES |  |  |  |
| receiving_td_rate_allowed | DOUBLE | YES |  |  |  |
| adot_allowed | DOUBLE | YES |  |  |  |
| yac_per_reception_allowed | DOUBLE | YES |  |  |  |
| yards_per_touch_allowed | DOUBLE | YES |  |  |  |
| passing_attempts_plus_sacks_allowed | DOUBLE | YES |  |  |  |
| sack_rate | DOUBLE | YES |  |  |  |
| defense_schema_version | VARCHAR | YES |  |  |  |
| defense_source | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| week | BIGINT | YES |  |  |  |
| game_type | VARCHAR | YES |  |  |  |
| gameday | VARCHAR | YES |  |  |  |
| gametime | VARCHAR | YES |  |  |  |
| home_team | VARCHAR | YES |  |  |  |
| away_team | VARCHAR | YES |  |  |  |
| home_score | DOUBLE | YES |  |  |  |
| away_score | DOUBLE | YES |  |  |  |
| opponent_team | VARCHAR | YES |  |  |  |
| defense_home | BOOLEAN | YES |  |  |  |
| points_allowed | DOUBLE | YES |  |  |  |
| game_order_timestamp | TIMESTAMP | YES |  |  |  |
| defense_game_number | DOUBLE | YES |  |  |  |

### `defense_actual_rushing`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| epa_allowed | DOUBLE | YES |  |  |  |
| epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| success_rate_allowed | DOUBLE | YES |  |  |  |
| success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| yards_per_play_allowed | DOUBLE | YES |  |  |  |
| yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| rushing_yards_per_carry | DOUBLE | YES |  |  |  |
| rushing_yards_per_carry_sample_count | DOUBLE | YES |  |  |  |
| rushing_td_rate_allowed | DOUBLE | YES |  |  |  |
| rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| mean_defenders_in_box | DOUBLE | YES |  |  |  |
| mean_defenders_in_box_sample_count | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_schema_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_actual_situational`

Records: 80335

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| epa_allowed | DOUBLE | YES |  |  |  |
| epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| success_rate_allowed | DOUBLE | YES |  |  |  |
| success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| yards_per_play_allowed | DOUBLE | YES |  |  |  |
| yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| situation | VARCHAR | NO | PRI |  |  |
| play_category | VARCHAR | NO | PRI |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_schema_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_actual_source_coverage`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| filtered_plays | DOUBLE | YES |  |  |  |
| advanced_matched | DOUBLE | YES |  |  |  |
| advanced_team_agreement | DOUBLE | YES |  |  |  |
| pressure_eligible_plays | DOUBLE | YES |  |  |  |
| pressure_observed_plays | DOUBLE | YES |  |  |  |
| pressure_coverage | DOUBLE | YES |  |  |  |
| coverage_eligible_plays | DOUBLE | YES |  |  |  |
| coverage_observed_plays | DOUBLE | YES |  |  |  |
| coverage_coverage | DOUBLE | YES |  |  |  |
| man_zone_eligible_plays | DOUBLE | YES |  |  |  |
| man_zone_observed_plays | DOUBLE | YES |  |  |  |
| man_zone_coverage | DOUBLE | YES |  |  |  |
| time_to_throw_eligible_plays | DOUBLE | YES |  |  |  |
| time_to_throw_observed_plays | DOUBLE | YES |  |  |  |
| time_to_throw_coverage | DOUBLE | YES |  |  |  |
| pass_rushers_eligible_plays | DOUBLE | YES |  |  |  |
| pass_rushers_observed_plays | DOUBLE | YES |  |  |  |
| pass_rushers_coverage | DOUBLE | YES |  |  |  |
| box_eligible_plays | DOUBLE | YES |  |  |  |
| box_observed_plays | DOUBLE | YES |  |  |  |
| box_coverage | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_schema_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_build_manifest`

Records: 2

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| captured_at_utc | VARCHAR | YES |  |  |  |
| storage_version | VARCHAR | YES |  |  |  |
| start_season | BIGINT | YES |  |  |  |
| end_season | BIGINT | YES |  |  |  |
| season_count | BIGINT | YES |  |  |  |
| data_table_count | BIGINT | YES |  |  |  |
| total_records | BIGINT | YES |  |  |  |
| row_counts_json | VARCHAR | YES |  |  |  |
| backup_path | VARCHAR | YES |  |  |  |
| backup_sha256 | VARCHAR | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_feature_context`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| week | BIGINT | YES |  |  |  |
| game_type | VARCHAR | YES |  |  |  |
| gameday | VARCHAR | YES |  |  |  |
| gametime | VARCHAR | YES |  |  |  |
| home_team | VARCHAR | YES |  |  |  |
| away_team | VARCHAR | YES |  |  |  |
| home_score | DOUBLE | YES |  |  |  |
| away_score | DOUBLE | YES |  |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| opponent_team | VARCHAR | YES |  |  |  |
| defense_home | BOOLEAN | YES |  |  |  |
| points_allowed | DOUBLE | YES |  |  |  |
| game_order_timestamp | TIMESTAMP | YES |  |  |  |
| defense_game_number | DOUBLE | YES |  |  |  |

### `defense_feature_registry`

Records: 1724

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| feature_family | VARCHAR | NO | PRI |  |  |
| feature_name | VARCHAR | NO | PRI |  |  |
| feature_dtype | VARCHAR | YES |  |  |  |
| rolling_window | DOUBLE | YES |  |  |  |
| source_type | VARCHAR | YES |  |  |  |
| registry_version | VARCHAR | YES |  |  |  |
| current_game_excluded | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |

### `defense_history_adjusted`

Records: 23752

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| model_position | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_adj_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_completions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_carries_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_targets_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_yac_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_touches_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_attempts_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_completions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_interceptions_recorded_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_sacks_recorded_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_carries_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_rushing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_rushing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_targets_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_receptions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_yac_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_touches_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_opportunities_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_scrimmage_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_scrimmage_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adj_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_completions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_carries_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_targets_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_yac_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_touches_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_attempts_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_completions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_interceptions_recorded_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_sacks_recorded_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_carries_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_rushing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_rushing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_targets_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_receptions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_yac_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_touches_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_opportunities_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_scrimmage_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_scrimmage_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adj_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_completions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_carries_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_targets_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_yac_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_touches_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_attempts_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_completions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_interceptions_recorded_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_sacks_recorded_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_carries_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_rushing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_rushing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_targets_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_receptions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_yac_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_touches_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_opportunities_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_scrimmage_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_scrimmage_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adj_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_completions_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| def_season_adj_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| def_season_adj_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_carries_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_targets_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_yac_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_touches_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adj_passing_attempts_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_completions_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_passing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_passing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_interceptions_recorded_std | DOUBLE | YES |  |  |  |
| def_season_adj_sacks_recorded_std | DOUBLE | YES |  |  |  |
| def_season_adj_passing_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_carries_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_rushing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_rushing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_targets_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_receptions_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_yac_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_touches_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_opportunities_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_scrimmage_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_scrimmage_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adj_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adj_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_history_coverage`

Records: 38860

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| coverage_category | VARCHAR | NO | PRI |  |  |
| coverage_label | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_std | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_std | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_observed_plays | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_observed_plays | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_history_explosive`

Records: 21368

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| explosive_definition | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_explosive_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_explosive_rate_mean | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_explosive_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_explosive_rate_std | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_explosive_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_explosive_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_explosive_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_explosive_rate_mean | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_explosive_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_explosive_rate_std | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_explosive_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_explosive_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_explosive_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_explosive_rate_mean | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_explosive_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_explosive_rate_std | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_explosive_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_explosive_rate_sample_count | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_season_explosive_plays_mean | DOUBLE | YES |  |  |  |
| def_season_explosive_rate_mean | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_observed_plays_std | DOUBLE | YES |  |  |  |
| def_season_explosive_plays_std | DOUBLE | YES |  |  |  |
| def_season_explosive_rate_std | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_explosive_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_explosive_rate_sample_count | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_history_front`

Records: 14702

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| box_category | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_history_passing`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_sack_rate_mean | DOUBLE | YES |  |  |  |
| def_last_3_qb_hit_rate_mean | DOUBLE | YES |  |  |  |
| def_last_3_pressure_rate_mean | DOUBLE | YES |  |  |  |
| def_last_3_mean_pass_rushers_mean | DOUBLE | YES |  |  |  |
| def_last_3_mean_time_to_throw_mean | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_interception_rate_mean | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adot_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yac_per_completion_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_sack_rate_std | DOUBLE | YES |  |  |  |
| def_last_3_qb_hit_rate_std | DOUBLE | YES |  |  |  |
| def_last_3_pressure_rate_std | DOUBLE | YES |  |  |  |
| def_last_3_mean_pass_rushers_std | DOUBLE | YES |  |  |  |
| def_last_3_mean_time_to_throw_std | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_interception_rate_std | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adot_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yac_per_completion_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_sack_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_qb_hit_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_pressure_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_mean_pass_rushers_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_mean_time_to_throw_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_interception_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yac_per_completion_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_sack_rate_mean | DOUBLE | YES |  |  |  |
| def_last_5_qb_hit_rate_mean | DOUBLE | YES |  |  |  |
| def_last_5_pressure_rate_mean | DOUBLE | YES |  |  |  |
| def_last_5_mean_pass_rushers_mean | DOUBLE | YES |  |  |  |
| def_last_5_mean_time_to_throw_mean | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_interception_rate_mean | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adot_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yac_per_completion_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_sack_rate_std | DOUBLE | YES |  |  |  |
| def_last_5_qb_hit_rate_std | DOUBLE | YES |  |  |  |
| def_last_5_pressure_rate_std | DOUBLE | YES |  |  |  |
| def_last_5_mean_pass_rushers_std | DOUBLE | YES |  |  |  |
| def_last_5_mean_time_to_throw_std | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_interception_rate_std | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adot_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yac_per_completion_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_sack_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_qb_hit_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_pressure_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_mean_pass_rushers_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_mean_time_to_throw_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_interception_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yac_per_completion_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_sack_rate_mean | DOUBLE | YES |  |  |  |
| def_last_8_qb_hit_rate_mean | DOUBLE | YES |  |  |  |
| def_last_8_pressure_rate_mean | DOUBLE | YES |  |  |  |
| def_last_8_mean_pass_rushers_mean | DOUBLE | YES |  |  |  |
| def_last_8_mean_time_to_throw_mean | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_interception_rate_mean | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adot_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yac_per_completion_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_sack_rate_std | DOUBLE | YES |  |  |  |
| def_last_8_qb_hit_rate_std | DOUBLE | YES |  |  |  |
| def_last_8_pressure_rate_std | DOUBLE | YES |  |  |  |
| def_last_8_mean_pass_rushers_std | DOUBLE | YES |  |  |  |
| def_last_8_mean_time_to_throw_std | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_interception_rate_std | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adot_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yac_per_completion_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_sack_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_qb_hit_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_pressure_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_mean_pass_rushers_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_mean_time_to_throw_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_interception_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yac_per_completion_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_sack_rate_mean | DOUBLE | YES |  |  |  |
| def_season_qb_hit_rate_mean | DOUBLE | YES |  |  |  |
| def_season_pressure_rate_mean | DOUBLE | YES |  |  |  |
| def_season_mean_pass_rushers_mean | DOUBLE | YES |  |  |  |
| def_season_mean_time_to_throw_mean | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_interception_rate_mean | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adot_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yac_per_completion_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_season_sack_rate_std | DOUBLE | YES |  |  |  |
| def_season_qb_hit_rate_std | DOUBLE | YES |  |  |  |
| def_season_pressure_rate_std | DOUBLE | YES |  |  |  |
| def_season_mean_pass_rushers_std | DOUBLE | YES |  |  |  |
| def_season_mean_time_to_throw_std | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_std | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_interception_rate_std | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adot_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yac_per_completion_allowed_std | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_sack_rate_sample_count | DOUBLE | YES |  |  |  |
| def_season_qb_hit_rate_sample_count | DOUBLE | YES |  |  |  |
| def_season_pressure_rate_sample_count | DOUBLE | YES |  |  |  |
| def_season_mean_pass_rushers_sample_count | DOUBLE | YES |  |  |  |
| def_season_mean_time_to_throw_sample_count | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_interception_rate_sample_count | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yac_per_completion_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_sack_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_qb_hit_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_pressure_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_mean_pass_rushers_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_mean_time_to_throw_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_interception_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_adot_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_yac_per_completion_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_sack_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_qb_hit_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_pressure_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_mean_pass_rushers_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_mean_time_to_throw_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_interception_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_cpoe_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_adot_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_yac_per_completion_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_sack_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_qb_hit_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_pressure_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_mean_pass_rushers_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_mean_time_to_throw_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_interception_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_adot_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_yac_per_completion_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_sack_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_qb_hit_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_pressure_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_mean_pass_rushers_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_mean_time_to_throw_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_interception_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_cpoe_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_adot_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_yac_per_completion_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_sack_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_qb_hit_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_pressure_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_mean_pass_rushers_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_mean_time_to_throw_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_interception_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_adot_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_yac_per_completion_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_sack_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_qb_hit_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_pressure_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_mean_pass_rushers_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_mean_time_to_throw_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_interception_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_cpoe_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_adot_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_yac_per_completion_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_sack_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_qb_hit_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_pressure_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_mean_pass_rushers_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_mean_time_to_throw_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_interception_rate_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_adot_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_yac_per_completion_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_sack_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_season_qb_hit_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_season_pressure_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_season_mean_pass_rushers_observed_plays | DOUBLE | YES |  |  |  |
| def_season_mean_time_to_throw_observed_plays | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_observed_plays | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_interception_rate_observed_plays | DOUBLE | YES |  |  |  |
| def_season_cpoe_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_adot_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_yac_per_completion_allowed_observed_plays | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_history_position`

Records: 23752

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| model_position | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_completions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_3_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_carries_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_targets_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yac_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_touches_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_offensive_player_records_mean | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_interception_rate_mean | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_per_carry_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_rushing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_catch_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_per_target_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_per_reception_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_receiving_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_adot_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yac_per_reception_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_touch_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_attempts_plus_sacks_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_sack_rate_mean | DOUBLE | YES |  |  |  |
| def_last_3_points_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_passing_attempts_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_completions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_interceptions_recorded_std | DOUBLE | YES |  |  |  |
| def_last_3_sacks_recorded_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_carries_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_rushing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_targets_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_receptions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_receiving_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_receiving_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yac_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_touches_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_opportunities_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_scrimmage_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_scrimmage_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_offensive_player_records_std | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_interception_rate_std | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_per_carry_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_rushing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_catch_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_per_target_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_per_reception_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_receiving_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_adot_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yac_per_reception_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_touch_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_attempts_plus_sacks_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_sack_rate_std | DOUBLE | YES |  |  |  |
| def_last_3_points_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_offensive_player_records_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_yards_per_attempt_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_interception_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_per_carry_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_catch_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_per_target_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_receiving_yards_per_reception_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_receiving_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yac_per_reception_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_touch_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_passing_attempts_plus_sacks_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_sack_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_points_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_completions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_5_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_carries_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_targets_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yac_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_touches_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_offensive_player_records_mean | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_interception_rate_mean | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_per_carry_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_rushing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_catch_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_per_target_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_per_reception_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_receiving_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_adot_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yac_per_reception_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_touch_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_attempts_plus_sacks_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_sack_rate_mean | DOUBLE | YES |  |  |  |
| def_last_5_points_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_passing_attempts_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_completions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_interceptions_recorded_std | DOUBLE | YES |  |  |  |
| def_last_5_sacks_recorded_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_carries_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_rushing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_targets_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_receptions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_receiving_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_receiving_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yac_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_touches_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_opportunities_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_scrimmage_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_scrimmage_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_offensive_player_records_std | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_interception_rate_std | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_per_carry_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_rushing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_catch_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_per_target_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_per_reception_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_receiving_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_adot_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yac_per_reception_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_touch_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_attempts_plus_sacks_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_sack_rate_std | DOUBLE | YES |  |  |  |
| def_last_5_points_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_offensive_player_records_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_yards_per_attempt_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_interception_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_per_carry_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_catch_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_per_target_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_receiving_yards_per_reception_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_receiving_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yac_per_reception_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_touch_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_passing_attempts_plus_sacks_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_sack_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_points_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_completions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_8_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_carries_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_targets_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yac_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_touches_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_offensive_player_records_mean | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_interception_rate_mean | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_per_carry_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_rushing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_catch_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_per_target_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_per_reception_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_receiving_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_adot_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yac_per_reception_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_touch_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_attempts_plus_sacks_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_sack_rate_mean | DOUBLE | YES |  |  |  |
| def_last_8_points_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_passing_attempts_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_completions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_interceptions_recorded_std | DOUBLE | YES |  |  |  |
| def_last_8_sacks_recorded_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_carries_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_rushing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_targets_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_receptions_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_receiving_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_receiving_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yac_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_touches_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_opportunities_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_scrimmage_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_scrimmage_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_offensive_player_records_std | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_interception_rate_std | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_per_carry_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_rushing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_catch_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_per_target_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_per_reception_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_receiving_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_adot_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yac_per_reception_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_touch_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_attempts_plus_sacks_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_sack_rate_std | DOUBLE | YES |  |  |  |
| def_last_8_points_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_offensive_player_records_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_yards_per_attempt_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_interception_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_per_carry_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_catch_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_per_target_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_receiving_yards_per_reception_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_receiving_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yac_per_reception_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_touch_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_passing_attempts_plus_sacks_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_sack_rate_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_points_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_attempts_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_completions_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_passing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_passing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_interceptions_recorded_mean | DOUBLE | YES |  |  |  |
| def_season_sacks_recorded_mean | DOUBLE | YES |  |  |  |
| def_season_passing_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_carries_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_rushing_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_targets_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_receptions_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_receiving_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_receiving_air_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yac_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_touches_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_opportunities_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_scrimmage_yards_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_scrimmage_tds_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_offensive_player_records_mean | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_interception_rate_mean | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_per_carry_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_rushing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_catch_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_per_target_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_per_reception_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_receiving_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_adot_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yac_per_reception_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_touch_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_passing_attempts_plus_sacks_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_sack_rate_mean | DOUBLE | YES |  |  |  |
| def_season_points_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_passing_attempts_allowed_std | DOUBLE | YES |  |  |  |
| def_season_completions_allowed_std | DOUBLE | YES |  |  |  |
| def_season_passing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_passing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_season_interceptions_recorded_std | DOUBLE | YES |  |  |  |
| def_season_sacks_recorded_std | DOUBLE | YES |  |  |  |
| def_season_passing_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_carries_allowed_std | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_rushing_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_season_targets_allowed_std | DOUBLE | YES |  |  |  |
| def_season_receptions_allowed_std | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_receiving_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_season_receiving_air_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yac_allowed_std | DOUBLE | YES |  |  |  |
| def_season_touches_allowed_std | DOUBLE | YES |  |  |  |
| def_season_opportunities_allowed_std | DOUBLE | YES |  |  |  |
| def_season_scrimmage_yards_allowed_std | DOUBLE | YES |  |  |  |
| def_season_scrimmage_tds_allowed_std | DOUBLE | YES |  |  |  |
| def_season_offensive_player_records_std | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_allowed_std | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_interception_rate_std | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_per_carry_allowed_std | DOUBLE | YES |  |  |  |
| def_season_rushing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_catch_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_per_target_allowed_std | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_per_reception_allowed_std | DOUBLE | YES |  |  |  |
| def_season_receiving_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_adot_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yac_per_reception_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yards_per_touch_allowed_std | DOUBLE | YES |  |  |  |
| def_season_passing_attempts_plus_sacks_allowed_std | DOUBLE | YES |  |  |  |
| def_season_sack_rate_std | DOUBLE | YES |  |  |  |
| def_season_points_allowed_std | DOUBLE | YES |  |  |  |
| def_season_passing_attempts_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_completions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_interceptions_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_season_sacks_recorded_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_carries_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_rushing_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_targets_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_receptions_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_receiving_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_receiving_air_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yac_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_touches_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_opportunities_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_scrimmage_yards_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_scrimmage_tds_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_offensive_player_records_sample_count | DOUBLE | YES |  |  |  |
| def_season_completion_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_yards_per_attempt_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_interception_rate_sample_count | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_per_carry_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_catch_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_per_target_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_receiving_yards_per_reception_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_receiving_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_adot_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yac_per_reception_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yards_per_touch_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_passing_attempts_plus_sacks_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_sack_rate_sample_count | DOUBLE | YES |  |  |  |
| def_season_points_allowed_sample_count | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_history_rushing`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_per_carry_mean | DOUBLE | YES |  |  |  |
| def_last_3_rushing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_mean_defenders_in_box_mean | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_per_carry_std | DOUBLE | YES |  |  |  |
| def_last_3_rushing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_mean_defenders_in_box_std | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_per_carry_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_mean_defenders_in_box_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_per_carry_mean | DOUBLE | YES |  |  |  |
| def_last_5_rushing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_mean_defenders_in_box_mean | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_per_carry_std | DOUBLE | YES |  |  |  |
| def_last_5_rushing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_mean_defenders_in_box_std | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_per_carry_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_mean_defenders_in_box_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_per_carry_mean | DOUBLE | YES |  |  |  |
| def_last_8_rushing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_mean_defenders_in_box_mean | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_per_carry_std | DOUBLE | YES |  |  |  |
| def_last_8_rushing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_mean_defenders_in_box_std | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_per_carry_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_mean_defenders_in_box_sample_count | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_per_carry_mean | DOUBLE | YES |  |  |  |
| def_season_rushing_td_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_mean_defenders_in_box_mean | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_per_carry_std | DOUBLE | YES |  |  |  |
| def_season_rushing_td_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_mean_defenders_in_box_std | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_per_carry_sample_count | DOUBLE | YES |  |  |  |
| def_season_rushing_td_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_mean_defenders_in_box_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_per_carry_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_rushing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_mean_defenders_in_box_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_rushing_yards_per_carry_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_rushing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_mean_defenders_in_box_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_per_carry_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_rushing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_mean_defenders_in_box_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_rushing_yards_per_carry_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_rushing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_mean_defenders_in_box_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_per_carry_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_rushing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_mean_defenders_in_box_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_rushing_yards_per_carry_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_rushing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_mean_defenders_in_box_observed_plays | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_per_carry_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_rushing_td_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_mean_defenders_in_box_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_rushing_yards_per_carry_observed_plays | DOUBLE | YES |  |  |  |
| def_season_rushing_td_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_mean_defenders_in_box_observed_plays | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_history_situational`

Records: 94001

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| situation | VARCHAR | NO | PRI |  |  |
| play_category | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_mean | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_std | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_std | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_std | DOUBLE | YES |  |  |  |
| def_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_3_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_3_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_5_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_5_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_last_8_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_last_8_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_weighted_mean | DOUBLE | YES |  |  |  |
| def_season_epa_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_success_rate_allowed_observed_plays | DOUBLE | YES |  |  |  |
| def_season_yards_per_play_allowed_observed_plays | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_history_source_coverage`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| defense_team | VARCHAR | NO | PRI |  |  |
| def_prior_games | BIGINT | YES |  |  |  |
| def_last_3_filtered_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_advanced_matched_mean | DOUBLE | YES |  |  |  |
| def_last_3_advanced_team_agreement_mean | DOUBLE | YES |  |  |  |
| def_last_3_pressure_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_pressure_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_pressure_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_3_coverage_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_coverage_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_coverage_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_3_box_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_box_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_3_box_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_3_filtered_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_advanced_matched_std | DOUBLE | YES |  |  |  |
| def_last_3_advanced_team_agreement_std | DOUBLE | YES |  |  |  |
| def_last_3_pressure_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_pressure_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_pressure_coverage_std | DOUBLE | YES |  |  |  |
| def_last_3_coverage_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_coverage_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_coverage_coverage_std | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_coverage_std | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_coverage_std | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_coverage_std | DOUBLE | YES |  |  |  |
| def_last_3_box_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_box_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_3_box_coverage_std | DOUBLE | YES |  |  |  |
| def_last_3_filtered_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_advanced_matched_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_advanced_team_agreement_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_pressure_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_pressure_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_pressure_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_coverage_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_coverage_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_coverage_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_man_zone_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_time_to_throw_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_pass_rushers_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_box_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_box_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_3_box_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_filtered_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_advanced_matched_mean | DOUBLE | YES |  |  |  |
| def_last_5_advanced_team_agreement_mean | DOUBLE | YES |  |  |  |
| def_last_5_pressure_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_pressure_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_pressure_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_5_coverage_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_coverage_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_coverage_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_5_box_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_box_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_5_box_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_5_filtered_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_advanced_matched_std | DOUBLE | YES |  |  |  |
| def_last_5_advanced_team_agreement_std | DOUBLE | YES |  |  |  |
| def_last_5_pressure_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_pressure_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_pressure_coverage_std | DOUBLE | YES |  |  |  |
| def_last_5_coverage_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_coverage_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_coverage_coverage_std | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_coverage_std | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_coverage_std | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_coverage_std | DOUBLE | YES |  |  |  |
| def_last_5_box_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_box_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_5_box_coverage_std | DOUBLE | YES |  |  |  |
| def_last_5_filtered_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_advanced_matched_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_advanced_team_agreement_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_pressure_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_pressure_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_pressure_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_coverage_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_coverage_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_coverage_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_man_zone_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_time_to_throw_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_pass_rushers_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_box_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_box_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_5_box_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_filtered_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_advanced_matched_mean | DOUBLE | YES |  |  |  |
| def_last_8_advanced_team_agreement_mean | DOUBLE | YES |  |  |  |
| def_last_8_pressure_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_pressure_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_pressure_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_8_coverage_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_coverage_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_coverage_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_8_box_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_box_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_last_8_box_coverage_mean | DOUBLE | YES |  |  |  |
| def_last_8_filtered_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_advanced_matched_std | DOUBLE | YES |  |  |  |
| def_last_8_advanced_team_agreement_std | DOUBLE | YES |  |  |  |
| def_last_8_pressure_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_pressure_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_pressure_coverage_std | DOUBLE | YES |  |  |  |
| def_last_8_coverage_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_coverage_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_coverage_coverage_std | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_coverage_std | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_coverage_std | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_coverage_std | DOUBLE | YES |  |  |  |
| def_last_8_box_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_box_observed_plays_std | DOUBLE | YES |  |  |  |
| def_last_8_box_coverage_std | DOUBLE | YES |  |  |  |
| def_last_8_filtered_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_advanced_matched_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_advanced_team_agreement_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_pressure_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_pressure_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_pressure_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_coverage_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_coverage_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_coverage_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_man_zone_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_time_to_throw_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_pass_rushers_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_box_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_box_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_last_8_box_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_season_filtered_plays_mean | DOUBLE | YES |  |  |  |
| def_season_advanced_matched_mean | DOUBLE | YES |  |  |  |
| def_season_advanced_team_agreement_mean | DOUBLE | YES |  |  |  |
| def_season_pressure_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_pressure_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_season_pressure_coverage_mean | DOUBLE | YES |  |  |  |
| def_season_coverage_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_coverage_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_season_coverage_coverage_mean | DOUBLE | YES |  |  |  |
| def_season_man_zone_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_man_zone_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_season_man_zone_coverage_mean | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_coverage_mean | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_coverage_mean | DOUBLE | YES |  |  |  |
| def_season_box_eligible_plays_mean | DOUBLE | YES |  |  |  |
| def_season_box_observed_plays_mean | DOUBLE | YES |  |  |  |
| def_season_box_coverage_mean | DOUBLE | YES |  |  |  |
| def_season_filtered_plays_std | DOUBLE | YES |  |  |  |
| def_season_advanced_matched_std | DOUBLE | YES |  |  |  |
| def_season_advanced_team_agreement_std | DOUBLE | YES |  |  |  |
| def_season_pressure_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_pressure_observed_plays_std | DOUBLE | YES |  |  |  |
| def_season_pressure_coverage_std | DOUBLE | YES |  |  |  |
| def_season_coverage_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_coverage_observed_plays_std | DOUBLE | YES |  |  |  |
| def_season_coverage_coverage_std | DOUBLE | YES |  |  |  |
| def_season_man_zone_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_man_zone_observed_plays_std | DOUBLE | YES |  |  |  |
| def_season_man_zone_coverage_std | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_observed_plays_std | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_coverage_std | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_observed_plays_std | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_coverage_std | DOUBLE | YES |  |  |  |
| def_season_box_eligible_plays_std | DOUBLE | YES |  |  |  |
| def_season_box_observed_plays_std | DOUBLE | YES |  |  |  |
| def_season_box_coverage_std | DOUBLE | YES |  |  |  |
| def_season_filtered_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_advanced_matched_sample_count | DOUBLE | YES |  |  |  |
| def_season_advanced_team_agreement_sample_count | DOUBLE | YES |  |  |  |
| def_season_pressure_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_pressure_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_pressure_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_season_coverage_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_coverage_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_coverage_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_season_man_zone_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_man_zone_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_man_zone_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_time_to_throw_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_pass_rushers_coverage_sample_count | DOUBLE | YES |  |  |  |
| def_season_box_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_box_observed_plays_sample_count | DOUBLE | YES |  |  |  |
| def_season_box_coverage_sample_count | DOUBLE | YES |  |  |  |
| defense_feature_family | VARCHAR | YES |  |  |  |
| defense_history_version | VARCHAR | YES |  |  |  |
| defense_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `defense_source_manifest`

Records: 12

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| season | BIGINT | NO | PRI |  |  |
| captured_at_utc | VARCHAR | YES |  |  |  |
| season_fingerprint | VARCHAR | YES |  |  |  |
| fingerprint_version | VARCHAR | YES |  |  |  |
| source_details_json | VARCHAR | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_efficiency`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| offensive_epa_per_play | DOUBLE | YES |  |  |  |
| offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| offensive_success_rate | DOUBLE | YES |  |  |  |
| offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| offensive_yards_per_play | DOUBLE | YES |  |  |  |
| offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| touchdown_per_play_rate | DOUBLE | YES |  |  |  |
| touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| turnover_per_play_rate | DOUBLE | YES |  |  |  |
| turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| passing_epa_per_play | DOUBLE | YES |  |  |  |
| passing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| passing_success_rate | DOUBLE | YES |  |  |  |
| passing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| passing_yards_per_play | DOUBLE | YES |  |  |  |
| passing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| passing_touchdown_per_play_rate | DOUBLE | YES |  |  |  |
| passing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| rushing_epa_per_play | DOUBLE | YES |  |  |  |
| rushing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| rushing_success_rate | DOUBLE | YES |  |  |  |
| rushing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| rushing_yards_per_play | DOUBLE | YES |  |  |  |
| rushing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| rushing_touchdown_per_play_rate | DOUBLE | YES |  |  |  |
| rushing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| early_down_epa_per_play | DOUBLE | YES |  |  |  |
| early_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| early_down_success_rate | DOUBLE | YES |  |  |  |
| early_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| early_down_yards_per_play | DOUBLE | YES |  |  |  |
| early_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| early_down_touchdown_per_play_rate | DOUBLE | YES |  |  |  |
| early_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| third_down_epa_per_play | DOUBLE | YES |  |  |  |
| third_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| third_down_success_rate | DOUBLE | YES |  |  |  |
| third_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| third_down_yards_per_play | DOUBLE | YES |  |  |  |
| third_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| third_down_touchdown_per_play_rate | DOUBLE | YES |  |  |  |
| third_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| red_zone_epa_per_play | DOUBLE | YES |  |  |  |
| red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| red_zone_success_rate | DOUBLE | YES |  |  |  |
| red_zone_success_rate_sample_count | DOUBLE | YES |  |  |  |
| red_zone_yards_per_play | DOUBLE | YES |  |  |  |
| red_zone_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| red_zone_touchdown_per_play_rate | DOUBLE | YES |  |  |  |
| red_zone_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| inside_10_epa_per_play | DOUBLE | YES |  |  |  |
| inside_10_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| inside_10_success_rate | DOUBLE | YES |  |  |  |
| inside_10_success_rate_sample_count | DOUBLE | YES |  |  |  |
| inside_10_yards_per_play | DOUBLE | YES |  |  |  |
| inside_10_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| inside_10_touchdown_per_play_rate | DOUBLE | YES |  |  |  |
| inside_10_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| goal_to_go_epa_per_play | DOUBLE | YES |  |  |  |
| goal_to_go_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| goal_to_go_success_rate | DOUBLE | YES |  |  |  |
| goal_to_go_success_rate_sample_count | DOUBLE | YES |  |  |  |
| goal_to_go_yards_per_play | DOUBLE | YES |  |  |  |
| goal_to_go_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| goal_to_go_touchdown_per_play_rate | DOUBLE | YES |  |  |  |
| goal_to_go_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_offensive_line`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| ctx_ol_roster_count | DOUBLE | YES |  |  |  |
| ctx_ol_participating_count | DOUBLE | YES |  |  |  |
| ctx_ol_unknown_snap_count | DOUBLE | YES |  |  |  |
| ctx_ol_reported_out_count | DOUBLE | YES |  |  |  |
| ctx_ol_mean_offense_pct | DOUBLE | YES |  |  |  |
| ctx_ol_top_five_count | DOUBLE | YES |  |  |  |
| ctx_ol_top_five_mean_snap_share | DOUBLE | YES |  |  |  |
| ctx_ol_returning_top_five | DOUBLE | YES |  |  |  |
| ctx_ol_top_five_changes | DOUBLE | YES |  |  |  |
| ctx_ol_top_five_continuity | DOUBLE | YES |  |  |  |
| env_ol_context_observed | BOOLEAN | YES |  |  |  |
| env_ol_measurement_type | VARCHAR | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_pace`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| same_team_clock_gap_seconds_proxy | DOUBLE | YES |  |  |  |
| same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| neutral_clock_gap_seconds_proxy | DOUBLE | YES |  |  |  |
| neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| pace_measurement_type | VARCHAR | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_personnel`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_personnel_player_records | DOUBLE | YES |  |  |  |
| env_matched_injury_reports | DOUBLE | YES |  |  |  |
| env_reported_out | DOUBLE | YES |  |  |  |
| env_reported_out_sample_count | DOUBLE | YES |  |  |  |
| env_reported_doubtful | DOUBLE | YES |  |  |  |
| env_reported_doubtful_sample_count | DOUBLE | YES |  |  |  |
| env_reported_questionable | DOUBLE | YES |  |  |  |
| env_reported_questionable_sample_count | DOUBLE | YES |  |  |  |
| env_practice_limited | DOUBLE | YES |  |  |  |
| env_practice_limited_sample_count | DOUBLE | YES |  |  |  |
| env_practice_dnp | DOUBLE | YES |  |  |  |
| env_practice_dnp_sample_count | DOUBLE | YES |  |  |  |
| env_reports_before_cutoff | DOUBLE | YES |  |  |  |
| env_reports_before_cutoff_sample_count | DOUBLE | YES |  |  |  |
| env_injury_reports_observed | BOOLEAN | YES |  |  |  |
| env_personnel_scope | VARCHAR | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_schedule`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| location | VARCHAR | YES |  |  |  |
| stadium_id | VARCHAR | YES |  |  |  |
| stadium | VARCHAR | YES |  |  |  |
| roof | VARCHAR | YES |  |  |  |
| surface | VARCHAR | YES |  |  |  |
| div_game | DOUBLE | YES |  |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_team_rest_days | DOUBLE | YES |  |  |  |
| env_opponent_rest_days | DOUBLE | YES |  |  |  |
| env_designated_home | BOOLEAN | YES |  |  |  |
| env_rest_advantage_days | DOUBLE | YES |  |  |  |
| env_short_rest | BOOLEAN | YES |  |  |  |
| env_extended_rest | BOOLEAN | YES |  |  |  |
| env_bye_length_rest | BOOLEAN | YES |  |  |  |
| env_neutral_site | BOOLEAN | YES |  |  |  |
| env_true_home | BOOLEAN | YES |  |  |  |
| env_true_away | BOOLEAN | YES |  |  |  |
| game_order_timestamp | TIMESTAMP | YES |  |  |  |
| env_previous_game_away | BOOLEAN | YES |  |  |  |
| env_consecutive_away_games | BOOLEAN | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_scoring`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| team_points | DOUBLE | YES |  |  |  |
| opponent_points | DOUBLE | YES |  |  |  |
| game_total_points | DOUBLE | YES |  |  |  |
| final_score_differential | DOUBLE | YES |  |  |  |
| team_win | BOOLEAN | YES |  |  |  |
| team_loss | BOOLEAN | YES |  |  |  |
| team_tie | BOOLEAN | YES |  |  |  |
| scoring_measurement_type | VARCHAR | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_script`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| mean_play_score_differential | DOUBLE | YES |  |  |  |
| mean_play_score_differential_sample_count | DOUBLE | YES |  |  |  |
| leading_play_share | DOUBLE | YES |  |  |  |
| leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| trailing_play_share | DOUBLE | YES |  |  |  |
| trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| tied_play_share | DOUBLE | YES |  |  |  |
| tied_play_share_sample_count | DOUBLE | YES |  |  |  |
| one_score_play_share | DOUBLE | YES |  |  |  |
| one_score_play_share_sample_count | DOUBLE | YES |  |  |  |
| large_lead_play_share | DOUBLE | YES |  |  |  |
| large_lead_play_share_sample_count | DOUBLE | YES |  |  |  |
| large_deficit_play_share | DOUBLE | YES |  |  |  |
| large_deficit_play_share_sample_count | DOUBLE | YES |  |  |  |
| leading_dropback_rate | DOUBLE | YES |  |  |  |
| leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| leading_designed_rush_rate | DOUBLE | YES |  |  |  |
| leading_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| trailing_dropback_rate | DOUBLE | YES |  |  |  |
| trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| trailing_designed_rush_rate | DOUBLE | YES |  |  |  |
| trailing_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| tied_dropback_rate | DOUBLE | YES |  |  |  |
| tied_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| tied_designed_rush_rate | DOUBLE | YES |  |  |  |
| tied_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_tendencies`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| eligible_plays | DOUBLE | YES |  |  |  |
| dropback_rate | DOUBLE | YES |  |  |  |
| dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| pass_attempt_rate | DOUBLE | YES |  |  |  |
| pass_attempt_rate_sample_count | DOUBLE | YES |  |  |  |
| designed_rush_rate | DOUBLE | YES |  |  |  |
| designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| scramble_rate | DOUBLE | YES |  |  |  |
| scramble_rate_sample_count | DOUBLE | YES |  |  |  |
| shotgun_rate | DOUBLE | YES |  |  |  |
| shotgun_rate_sample_count | DOUBLE | YES |  |  |  |
| no_huddle_rate | DOUBLE | YES |  |  |  |
| no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| expected_pass_probability | DOUBLE | YES |  |  |  |
| expected_pass_probability_sample_count | DOUBLE | YES |  |  |  |
| pass_rate_over_expected_raw | DOUBLE | YES |  |  |  |
| pass_rate_over_expected_raw_sample_count | DOUBLE | YES |  |  |  |
| neutral_dropback_rate | DOUBLE | YES |  |  |  |
| neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| neutral_designed_rush_rate | DOUBLE | YES |  |  |  |
| neutral_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| early_down_dropback_rate | DOUBLE | YES |  |  |  |
| early_down_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| early_down_designed_rush_rate | DOUBLE | YES |  |  |  |
| early_down_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| red_zone_dropback_rate | DOUBLE | YES |  |  |  |
| red_zone_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| red_zone_designed_rush_rate | DOUBLE | YES |  |  |  |
| red_zone_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_volume`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| full_game_offensive_plays | DOUBLE | YES |  |  |  |
| full_game_dropbacks | DOUBLE | YES |  |  |  |
| full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| full_game_pass_attempts | DOUBLE | YES |  |  |  |
| full_game_pass_attempts_sample_count | DOUBLE | YES |  |  |  |
| full_game_designed_rushes | DOUBLE | YES |  |  |  |
| full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| full_game_scrambles | DOUBLE | YES |  |  |  |
| full_game_scrambles_sample_count | DOUBLE | YES |  |  |  |
| full_game_sacks | DOUBLE | YES |  |  |  |
| full_game_sacks_sample_count | DOUBLE | YES |  |  |  |
| competitive_offensive_plays | DOUBLE | YES |  |  |  |
| competitive_play_share | DOUBLE | YES |  |  |  |
| full_game_dropback_rate | DOUBLE | YES |  |  |  |
| full_game_designed_rush_rate | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_actual_weather`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| physical_venue_id | VARCHAR | YES |  |  |  |
| weather_exposure | VARCHAR | YES |  |  |  |
| average_temperature_f | DOUBLE | YES |  |  |  |
| average_apparent_temperature_f | DOUBLE | YES |  |  |  |
| average_humidity_pct | DOUBLE | YES |  |  |  |
| average_wind_mph | DOUBLE | YES |  |  |  |
| maximum_wind_mph | DOUBLE | YES |  |  |  |
| maximum_gust_mph | DOUBLE | YES |  |  |  |
| total_precipitation_mm | DOUBLE | YES |  |  |  |
| total_rain_mm | DOUBLE | YES |  |  |  |
| total_snowfall_cm | DOUBLE | YES |  |  |  |
| coverage_pct | DOUBLE | YES |  |  |  |
| weather_data_type | VARCHAR | YES |  |  |  |
| weather_provider | VARCHAR | YES |  |  |  |
| weather_model | VARCHAR | YES |  |  |  |
| env_weather_observed | BOOLEAN | YES |  |  |  |
| env_freezing_weather | BOOLEAN | YES |  |  |  |
| env_cold_weather | BOOLEAN | YES |  |  |  |
| env_hot_weather | BOOLEAN | YES |  |  |  |
| env_strong_wind | BOOLEAN | YES |  |  |  |
| env_very_strong_wind | BOOLEAN | YES |  |  |  |
| env_precipitation_present | BOOLEAN | YES |  |  |  |
| env_snowfall_present | BOOLEAN | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_build_manifest`

Records: 2

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| captured_at_utc | VARCHAR | YES |  |  |  |
| storage_version | VARCHAR | YES |  |  |  |
| start_season | DOUBLE | YES |  |  |  |
| end_season | DOUBLE | YES |  |  |  |
| season_count | DOUBLE | YES |  |  |  |
| data_table_count | DOUBLE | YES |  |  |  |
| total_records | DOUBLE | YES |  |  |  |
| row_counts_json | VARCHAR | YES |  |  |  |
| backup_path | VARCHAR | YES |  |  |  |
| backup_sha256 | VARCHAR | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_feature_context`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| week | BIGINT | YES |  |  |  |
| game_type | VARCHAR | YES |  |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| opponent_team | VARCHAR | YES |  |  |  |
| offense_home | BOOLEAN | YES |  |  |  |
| game_order_timestamp | TIMESTAMP | YES |  |  |  |
| offense_game_number | BIGINT | YES |  |  |  |
| team_points | DOUBLE | YES |  |  |  |
| opponent_points | DOUBLE | YES |  |  |  |
| game_total_points | DOUBLE | YES |  |  |  |
| final_score_differential | DOUBLE | YES |  |  |  |

### `environment_feature_registry`

Records: 2296

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| feature_family | VARCHAR | NO | PRI |  |  |
| feature_name | VARCHAR | NO | PRI |  |  |
| feature_dtype | VARCHAR | YES |  |  |  |
| registry_version | VARCHAR | YES |  |  |  |
| current_game_excluded | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_efficiency`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_3_offensive_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_offensive_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_offensive_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_turnover_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_passing_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_passing_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_passing_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_passing_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_rushing_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_rushing_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_rushing_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_rushing_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_third_down_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_third_down_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_third_down_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_third_down_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_3_offensive_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_offensive_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_offensive_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_turnover_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_passing_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_passing_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_passing_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_passing_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_rushing_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_rushing_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_rushing_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_rushing_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_early_down_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_early_down_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_early_down_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_early_down_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_third_down_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_third_down_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_third_down_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_third_down_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_passing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_passing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_passing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_passing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_rushing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_rushing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_rushing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_rushing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_early_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_early_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_early_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_early_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_third_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_third_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_third_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_third_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_offensive_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_offensive_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_offensive_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_turnover_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_passing_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_passing_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_passing_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_passing_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_rushing_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_rushing_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_rushing_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_rushing_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_third_down_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_third_down_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_third_down_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_third_down_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_offensive_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_offensive_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_offensive_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_turnover_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_passing_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_passing_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_passing_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_passing_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_rushing_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_rushing_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_rushing_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_rushing_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_early_down_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_early_down_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_early_down_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_early_down_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_third_down_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_third_down_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_third_down_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_third_down_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_inside_10_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_goal_to_go_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_5_offensive_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_offensive_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_offensive_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_turnover_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_passing_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_passing_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_passing_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_passing_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_rushing_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_rushing_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_rushing_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_rushing_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_third_down_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_third_down_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_third_down_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_third_down_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_5_offensive_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_offensive_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_offensive_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_turnover_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_passing_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_passing_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_passing_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_passing_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_rushing_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_rushing_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_rushing_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_rushing_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_early_down_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_early_down_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_early_down_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_early_down_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_third_down_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_third_down_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_third_down_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_third_down_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_passing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_passing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_passing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_passing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_rushing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_rushing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_rushing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_rushing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_early_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_early_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_early_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_early_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_third_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_third_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_third_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_third_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_offensive_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_offensive_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_offensive_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_turnover_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_passing_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_passing_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_passing_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_passing_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_rushing_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_rushing_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_rushing_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_rushing_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_third_down_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_third_down_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_third_down_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_third_down_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_offensive_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_offensive_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_offensive_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_turnover_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_passing_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_passing_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_passing_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_passing_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_rushing_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_rushing_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_rushing_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_rushing_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_early_down_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_early_down_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_early_down_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_early_down_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_third_down_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_third_down_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_third_down_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_third_down_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_inside_10_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_goal_to_go_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_8_offensive_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_offensive_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_offensive_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_turnover_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_passing_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_passing_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_passing_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_passing_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_rushing_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_rushing_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_rushing_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_rushing_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_third_down_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_third_down_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_third_down_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_third_down_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_success_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_8_offensive_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_offensive_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_offensive_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_turnover_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_passing_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_passing_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_passing_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_passing_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_rushing_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_rushing_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_rushing_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_rushing_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_early_down_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_early_down_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_early_down_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_early_down_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_third_down_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_third_down_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_third_down_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_third_down_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_success_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_passing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_passing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_passing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_passing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_rushing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_rushing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_rushing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_rushing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_early_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_early_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_early_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_early_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_third_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_third_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_third_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_third_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_offensive_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_offensive_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_offensive_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_turnover_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_passing_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_passing_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_passing_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_passing_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_rushing_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_rushing_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_rushing_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_rushing_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_third_down_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_third_down_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_third_down_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_third_down_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_offensive_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_offensive_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_offensive_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_turnover_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_passing_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_passing_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_passing_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_passing_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_rushing_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_rushing_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_rushing_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_rushing_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_early_down_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_early_down_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_early_down_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_early_down_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_third_down_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_third_down_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_third_down_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_third_down_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_inside_10_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_goal_to_go_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_season_offensive_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_offensive_success_rate_mean | DOUBLE | YES |  |  |  |
| env_season_offensive_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_turnover_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_passing_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_passing_success_rate_mean | DOUBLE | YES |  |  |  |
| env_season_passing_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_passing_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_rushing_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_rushing_success_rate_mean | DOUBLE | YES |  |  |  |
| env_season_rushing_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_rushing_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_success_rate_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_third_down_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_third_down_success_rate_mean | DOUBLE | YES |  |  |  |
| env_season_third_down_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_third_down_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_success_rate_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_inside_10_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_inside_10_success_rate_mean | DOUBLE | YES |  |  |  |
| env_season_inside_10_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_inside_10_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_epa_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_success_rate_mean | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_yards_per_play_mean | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_touchdown_per_play_rate_mean | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_season_offensive_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_season_offensive_success_rate_std | DOUBLE | YES |  |  |  |
| env_season_offensive_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_season_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_turnover_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_passing_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_season_passing_success_rate_std | DOUBLE | YES |  |  |  |
| env_season_passing_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_season_passing_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_rushing_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_season_rushing_success_rate_std | DOUBLE | YES |  |  |  |
| env_season_rushing_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_season_rushing_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_early_down_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_season_early_down_success_rate_std | DOUBLE | YES |  |  |  |
| env_season_early_down_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_season_early_down_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_third_down_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_season_third_down_success_rate_std | DOUBLE | YES |  |  |  |
| env_season_third_down_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_season_third_down_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_red_zone_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_season_red_zone_success_rate_std | DOUBLE | YES |  |  |  |
| env_season_red_zone_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_season_red_zone_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_inside_10_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_season_inside_10_success_rate_std | DOUBLE | YES |  |  |  |
| env_season_inside_10_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_season_inside_10_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_epa_per_play_std | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_success_rate_std | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_yards_per_play_std | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_touchdown_per_play_rate_std | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_season_offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_passing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_passing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_passing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_passing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_rushing_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_rushing_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_rushing_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_rushing_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_early_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_early_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_early_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_early_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_third_down_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_third_down_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_third_down_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_third_down_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_red_zone_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_red_zone_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_red_zone_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_inside_10_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_inside_10_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_inside_10_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_inside_10_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_success_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_touchdown_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_offensive_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_offensive_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_offensive_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_turnover_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_passing_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_passing_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_passing_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_passing_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_rushing_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_rushing_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_rushing_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_rushing_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_third_down_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_third_down_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_third_down_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_third_down_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_inside_10_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_inside_10_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_inside_10_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_inside_10_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_epa_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_success_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_yards_per_play_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_touchdown_per_play_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_offensive_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_offensive_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_offensive_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_turnover_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_passing_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_passing_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_passing_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_passing_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_rushing_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_rushing_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_rushing_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_rushing_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_early_down_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_early_down_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_early_down_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_early_down_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_third_down_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_third_down_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_third_down_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_third_down_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_red_zone_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_red_zone_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_red_zone_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_red_zone_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_inside_10_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_inside_10_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_inside_10_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_inside_10_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_epa_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_success_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_yards_per_play_observed_plays | DOUBLE | YES |  |  |  |
| env_season_goal_to_go_touchdown_per_play_rate_observed_plays | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_offensive_line`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_ctx_ol_roster_count_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_participating_count_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_unknown_snap_count_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_reported_out_count_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_mean_offense_pct_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_count_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_mean_snap_share_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_returning_top_five_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_changes_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_continuity_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_ol_context_observed_mean | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_roster_count_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_participating_count_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_unknown_snap_count_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_reported_out_count_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_mean_offense_pct_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_count_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_mean_snap_share_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_returning_top_five_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_changes_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_continuity_std | DOUBLE | YES |  |  |  |
| env_last_3_env_ol_context_observed_std | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_roster_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_participating_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_unknown_snap_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_reported_out_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_mean_offense_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_mean_snap_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_returning_top_five_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_changes_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_ctx_ol_top_five_continuity_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_ol_context_observed_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_roster_count_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_participating_count_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_unknown_snap_count_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_reported_out_count_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_mean_offense_pct_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_count_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_mean_snap_share_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_returning_top_five_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_changes_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_continuity_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_ol_context_observed_mean | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_roster_count_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_participating_count_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_unknown_snap_count_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_reported_out_count_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_mean_offense_pct_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_count_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_mean_snap_share_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_returning_top_five_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_changes_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_continuity_std | DOUBLE | YES |  |  |  |
| env_last_5_env_ol_context_observed_std | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_roster_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_participating_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_unknown_snap_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_reported_out_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_mean_offense_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_mean_snap_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_returning_top_five_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_changes_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_ctx_ol_top_five_continuity_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_ol_context_observed_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_roster_count_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_participating_count_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_unknown_snap_count_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_reported_out_count_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_mean_offense_pct_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_count_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_mean_snap_share_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_returning_top_five_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_changes_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_continuity_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_ol_context_observed_mean | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_roster_count_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_participating_count_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_unknown_snap_count_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_reported_out_count_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_mean_offense_pct_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_count_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_mean_snap_share_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_returning_top_five_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_changes_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_continuity_std | DOUBLE | YES |  |  |  |
| env_last_8_env_ol_context_observed_std | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_roster_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_participating_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_unknown_snap_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_reported_out_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_mean_offense_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_count_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_mean_snap_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_returning_top_five_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_changes_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_ctx_ol_top_five_continuity_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_ol_context_observed_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_roster_count_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_participating_count_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_unknown_snap_count_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_reported_out_count_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_mean_offense_pct_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_count_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_mean_snap_share_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_returning_top_five_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_changes_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_continuity_mean | DOUBLE | YES |  |  |  |
| env_season_env_ol_context_observed_mean | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_roster_count_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_participating_count_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_unknown_snap_count_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_reported_out_count_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_mean_offense_pct_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_count_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_mean_snap_share_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_returning_top_five_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_changes_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_continuity_std | DOUBLE | YES |  |  |  |
| env_season_env_ol_context_observed_std | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_roster_count_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_participating_count_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_unknown_snap_count_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_reported_out_count_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_mean_offense_pct_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_count_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_mean_snap_share_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_returning_top_five_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_changes_sample_count | DOUBLE | YES |  |  |  |
| env_season_ctx_ol_top_five_continuity_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_ol_context_observed_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_opponent`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| opponent_team | VARCHAR | YES |  |  |  |
| opp_volume_env_last_3_full_game_offensive_plays_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_3_full_game_offensive_plays_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_3_full_game_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_offensive_plays_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_offensive_plays_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_offensive_plays_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_offensive_plays_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_offensive_plays_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_offensive_plays_std | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_last_3_full_game_dropbacks_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_3_full_game_dropbacks_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_3_full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_dropbacks_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_dropbacks_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_dropbacks_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_dropbacks_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_dropbacks_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_dropbacks_std | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_last_3_full_game_designed_rushes_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_3_full_game_designed_rushes_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_3_full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_designed_rushes_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_designed_rushes_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_5_full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_designed_rushes_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_designed_rushes_std | DOUBLE | YES |  |  |  |
| opp_volume_env_last_8_full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_designed_rushes_mean | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_designed_rushes_std | DOUBLE | YES |  |  |  |
| opp_volume_env_season_full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| opp_pace_env_last_3_same_team_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| opp_pace_env_last_3_same_team_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| opp_pace_env_last_3_same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| opp_pace_env_last_5_same_team_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| opp_pace_env_last_5_same_team_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| opp_pace_env_last_5_same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| opp_pace_env_last_8_same_team_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| opp_pace_env_last_8_same_team_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| opp_pace_env_last_8_same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| opp_pace_env_season_same_team_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| opp_pace_env_season_same_team_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| opp_pace_env_season_same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| opp_pace_env_last_3_neutral_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| opp_pace_env_last_3_neutral_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| opp_pace_env_last_3_neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| opp_pace_env_last_5_neutral_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| opp_pace_env_last_5_neutral_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| opp_pace_env_last_5_neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| opp_pace_env_last_8_neutral_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| opp_pace_env_last_8_neutral_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| opp_pace_env_last_8_neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| opp_pace_env_season_neutral_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| opp_pace_env_season_neutral_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| opp_pace_env_season_neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_neutral_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_neutral_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_neutral_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_neutral_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_neutral_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_neutral_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_neutral_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_neutral_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_no_huddle_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_no_huddle_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_3_no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_no_huddle_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_no_huddle_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_5_no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_no_huddle_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_no_huddle_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_last_8_no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_no_huddle_rate_mean | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_no_huddle_rate_std | DOUBLE | YES |  |  |  |
| opp_tendencies_env_season_no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_leading_play_share_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_leading_play_share_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_leading_play_share_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_leading_play_share_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_leading_play_share_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_leading_play_share_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_season_leading_play_share_mean | DOUBLE | YES |  |  |  |
| opp_script_env_season_leading_play_share_std | DOUBLE | YES |  |  |  |
| opp_script_env_season_leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_trailing_play_share_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_trailing_play_share_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_trailing_play_share_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_trailing_play_share_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_trailing_play_share_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_trailing_play_share_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_season_trailing_play_share_mean | DOUBLE | YES |  |  |  |
| opp_script_env_season_trailing_play_share_std | DOUBLE | YES |  |  |  |
| opp_script_env_season_trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_leading_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_leading_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_leading_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_leading_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_leading_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_leading_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_season_leading_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_script_env_season_leading_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_script_env_season_leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_trailing_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_trailing_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_3_trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_trailing_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_trailing_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_5_trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_trailing_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_trailing_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_script_env_last_8_trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_script_env_season_trailing_dropback_rate_mean | DOUBLE | YES |  |  |  |
| opp_script_env_season_trailing_dropback_rate_std | DOUBLE | YES |  |  |  |
| opp_script_env_season_trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_epa_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_epa_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_epa_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_epa_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_epa_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_epa_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_epa_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_epa_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_success_rate_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_success_rate_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_success_rate_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_success_rate_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_success_rate_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_success_rate_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_success_rate_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_success_rate_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_success_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_yards_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_yards_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_yards_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_yards_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_yards_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_yards_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_yards_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_yards_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_offensive_yards_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_red_zone_epa_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_red_zone_epa_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_red_zone_epa_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_red_zone_epa_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_red_zone_epa_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_red_zone_epa_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_red_zone_epa_per_play_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_red_zone_epa_per_play_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_red_zone_epa_per_play_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_turnover_per_play_rate_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_turnover_per_play_rate_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_3_turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_turnover_per_play_rate_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_turnover_per_play_rate_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_5_turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_turnover_per_play_rate_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_turnover_per_play_rate_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_last_8_turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_turnover_per_play_rate_mean | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_turnover_per_play_rate_std | DOUBLE | YES |  |  |  |
| opp_efficiency_env_season_turnover_per_play_rate_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_team_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_team_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_team_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_team_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_team_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_team_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_team_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_team_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_team_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_team_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_team_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_team_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_opponent_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_opponent_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_opponent_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_opponent_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_opponent_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_opponent_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_opponent_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_opponent_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_opponent_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_opponent_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_opponent_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_opponent_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_game_total_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_game_total_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_3_game_total_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_game_total_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_game_total_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_5_game_total_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_game_total_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_game_total_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_last_8_game_total_points_sample_count | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_game_total_points_mean | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_game_total_points_std | DOUBLE | YES |  |  |  |
| opp_scoring_env_season_game_total_points_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_pace`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_3_same_team_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| env_last_3_neutral_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| env_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_3_same_team_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| env_last_3_neutral_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| env_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_same_team_clock_gap_seconds_proxy_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_neutral_clock_gap_seconds_proxy_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_same_team_clock_gap_seconds_proxy_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_neutral_clock_gap_seconds_proxy_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_5_same_team_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| env_last_5_neutral_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_5_same_team_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| env_last_5_neutral_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_same_team_clock_gap_seconds_proxy_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_neutral_clock_gap_seconds_proxy_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_same_team_clock_gap_seconds_proxy_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_neutral_clock_gap_seconds_proxy_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_8_same_team_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| env_last_8_neutral_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_8_same_team_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| env_last_8_neutral_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_same_team_clock_gap_seconds_proxy_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_neutral_clock_gap_seconds_proxy_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_same_team_clock_gap_seconds_proxy_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_neutral_clock_gap_seconds_proxy_observed_plays | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_season_same_team_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| env_season_neutral_clock_gap_seconds_proxy_mean | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_season_same_team_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| env_season_neutral_clock_gap_seconds_proxy_std | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_season_same_team_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| env_season_neutral_clock_gap_seconds_proxy_sample_count | DOUBLE | YES |  |  |  |
| env_season_same_team_clock_gap_seconds_proxy_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_neutral_clock_gap_seconds_proxy_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_same_team_clock_gap_seconds_proxy_observed_plays | DOUBLE | YES |  |  |  |
| env_season_neutral_clock_gap_seconds_proxy_observed_plays | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_personnel`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_env_personnel_player_records_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_matched_injury_reports_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_out_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_doubtful_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_questionable_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_practice_limited_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_practice_dnp_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_reports_before_cutoff_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_injury_reports_observed_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_personnel_player_records_std | DOUBLE | YES |  |  |  |
| env_last_3_env_matched_injury_reports_std | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_out_std | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_doubtful_std | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_questionable_std | DOUBLE | YES |  |  |  |
| env_last_3_env_practice_limited_std | DOUBLE | YES |  |  |  |
| env_last_3_env_practice_dnp_std | DOUBLE | YES |  |  |  |
| env_last_3_env_reports_before_cutoff_std | DOUBLE | YES |  |  |  |
| env_last_3_env_injury_reports_observed_std | DOUBLE | YES |  |  |  |
| env_last_3_env_personnel_player_records_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_matched_injury_reports_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_out_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_doubtful_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_reported_questionable_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_practice_limited_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_practice_dnp_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_reports_before_cutoff_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_injury_reports_observed_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_personnel_player_records_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_matched_injury_reports_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_out_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_doubtful_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_questionable_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_practice_limited_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_practice_dnp_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_reports_before_cutoff_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_injury_reports_observed_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_personnel_player_records_std | DOUBLE | YES |  |  |  |
| env_last_5_env_matched_injury_reports_std | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_out_std | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_doubtful_std | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_questionable_std | DOUBLE | YES |  |  |  |
| env_last_5_env_practice_limited_std | DOUBLE | YES |  |  |  |
| env_last_5_env_practice_dnp_std | DOUBLE | YES |  |  |  |
| env_last_5_env_reports_before_cutoff_std | DOUBLE | YES |  |  |  |
| env_last_5_env_injury_reports_observed_std | DOUBLE | YES |  |  |  |
| env_last_5_env_personnel_player_records_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_matched_injury_reports_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_out_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_doubtful_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_reported_questionable_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_practice_limited_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_practice_dnp_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_reports_before_cutoff_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_injury_reports_observed_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_personnel_player_records_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_matched_injury_reports_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_out_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_doubtful_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_questionable_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_practice_limited_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_practice_dnp_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_reports_before_cutoff_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_injury_reports_observed_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_personnel_player_records_std | DOUBLE | YES |  |  |  |
| env_last_8_env_matched_injury_reports_std | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_out_std | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_doubtful_std | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_questionable_std | DOUBLE | YES |  |  |  |
| env_last_8_env_practice_limited_std | DOUBLE | YES |  |  |  |
| env_last_8_env_practice_dnp_std | DOUBLE | YES |  |  |  |
| env_last_8_env_reports_before_cutoff_std | DOUBLE | YES |  |  |  |
| env_last_8_env_injury_reports_observed_std | DOUBLE | YES |  |  |  |
| env_last_8_env_personnel_player_records_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_matched_injury_reports_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_out_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_doubtful_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_reported_questionable_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_practice_limited_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_practice_dnp_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_reports_before_cutoff_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_injury_reports_observed_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_personnel_player_records_mean | DOUBLE | YES |  |  |  |
| env_season_env_matched_injury_reports_mean | DOUBLE | YES |  |  |  |
| env_season_env_reported_out_mean | DOUBLE | YES |  |  |  |
| env_season_env_reported_doubtful_mean | DOUBLE | YES |  |  |  |
| env_season_env_reported_questionable_mean | DOUBLE | YES |  |  |  |
| env_season_env_practice_limited_mean | DOUBLE | YES |  |  |  |
| env_season_env_practice_dnp_mean | DOUBLE | YES |  |  |  |
| env_season_env_reports_before_cutoff_mean | DOUBLE | YES |  |  |  |
| env_season_env_injury_reports_observed_mean | DOUBLE | YES |  |  |  |
| env_season_env_personnel_player_records_std | DOUBLE | YES |  |  |  |
| env_season_env_matched_injury_reports_std | DOUBLE | YES |  |  |  |
| env_season_env_reported_out_std | DOUBLE | YES |  |  |  |
| env_season_env_reported_doubtful_std | DOUBLE | YES |  |  |  |
| env_season_env_reported_questionable_std | DOUBLE | YES |  |  |  |
| env_season_env_practice_limited_std | DOUBLE | YES |  |  |  |
| env_season_env_practice_dnp_std | DOUBLE | YES |  |  |  |
| env_season_env_reports_before_cutoff_std | DOUBLE | YES |  |  |  |
| env_season_env_injury_reports_observed_std | DOUBLE | YES |  |  |  |
| env_season_env_personnel_player_records_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_matched_injury_reports_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_reported_out_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_reported_doubtful_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_reported_questionable_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_practice_limited_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_practice_dnp_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_reports_before_cutoff_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_injury_reports_observed_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_schedule`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_div_game_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_team_rest_days_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_opponent_rest_days_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_designated_home_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_rest_advantage_days_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_short_rest_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_extended_rest_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_bye_length_rest_mean | DOUBLE | YES |  |  |  |
| env_last_3_div_game_std | DOUBLE | YES |  |  |  |
| env_last_3_env_team_rest_days_std | DOUBLE | YES |  |  |  |
| env_last_3_env_opponent_rest_days_std | DOUBLE | YES |  |  |  |
| env_last_3_env_designated_home_std | DOUBLE | YES |  |  |  |
| env_last_3_env_rest_advantage_days_std | DOUBLE | YES |  |  |  |
| env_last_3_env_short_rest_std | DOUBLE | YES |  |  |  |
| env_last_3_env_extended_rest_std | DOUBLE | YES |  |  |  |
| env_last_3_env_bye_length_rest_std | DOUBLE | YES |  |  |  |
| env_last_3_div_game_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_team_rest_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_opponent_rest_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_designated_home_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_rest_advantage_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_short_rest_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_extended_rest_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_bye_length_rest_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_div_game_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_team_rest_days_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_opponent_rest_days_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_designated_home_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_rest_advantage_days_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_short_rest_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_extended_rest_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_bye_length_rest_mean | DOUBLE | YES |  |  |  |
| env_last_5_div_game_std | DOUBLE | YES |  |  |  |
| env_last_5_env_team_rest_days_std | DOUBLE | YES |  |  |  |
| env_last_5_env_opponent_rest_days_std | DOUBLE | YES |  |  |  |
| env_last_5_env_designated_home_std | DOUBLE | YES |  |  |  |
| env_last_5_env_rest_advantage_days_std | DOUBLE | YES |  |  |  |
| env_last_5_env_short_rest_std | DOUBLE | YES |  |  |  |
| env_last_5_env_extended_rest_std | DOUBLE | YES |  |  |  |
| env_last_5_env_bye_length_rest_std | DOUBLE | YES |  |  |  |
| env_last_5_div_game_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_team_rest_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_opponent_rest_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_designated_home_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_rest_advantage_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_short_rest_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_extended_rest_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_bye_length_rest_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_div_game_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_team_rest_days_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_opponent_rest_days_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_designated_home_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_rest_advantage_days_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_short_rest_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_extended_rest_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_bye_length_rest_mean | DOUBLE | YES |  |  |  |
| env_last_8_div_game_std | DOUBLE | YES |  |  |  |
| env_last_8_env_team_rest_days_std | DOUBLE | YES |  |  |  |
| env_last_8_env_opponent_rest_days_std | DOUBLE | YES |  |  |  |
| env_last_8_env_designated_home_std | DOUBLE | YES |  |  |  |
| env_last_8_env_rest_advantage_days_std | DOUBLE | YES |  |  |  |
| env_last_8_env_short_rest_std | DOUBLE | YES |  |  |  |
| env_last_8_env_extended_rest_std | DOUBLE | YES |  |  |  |
| env_last_8_env_bye_length_rest_std | DOUBLE | YES |  |  |  |
| env_last_8_div_game_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_team_rest_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_opponent_rest_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_designated_home_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_rest_advantage_days_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_short_rest_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_extended_rest_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_bye_length_rest_sample_count | DOUBLE | YES |  |  |  |
| env_season_div_game_mean | DOUBLE | YES |  |  |  |
| env_season_env_team_rest_days_mean | DOUBLE | YES |  |  |  |
| env_season_env_opponent_rest_days_mean | DOUBLE | YES |  |  |  |
| env_season_env_designated_home_mean | DOUBLE | YES |  |  |  |
| env_season_env_rest_advantage_days_mean | DOUBLE | YES |  |  |  |
| env_season_env_short_rest_mean | DOUBLE | YES |  |  |  |
| env_season_env_extended_rest_mean | DOUBLE | YES |  |  |  |
| env_season_env_bye_length_rest_mean | DOUBLE | YES |  |  |  |
| env_season_div_game_std | DOUBLE | YES |  |  |  |
| env_season_env_team_rest_days_std | DOUBLE | YES |  |  |  |
| env_season_env_opponent_rest_days_std | DOUBLE | YES |  |  |  |
| env_season_env_designated_home_std | DOUBLE | YES |  |  |  |
| env_season_env_rest_advantage_days_std | DOUBLE | YES |  |  |  |
| env_season_env_short_rest_std | DOUBLE | YES |  |  |  |
| env_season_env_extended_rest_std | DOUBLE | YES |  |  |  |
| env_season_env_bye_length_rest_std | DOUBLE | YES |  |  |  |
| env_season_div_game_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_team_rest_days_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_opponent_rest_days_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_designated_home_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_rest_advantage_days_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_short_rest_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_extended_rest_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_bye_length_rest_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_scoring`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_team_points_mean | DOUBLE | YES |  |  |  |
| env_last_3_opponent_points_mean | DOUBLE | YES |  |  |  |
| env_last_3_game_total_points_mean | DOUBLE | YES |  |  |  |
| env_last_3_final_score_differential_mean | DOUBLE | YES |  |  |  |
| env_last_3_team_win_mean | DOUBLE | YES |  |  |  |
| env_last_3_team_loss_mean | DOUBLE | YES |  |  |  |
| env_last_3_team_tie_mean | DOUBLE | YES |  |  |  |
| env_last_3_team_points_std | DOUBLE | YES |  |  |  |
| env_last_3_opponent_points_std | DOUBLE | YES |  |  |  |
| env_last_3_game_total_points_std | DOUBLE | YES |  |  |  |
| env_last_3_final_score_differential_std | DOUBLE | YES |  |  |  |
| env_last_3_team_win_std | DOUBLE | YES |  |  |  |
| env_last_3_team_loss_std | DOUBLE | YES |  |  |  |
| env_last_3_team_tie_std | DOUBLE | YES |  |  |  |
| env_last_3_team_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_opponent_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_game_total_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_final_score_differential_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_team_win_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_team_loss_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_team_tie_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_team_points_mean | DOUBLE | YES |  |  |  |
| env_last_5_opponent_points_mean | DOUBLE | YES |  |  |  |
| env_last_5_game_total_points_mean | DOUBLE | YES |  |  |  |
| env_last_5_final_score_differential_mean | DOUBLE | YES |  |  |  |
| env_last_5_team_win_mean | DOUBLE | YES |  |  |  |
| env_last_5_team_loss_mean | DOUBLE | YES |  |  |  |
| env_last_5_team_tie_mean | DOUBLE | YES |  |  |  |
| env_last_5_team_points_std | DOUBLE | YES |  |  |  |
| env_last_5_opponent_points_std | DOUBLE | YES |  |  |  |
| env_last_5_game_total_points_std | DOUBLE | YES |  |  |  |
| env_last_5_final_score_differential_std | DOUBLE | YES |  |  |  |
| env_last_5_team_win_std | DOUBLE | YES |  |  |  |
| env_last_5_team_loss_std | DOUBLE | YES |  |  |  |
| env_last_5_team_tie_std | DOUBLE | YES |  |  |  |
| env_last_5_team_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_opponent_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_game_total_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_final_score_differential_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_team_win_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_team_loss_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_team_tie_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_team_points_mean | DOUBLE | YES |  |  |  |
| env_last_8_opponent_points_mean | DOUBLE | YES |  |  |  |
| env_last_8_game_total_points_mean | DOUBLE | YES |  |  |  |
| env_last_8_final_score_differential_mean | DOUBLE | YES |  |  |  |
| env_last_8_team_win_mean | DOUBLE | YES |  |  |  |
| env_last_8_team_loss_mean | DOUBLE | YES |  |  |  |
| env_last_8_team_tie_mean | DOUBLE | YES |  |  |  |
| env_last_8_team_points_std | DOUBLE | YES |  |  |  |
| env_last_8_opponent_points_std | DOUBLE | YES |  |  |  |
| env_last_8_game_total_points_std | DOUBLE | YES |  |  |  |
| env_last_8_final_score_differential_std | DOUBLE | YES |  |  |  |
| env_last_8_team_win_std | DOUBLE | YES |  |  |  |
| env_last_8_team_loss_std | DOUBLE | YES |  |  |  |
| env_last_8_team_tie_std | DOUBLE | YES |  |  |  |
| env_last_8_team_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_opponent_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_game_total_points_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_final_score_differential_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_team_win_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_team_loss_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_team_tie_sample_count | DOUBLE | YES |  |  |  |
| env_season_team_points_mean | DOUBLE | YES |  |  |  |
| env_season_opponent_points_mean | DOUBLE | YES |  |  |  |
| env_season_game_total_points_mean | DOUBLE | YES |  |  |  |
| env_season_final_score_differential_mean | DOUBLE | YES |  |  |  |
| env_season_team_win_mean | DOUBLE | YES |  |  |  |
| env_season_team_loss_mean | DOUBLE | YES |  |  |  |
| env_season_team_tie_mean | DOUBLE | YES |  |  |  |
| env_season_team_points_std | DOUBLE | YES |  |  |  |
| env_season_opponent_points_std | DOUBLE | YES |  |  |  |
| env_season_game_total_points_std | DOUBLE | YES |  |  |  |
| env_season_final_score_differential_std | DOUBLE | YES |  |  |  |
| env_season_team_win_std | DOUBLE | YES |  |  |  |
| env_season_team_loss_std | DOUBLE | YES |  |  |  |
| env_season_team_tie_std | DOUBLE | YES |  |  |  |
| env_season_team_points_sample_count | DOUBLE | YES |  |  |  |
| env_season_opponent_points_sample_count | DOUBLE | YES |  |  |  |
| env_season_game_total_points_sample_count | DOUBLE | YES |  |  |  |
| env_season_final_score_differential_sample_count | DOUBLE | YES |  |  |  |
| env_season_team_win_sample_count | DOUBLE | YES |  |  |  |
| env_season_team_loss_sample_count | DOUBLE | YES |  |  |  |
| env_season_team_tie_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_script`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_3_mean_play_score_differential_mean | DOUBLE | YES |  |  |  |
| env_last_3_leading_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_3_trailing_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_3_tied_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_3_one_score_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_3_large_lead_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_3_large_deficit_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_3_leading_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_leading_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_trailing_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_trailing_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_tied_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_tied_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_3_mean_play_score_differential_std | DOUBLE | YES |  |  |  |
| env_last_3_leading_play_share_std | DOUBLE | YES |  |  |  |
| env_last_3_trailing_play_share_std | DOUBLE | YES |  |  |  |
| env_last_3_tied_play_share_std | DOUBLE | YES |  |  |  |
| env_last_3_one_score_play_share_std | DOUBLE | YES |  |  |  |
| env_last_3_large_lead_play_share_std | DOUBLE | YES |  |  |  |
| env_last_3_large_deficit_play_share_std | DOUBLE | YES |  |  |  |
| env_last_3_leading_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_leading_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_trailing_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_trailing_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_tied_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_tied_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_mean_play_score_differential_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_tied_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_one_score_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_large_lead_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_large_deficit_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_leading_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_trailing_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_tied_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_tied_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_mean_play_score_differential_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_leading_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_trailing_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_tied_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_one_score_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_large_lead_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_large_deficit_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_leading_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_leading_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_trailing_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_trailing_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_tied_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_tied_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_mean_play_score_differential_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_leading_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_trailing_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_tied_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_one_score_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_large_lead_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_large_deficit_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_leading_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_leading_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_trailing_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_trailing_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_tied_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_tied_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_5_mean_play_score_differential_mean | DOUBLE | YES |  |  |  |
| env_last_5_leading_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_5_trailing_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_5_tied_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_5_one_score_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_5_large_lead_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_5_large_deficit_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_5_leading_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_leading_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_trailing_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_trailing_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_tied_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_tied_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_5_mean_play_score_differential_std | DOUBLE | YES |  |  |  |
| env_last_5_leading_play_share_std | DOUBLE | YES |  |  |  |
| env_last_5_trailing_play_share_std | DOUBLE | YES |  |  |  |
| env_last_5_tied_play_share_std | DOUBLE | YES |  |  |  |
| env_last_5_one_score_play_share_std | DOUBLE | YES |  |  |  |
| env_last_5_large_lead_play_share_std | DOUBLE | YES |  |  |  |
| env_last_5_large_deficit_play_share_std | DOUBLE | YES |  |  |  |
| env_last_5_leading_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_leading_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_trailing_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_trailing_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_tied_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_tied_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_mean_play_score_differential_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_tied_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_one_score_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_large_lead_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_large_deficit_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_leading_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_trailing_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_tied_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_tied_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_mean_play_score_differential_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_leading_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_trailing_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_tied_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_one_score_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_large_lead_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_large_deficit_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_leading_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_leading_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_trailing_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_trailing_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_tied_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_tied_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_mean_play_score_differential_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_leading_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_trailing_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_tied_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_one_score_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_large_lead_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_large_deficit_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_leading_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_leading_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_trailing_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_trailing_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_tied_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_tied_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_8_mean_play_score_differential_mean | DOUBLE | YES |  |  |  |
| env_last_8_leading_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_8_trailing_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_8_tied_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_8_one_score_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_8_large_lead_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_8_large_deficit_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_8_leading_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_leading_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_trailing_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_trailing_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_tied_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_tied_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_8_mean_play_score_differential_std | DOUBLE | YES |  |  |  |
| env_last_8_leading_play_share_std | DOUBLE | YES |  |  |  |
| env_last_8_trailing_play_share_std | DOUBLE | YES |  |  |  |
| env_last_8_tied_play_share_std | DOUBLE | YES |  |  |  |
| env_last_8_one_score_play_share_std | DOUBLE | YES |  |  |  |
| env_last_8_large_lead_play_share_std | DOUBLE | YES |  |  |  |
| env_last_8_large_deficit_play_share_std | DOUBLE | YES |  |  |  |
| env_last_8_leading_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_leading_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_trailing_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_trailing_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_tied_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_tied_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_mean_play_score_differential_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_tied_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_one_score_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_large_lead_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_large_deficit_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_leading_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_trailing_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_tied_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_tied_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_mean_play_score_differential_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_leading_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_trailing_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_tied_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_one_score_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_large_lead_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_large_deficit_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_leading_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_leading_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_trailing_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_trailing_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_tied_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_tied_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_mean_play_score_differential_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_leading_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_trailing_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_tied_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_one_score_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_large_lead_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_large_deficit_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_leading_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_leading_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_trailing_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_trailing_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_tied_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_tied_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_season_mean_play_score_differential_mean | DOUBLE | YES |  |  |  |
| env_season_leading_play_share_mean | DOUBLE | YES |  |  |  |
| env_season_trailing_play_share_mean | DOUBLE | YES |  |  |  |
| env_season_tied_play_share_mean | DOUBLE | YES |  |  |  |
| env_season_one_score_play_share_mean | DOUBLE | YES |  |  |  |
| env_season_large_lead_play_share_mean | DOUBLE | YES |  |  |  |
| env_season_large_deficit_play_share_mean | DOUBLE | YES |  |  |  |
| env_season_leading_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_season_leading_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_season_trailing_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_season_trailing_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_season_tied_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_season_tied_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_season_mean_play_score_differential_std | DOUBLE | YES |  |  |  |
| env_season_leading_play_share_std | DOUBLE | YES |  |  |  |
| env_season_trailing_play_share_std | DOUBLE | YES |  |  |  |
| env_season_tied_play_share_std | DOUBLE | YES |  |  |  |
| env_season_one_score_play_share_std | DOUBLE | YES |  |  |  |
| env_season_large_lead_play_share_std | DOUBLE | YES |  |  |  |
| env_season_large_deficit_play_share_std | DOUBLE | YES |  |  |  |
| env_season_leading_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_season_leading_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_season_trailing_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_season_trailing_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_season_tied_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_season_tied_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_season_mean_play_score_differential_sample_count | DOUBLE | YES |  |  |  |
| env_season_leading_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_season_trailing_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_season_tied_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_season_one_score_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_season_large_lead_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_season_large_deficit_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_season_leading_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_leading_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_trailing_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_trailing_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_tied_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_tied_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_mean_play_score_differential_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_leading_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_trailing_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_tied_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_one_score_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_large_lead_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_large_deficit_play_share_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_leading_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_leading_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_trailing_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_trailing_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_tied_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_tied_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_mean_play_score_differential_observed_plays | DOUBLE | YES |  |  |  |
| env_season_leading_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_season_trailing_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_season_tied_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_season_one_score_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_season_large_lead_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_season_large_deficit_play_share_observed_plays | DOUBLE | YES |  |  |  |
| env_season_leading_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_leading_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_trailing_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_trailing_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_tied_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_tied_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_tendencies`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_3_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_pass_attempt_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_scramble_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_shotgun_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_no_huddle_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_expected_pass_probability_mean | DOUBLE | YES |  |  |  |
| env_last_3_pass_rate_over_expected_raw_mean | DOUBLE | YES |  |  |  |
| env_last_3_neutral_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_neutral_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_3_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_pass_attempt_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_scramble_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_shotgun_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_no_huddle_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_expected_pass_probability_std | DOUBLE | YES |  |  |  |
| env_last_3_pass_rate_over_expected_raw_std | DOUBLE | YES |  |  |  |
| env_last_3_neutral_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_neutral_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_early_down_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_early_down_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_pass_attempt_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_scramble_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_shotgun_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_expected_pass_probability_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_pass_rate_over_expected_raw_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_neutral_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_early_down_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_early_down_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_pass_attempt_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_scramble_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_shotgun_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_no_huddle_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_expected_pass_probability_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_pass_rate_over_expected_raw_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_neutral_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_neutral_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_early_down_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_3_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_pass_attempt_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_scramble_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_shotgun_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_no_huddle_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_expected_pass_probability_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_pass_rate_over_expected_raw_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_neutral_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_neutral_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_early_down_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_early_down_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_3_red_zone_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_5_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_pass_attempt_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_scramble_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_shotgun_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_no_huddle_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_expected_pass_probability_mean | DOUBLE | YES |  |  |  |
| env_last_5_pass_rate_over_expected_raw_mean | DOUBLE | YES |  |  |  |
| env_last_5_neutral_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_neutral_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_5_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_pass_attempt_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_scramble_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_shotgun_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_no_huddle_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_expected_pass_probability_std | DOUBLE | YES |  |  |  |
| env_last_5_pass_rate_over_expected_raw_std | DOUBLE | YES |  |  |  |
| env_last_5_neutral_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_neutral_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_early_down_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_early_down_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_pass_attempt_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_scramble_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_shotgun_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_expected_pass_probability_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_pass_rate_over_expected_raw_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_neutral_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_early_down_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_early_down_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_pass_attempt_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_scramble_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_shotgun_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_no_huddle_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_expected_pass_probability_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_pass_rate_over_expected_raw_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_neutral_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_neutral_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_early_down_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_5_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_pass_attempt_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_scramble_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_shotgun_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_no_huddle_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_expected_pass_probability_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_pass_rate_over_expected_raw_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_neutral_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_neutral_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_early_down_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_early_down_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_5_red_zone_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_last_8_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_pass_attempt_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_scramble_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_shotgun_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_no_huddle_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_expected_pass_probability_mean | DOUBLE | YES |  |  |  |
| env_last_8_pass_rate_over_expected_raw_mean | DOUBLE | YES |  |  |  |
| env_last_8_neutral_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_neutral_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_last_8_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_pass_attempt_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_scramble_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_shotgun_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_no_huddle_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_expected_pass_probability_std | DOUBLE | YES |  |  |  |
| env_last_8_pass_rate_over_expected_raw_std | DOUBLE | YES |  |  |  |
| env_last_8_neutral_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_neutral_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_early_down_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_early_down_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_pass_attempt_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_scramble_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_shotgun_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_expected_pass_probability_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_pass_rate_over_expected_raw_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_neutral_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_early_down_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_early_down_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_pass_attempt_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_scramble_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_shotgun_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_no_huddle_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_expected_pass_probability_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_pass_rate_over_expected_raw_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_neutral_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_neutral_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_early_down_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_last_8_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_pass_attempt_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_scramble_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_shotgun_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_no_huddle_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_expected_pass_probability_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_pass_rate_over_expected_raw_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_neutral_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_neutral_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_early_down_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_early_down_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_last_8_red_zone_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_mean | DOUBLE | YES |  |  |  |
| env_season_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_season_pass_attempt_rate_mean | DOUBLE | YES |  |  |  |
| env_season_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_season_scramble_rate_mean | DOUBLE | YES |  |  |  |
| env_season_shotgun_rate_mean | DOUBLE | YES |  |  |  |
| env_season_no_huddle_rate_mean | DOUBLE | YES |  |  |  |
| env_season_expected_pass_probability_mean | DOUBLE | YES |  |  |  |
| env_season_pass_rate_over_expected_raw_mean | DOUBLE | YES |  |  |  |
| env_season_neutral_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_season_neutral_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_std | DOUBLE | YES |  |  |  |
| env_season_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_season_pass_attempt_rate_std | DOUBLE | YES |  |  |  |
| env_season_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_season_scramble_rate_std | DOUBLE | YES |  |  |  |
| env_season_shotgun_rate_std | DOUBLE | YES |  |  |  |
| env_season_no_huddle_rate_std | DOUBLE | YES |  |  |  |
| env_season_expected_pass_probability_std | DOUBLE | YES |  |  |  |
| env_season_pass_rate_over_expected_raw_std | DOUBLE | YES |  |  |  |
| env_season_neutral_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_season_neutral_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_season_early_down_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_season_early_down_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_season_red_zone_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_season_red_zone_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_season_eligible_plays_sample_count | DOUBLE | YES |  |  |  |
| env_season_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_pass_attempt_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_scramble_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_shotgun_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_no_huddle_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_expected_pass_probability_sample_count | DOUBLE | YES |  |  |  |
| env_season_pass_rate_over_expected_raw_sample_count | DOUBLE | YES |  |  |  |
| env_season_neutral_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_neutral_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_early_down_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_early_down_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_red_zone_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_red_zone_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_pass_attempt_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_scramble_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_shotgun_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_no_huddle_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_expected_pass_probability_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_pass_rate_over_expected_raw_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_neutral_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_neutral_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_early_down_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_dropback_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_red_zone_designed_rush_rate_weighted_mean | DOUBLE | YES |  |  |  |
| env_season_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_pass_attempt_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_scramble_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_shotgun_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_no_huddle_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_expected_pass_probability_observed_plays | DOUBLE | YES |  |  |  |
| env_season_pass_rate_over_expected_raw_observed_plays | DOUBLE | YES |  |  |  |
| env_season_neutral_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_neutral_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_early_down_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_early_down_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_red_zone_dropback_rate_observed_plays | DOUBLE | YES |  |  |  |
| env_season_red_zone_designed_rush_rate_observed_plays | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_volume`

Records: 5694

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_full_game_offensive_plays_mean | DOUBLE | YES |  |  |  |
| env_last_3_full_game_dropbacks_mean | DOUBLE | YES |  |  |  |
| env_last_3_full_game_pass_attempts_mean | DOUBLE | YES |  |  |  |
| env_last_3_full_game_designed_rushes_mean | DOUBLE | YES |  |  |  |
| env_last_3_full_game_scrambles_mean | DOUBLE | YES |  |  |  |
| env_last_3_full_game_sacks_mean | DOUBLE | YES |  |  |  |
| env_last_3_competitive_offensive_plays_mean | DOUBLE | YES |  |  |  |
| env_last_3_competitive_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_3_full_game_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_full_game_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_3_full_game_offensive_plays_std | DOUBLE | YES |  |  |  |
| env_last_3_full_game_dropbacks_std | DOUBLE | YES |  |  |  |
| env_last_3_full_game_pass_attempts_std | DOUBLE | YES |  |  |  |
| env_last_3_full_game_designed_rushes_std | DOUBLE | YES |  |  |  |
| env_last_3_full_game_scrambles_std | DOUBLE | YES |  |  |  |
| env_last_3_full_game_sacks_std | DOUBLE | YES |  |  |  |
| env_last_3_competitive_offensive_plays_std | DOUBLE | YES |  |  |  |
| env_last_3_competitive_play_share_std | DOUBLE | YES |  |  |  |
| env_last_3_full_game_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_full_game_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_3_full_game_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_full_game_pass_attempts_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_full_game_scrambles_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_full_game_sacks_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_competitive_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_competitive_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_full_game_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_full_game_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_full_game_offensive_plays_mean | DOUBLE | YES |  |  |  |
| env_last_5_full_game_dropbacks_mean | DOUBLE | YES |  |  |  |
| env_last_5_full_game_pass_attempts_mean | DOUBLE | YES |  |  |  |
| env_last_5_full_game_designed_rushes_mean | DOUBLE | YES |  |  |  |
| env_last_5_full_game_scrambles_mean | DOUBLE | YES |  |  |  |
| env_last_5_full_game_sacks_mean | DOUBLE | YES |  |  |  |
| env_last_5_competitive_offensive_plays_mean | DOUBLE | YES |  |  |  |
| env_last_5_competitive_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_5_full_game_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_full_game_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_5_full_game_offensive_plays_std | DOUBLE | YES |  |  |  |
| env_last_5_full_game_dropbacks_std | DOUBLE | YES |  |  |  |
| env_last_5_full_game_pass_attempts_std | DOUBLE | YES |  |  |  |
| env_last_5_full_game_designed_rushes_std | DOUBLE | YES |  |  |  |
| env_last_5_full_game_scrambles_std | DOUBLE | YES |  |  |  |
| env_last_5_full_game_sacks_std | DOUBLE | YES |  |  |  |
| env_last_5_competitive_offensive_plays_std | DOUBLE | YES |  |  |  |
| env_last_5_competitive_play_share_std | DOUBLE | YES |  |  |  |
| env_last_5_full_game_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_full_game_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_5_full_game_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_full_game_pass_attempts_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_full_game_scrambles_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_full_game_sacks_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_competitive_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_competitive_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_full_game_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_full_game_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_full_game_offensive_plays_mean | DOUBLE | YES |  |  |  |
| env_last_8_full_game_dropbacks_mean | DOUBLE | YES |  |  |  |
| env_last_8_full_game_pass_attempts_mean | DOUBLE | YES |  |  |  |
| env_last_8_full_game_designed_rushes_mean | DOUBLE | YES |  |  |  |
| env_last_8_full_game_scrambles_mean | DOUBLE | YES |  |  |  |
| env_last_8_full_game_sacks_mean | DOUBLE | YES |  |  |  |
| env_last_8_competitive_offensive_plays_mean | DOUBLE | YES |  |  |  |
| env_last_8_competitive_play_share_mean | DOUBLE | YES |  |  |  |
| env_last_8_full_game_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_full_game_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_last_8_full_game_offensive_plays_std | DOUBLE | YES |  |  |  |
| env_last_8_full_game_dropbacks_std | DOUBLE | YES |  |  |  |
| env_last_8_full_game_pass_attempts_std | DOUBLE | YES |  |  |  |
| env_last_8_full_game_designed_rushes_std | DOUBLE | YES |  |  |  |
| env_last_8_full_game_scrambles_std | DOUBLE | YES |  |  |  |
| env_last_8_full_game_sacks_std | DOUBLE | YES |  |  |  |
| env_last_8_competitive_offensive_plays_std | DOUBLE | YES |  |  |  |
| env_last_8_competitive_play_share_std | DOUBLE | YES |  |  |  |
| env_last_8_full_game_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_full_game_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_last_8_full_game_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_full_game_pass_attempts_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_full_game_scrambles_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_full_game_sacks_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_competitive_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_competitive_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_full_game_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_full_game_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_full_game_offensive_plays_mean | DOUBLE | YES |  |  |  |
| env_season_full_game_dropbacks_mean | DOUBLE | YES |  |  |  |
| env_season_full_game_pass_attempts_mean | DOUBLE | YES |  |  |  |
| env_season_full_game_designed_rushes_mean | DOUBLE | YES |  |  |  |
| env_season_full_game_scrambles_mean | DOUBLE | YES |  |  |  |
| env_season_full_game_sacks_mean | DOUBLE | YES |  |  |  |
| env_season_competitive_offensive_plays_mean | DOUBLE | YES |  |  |  |
| env_season_competitive_play_share_mean | DOUBLE | YES |  |  |  |
| env_season_full_game_dropback_rate_mean | DOUBLE | YES |  |  |  |
| env_season_full_game_designed_rush_rate_mean | DOUBLE | YES |  |  |  |
| env_season_full_game_offensive_plays_std | DOUBLE | YES |  |  |  |
| env_season_full_game_dropbacks_std | DOUBLE | YES |  |  |  |
| env_season_full_game_pass_attempts_std | DOUBLE | YES |  |  |  |
| env_season_full_game_designed_rushes_std | DOUBLE | YES |  |  |  |
| env_season_full_game_scrambles_std | DOUBLE | YES |  |  |  |
| env_season_full_game_sacks_std | DOUBLE | YES |  |  |  |
| env_season_competitive_offensive_plays_std | DOUBLE | YES |  |  |  |
| env_season_competitive_play_share_std | DOUBLE | YES |  |  |  |
| env_season_full_game_dropback_rate_std | DOUBLE | YES |  |  |  |
| env_season_full_game_designed_rush_rate_std | DOUBLE | YES |  |  |  |
| env_season_full_game_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| env_season_full_game_dropbacks_sample_count | DOUBLE | YES |  |  |  |
| env_season_full_game_pass_attempts_sample_count | DOUBLE | YES |  |  |  |
| env_season_full_game_designed_rushes_sample_count | DOUBLE | YES |  |  |  |
| env_season_full_game_scrambles_sample_count | DOUBLE | YES |  |  |  |
| env_season_full_game_sacks_sample_count | DOUBLE | YES |  |  |  |
| env_season_competitive_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| env_season_competitive_play_share_sample_count | DOUBLE | YES |  |  |  |
| env_season_full_game_dropback_rate_sample_count | DOUBLE | YES |  |  |  |
| env_season_full_game_designed_rush_rate_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_history_weather`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | BIGINT | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| offense_team | VARCHAR | NO | PRI |  |  |
| env_prior_games | BIGINT | YES |  |  |  |
| env_last_3_average_temperature_f_mean | DOUBLE | YES |  |  |  |
| env_last_3_average_apparent_temperature_f_mean | DOUBLE | YES |  |  |  |
| env_last_3_average_humidity_pct_mean | DOUBLE | YES |  |  |  |
| env_last_3_average_wind_mph_mean | DOUBLE | YES |  |  |  |
| env_last_3_maximum_wind_mph_mean | DOUBLE | YES |  |  |  |
| env_last_3_maximum_gust_mph_mean | DOUBLE | YES |  |  |  |
| env_last_3_total_precipitation_mm_mean | DOUBLE | YES |  |  |  |
| env_last_3_total_rain_mm_mean | DOUBLE | YES |  |  |  |
| env_last_3_total_snowfall_cm_mean | DOUBLE | YES |  |  |  |
| env_last_3_coverage_pct_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_weather_observed_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_freezing_weather_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_cold_weather_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_hot_weather_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_strong_wind_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_very_strong_wind_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_precipitation_present_mean | DOUBLE | YES |  |  |  |
| env_last_3_env_snowfall_present_mean | DOUBLE | YES |  |  |  |
| env_last_3_average_temperature_f_std | DOUBLE | YES |  |  |  |
| env_last_3_average_apparent_temperature_f_std | DOUBLE | YES |  |  |  |
| env_last_3_average_humidity_pct_std | DOUBLE | YES |  |  |  |
| env_last_3_average_wind_mph_std | DOUBLE | YES |  |  |  |
| env_last_3_maximum_wind_mph_std | DOUBLE | YES |  |  |  |
| env_last_3_maximum_gust_mph_std | DOUBLE | YES |  |  |  |
| env_last_3_total_precipitation_mm_std | DOUBLE | YES |  |  |  |
| env_last_3_total_rain_mm_std | DOUBLE | YES |  |  |  |
| env_last_3_total_snowfall_cm_std | DOUBLE | YES |  |  |  |
| env_last_3_coverage_pct_std | DOUBLE | YES |  |  |  |
| env_last_3_env_weather_observed_std | DOUBLE | YES |  |  |  |
| env_last_3_env_freezing_weather_std | DOUBLE | YES |  |  |  |
| env_last_3_env_cold_weather_std | DOUBLE | YES |  |  |  |
| env_last_3_env_hot_weather_std | DOUBLE | YES |  |  |  |
| env_last_3_env_strong_wind_std | DOUBLE | YES |  |  |  |
| env_last_3_env_very_strong_wind_std | DOUBLE | YES |  |  |  |
| env_last_3_env_precipitation_present_std | DOUBLE | YES |  |  |  |
| env_last_3_env_snowfall_present_std | DOUBLE | YES |  |  |  |
| env_last_3_average_temperature_f_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_average_apparent_temperature_f_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_average_humidity_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_average_wind_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_maximum_wind_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_maximum_gust_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_total_precipitation_mm_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_total_rain_mm_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_total_snowfall_cm_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_coverage_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_weather_observed_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_freezing_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_cold_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_hot_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_strong_wind_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_very_strong_wind_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_precipitation_present_sample_count | DOUBLE | YES |  |  |  |
| env_last_3_env_snowfall_present_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_average_temperature_f_mean | DOUBLE | YES |  |  |  |
| env_last_5_average_apparent_temperature_f_mean | DOUBLE | YES |  |  |  |
| env_last_5_average_humidity_pct_mean | DOUBLE | YES |  |  |  |
| env_last_5_average_wind_mph_mean | DOUBLE | YES |  |  |  |
| env_last_5_maximum_wind_mph_mean | DOUBLE | YES |  |  |  |
| env_last_5_maximum_gust_mph_mean | DOUBLE | YES |  |  |  |
| env_last_5_total_precipitation_mm_mean | DOUBLE | YES |  |  |  |
| env_last_5_total_rain_mm_mean | DOUBLE | YES |  |  |  |
| env_last_5_total_snowfall_cm_mean | DOUBLE | YES |  |  |  |
| env_last_5_coverage_pct_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_weather_observed_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_freezing_weather_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_cold_weather_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_hot_weather_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_strong_wind_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_very_strong_wind_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_precipitation_present_mean | DOUBLE | YES |  |  |  |
| env_last_5_env_snowfall_present_mean | DOUBLE | YES |  |  |  |
| env_last_5_average_temperature_f_std | DOUBLE | YES |  |  |  |
| env_last_5_average_apparent_temperature_f_std | DOUBLE | YES |  |  |  |
| env_last_5_average_humidity_pct_std | DOUBLE | YES |  |  |  |
| env_last_5_average_wind_mph_std | DOUBLE | YES |  |  |  |
| env_last_5_maximum_wind_mph_std | DOUBLE | YES |  |  |  |
| env_last_5_maximum_gust_mph_std | DOUBLE | YES |  |  |  |
| env_last_5_total_precipitation_mm_std | DOUBLE | YES |  |  |  |
| env_last_5_total_rain_mm_std | DOUBLE | YES |  |  |  |
| env_last_5_total_snowfall_cm_std | DOUBLE | YES |  |  |  |
| env_last_5_coverage_pct_std | DOUBLE | YES |  |  |  |
| env_last_5_env_weather_observed_std | DOUBLE | YES |  |  |  |
| env_last_5_env_freezing_weather_std | DOUBLE | YES |  |  |  |
| env_last_5_env_cold_weather_std | DOUBLE | YES |  |  |  |
| env_last_5_env_hot_weather_std | DOUBLE | YES |  |  |  |
| env_last_5_env_strong_wind_std | DOUBLE | YES |  |  |  |
| env_last_5_env_very_strong_wind_std | DOUBLE | YES |  |  |  |
| env_last_5_env_precipitation_present_std | DOUBLE | YES |  |  |  |
| env_last_5_env_snowfall_present_std | DOUBLE | YES |  |  |  |
| env_last_5_average_temperature_f_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_average_apparent_temperature_f_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_average_humidity_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_average_wind_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_maximum_wind_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_maximum_gust_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_total_precipitation_mm_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_total_rain_mm_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_total_snowfall_cm_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_coverage_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_weather_observed_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_freezing_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_cold_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_hot_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_strong_wind_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_very_strong_wind_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_precipitation_present_sample_count | DOUBLE | YES |  |  |  |
| env_last_5_env_snowfall_present_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_average_temperature_f_mean | DOUBLE | YES |  |  |  |
| env_last_8_average_apparent_temperature_f_mean | DOUBLE | YES |  |  |  |
| env_last_8_average_humidity_pct_mean | DOUBLE | YES |  |  |  |
| env_last_8_average_wind_mph_mean | DOUBLE | YES |  |  |  |
| env_last_8_maximum_wind_mph_mean | DOUBLE | YES |  |  |  |
| env_last_8_maximum_gust_mph_mean | DOUBLE | YES |  |  |  |
| env_last_8_total_precipitation_mm_mean | DOUBLE | YES |  |  |  |
| env_last_8_total_rain_mm_mean | DOUBLE | YES |  |  |  |
| env_last_8_total_snowfall_cm_mean | DOUBLE | YES |  |  |  |
| env_last_8_coverage_pct_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_weather_observed_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_freezing_weather_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_cold_weather_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_hot_weather_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_strong_wind_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_very_strong_wind_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_precipitation_present_mean | DOUBLE | YES |  |  |  |
| env_last_8_env_snowfall_present_mean | DOUBLE | YES |  |  |  |
| env_last_8_average_temperature_f_std | DOUBLE | YES |  |  |  |
| env_last_8_average_apparent_temperature_f_std | DOUBLE | YES |  |  |  |
| env_last_8_average_humidity_pct_std | DOUBLE | YES |  |  |  |
| env_last_8_average_wind_mph_std | DOUBLE | YES |  |  |  |
| env_last_8_maximum_wind_mph_std | DOUBLE | YES |  |  |  |
| env_last_8_maximum_gust_mph_std | DOUBLE | YES |  |  |  |
| env_last_8_total_precipitation_mm_std | DOUBLE | YES |  |  |  |
| env_last_8_total_rain_mm_std | DOUBLE | YES |  |  |  |
| env_last_8_total_snowfall_cm_std | DOUBLE | YES |  |  |  |
| env_last_8_coverage_pct_std | DOUBLE | YES |  |  |  |
| env_last_8_env_weather_observed_std | DOUBLE | YES |  |  |  |
| env_last_8_env_freezing_weather_std | DOUBLE | YES |  |  |  |
| env_last_8_env_cold_weather_std | DOUBLE | YES |  |  |  |
| env_last_8_env_hot_weather_std | DOUBLE | YES |  |  |  |
| env_last_8_env_strong_wind_std | DOUBLE | YES |  |  |  |
| env_last_8_env_very_strong_wind_std | DOUBLE | YES |  |  |  |
| env_last_8_env_precipitation_present_std | DOUBLE | YES |  |  |  |
| env_last_8_env_snowfall_present_std | DOUBLE | YES |  |  |  |
| env_last_8_average_temperature_f_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_average_apparent_temperature_f_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_average_humidity_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_average_wind_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_maximum_wind_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_maximum_gust_mph_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_total_precipitation_mm_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_total_rain_mm_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_total_snowfall_cm_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_coverage_pct_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_weather_observed_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_freezing_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_cold_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_hot_weather_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_strong_wind_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_very_strong_wind_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_precipitation_present_sample_count | DOUBLE | YES |  |  |  |
| env_last_8_env_snowfall_present_sample_count | DOUBLE | YES |  |  |  |
| env_season_average_temperature_f_mean | DOUBLE | YES |  |  |  |
| env_season_average_apparent_temperature_f_mean | DOUBLE | YES |  |  |  |
| env_season_average_humidity_pct_mean | DOUBLE | YES |  |  |  |
| env_season_average_wind_mph_mean | DOUBLE | YES |  |  |  |
| env_season_maximum_wind_mph_mean | DOUBLE | YES |  |  |  |
| env_season_maximum_gust_mph_mean | DOUBLE | YES |  |  |  |
| env_season_total_precipitation_mm_mean | DOUBLE | YES |  |  |  |
| env_season_total_rain_mm_mean | DOUBLE | YES |  |  |  |
| env_season_total_snowfall_cm_mean | DOUBLE | YES |  |  |  |
| env_season_coverage_pct_mean | DOUBLE | YES |  |  |  |
| env_season_env_weather_observed_mean | DOUBLE | YES |  |  |  |
| env_season_env_freezing_weather_mean | DOUBLE | YES |  |  |  |
| env_season_env_cold_weather_mean | DOUBLE | YES |  |  |  |
| env_season_env_hot_weather_mean | DOUBLE | YES |  |  |  |
| env_season_env_strong_wind_mean | DOUBLE | YES |  |  |  |
| env_season_env_very_strong_wind_mean | DOUBLE | YES |  |  |  |
| env_season_env_precipitation_present_mean | DOUBLE | YES |  |  |  |
| env_season_env_snowfall_present_mean | DOUBLE | YES |  |  |  |
| env_season_average_temperature_f_std | DOUBLE | YES |  |  |  |
| env_season_average_apparent_temperature_f_std | DOUBLE | YES |  |  |  |
| env_season_average_humidity_pct_std | DOUBLE | YES |  |  |  |
| env_season_average_wind_mph_std | DOUBLE | YES |  |  |  |
| env_season_maximum_wind_mph_std | DOUBLE | YES |  |  |  |
| env_season_maximum_gust_mph_std | DOUBLE | YES |  |  |  |
| env_season_total_precipitation_mm_std | DOUBLE | YES |  |  |  |
| env_season_total_rain_mm_std | DOUBLE | YES |  |  |  |
| env_season_total_snowfall_cm_std | DOUBLE | YES |  |  |  |
| env_season_coverage_pct_std | DOUBLE | YES |  |  |  |
| env_season_env_weather_observed_std | DOUBLE | YES |  |  |  |
| env_season_env_freezing_weather_std | DOUBLE | YES |  |  |  |
| env_season_env_cold_weather_std | DOUBLE | YES |  |  |  |
| env_season_env_hot_weather_std | DOUBLE | YES |  |  |  |
| env_season_env_strong_wind_std | DOUBLE | YES |  |  |  |
| env_season_env_very_strong_wind_std | DOUBLE | YES |  |  |  |
| env_season_env_precipitation_present_std | DOUBLE | YES |  |  |  |
| env_season_env_snowfall_present_std | DOUBLE | YES |  |  |  |
| env_season_average_temperature_f_sample_count | DOUBLE | YES |  |  |  |
| env_season_average_apparent_temperature_f_sample_count | DOUBLE | YES |  |  |  |
| env_season_average_humidity_pct_sample_count | DOUBLE | YES |  |  |  |
| env_season_average_wind_mph_sample_count | DOUBLE | YES |  |  |  |
| env_season_maximum_wind_mph_sample_count | DOUBLE | YES |  |  |  |
| env_season_maximum_gust_mph_sample_count | DOUBLE | YES |  |  |  |
| env_season_total_precipitation_mm_sample_count | DOUBLE | YES |  |  |  |
| env_season_total_rain_mm_sample_count | DOUBLE | YES |  |  |  |
| env_season_total_snowfall_cm_sample_count | DOUBLE | YES |  |  |  |
| env_season_coverage_pct_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_weather_observed_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_freezing_weather_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_cold_weather_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_hot_weather_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_strong_wind_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_very_strong_wind_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_precipitation_present_sample_count | DOUBLE | YES |  |  |  |
| env_season_env_snowfall_present_sample_count | DOUBLE | YES |  |  |  |
| environment_family | VARCHAR | YES |  |  |  |
| environment_history_version | VARCHAR | YES |  |  |  |
| environment_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `environment_source_manifest`

Records: 12

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| season | BIGINT | NO | PRI |  |  |
| captured_at_utc | VARCHAR | YES |  |  |  |
| season_fingerprint | VARCHAR | YES |  |  |  |
| fingerprint_version | VARCHAR | YES |  |  |  |
| source_details_json | VARCHAR | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `game_weather_forecast_hourly`

Records: 5

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| game_id | VARCHAR | NO | PRI |  |  |
| forecast_id | VARCHAR | NO | PRI |  |  |
| weather_time_utc | TIMESTAMP WITH TIME ZONE | NO | PRI |  |  |
| temperature_2m | DOUBLE | YES |  |  |  |
| apparent_temperature | DOUBLE | YES |  |  |  |
| relative_humidity_2m | DOUBLE | YES |  |  |  |
| precipitation | DOUBLE | YES |  |  |  |
| rain | DOUBLE | YES |  |  |  |
| snowfall | DOUBLE | YES |  |  |  |
| surface_pressure | DOUBLE | YES |  |  |  |
| wind_speed_10m | DOUBLE | YES |  |  |  |
| wind_direction_10m | DOUBLE | YES |  |  |  |
| wind_gusts_10m | DOUBLE | YES |  |  |  |
| missing_variable_count | INTEGER | YES |  |  |  |
| weather_data_type | VARCHAR | NO |  |  |  |
| weather_provider | VARCHAR | NO |  |  |  |
| weather_model | VARCHAR | NO |  |  |  |

### `game_weather_forecasts`

Records: 1

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| game_id | VARCHAR | NO | PRI |  |  |
| forecast_id | VARCHAR | NO | PRI |  |  |
| season | INTEGER | YES |  |  |  |
| week | INTEGER | YES |  |  |  |
| physical_venue_id | VARCHAR | YES |  |  |  |
| stadium | VARCHAR | YES |  |  |  |
| weather_exposure | VARCHAR | YES |  |  |  |
| kickoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| prediction_cutoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| retrieved_at_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| window_start_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| window_end_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| forecast_lead_hours | DOUBLE | YES |  |  |  |
| average_temperature_f | DOUBLE | YES |  |  |  |
| minimum_temperature_f | DOUBLE | YES |  |  |  |
| maximum_temperature_f | DOUBLE | YES |  |  |  |
| average_apparent_temperature_f | DOUBLE | YES |  |  |  |
| average_humidity_pct | DOUBLE | YES |  |  |  |
| average_wind_mph | DOUBLE | YES |  |  |  |
| maximum_wind_mph | DOUBLE | YES |  |  |  |
| maximum_gust_mph | DOUBLE | YES |  |  |  |
| total_precipitation_mm | DOUBLE | YES |  |  |  |
| total_rain_mm | DOUBLE | YES |  |  |  |
| total_snowfall_cm | DOUBLE | YES |  |  |  |
| average_surface_pressure_hpa | DOUBLE | YES |  |  |  |
| expected_hourly_records | INTEGER | YES |  |  |  |
| actual_hourly_records | INTEGER | YES |  |  |  |
| missing_weather_values | INTEGER | YES |  |  |  |
| coverage_pct | DOUBLE | YES |  |  |  |
| weather_data_type | VARCHAR | NO |  |  |  |
| weather_provider | VARCHAR | NO |  |  |  |
| weather_model | VARCHAR | NO |  |  |  |
| pregame_forecast_eligible | BOOLEAN | YES |  | false |  |
| eligibility_reason | VARCHAR | YES |  |  |  |
| updated_at_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |

### `game_weather_historical_forecast_hourly`

Records: 34

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| forecast_id | VARCHAR | NO | PRI |  |  |
| game_id | VARCHAR | NO |  |  |  |
| weather_time_utc | TIMESTAMP WITH TIME ZONE | NO | PRI |  |  |
| temperature_2m | DOUBLE | YES |  |  |  |
| apparent_temperature | DOUBLE | YES |  |  |  |
| relative_humidity_2m | DOUBLE | YES |  |  |  |
| precipitation | DOUBLE | YES |  |  |  |
| rain | DOUBLE | YES |  |  |  |
| snowfall | DOUBLE | YES |  |  |  |
| surface_pressure | DOUBLE | YES |  |  |  |
| wind_speed_10m | DOUBLE | YES |  |  |  |
| wind_direction_10m | DOUBLE | YES |  |  |  |
| wind_gusts_10m | DOUBLE | YES |  |  |  |
| missing_variable_count | INTEGER | YES |  |  |  |
| weather_data_type | VARCHAR | NO |  |  |  |
| pregame_forecast_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `game_weather_historical_forecasts`

Records: 6

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| forecast_id | VARCHAR | NO | PRI |  |  |
| game_id | VARCHAR | NO |  |  |  |
| season | INTEGER | NO |  |  |  |
| week | INTEGER | NO |  |  |  |
| physical_venue_id | VARCHAR | NO |  |  |  |
| stadium | VARCHAR | YES |  |  |  |
| weather_exposure | VARCHAR | YES |  |  |  |
| kickoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| prediction_cutoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| window_start_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| window_end_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| average_temperature_f | DOUBLE | YES |  |  |  |
| minimum_temperature_f | DOUBLE | YES |  |  |  |
| maximum_temperature_f | DOUBLE | YES |  |  |  |
| average_apparent_temperature_f | DOUBLE | YES |  |  |  |
| average_humidity_pct | DOUBLE | YES |  |  |  |
| average_wind_mph | DOUBLE | YES |  |  |  |
| maximum_wind_mph | DOUBLE | YES |  |  |  |
| maximum_gust_mph | DOUBLE | YES |  |  |  |
| total_precipitation_mm | DOUBLE | YES |  |  |  |
| total_rain_mm | DOUBLE | YES |  |  |  |
| total_snowfall_cm | DOUBLE | YES |  |  |  |
| average_surface_pressure_hpa | DOUBLE | YES |  |  |  |
| expected_hourly_records | INTEGER | YES |  |  |  |
| actual_hourly_records | INTEGER | YES |  |  |  |
| missing_weather_values | INTEGER | YES |  |  |  |
| coverage_pct | DOUBLE | YES |  |  |  |
| grid_distance_km | DOUBLE | YES |  |  |  |
| grid_distance_limit_km | DOUBLE | YES |  |  |  |
| grid_distance_valid | BOOLEAN | YES |  |  |  |
| complete_hourly_window | BOOLEAN | YES |  |  |  |
| complete_weather_variables | BOOLEAN | YES |  |  |  |
| metadata_verified | BOOLEAN | YES |  |  |  |
| model_run_lead_hours | DOUBLE | YES |  |  |  |
| estimated_publication_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| availability_classification | VARCHAR | YES |  |  |  |
| eligibility_blockers_json | VARCHAR | YES |  |  |  |
| feature_schema_version | VARCHAR | YES |  |  |  |
| weather_data_type | VARCHAR | NO |  |  |  |
| weather_provider | VARCHAR | YES |  |  |  |
| weather_model | VARCHAR | YES |  |  |  |
| response_sha256 | VARCHAR | YES |  |  |  |
| publication_evidence_verified | BOOLEAN | YES |  |  |  |
| pregame_forecast_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `game_weather_history`

Records: 1820

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| game_id | VARCHAR | NO | PRI |  |  |
| archive_id | VARCHAR | NO | PRI |  |  |
| season | INTEGER | YES |  |  |  |
| week | INTEGER | YES |  |  |  |
| physical_venue_id | VARCHAR | YES |  |  |  |
| stadium | VARCHAR | YES |  |  |  |
| weather_exposure | VARCHAR | YES |  |  |  |
| kickoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| window_start_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| window_end_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| average_temperature_f | DOUBLE | YES |  |  |  |
| minimum_temperature_f | DOUBLE | YES |  |  |  |
| maximum_temperature_f | DOUBLE | YES |  |  |  |
| average_apparent_temperature_f | DOUBLE | YES |  |  |  |
| average_humidity_pct | DOUBLE | YES |  |  |  |
| average_wind_mph | DOUBLE | YES |  |  |  |
| maximum_wind_mph | DOUBLE | YES |  |  |  |
| maximum_gust_mph | DOUBLE | YES |  |  |  |
| total_precipitation_mm | DOUBLE | YES |  |  |  |
| total_rain_mm | DOUBLE | YES |  |  |  |
| total_snowfall_cm | DOUBLE | YES |  |  |  |
| average_surface_pressure_hpa | DOUBLE | YES |  |  |  |
| expected_hourly_records | INTEGER | YES |  |  |  |
| actual_hourly_records | INTEGER | YES |  |  |  |
| missing_weather_values | INTEGER | YES |  |  |  |
| coverage_pct | DOUBLE | YES |  |  |  |
| weather_data_type | VARCHAR | NO |  |  |  |
| weather_provider | VARCHAR | NO |  |  |  |
| weather_model | VARCHAR | NO |  |  |  |
| pregame_forecast_eligible | BOOLEAN | YES |  | false |  |
| updated_at_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |

### `game_weather_hourly`

Records: 54096

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| game_id | VARCHAR | NO | PRI |  |  |
| archive_id | VARCHAR | NO | PRI |  |  |
| weather_time_utc | TIMESTAMP WITH TIME ZONE | NO | PRI |  |  |
| temperature_2m | DOUBLE | YES |  |  |  |
| apparent_temperature | DOUBLE | YES |  |  |  |
| relative_humidity_2m | DOUBLE | YES |  |  |  |
| precipitation | DOUBLE | YES |  |  |  |
| rain | DOUBLE | YES |  |  |  |
| snowfall | DOUBLE | YES |  |  |  |
| surface_pressure | DOUBLE | YES |  |  |  |
| wind_speed_10m | DOUBLE | YES |  |  |  |
| wind_direction_10m | DOUBLE | YES |  |  |  |
| wind_gusts_10m | DOUBLE | YES |  |  |  |
| missing_variable_count | INTEGER | YES |  |  |  |
| weather_data_type | VARCHAR | NO |  |  |  |
| weather_provider | VARCHAR | NO |  |  |  |
| weather_model | VARCHAR | NO |  |  |  |

### `participation_advanced_actuals`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| ctx_roster_teammates | DOUBLE | YES |  |  |  |
| ctx_same_position_roster_teammates | DOUBLE | YES |  |  |  |
| ctx_participating_teammates | DOUBLE | YES |  |  |  |
| ctx_same_position_participating_teammates | DOUBLE | YES |  |  |  |
| ctx_unknown_teammates | DOUBLE | YES |  |  |  |
| ctx_same_position_unknown_teammates | DOUBLE | YES |  |  |  |
| ctx_reported_out_teammates | DOUBLE | YES |  |  |  |
| ctx_same_position_reported_out_teammates | DOUBLE | YES |  |  |  |
| ctx_previous_targets | DOUBLE | YES |  |  |  |
| ctx_change_targets | DOUBLE | YES |  |  |  |
| ctx_previous_carries | DOUBLE | YES |  |  |  |
| ctx_change_carries | DOUBLE | YES |  |  |  |
| ctx_previous_total_touches | DOUBLE | YES |  |  |  |
| ctx_change_total_touches | DOUBLE | YES |  |  |  |
| ctx_previous_total_opportunities | DOUBLE | YES |  |  |  |
| ctx_change_total_opportunities | DOUBLE | YES |  |  |  |
| ctx_previous_calculated_target_share | DOUBLE | YES |  |  |  |
| ctx_change_calculated_target_share | DOUBLE | YES |  |  |  |
| ctx_previous_carry_share | DOUBLE | YES |  |  |  |
| ctx_change_carry_share | DOUBLE | YES |  |  |  |
| ctx_teammate_reported_out_prior_targets | DOUBLE | YES |  |  |  |
| ctx_teammate_targets_missing_history | BIGINT | YES |  |  |  |
| ctx_teammate_targets_known_history | BIGINT | YES |  |  |  |
| ctx_teammate_reported_out_prior_carries | DOUBLE | YES |  |  |  |
| ctx_teammate_carries_missing_history | BIGINT | YES |  |  |  |
| ctx_teammate_carries_known_history | BIGINT | YES |  |  |  |
| ctx_teammate_reported_out_prior_total_touches | DOUBLE | YES |  |  |  |
| ctx_teammate_total_touches_missing_history | BIGINT | YES |  |  |  |
| ctx_teammate_total_touches_known_history | BIGINT | YES |  |  |  |
| ctx_teammate_reported_out_prior_total_opportunities | DOUBLE | YES |  |  |  |
| ctx_teammate_total_opportunities_missing_history | BIGINT | YES |  |  |  |
| ctx_teammate_total_opportunities_known_history | BIGINT | YES |  |  |  |
| ctx_ol_roster_count | BIGINT | YES |  |  |  |
| ctx_ol_participating_count | BIGINT | YES |  |  |  |
| ctx_ol_unknown_snap_count | BIGINT | YES |  |  |  |
| ctx_ol_reported_out_count | BIGINT | YES |  |  |  |
| ctx_ol_mean_offense_pct | DOUBLE | YES |  |  |  |
| ctx_ol_top_five_count | BIGINT | YES |  |  |  |
| ctx_ol_top_five_mean_snap_share | DOUBLE | YES |  |  |  |
| ctx_ol_returning_top_five | DOUBLE | YES |  |  |  |
| ctx_ol_top_five_changes | DOUBLE | YES |  |  |  |
| ctx_ol_top_five_continuity | DOUBLE | YES |  |  |  |
| ctx_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `participation_availability`

Records: 499682

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| week | INTEGER | YES |  |  |  |
| game_type | VARCHAR | YES |  |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| full_name | VARCHAR | YES |  |  |  |
| position | VARCHAR | YES |  |  |  |
| status | VARCHAR | YES |  |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| gameday | VARCHAR | YES |  |  |  |
| gametime | VARCHAR | YES |  |  |  |
| home_team | VARCHAR | YES |  |  |  |
| away_team | VARCHAR | YES |  |  |  |
| game_order_timestamp | TIMESTAMP | YES |  |  |  |
| team_game_number | BIGINT | YES |  |  |  |
| offense_snaps | DOUBLE | YES |  |  |  |
| defense_snaps | DOUBLE | YES |  |  |  |
| st_snaps | DOUBLE | YES |  |  |  |
| offense_pct | DOUBLE | YES |  |  |  |
| availability_snap_recorded | BOOLEAN | YES |  |  |  |
| availability_total_snaps | DOUBLE | YES |  |  |  |
| availability_played | BOOLEAN | YES |  |  |  |
| availability_zero_recorded_snaps | BOOLEAN | YES |  |  |  |
| availability_participation_status | VARCHAR | YES |  |  |  |
| injury_game_designation | VARCHAR | YES |  |  |  |
| injury_practice_status | VARCHAR | YES |  |  |  |
| injury_modified_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| availability_injury_report_matched | BOOLEAN | YES |  |  |  |
| availability_out_without_play_evidence | BOOLEAN | YES |  |  |  |
| availability_out_with_play_evidence | BOOLEAN | YES |  |  |  |
| availability_return_after_reported_out | BOOLEAN | YES |  |  |  |
| availability_previous_offense_pct | DOUBLE | YES |  |  |  |
| availability_offense_pct_change | DOUBLE | YES |  |  |  |
| availability_last_3_played_count | DOUBLE | YES |  |  |  |
| availability_last_3_known_count | DOUBLE | YES |  |  |  |
| availability_last_5_played_count | DOUBLE | YES |  |  |  |
| availability_last_5_known_count | DOUBLE | YES |  |  |  |
| availability_last_8_played_count | DOUBLE | YES |  |  |  |
| availability_last_8_known_count | DOUBLE | YES |  |  |  |
| availability_schema_version | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |

### `participation_build_manifest`

Records: 2

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| captured_at_utc | VARCHAR | NO |  |  |  |
| schema_version | VARCHAR | NO |  |  |  |
| seasons_json | VARCHAR | NO |  |  |  |
| row_counts_json | VARCHAR | NO |  |  |  |
| table_count | INTEGER | NO |  |  |  |
| research_only | BOOLEAN | NO |  |  |  |
| pregame_feature_eligible | BOOLEAN | NO |  |  |  |
| model_training_eligible | BOOLEAN | NO |  |  |  |

### `participation_depth_roles`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| role_cutoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| role_roster_status | VARCHAR | YES |  |  |  |
| role_roster_status_detail | VARCHAR | YES |  |  |  |
| role_roster_position | VARCHAR | YES |  |  |  |
| role_roster_matched | BOOLEAN | YES |  |  |  |
| role_roster_active_listed | BOOLEAN | YES |  |  |  |
| role_roster_inactive_listed | BOOLEAN | YES |  |  |  |
| role_roster_reserve_listed | BOOLEAN | YES |  |  |  |
| role_best_listed_rank | BIGINT | YES |  |  |  |
| role_worst_listed_rank | BIGINT | YES |  |  |  |
| role_assignment_count | BIGINT | YES |  |  |  |
| role_distinct_ranks | DOUBLE | YES |  |  |  |
| role_first_rank_assignments | BIGINT | YES |  |  |  |
| role_snapshot_age_hours | DOUBLE | YES |  |  |  |
| role_depth_format | VARCHAR | YES |  |  |  |
| role_any_first_rank | BOOLEAN | YES |  |  |  |
| role_multiple_listed_ranks | BOOLEAN | YES |  |  |  |
| role_rank_range | BIGINT | YES |  |  |  |
| role_depth_matched | BOOLEAN | YES |  |  |  |
| role_previous_listed_rank | BIGINT | YES |  |  |  |
| role_previous_depth_format | VARCHAR | YES |  |  |  |
| role_rank_comparable | BOOLEAN | YES |  |  |  |
| role_rank_change | BIGINT | YES |  |  |  |
| role_promoted | BOOLEAN | YES |  |  |  |
| role_demoted | BOOLEAN | YES |  |  |  |
| role_rank_unchanged | BOOLEAN | YES |  |  |  |
| role_previous_roster_status | VARCHAR | YES |  |  |  |
| role_roster_status_changed | BOOLEAN | YES |  |  |  |
| role_schema_version | VARCHAR | YES |  |  |  |
| role_research_only | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `participation_feature_registry`

Records: 599

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| feature_name | VARCHAR | NO | PRI |  |  |
| feature_family | VARCHAR | YES |  |  |  |
| storage_table | VARCHAR | YES |  |  |  |
| data_type | VARCHAR | YES |  |  |  |
| classification | VARCHAR | YES |  |  |  |
| registry_version | VARCHAR | YES |  |  |  |
| nonmissing_records | BIGINT | YES |  |  |  |
| total_records | BIGINT | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `participation_injury_reports`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| injury_modified_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| injury_practice_status_raw | VARCHAR | YES |  |  |  |
| injury_game_status_raw | VARCHAR | YES |  |  |  |
| injury_practice_status | VARCHAR | YES |  |  |  |
| injury_game_designation | VARCHAR | YES |  |  |  |
| injury_practice_level | BIGINT | YES |  |  |  |
| injury_reported_out | BOOLEAN | YES |  |  |  |
| injury_reported_doubtful | BOOLEAN | YES |  |  |  |
| injury_reported_questionable | BOOLEAN | YES |  |  |  |
| injury_practice_full | BOOLEAN | YES |  |  |  |
| injury_practice_limited | BOOLEAN | YES |  |  |  |
| injury_practice_dnp | BOOLEAN | YES |  |  |  |
| injury_non_injury_reason | BOOLEAN | YES |  |  |  |
| injury_illness_reported | BOOLEAN | YES |  |  |  |
| injury_other_reason_reported | BOOLEAN | YES |  |  |  |
| injury_reason_count | DOUBLE | YES |  |  |  |
| injury_timestamp_available | BOOLEAN | YES |  |  |  |
| injury_schema_version | VARCHAR | YES |  |  |  |
| injury_previous_report_week | BIGINT | YES |  |  |  |
| injury_weeks_since_previous_report | BIGINT | YES |  |  |  |
| injury_prior_report_count | DOUBLE | YES |  |  |  |
| injury_previous_practice_level | BIGINT | YES |  |  |  |
| injury_practice_change_comparable | BOOLEAN | YES |  |  |  |
| injury_practice_level_change | BIGINT | YES |  |  |  |
| injury_practice_improved | BOOLEAN | YES |  |  |  |
| injury_practice_declined | BOOLEAN | YES |  |  |  |
| injury_previous_game_designation | VARCHAR | YES |  |  |  |
| injury_return_to_full_practice | BOOLEAN | YES |  |  |  |
| injury_consecutive_report_weeks | DOUBLE | YES |  |  |  |
| injury_report_matched | BOOLEAN | YES |  |  |  |
| injury_report_age_hours | DOUBLE | YES |  |  |  |
| injury_modified_before_cutoff | BOOLEAN | YES |  |  |  |
| injury_availability_status | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `participation_lagged_features`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| part_last_3_pp_offensive_plays_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_offensive_plays_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_offensive_plays_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_offensive_plays_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_offensive_plays_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_offensive_plays_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_offensive_plays_mean | DOUBLE | YES |  |  |  |
| part_season_pp_offensive_plays_std | DOUBLE | YES |  |  |  |
| part_season_pp_offensive_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_plays_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_plays_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_plays_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_plays_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_plays_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_plays_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_plays_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_passing_plays_mean | DOUBLE | YES |  |  |  |
| part_season_pp_passing_plays_std | DOUBLE | YES |  |  |  |
| part_season_pp_passing_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_plays_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_plays_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_plays_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_plays_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_plays_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_plays_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_plays_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_plays_mean | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_plays_std | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_plays_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_recorded_targets_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_recorded_targets_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_recorded_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_recorded_targets_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_recorded_targets_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_recorded_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_recorded_targets_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_recorded_targets_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_recorded_targets_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_recorded_targets_mean | DOUBLE | YES |  |  |  |
| part_season_pp_recorded_targets_std | DOUBLE | YES |  |  |  |
| part_season_pp_recorded_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_recorded_carries_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_recorded_carries_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_recorded_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_recorded_carries_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_recorded_carries_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_recorded_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_recorded_carries_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_recorded_carries_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_recorded_carries_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_recorded_carries_mean | DOUBLE | YES |  |  |  |
| part_season_pp_recorded_carries_std | DOUBLE | YES |  |  |  |
| part_season_pp_recorded_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_offensive_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_offensive_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_offensive_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_offensive_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_offensive_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_offensive_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_offensive_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_offensive_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_offensive_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_offensive_participation_share_mean | DOUBLE | YES |  |  |  |
| part_season_pp_offensive_participation_share_std | DOUBLE | YES |  |  |  |
| part_season_pp_offensive_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_passing_participation_share_mean | DOUBLE | YES |  |  |  |
| part_season_pp_passing_participation_share_std | DOUBLE | YES |  |  |  |
| part_season_pp_passing_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_participation_share_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_participation_share_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_participation_share_mean | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_participation_share_std | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_participation_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_targets_per_on_field_passing_play_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_targets_per_on_field_passing_play_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_targets_per_on_field_passing_play_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_targets_per_on_field_passing_play_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_targets_per_on_field_passing_play_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_targets_per_on_field_passing_play_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_targets_per_on_field_passing_play_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_targets_per_on_field_passing_play_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_targets_per_on_field_passing_play_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_targets_per_on_field_passing_play_mean | DOUBLE | YES |  |  |  |
| part_season_pp_targets_per_on_field_passing_play_std | DOUBLE | YES |  |  |  |
| part_season_pp_targets_per_on_field_passing_play_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_carries_per_on_field_rushing_play_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_carries_per_on_field_rushing_play_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_carries_per_on_field_rushing_play_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_carries_per_on_field_rushing_play_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_carries_per_on_field_rushing_play_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_carries_per_on_field_rushing_play_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_carries_per_on_field_rushing_play_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_carries_per_on_field_rushing_play_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_carries_per_on_field_rushing_play_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_carries_per_on_field_rushing_play_mean | DOUBLE | YES |  |  |  |
| part_season_pp_carries_per_on_field_rushing_play_std | DOUBLE | YES |  |  |  |
| part_season_pp_carries_per_on_field_rushing_play_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_personnel_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_personnel_coverage_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_personnel_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_personnel_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_personnel_coverage_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_personnel_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_personnel_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_personnel_coverage_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_personnel_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_personnel_coverage_mean | DOUBLE | YES |  |  |  |
| part_season_pp_personnel_coverage_std | DOUBLE | YES |  |  |  |
| part_season_pp_personnel_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_coverage_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_passing_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_coverage_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_passing_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_coverage_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_passing_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_passing_coverage_mean | DOUBLE | YES |  |  |  |
| part_season_pp_passing_coverage_std | DOUBLE | YES |  |  |  |
| part_season_pp_passing_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_coverage_std | DOUBLE | YES |  |  |  |
| part_last_3_pp_rushing_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_coverage_std | DOUBLE | YES |  |  |  |
| part_last_5_pp_rushing_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_coverage_mean | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_coverage_std | DOUBLE | YES |  |  |  |
| part_last_8_pp_rushing_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_coverage_mean | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_coverage_std | DOUBLE | YES |  |  |  |
| part_season_pp_rushing_coverage_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_participating_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_participating_teammates_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_participating_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_participating_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_participating_teammates_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_participating_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_participating_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_participating_teammates_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_participating_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_participating_teammates_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_participating_teammates_std | DOUBLE | YES |  |  |  |
| part_season_ctx_participating_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_unknown_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_unknown_teammates_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_unknown_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_unknown_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_unknown_teammates_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_unknown_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_unknown_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_unknown_teammates_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_unknown_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_unknown_teammates_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_unknown_teammates_std | DOUBLE | YES |  |  |  |
| part_season_ctx_unknown_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_reported_out_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_reported_out_teammates_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_reported_out_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_reported_out_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_reported_out_teammates_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_reported_out_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_reported_out_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_reported_out_teammates_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_reported_out_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_reported_out_teammates_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_reported_out_teammates_std | DOUBLE | YES |  |  |  |
| part_season_ctx_reported_out_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_same_position_participating_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_same_position_participating_teammates_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_same_position_participating_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_same_position_participating_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_same_position_participating_teammates_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_same_position_participating_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_same_position_participating_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_same_position_participating_teammates_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_same_position_participating_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_same_position_participating_teammates_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_same_position_participating_teammates_std | DOUBLE | YES |  |  |  |
| part_season_ctx_same_position_participating_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_same_position_reported_out_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_same_position_reported_out_teammates_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_same_position_reported_out_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_same_position_reported_out_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_same_position_reported_out_teammates_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_same_position_reported_out_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_same_position_reported_out_teammates_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_same_position_reported_out_teammates_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_same_position_reported_out_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_same_position_reported_out_teammates_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_same_position_reported_out_teammates_std | DOUBLE | YES |  |  |  |
| part_season_ctx_same_position_reported_out_teammates_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_targets_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_targets_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_targets_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_targets_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_targets_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_targets_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_targets_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_change_targets_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_change_targets_std | DOUBLE | YES |  |  |  |
| part_season_ctx_change_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_carries_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_carries_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_carries_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_carries_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_carries_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_carries_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_carries_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_change_carries_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_change_carries_std | DOUBLE | YES |  |  |  |
| part_season_ctx_change_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_total_touches_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_total_touches_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_total_touches_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_total_touches_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_total_touches_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_total_touches_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_total_touches_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_total_touches_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_total_touches_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_change_total_touches_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_change_total_touches_std | DOUBLE | YES |  |  |  |
| part_season_ctx_change_total_touches_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_total_opportunities_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_total_opportunities_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_total_opportunities_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_total_opportunities_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_total_opportunities_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_total_opportunities_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_total_opportunities_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_total_opportunities_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_total_opportunities_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_change_total_opportunities_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_change_total_opportunities_std | DOUBLE | YES |  |  |  |
| part_season_ctx_change_total_opportunities_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_calculated_target_share_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_calculated_target_share_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_calculated_target_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_calculated_target_share_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_calculated_target_share_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_calculated_target_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_calculated_target_share_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_calculated_target_share_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_calculated_target_share_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_change_calculated_target_share_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_change_calculated_target_share_std | DOUBLE | YES |  |  |  |
| part_season_ctx_change_calculated_target_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_carry_share_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_carry_share_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_change_carry_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_carry_share_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_carry_share_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_change_carry_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_carry_share_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_carry_share_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_change_carry_share_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_change_carry_share_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_change_carry_share_std | DOUBLE | YES |  |  |  |
| part_season_ctx_change_carry_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_teammate_reported_out_prior_targets_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_teammate_reported_out_prior_targets_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_teammate_reported_out_prior_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_teammate_reported_out_prior_targets_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_teammate_reported_out_prior_targets_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_teammate_reported_out_prior_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_teammate_reported_out_prior_targets_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_teammate_reported_out_prior_targets_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_teammate_reported_out_prior_targets_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_teammate_reported_out_prior_targets_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_teammate_reported_out_prior_targets_std | DOUBLE | YES |  |  |  |
| part_season_ctx_teammate_reported_out_prior_targets_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_teammate_reported_out_prior_carries_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_teammate_reported_out_prior_carries_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_teammate_reported_out_prior_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_teammate_reported_out_prior_carries_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_teammate_reported_out_prior_carries_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_teammate_reported_out_prior_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_teammate_reported_out_prior_carries_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_teammate_reported_out_prior_carries_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_teammate_reported_out_prior_carries_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_teammate_reported_out_prior_carries_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_teammate_reported_out_prior_carries_std | DOUBLE | YES |  |  |  |
| part_season_ctx_teammate_reported_out_prior_carries_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_participating_count_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_participating_count_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_participating_count_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_participating_count_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_participating_count_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_participating_count_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_participating_count_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_participating_count_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_participating_count_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_participating_count_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_participating_count_std | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_participating_count_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_reported_out_count_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_reported_out_count_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_reported_out_count_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_reported_out_count_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_reported_out_count_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_reported_out_count_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_reported_out_count_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_reported_out_count_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_reported_out_count_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_reported_out_count_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_reported_out_count_std | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_reported_out_count_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_mean_snap_share_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_mean_snap_share_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_mean_snap_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_mean_snap_share_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_mean_snap_share_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_mean_snap_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_mean_snap_share_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_mean_snap_share_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_mean_snap_share_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_mean_snap_share_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_mean_snap_share_std | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_mean_snap_share_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_returning_top_five_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_returning_top_five_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_returning_top_five_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_returning_top_five_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_returning_top_five_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_returning_top_five_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_returning_top_five_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_returning_top_five_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_returning_top_five_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_returning_top_five_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_returning_top_five_std | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_returning_top_five_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_changes_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_changes_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_changes_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_changes_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_changes_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_changes_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_changes_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_changes_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_changes_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_changes_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_changes_std | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_changes_sample_count | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_continuity_mean | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_continuity_std | DOUBLE | YES |  |  |  |
| part_last_3_ctx_ol_top_five_continuity_sample_count | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_continuity_mean | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_continuity_std | DOUBLE | YES |  |  |  |
| part_last_5_ctx_ol_top_five_continuity_sample_count | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_continuity_mean | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_continuity_std | DOUBLE | YES |  |  |  |
| part_last_8_ctx_ol_top_five_continuity_sample_count | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_continuity_mean | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_continuity_std | DOUBLE | YES |  |  |  |
| part_season_ctx_ol_top_five_continuity_sample_count | DOUBLE | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `participation_play_actuals`

Records: 93471

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| pp_offensive_plays | BIGINT | YES |  |  |  |
| pp_passing_plays | BIGINT | YES |  |  |  |
| pp_rushing_plays | BIGINT | YES |  |  |  |
| pp_recorded_targets | BIGINT | YES |  |  |  |
| pp_recorded_carries | BIGINT | YES |  |  |  |
| pp_team_eligible_plays | BIGINT | YES |  |  |  |
| pp_team_matched_plays | BIGINT | YES |  |  |  |
| pp_team_covered_plays | BIGINT | YES |  |  |  |
| pp_team_passing_plays | BIGINT | YES |  |  |  |
| pp_team_rushing_plays | BIGINT | YES |  |  |  |
| pp_team_covered_passing_plays | BIGINT | YES |  |  |  |
| pp_team_covered_rushing_plays | BIGINT | YES |  |  |  |
| pp_personnel_coverage | DOUBLE | YES |  |  |  |
| pp_passing_coverage | DOUBLE | YES |  |  |  |
| pp_rushing_coverage | DOUBLE | YES |  |  |  |
| pp_offensive_participation_share | DOUBLE | YES |  |  |  |
| pp_passing_participation_share | DOUBLE | YES |  |  |  |
| pp_rushing_participation_share | DOUBLE | YES |  |  |  |
| pp_targets_per_on_field_passing_play | DOUBLE | YES |  |  |  |
| pp_carries_per_on_field_rushing_play | DOUBLE | YES |  |  |  |
| pp_actual_routes_run | "NULL" | YES |  |  |  |
| pp_route_participation_rate | "NULL" | YES |  |  |  |
| pp_targets_per_route_run | "NULL" | YES |  |  |  |
| pp_yards_per_route_run | "NULL" | YES |  |  |  |
| pp_schema_version | VARCHAR | YES |  |  |  |
| pp_data_type | VARCHAR | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `participation_route_coverage`

Records: 39222

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| route_attributed_targets | BIGINT | YES |  |  |  |
| route_recorded_targets | BIGINT | YES |  |  |  |
| route_missing_targets | BIGINT | YES |  |  |  |
| route_target_coverage | DOUBLE | YES |  |  |  |
| route_provider | VARCHAR | YES |  |  |  |
| route_schema_version | VARCHAR | YES |  |  |  |
| route_data_type | VARCHAR | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |

### `participation_route_distribution`

Records: 98288

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| route_type | VARCHAR | NO | PRI |  |  |
| route_target_count | BIGINT | YES |  |  |  |
| route_attributed_targets | BIGINT | YES |  |  |  |
| route_recorded_targets | BIGINT | YES |  |  |  |
| route_missing_targets | BIGINT | YES |  |  |  |
| route_target_coverage | DOUBLE | YES |  |  |  |
| route_target_share | DOUBLE | YES |  |  |  |
| route_provider | VARCHAR | YES |  |  |  |
| route_schema_version | VARCHAR | YES |  |  |  |
| route_data_type | VARCHAR | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |

### `participation_snap_history`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| snap_prior_games_recorded | DOUBLE | YES |  |  |  |
| snap_last_3_offense_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_3_offense_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_3_offense_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_5_offense_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_5_offense_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_5_offense_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_8_offense_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_8_offense_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_8_offense_snaps_std | DOUBLE | YES |  |  |  |
| snap_std_offense_snaps_mean | DOUBLE | YES |  |  |  |
| snap_std_offense_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_std_offense_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_3_offense_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_3_offense_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_3_offense_pct_std | DOUBLE | YES |  |  |  |
| snap_last_5_offense_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_5_offense_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_5_offense_pct_std | DOUBLE | YES |  |  |  |
| snap_last_8_offense_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_8_offense_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_8_offense_pct_std | DOUBLE | YES |  |  |  |
| snap_std_offense_pct_mean | DOUBLE | YES |  |  |  |
| snap_std_offense_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_std_offense_pct_std | DOUBLE | YES |  |  |  |
| snap_last_3_defense_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_3_defense_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_3_defense_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_5_defense_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_5_defense_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_5_defense_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_8_defense_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_8_defense_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_8_defense_snaps_std | DOUBLE | YES |  |  |  |
| snap_std_defense_snaps_mean | DOUBLE | YES |  |  |  |
| snap_std_defense_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_std_defense_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_3_defense_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_3_defense_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_3_defense_pct_std | DOUBLE | YES |  |  |  |
| snap_last_5_defense_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_5_defense_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_5_defense_pct_std | DOUBLE | YES |  |  |  |
| snap_last_8_defense_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_8_defense_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_8_defense_pct_std | DOUBLE | YES |  |  |  |
| snap_std_defense_pct_mean | DOUBLE | YES |  |  |  |
| snap_std_defense_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_std_defense_pct_std | DOUBLE | YES |  |  |  |
| snap_last_3_st_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_3_st_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_3_st_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_5_st_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_5_st_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_5_st_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_8_st_snaps_mean | DOUBLE | YES |  |  |  |
| snap_last_8_st_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_last_8_st_snaps_std | DOUBLE | YES |  |  |  |
| snap_std_st_snaps_mean | DOUBLE | YES |  |  |  |
| snap_std_st_snaps_sample_count | DOUBLE | YES |  |  |  |
| snap_std_st_snaps_std | DOUBLE | YES |  |  |  |
| snap_last_3_st_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_3_st_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_3_st_pct_std | DOUBLE | YES |  |  |  |
| snap_last_5_st_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_5_st_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_5_st_pct_std | DOUBLE | YES |  |  |  |
| snap_last_8_st_pct_mean | DOUBLE | YES |  |  |  |
| snap_last_8_st_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_last_8_st_pct_std | DOUBLE | YES |  |  |  |
| snap_std_st_pct_mean | DOUBLE | YES |  |  |  |
| snap_std_st_pct_sample_count | DOUBLE | YES |  |  |  |
| snap_std_st_pct_std | DOUBLE | YES |  |  |  |
| snap_role_offense_snaps_recent_mean | DOUBLE | YES |  |  |  |
| snap_role_offense_snaps_baseline_mean | DOUBLE | YES |  |  |  |
| snap_role_offense_snaps_absolute_change | DOUBLE | YES |  |  |  |
| snap_role_offense_snaps_relative_change | DOUBLE | YES |  |  |  |
| snap_role_offense_snaps_comparable | BOOLEAN | YES |  |  |  |
| snap_role_offense_pct_recent_mean | DOUBLE | YES |  |  |  |
| snap_role_offense_pct_baseline_mean | DOUBLE | YES |  |  |  |
| snap_role_offense_pct_absolute_change | DOUBLE | YES |  |  |  |
| snap_role_offense_pct_relative_change | DOUBLE | YES |  |  |  |
| snap_role_offense_pct_comparable | BOOLEAN | YES |  |  |  |
| research_only | BOOLEAN | YES |  |  |  |
| publication_time_verified | BOOLEAN | YES |  |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

### `participation_source_manifest`

Records: 12

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| season | INTEGER | NO | PRI |  |  |
| captured_at_utc | VARCHAR | NO |  |  |  |
| season_fingerprint | VARCHAR | NO |  |  |  |
| fingerprint_version | VARCHAR | NO |  |  |  |
| source_details_json | VARCHAR | NO |  |  |  |
| source_lineage_verified | BOOLEAN | NO |  |  |  |
| pregame_feature_eligible | BOOLEAN | NO |  |  |  |
| model_training_eligible | BOOLEAN | NO |  |  |  |

### `player_feature_availability`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| pregame_feature_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |
| availability_status | VARCHAR | YES |  |  |  |
| availability_reason | VARCHAR | YES |  |  |  |
| dataset_schema_version | VARCHAR | YES |  |  |  |

### `player_feature_context`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| week | INTEGER | YES |  |  |  |
| season_type | VARCHAR | YES |  |  |  |
| player_display_name | VARCHAR | YES |  |  |  |
| model_position | VARCHAR | YES |  |  |  |
| opponent_team | VARCHAR | YES |  |  |  |
| game_order_timestamp | TIMESTAMP | YES |  |  |  |

### `player_feature_manifest`

Records: 23

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| season | INTEGER | NO |  |  |  |
| created_at_utc | VARCHAR | NO |  |  |  |
| storage_schema_version | VARCHAR | NO |  |  |  |
| player_records | BIGINT | NO |  |  |  |
| candidate_features | INTEGER | NO |  |  |  |
| table_counts_json | VARCHAR | NO |  |  |  |
| storage_mode | VARCHAR | NO |  |  |  |
| pregame_feature_eligible | BOOLEAN | NO |  |  |  |
| model_training_eligible | BOOLEAN | NO |  |  |  |
| source_lineage_verified | BOOLEAN | NO |  |  |  |

### `player_feature_registry`

Records: 2677

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| column_name | VARCHAR | NO | PRI |  |  |
| category | VARCHAR | YES |  |  |  |
| feature_family | VARCHAR | YES |  |  |  |
| candidate_feature | BOOLEAN | YES |  |  |  |
| requires_point_in_time_validation | BOOLEAN | YES |  |  |  |
| approved_for_pregame | BOOLEAN | YES |  |  |  |
| approved_for_model_training | BOOLEAN | YES |  |  |  |
| registry_version | VARCHAR | YES |  |  |  |

### `player_feature_source_manifest`

Records: 12

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| build_id | VARCHAR | NO | PRI |  |  |
| season | INTEGER | NO |  |  |  |
| captured_at_utc | VARCHAR | NO |  |  |  |
| season_fingerprint | VARCHAR | NO |  |  |  |
| fingerprint_version | VARCHAR | NO |  |  |  |
| feature_code_sha256 | VARCHAR | NO |  |  |  |
| source_details_json | VARCHAR | NO |  |  |  |
| source_manifest_version | VARCHAR | NO |  |  |  |
| source_lineage_verified | BOOLEAN | NO |  |  |  |

### `player_features_coverage`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| prior_games_recorded | BIGINT | YES |  |  |  |
| last_3_games_available | BIGINT | YES |  |  |  |
| last_3_attempts_sample_count | BIGINT | YES |  |  |  |
| last_3_completions_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_yards_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_tds_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_interceptions_sample_count | BIGINT | YES |  |  |  |
| last_3_sacks_suffered_sample_count | BIGINT | YES |  |  |  |
| last_3_completion_pct_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_yards_per_attempt_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_epa_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_cpoe_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_3_pass_attempt_share_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| last_3_carries_sample_count | BIGINT | YES |  |  |  |
| last_3_rushing_yards_sample_count | BIGINT | YES |  |  |  |
| last_3_rushing_tds_sample_count | BIGINT | YES |  |  |  |
| last_3_rushing_first_downs_sample_count | BIGINT | YES |  |  |  |
| last_3_yards_per_carry_sample_count | BIGINT | YES |  |  |  |
| last_3_rushing_epa_sample_count | BIGINT | YES |  |  |  |
| last_3_rushing_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_3_carry_share_sample_count | BIGINT | YES |  |  |  |
| last_3_targets_sample_count | BIGINT | YES |  |  |  |
| last_3_receptions_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_yards_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_tds_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_air_yards_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_yards_after_catch_sample_count | BIGINT | YES |  |  |  |
| last_3_catch_rate_sample_count | BIGINT | YES |  |  |  |
| last_3_yards_per_target_sample_count | BIGINT | YES |  |  |  |
| last_3_yards_per_reception_sample_count | BIGINT | YES |  |  |  |
| last_3_average_depth_of_target_sample_count | BIGINT | YES |  |  |  |
| last_3_yac_per_reception_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_epa_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_3_calculated_target_share_sample_count | BIGINT | YES |  |  |  |
| last_3_calculated_air_yards_share_sample_count | BIGINT | YES |  |  |  |
| last_3_calculated_wopr_sample_count | BIGINT | YES |  |  |  |
| last_3_total_touches_sample_count | BIGINT | YES |  |  |  |
| last_3_total_opportunities_sample_count | BIGINT | YES |  |  |  |
| last_3_scrimmage_yards_sample_count | BIGINT | YES |  |  |  |
| last_3_scrimmage_tds_sample_count | BIGINT | YES |  |  |  |
| last_3_yards_per_touch_sample_count | BIGINT | YES |  |  |  |
| last_3_touch_share_sample_count | BIGINT | YES |  |  |  |
| last_3_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| last_3_team_pass_attempts_sample_count | BIGINT | YES |  |  |  |
| last_3_team_carries_sample_count | BIGINT | YES |  |  |  |
| last_3_team_targets_sample_count | BIGINT | YES |  |  |  |
| last_3_team_statistical_play_volume_sample_count | BIGINT | YES |  |  |  |
| last_3_team_pass_volume_rate_sample_count | BIGINT | YES |  |  |  |
| last_3_team_rush_volume_rate_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_qb_dropbacks_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_qb_scrambles_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_non_scramble_carries_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_pass_attempts_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_carries_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_targets_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_receptions_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_inside_10_carries_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_inside_10_targets_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_inside_5_carries_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_inside_5_targets_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_goal_to_go_play_carries_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_goal_to_go_play_targets_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_third_down_carries_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_third_down_targets_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_carries_share_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_targets_share_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_inside_5_carries_share_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_inside_5_targets_share_sample_count | BIGINT | YES |  |  |  |
| last_5_games_available | BIGINT | YES |  |  |  |
| last_5_attempts_sample_count | BIGINT | YES |  |  |  |
| last_5_completions_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_yards_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_tds_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_interceptions_sample_count | BIGINT | YES |  |  |  |
| last_5_sacks_suffered_sample_count | BIGINT | YES |  |  |  |
| last_5_completion_pct_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_yards_per_attempt_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_epa_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_cpoe_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_5_pass_attempt_share_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| last_5_carries_sample_count | BIGINT | YES |  |  |  |
| last_5_rushing_yards_sample_count | BIGINT | YES |  |  |  |
| last_5_rushing_tds_sample_count | BIGINT | YES |  |  |  |
| last_5_rushing_first_downs_sample_count | BIGINT | YES |  |  |  |
| last_5_yards_per_carry_sample_count | BIGINT | YES |  |  |  |
| last_5_rushing_epa_sample_count | BIGINT | YES |  |  |  |
| last_5_rushing_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_5_carry_share_sample_count | BIGINT | YES |  |  |  |
| last_5_targets_sample_count | BIGINT | YES |  |  |  |
| last_5_receptions_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_yards_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_tds_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_air_yards_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_yards_after_catch_sample_count | BIGINT | YES |  |  |  |
| last_5_catch_rate_sample_count | BIGINT | YES |  |  |  |
| last_5_yards_per_target_sample_count | BIGINT | YES |  |  |  |
| last_5_yards_per_reception_sample_count | BIGINT | YES |  |  |  |
| last_5_average_depth_of_target_sample_count | BIGINT | YES |  |  |  |
| last_5_yac_per_reception_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_epa_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_5_calculated_target_share_sample_count | BIGINT | YES |  |  |  |
| last_5_calculated_air_yards_share_sample_count | BIGINT | YES |  |  |  |
| last_5_calculated_wopr_sample_count | BIGINT | YES |  |  |  |
| last_5_total_touches_sample_count | BIGINT | YES |  |  |  |
| last_5_total_opportunities_sample_count | BIGINT | YES |  |  |  |
| last_5_scrimmage_yards_sample_count | BIGINT | YES |  |  |  |
| last_5_scrimmage_tds_sample_count | BIGINT | YES |  |  |  |
| last_5_yards_per_touch_sample_count | BIGINT | YES |  |  |  |
| last_5_touch_share_sample_count | BIGINT | YES |  |  |  |
| last_5_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| last_5_team_pass_attempts_sample_count | BIGINT | YES |  |  |  |
| last_5_team_carries_sample_count | BIGINT | YES |  |  |  |
| last_5_team_targets_sample_count | BIGINT | YES |  |  |  |
| last_5_team_statistical_play_volume_sample_count | BIGINT | YES |  |  |  |
| last_5_team_pass_volume_rate_sample_count | BIGINT | YES |  |  |  |
| last_5_team_rush_volume_rate_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_qb_dropbacks_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_qb_scrambles_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_non_scramble_carries_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_carries_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_targets_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_receptions_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_inside_10_carries_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_inside_10_targets_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_inside_5_carries_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_inside_5_targets_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_goal_to_go_play_carries_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_goal_to_go_play_targets_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_third_down_carries_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_third_down_targets_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_carries_share_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_targets_share_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_inside_5_carries_share_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_inside_5_targets_share_sample_count | BIGINT | YES |  |  |  |
| last_8_games_available | BIGINT | YES |  |  |  |
| last_8_attempts_sample_count | BIGINT | YES |  |  |  |
| last_8_completions_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_yards_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_tds_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_interceptions_sample_count | BIGINT | YES |  |  |  |
| last_8_sacks_suffered_sample_count | BIGINT | YES |  |  |  |
| last_8_completion_pct_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_yards_per_attempt_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_epa_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_cpoe_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_8_pass_attempt_share_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| last_8_carries_sample_count | BIGINT | YES |  |  |  |
| last_8_rushing_yards_sample_count | BIGINT | YES |  |  |  |
| last_8_rushing_tds_sample_count | BIGINT | YES |  |  |  |
| last_8_rushing_first_downs_sample_count | BIGINT | YES |  |  |  |
| last_8_yards_per_carry_sample_count | BIGINT | YES |  |  |  |
| last_8_rushing_epa_sample_count | BIGINT | YES |  |  |  |
| last_8_rushing_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_8_carry_share_sample_count | BIGINT | YES |  |  |  |
| last_8_targets_sample_count | BIGINT | YES |  |  |  |
| last_8_receptions_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_yards_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_tds_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_air_yards_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_yards_after_catch_sample_count | BIGINT | YES |  |  |  |
| last_8_catch_rate_sample_count | BIGINT | YES |  |  |  |
| last_8_yards_per_target_sample_count | BIGINT | YES |  |  |  |
| last_8_yards_per_reception_sample_count | BIGINT | YES |  |  |  |
| last_8_average_depth_of_target_sample_count | BIGINT | YES |  |  |  |
| last_8_yac_per_reception_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_epa_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_td_rate_sample_count | BIGINT | YES |  |  |  |
| last_8_calculated_target_share_sample_count | BIGINT | YES |  |  |  |
| last_8_calculated_air_yards_share_sample_count | BIGINT | YES |  |  |  |
| last_8_calculated_wopr_sample_count | BIGINT | YES |  |  |  |
| last_8_total_touches_sample_count | BIGINT | YES |  |  |  |
| last_8_total_opportunities_sample_count | BIGINT | YES |  |  |  |
| last_8_scrimmage_yards_sample_count | BIGINT | YES |  |  |  |
| last_8_scrimmage_tds_sample_count | BIGINT | YES |  |  |  |
| last_8_yards_per_touch_sample_count | BIGINT | YES |  |  |  |
| last_8_touch_share_sample_count | BIGINT | YES |  |  |  |
| last_8_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| last_8_team_pass_attempts_sample_count | BIGINT | YES |  |  |  |
| last_8_team_carries_sample_count | BIGINT | YES |  |  |  |
| last_8_team_targets_sample_count | BIGINT | YES |  |  |  |
| last_8_team_statistical_play_volume_sample_count | BIGINT | YES |  |  |  |
| last_8_team_pass_volume_rate_sample_count | BIGINT | YES |  |  |  |
| last_8_team_rush_volume_rate_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_qb_dropbacks_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_qb_scrambles_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_non_scramble_carries_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_carries_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_targets_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_receptions_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_inside_10_carries_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_inside_10_targets_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_inside_5_carries_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_inside_5_targets_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_goal_to_go_play_carries_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_goal_to_go_play_targets_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_third_down_carries_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_third_down_targets_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_carries_share_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_targets_share_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_inside_5_carries_share_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_inside_5_targets_share_sample_count | BIGINT | YES |  |  |  |
| std_games_recorded | BIGINT | YES |  |  |  |
| std_attempts_sample_count | BIGINT | YES |  |  |  |
| std_completions_sample_count | BIGINT | YES |  |  |  |
| std_passing_yards_sample_count | BIGINT | YES |  |  |  |
| std_passing_tds_sample_count | BIGINT | YES |  |  |  |
| std_passing_interceptions_sample_count | BIGINT | YES |  |  |  |
| std_sacks_suffered_sample_count | BIGINT | YES |  |  |  |
| std_completion_pct_sample_count | BIGINT | YES |  |  |  |
| std_passing_yards_per_attempt_sample_count | BIGINT | YES |  |  |  |
| std_passing_epa_sample_count | BIGINT | YES |  |  |  |
| std_passing_cpoe_sample_count | BIGINT | YES |  |  |  |
| std_passing_td_rate_sample_count | BIGINT | YES |  |  |  |
| std_pass_attempt_share_sample_count | BIGINT | YES |  |  |  |
| std_passing_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| std_carries_sample_count | BIGINT | YES |  |  |  |
| std_rushing_yards_sample_count | BIGINT | YES |  |  |  |
| std_rushing_tds_sample_count | BIGINT | YES |  |  |  |
| std_rushing_first_downs_sample_count | BIGINT | YES |  |  |  |
| std_yards_per_carry_sample_count | BIGINT | YES |  |  |  |
| std_rushing_epa_sample_count | BIGINT | YES |  |  |  |
| std_rushing_td_rate_sample_count | BIGINT | YES |  |  |  |
| std_carry_share_sample_count | BIGINT | YES |  |  |  |
| std_targets_sample_count | BIGINT | YES |  |  |  |
| std_receptions_sample_count | BIGINT | YES |  |  |  |
| std_receiving_yards_sample_count | BIGINT | YES |  |  |  |
| std_receiving_tds_sample_count | BIGINT | YES |  |  |  |
| std_receiving_air_yards_sample_count | BIGINT | YES |  |  |  |
| std_receiving_yards_after_catch_sample_count | BIGINT | YES |  |  |  |
| std_catch_rate_sample_count | BIGINT | YES |  |  |  |
| std_yards_per_target_sample_count | BIGINT | YES |  |  |  |
| std_yards_per_reception_sample_count | BIGINT | YES |  |  |  |
| std_average_depth_of_target_sample_count | BIGINT | YES |  |  |  |
| std_yac_per_reception_sample_count | BIGINT | YES |  |  |  |
| std_receiving_epa_sample_count | BIGINT | YES |  |  |  |
| std_receiving_td_rate_sample_count | BIGINT | YES |  |  |  |
| std_calculated_target_share_sample_count | BIGINT | YES |  |  |  |
| std_calculated_air_yards_share_sample_count | BIGINT | YES |  |  |  |
| std_calculated_wopr_sample_count | BIGINT | YES |  |  |  |
| std_total_touches_sample_count | BIGINT | YES |  |  |  |
| std_total_opportunities_sample_count | BIGINT | YES |  |  |  |
| std_scrimmage_yards_sample_count | BIGINT | YES |  |  |  |
| std_scrimmage_tds_sample_count | BIGINT | YES |  |  |  |
| std_yards_per_touch_sample_count | BIGINT | YES |  |  |  |
| std_touch_share_sample_count | BIGINT | YES |  |  |  |
| std_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| std_team_pass_attempts_sample_count | BIGINT | YES |  |  |  |
| std_team_carries_sample_count | BIGINT | YES |  |  |  |
| std_team_targets_sample_count | BIGINT | YES |  |  |  |
| std_team_statistical_play_volume_sample_count | BIGINT | YES |  |  |  |
| std_team_pass_volume_rate_sample_count | BIGINT | YES |  |  |  |
| std_team_rush_volume_rate_sample_count | BIGINT | YES |  |  |  |
| std_filtered_qb_dropbacks_sample_count | BIGINT | YES |  |  |  |
| std_filtered_qb_scrambles_sample_count | BIGINT | YES |  |  |  |
| std_filtered_non_scramble_carries_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_carries_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_targets_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_receptions_sample_count | BIGINT | YES |  |  |  |
| std_filtered_inside_10_carries_sample_count | BIGINT | YES |  |  |  |
| std_filtered_inside_10_targets_sample_count | BIGINT | YES |  |  |  |
| std_filtered_inside_5_carries_sample_count | BIGINT | YES |  |  |  |
| std_filtered_inside_5_targets_sample_count | BIGINT | YES |  |  |  |
| std_filtered_goal_to_go_play_carries_sample_count | BIGINT | YES |  |  |  |
| std_filtered_goal_to_go_play_targets_sample_count | BIGINT | YES |  |  |  |
| std_filtered_third_down_carries_sample_count | BIGINT | YES |  |  |  |
| std_filtered_third_down_targets_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_carries_share_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_targets_share_sample_count | BIGINT | YES |  |  |  |
| std_filtered_inside_5_carries_share_sample_count | BIGINT | YES |  |  |  |
| std_filtered_inside_5_targets_share_sample_count | BIGINT | YES |  |  |  |
| std_passing_attempts_plus_sacks_sample_count | BIGINT | YES |  |  |  |
| std_passing_air_yards_sample_count | BIGINT | YES |  |  |  |
| std_team_attempts_plus_sacks_sample_count | BIGINT | YES |  |  |  |
| std_team_receptions_sample_count | BIGINT | YES |  |  |  |
| std_team_receiving_air_yards_sample_count | BIGINT | YES |  |  |  |
| std_team_touches_sample_count | BIGINT | YES |  |  |  |
| std_team_opportunities_sample_count | BIGINT | YES |  |  |  |
| std_attempts_complete | BOOLEAN | YES |  |  |  |
| std_completions_complete | BOOLEAN | YES |  |  |  |
| std_passing_yards_complete | BOOLEAN | YES |  |  |  |
| std_passing_tds_complete | BOOLEAN | YES |  |  |  |
| std_passing_interceptions_complete | BOOLEAN | YES |  |  |  |
| std_sacks_suffered_complete | BOOLEAN | YES |  |  |  |
| std_passing_attempts_plus_sacks_complete | BOOLEAN | YES |  |  |  |
| std_passing_air_yards_complete | BOOLEAN | YES |  |  |  |
| std_carries_complete | BOOLEAN | YES |  |  |  |
| std_rushing_yards_complete | BOOLEAN | YES |  |  |  |
| std_rushing_tds_complete | BOOLEAN | YES |  |  |  |
| std_targets_complete | BOOLEAN | YES |  |  |  |
| std_receptions_complete | BOOLEAN | YES |  |  |  |
| std_receiving_yards_complete | BOOLEAN | YES |  |  |  |
| std_receiving_tds_complete | BOOLEAN | YES |  |  |  |
| std_receiving_air_yards_complete | BOOLEAN | YES |  |  |  |
| std_receiving_yards_after_catch_complete | BOOLEAN | YES |  |  |  |
| std_total_touches_complete | BOOLEAN | YES |  |  |  |
| std_total_opportunities_complete | BOOLEAN | YES |  |  |  |
| std_scrimmage_yards_complete | BOOLEAN | YES |  |  |  |
| std_scrimmage_tds_complete | BOOLEAN | YES |  |  |  |
| std_team_pass_attempts_complete | BOOLEAN | YES |  |  |  |
| std_team_attempts_plus_sacks_complete | BOOLEAN | YES |  |  |  |
| std_team_carries_complete | BOOLEAN | YES |  |  |  |
| std_team_targets_complete | BOOLEAN | YES |  |  |  |
| std_team_receptions_complete | BOOLEAN | YES |  |  |  |
| std_team_receiving_air_yards_complete | BOOLEAN | YES |  |  |  |
| std_team_touches_complete | BOOLEAN | YES |  |  |  |
| std_team_opportunities_complete | BOOLEAN | YES |  |  |  |
| std_filtered_qb_dropbacks_complete | BOOLEAN | YES |  |  |  |
| std_filtered_qb_scrambles_complete | BOOLEAN | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_complete | BOOLEAN | YES |  |  |  |
| std_filtered_red_zone_carries_complete | BOOLEAN | YES |  |  |  |
| std_filtered_red_zone_targets_complete | BOOLEAN | YES |  |  |  |
| std_filtered_red_zone_receptions_complete | BOOLEAN | YES |  |  |  |
| std_filtered_inside_10_carries_complete | BOOLEAN | YES |  |  |  |
| std_filtered_inside_10_targets_complete | BOOLEAN | YES |  |  |  |
| std_filtered_inside_5_carries_complete | BOOLEAN | YES |  |  |  |
| std_filtered_inside_5_targets_complete | BOOLEAN | YES |  |  |  |
| std_filtered_goal_to_go_play_carries_complete | BOOLEAN | YES |  |  |  |
| std_filtered_goal_to_go_play_targets_complete | BOOLEAN | YES |  |  |  |
| std_weighted_completion_pct_sample_count | BIGINT | YES |  |  |  |
| std_weighted_passing_yards_per_attempt_sample_count | BIGINT | YES |  |  |  |
| std_weighted_passing_td_rate_sample_count | BIGINT | YES |  |  |  |
| std_weighted_interception_rate_sample_count | BIGINT | YES |  |  |  |
| std_weighted_sack_rate_sample_count | BIGINT | YES |  |  |  |
| std_weighted_yards_per_carry_sample_count | BIGINT | YES |  |  |  |
| std_weighted_rushing_td_rate_sample_count | BIGINT | YES |  |  |  |
| std_weighted_catch_rate_sample_count | BIGINT | YES |  |  |  |
| std_weighted_yards_per_target_sample_count | BIGINT | YES |  |  |  |
| std_weighted_yards_per_reception_sample_count | BIGINT | YES |  |  |  |
| std_weighted_average_depth_of_target_sample_count | BIGINT | YES |  |  |  |
| std_weighted_yac_per_reception_sample_count | BIGINT | YES |  |  |  |
| std_weighted_receiving_td_rate_sample_count | BIGINT | YES |  |  |  |
| std_weighted_yards_per_touch_sample_count | BIGINT | YES |  |  |  |
| std_weighted_pass_attempt_share_sample_count | BIGINT | YES |  |  |  |
| std_weighted_passing_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| std_weighted_carry_share_sample_count | BIGINT | YES |  |  |  |
| std_weighted_target_share_sample_count | BIGINT | YES |  |  |  |
| std_weighted_reception_share_sample_count | BIGINT | YES |  |  |  |
| std_weighted_air_yards_share_sample_count | BIGINT | YES |  |  |  |
| std_weighted_touch_share_sample_count | BIGINT | YES |  |  |  |
| std_weighted_opportunity_share_sample_count | BIGINT | YES |  |  |  |
| last_3_attempts_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_completions_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_interceptions_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_passing_yards_per_attempt_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_completion_pct_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_rushing_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_rushing_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_yards_per_carry_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_carry_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_targets_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_receptions_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_catch_rate_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_yards_per_target_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_yards_per_reception_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_receiving_air_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_average_depth_of_target_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_calculated_target_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_calculated_air_yards_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_total_touches_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_total_opportunities_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_scrimmage_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_scrimmage_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_yards_per_touch_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_touch_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_opportunity_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_qb_dropbacks_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_qb_scrambles_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_pass_attempts_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_red_zone_targets_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_inside_5_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_3_filtered_inside_5_targets_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_attempts_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_completions_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_interceptions_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_passing_yards_per_attempt_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_completion_pct_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_rushing_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_rushing_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_yards_per_carry_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_carry_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_targets_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_receptions_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_catch_rate_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_yards_per_target_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_yards_per_reception_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_receiving_air_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_average_depth_of_target_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_calculated_target_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_calculated_air_yards_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_total_touches_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_total_opportunities_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_scrimmage_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_scrimmage_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_yards_per_touch_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_touch_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_opportunity_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_qb_dropbacks_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_qb_scrambles_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_red_zone_targets_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_inside_5_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_5_filtered_inside_5_targets_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_attempts_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_completions_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_interceptions_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_passing_yards_per_attempt_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_completion_pct_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_rushing_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_rushing_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_yards_per_carry_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_carry_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_targets_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_receptions_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_catch_rate_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_yards_per_target_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_yards_per_reception_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_receiving_air_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_average_depth_of_target_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_calculated_target_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_calculated_air_yards_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_total_touches_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_total_opportunities_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_scrimmage_yards_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_scrimmage_tds_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_yards_per_touch_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_touch_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_opportunity_share_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_qb_dropbacks_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_qb_scrambles_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_red_zone_targets_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_inside_5_carries_variability_sample_count | BIGINT | YES |  |  |  |
| last_8_filtered_inside_5_targets_variability_sample_count | BIGINT | YES |  |  |  |
| std_attempts_variability_sample_count | BIGINT | YES |  |  |  |
| std_completions_variability_sample_count | BIGINT | YES |  |  |  |
| std_passing_yards_variability_sample_count | BIGINT | YES |  |  |  |
| std_passing_tds_variability_sample_count | BIGINT | YES |  |  |  |
| std_passing_interceptions_variability_sample_count | BIGINT | YES |  |  |  |
| std_passing_yards_per_attempt_variability_sample_count | BIGINT | YES |  |  |  |
| std_completion_pct_variability_sample_count | BIGINT | YES |  |  |  |
| std_carries_variability_sample_count | BIGINT | YES |  |  |  |
| std_rushing_yards_variability_sample_count | BIGINT | YES |  |  |  |
| std_rushing_tds_variability_sample_count | BIGINT | YES |  |  |  |
| std_yards_per_carry_variability_sample_count | BIGINT | YES |  |  |  |
| std_carry_share_variability_sample_count | BIGINT | YES |  |  |  |
| std_targets_variability_sample_count | BIGINT | YES |  |  |  |
| std_receptions_variability_sample_count | BIGINT | YES |  |  |  |
| std_receiving_yards_variability_sample_count | BIGINT | YES |  |  |  |
| std_receiving_tds_variability_sample_count | BIGINT | YES |  |  |  |
| std_catch_rate_variability_sample_count | BIGINT | YES |  |  |  |
| std_yards_per_target_variability_sample_count | BIGINT | YES |  |  |  |
| std_yards_per_reception_variability_sample_count | BIGINT | YES |  |  |  |
| std_receiving_air_yards_variability_sample_count | BIGINT | YES |  |  |  |
| std_average_depth_of_target_variability_sample_count | BIGINT | YES |  |  |  |
| std_calculated_target_share_variability_sample_count | BIGINT | YES |  |  |  |
| std_calculated_air_yards_share_variability_sample_count | BIGINT | YES |  |  |  |
| std_total_touches_variability_sample_count | BIGINT | YES |  |  |  |
| std_total_opportunities_variability_sample_count | BIGINT | YES |  |  |  |
| std_scrimmage_yards_variability_sample_count | BIGINT | YES |  |  |  |
| std_scrimmage_tds_variability_sample_count | BIGINT | YES |  |  |  |
| std_yards_per_touch_variability_sample_count | BIGINT | YES |  |  |  |
| std_touch_share_variability_sample_count | BIGINT | YES |  |  |  |
| std_opportunity_share_variability_sample_count | BIGINT | YES |  |  |  |
| std_filtered_qb_dropbacks_variability_sample_count | BIGINT | YES |  |  |  |
| std_filtered_qb_scrambles_variability_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_variability_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_carries_variability_sample_count | BIGINT | YES |  |  |  |
| std_filtered_red_zone_targets_variability_sample_count | BIGINT | YES |  |  |  |
| std_filtered_inside_5_carries_variability_sample_count | BIGINT | YES |  |  |  |
| std_filtered_inside_5_targets_variability_sample_count | BIGINT | YES |  |  |  |
| role_attempts_recent_sample_count | BIGINT | YES |  |  |  |
| role_attempts_baseline_sample_count | BIGINT | YES |  |  |  |
| role_attempts_comparable | BOOLEAN | YES |  |  |  |
| role_passing_attempts_plus_sacks_recent_sample_count | BIGINT | YES |  |  |  |
| role_passing_attempts_plus_sacks_baseline_sample_count | BIGINT | YES |  |  |  |
| role_passing_attempts_plus_sacks_comparable | BOOLEAN | YES |  |  |  |
| role_pass_attempt_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_pass_attempt_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_pass_attempt_share_comparable | BOOLEAN | YES |  |  |  |
| role_passing_opportunity_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_passing_opportunity_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_passing_opportunity_share_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_qb_dropbacks_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_qb_dropbacks_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_qb_dropbacks_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_qb_scrambles_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_qb_scrambles_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_qb_scrambles_comparable | BOOLEAN | YES |  |  |  |
| role_carries_recent_sample_count | BIGINT | YES |  |  |  |
| role_carries_baseline_sample_count | BIGINT | YES |  |  |  |
| role_carries_comparable | BOOLEAN | YES |  |  |  |
| role_carry_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_carry_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_carry_share_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_non_scramble_carries_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_non_scramble_carries_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_non_scramble_carries_comparable | BOOLEAN | YES |  |  |  |
| role_targets_recent_sample_count | BIGINT | YES |  |  |  |
| role_targets_baseline_sample_count | BIGINT | YES |  |  |  |
| role_targets_comparable | BOOLEAN | YES |  |  |  |
| role_receptions_recent_sample_count | BIGINT | YES |  |  |  |
| role_receptions_baseline_sample_count | BIGINT | YES |  |  |  |
| role_receptions_comparable | BOOLEAN | YES |  |  |  |
| role_calculated_target_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_calculated_target_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_calculated_target_share_comparable | BOOLEAN | YES |  |  |  |
| role_calculated_air_yards_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_calculated_air_yards_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_calculated_air_yards_share_comparable | BOOLEAN | YES |  |  |  |
| role_receiving_air_yards_recent_sample_count | BIGINT | YES |  |  |  |
| role_receiving_air_yards_baseline_sample_count | BIGINT | YES |  |  |  |
| role_receiving_air_yards_comparable | BOOLEAN | YES |  |  |  |
| role_calculated_wopr_recent_sample_count | BIGINT | YES |  |  |  |
| role_calculated_wopr_baseline_sample_count | BIGINT | YES |  |  |  |
| role_calculated_wopr_comparable | BOOLEAN | YES |  |  |  |
| role_total_touches_recent_sample_count | BIGINT | YES |  |  |  |
| role_total_touches_baseline_sample_count | BIGINT | YES |  |  |  |
| role_total_touches_comparable | BOOLEAN | YES |  |  |  |
| role_total_opportunities_recent_sample_count | BIGINT | YES |  |  |  |
| role_total_opportunities_baseline_sample_count | BIGINT | YES |  |  |  |
| role_total_opportunities_comparable | BOOLEAN | YES |  |  |  |
| role_touch_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_touch_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_touch_share_comparable | BOOLEAN | YES |  |  |  |
| role_opportunity_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_opportunity_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_opportunity_share_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_red_zone_pass_attempts_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_pass_attempts_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_pass_attempts_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_red_zone_carries_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_carries_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_carries_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_red_zone_targets_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_targets_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_targets_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_inside_10_carries_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_inside_10_carries_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_inside_10_carries_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_inside_10_targets_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_inside_10_targets_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_inside_10_targets_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_inside_5_carries_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_inside_5_carries_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_inside_5_carries_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_inside_5_targets_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_inside_5_targets_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_inside_5_targets_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_goal_to_go_play_carries_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_goal_to_go_play_carries_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_goal_to_go_play_carries_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_goal_to_go_play_targets_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_goal_to_go_play_targets_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_goal_to_go_play_targets_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_red_zone_carries_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_carries_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_carries_share_comparable | BOOLEAN | YES |  |  |  |
| role_filtered_red_zone_targets_share_recent_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_targets_share_baseline_sample_count | BIGINT | YES |  |  |  |
| role_filtered_red_zone_targets_share_comparable | BOOLEAN | YES |  |  |  |

### `player_features_production`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| std_attempts_observed_total | DOUBLE | YES |  |  |  |
| std_completions_observed_total | DOUBLE | YES |  |  |  |
| std_passing_yards_observed_total | DOUBLE | YES |  |  |  |
| std_passing_tds_observed_total | DOUBLE | YES |  |  |  |
| std_passing_interceptions_observed_total | DOUBLE | YES |  |  |  |
| std_sacks_suffered_observed_total | DOUBLE | YES |  |  |  |
| std_passing_attempts_plus_sacks_observed_total | DOUBLE | YES |  |  |  |
| std_passing_air_yards_observed_total | DOUBLE | YES |  |  |  |
| std_carries_observed_total | DOUBLE | YES |  |  |  |
| std_rushing_yards_observed_total | DOUBLE | YES |  |  |  |
| std_rushing_tds_observed_total | DOUBLE | YES |  |  |  |
| std_targets_observed_total | DOUBLE | YES |  |  |  |
| std_receptions_observed_total | DOUBLE | YES |  |  |  |
| std_receiving_yards_observed_total | DOUBLE | YES |  |  |  |
| std_receiving_tds_observed_total | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_observed_total | DOUBLE | YES |  |  |  |
| std_receiving_yards_after_catch_observed_total | DOUBLE | YES |  |  |  |
| std_total_touches_observed_total | DOUBLE | YES |  |  |  |
| std_total_opportunities_observed_total | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_observed_total | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_observed_total | DOUBLE | YES |  |  |  |
| std_team_pass_attempts_observed_total | DOUBLE | YES |  |  |  |
| std_team_attempts_plus_sacks_observed_total | DOUBLE | YES |  |  |  |
| std_team_carries_observed_total | DOUBLE | YES |  |  |  |
| std_team_targets_observed_total | DOUBLE | YES |  |  |  |
| std_team_receptions_observed_total | DOUBLE | YES |  |  |  |
| std_team_receiving_air_yards_observed_total | DOUBLE | YES |  |  |  |
| std_team_touches_observed_total | DOUBLE | YES |  |  |  |
| std_team_opportunities_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_receptions_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_inside_10_carries_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_inside_10_targets_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_goal_to_go_play_carries_observed_total | DOUBLE | YES |  |  |  |
| std_filtered_goal_to_go_play_targets_observed_total | DOUBLE | YES |  |  |  |

### `player_features_role`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| role_attempts_recent_mean | DOUBLE | YES |  |  |  |
| role_attempts_baseline_mean | DOUBLE | YES |  |  |  |
| role_attempts_absolute_change | DOUBLE | YES |  |  |  |
| role_attempts_relative_change | DOUBLE | YES |  |  |  |
| role_passing_attempts_plus_sacks_recent_mean | DOUBLE | YES |  |  |  |
| role_passing_attempts_plus_sacks_baseline_mean | DOUBLE | YES |  |  |  |
| role_passing_attempts_plus_sacks_absolute_change | DOUBLE | YES |  |  |  |
| role_passing_attempts_plus_sacks_relative_change | DOUBLE | YES |  |  |  |
| role_pass_attempt_share_recent_mean | DOUBLE | YES |  |  |  |
| role_pass_attempt_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_pass_attempt_share_absolute_change | DOUBLE | YES |  |  |  |
| role_pass_attempt_share_relative_change | DOUBLE | YES |  |  |  |
| role_passing_opportunity_share_recent_mean | DOUBLE | YES |  |  |  |
| role_passing_opportunity_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_passing_opportunity_share_absolute_change | DOUBLE | YES |  |  |  |
| role_passing_opportunity_share_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_qb_dropbacks_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_qb_dropbacks_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_qb_dropbacks_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_qb_dropbacks_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_qb_scrambles_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_qb_scrambles_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_qb_scrambles_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_qb_scrambles_relative_change | DOUBLE | YES |  |  |  |
| role_carries_recent_mean | DOUBLE | YES |  |  |  |
| role_carries_baseline_mean | DOUBLE | YES |  |  |  |
| role_carries_absolute_change | DOUBLE | YES |  |  |  |
| role_carries_relative_change | DOUBLE | YES |  |  |  |
| role_carry_share_recent_mean | DOUBLE | YES |  |  |  |
| role_carry_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_carry_share_absolute_change | DOUBLE | YES |  |  |  |
| role_carry_share_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_non_scramble_carries_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_non_scramble_carries_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_non_scramble_carries_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_non_scramble_carries_relative_change | DOUBLE | YES |  |  |  |
| role_targets_recent_mean | DOUBLE | YES |  |  |  |
| role_targets_baseline_mean | DOUBLE | YES |  |  |  |
| role_targets_absolute_change | DOUBLE | YES |  |  |  |
| role_targets_relative_change | DOUBLE | YES |  |  |  |
| role_receptions_recent_mean | DOUBLE | YES |  |  |  |
| role_receptions_baseline_mean | DOUBLE | YES |  |  |  |
| role_receptions_absolute_change | DOUBLE | YES |  |  |  |
| role_receptions_relative_change | DOUBLE | YES |  |  |  |
| role_calculated_target_share_recent_mean | DOUBLE | YES |  |  |  |
| role_calculated_target_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_calculated_target_share_absolute_change | DOUBLE | YES |  |  |  |
| role_calculated_target_share_relative_change | DOUBLE | YES |  |  |  |
| role_calculated_air_yards_share_recent_mean | DOUBLE | YES |  |  |  |
| role_calculated_air_yards_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_calculated_air_yards_share_absolute_change | DOUBLE | YES |  |  |  |
| role_calculated_air_yards_share_relative_change | DOUBLE | YES |  |  |  |
| role_receiving_air_yards_recent_mean | DOUBLE | YES |  |  |  |
| role_receiving_air_yards_baseline_mean | DOUBLE | YES |  |  |  |
| role_receiving_air_yards_absolute_change | DOUBLE | YES |  |  |  |
| role_receiving_air_yards_relative_change | DOUBLE | YES |  |  |  |
| role_calculated_wopr_recent_mean | DOUBLE | YES |  |  |  |
| role_calculated_wopr_baseline_mean | DOUBLE | YES |  |  |  |
| role_calculated_wopr_absolute_change | DOUBLE | YES |  |  |  |
| role_calculated_wopr_relative_change | DOUBLE | YES |  |  |  |
| role_total_touches_recent_mean | DOUBLE | YES |  |  |  |
| role_total_touches_baseline_mean | DOUBLE | YES |  |  |  |
| role_total_touches_absolute_change | DOUBLE | YES |  |  |  |
| role_total_touches_relative_change | DOUBLE | YES |  |  |  |
| role_total_opportunities_recent_mean | DOUBLE | YES |  |  |  |
| role_total_opportunities_baseline_mean | DOUBLE | YES |  |  |  |
| role_total_opportunities_absolute_change | DOUBLE | YES |  |  |  |
| role_total_opportunities_relative_change | DOUBLE | YES |  |  |  |
| role_touch_share_recent_mean | DOUBLE | YES |  |  |  |
| role_touch_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_touch_share_absolute_change | DOUBLE | YES |  |  |  |
| role_touch_share_relative_change | DOUBLE | YES |  |  |  |
| role_opportunity_share_recent_mean | DOUBLE | YES |  |  |  |
| role_opportunity_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_opportunity_share_absolute_change | DOUBLE | YES |  |  |  |
| role_opportunity_share_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_pass_attempts_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_pass_attempts_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_pass_attempts_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_pass_attempts_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_carries_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_carries_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_carries_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_carries_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_targets_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_targets_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_targets_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_targets_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_inside_10_carries_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_inside_10_carries_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_inside_10_carries_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_inside_10_carries_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_inside_10_targets_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_inside_10_targets_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_inside_10_targets_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_inside_10_targets_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_inside_5_carries_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_inside_5_carries_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_inside_5_carries_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_inside_5_carries_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_inside_5_targets_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_inside_5_targets_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_inside_5_targets_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_inside_5_targets_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_goal_to_go_play_carries_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_goal_to_go_play_carries_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_goal_to_go_play_carries_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_goal_to_go_play_carries_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_goal_to_go_play_targets_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_goal_to_go_play_targets_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_goal_to_go_play_targets_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_goal_to_go_play_targets_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_carries_share_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_carries_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_carries_share_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_carries_share_relative_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_targets_share_recent_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_targets_share_baseline_mean | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_targets_share_absolute_change | DOUBLE | YES |  |  |  |
| role_filtered_red_zone_targets_share_relative_change | DOUBLE | YES |  |  |  |

### `player_features_rolling`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| last_3_attempts_mean | DOUBLE | YES |  |  |  |
| last_3_completions_mean | DOUBLE | YES |  |  |  |
| last_3_passing_yards_mean | DOUBLE | YES |  |  |  |
| last_3_passing_tds_mean | DOUBLE | YES |  |  |  |
| last_3_passing_interceptions_mean | DOUBLE | YES |  |  |  |
| last_3_sacks_suffered_mean | DOUBLE | YES |  |  |  |
| last_3_completion_pct_mean | DOUBLE | YES |  |  |  |
| last_3_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| last_3_passing_epa_mean | DOUBLE | YES |  |  |  |
| last_3_passing_cpoe_mean | DOUBLE | YES |  |  |  |
| last_3_passing_td_rate_mean | DOUBLE | YES |  |  |  |
| last_3_pass_attempt_share_mean | DOUBLE | YES |  |  |  |
| last_3_passing_opportunity_share_mean | DOUBLE | YES |  |  |  |
| last_3_carries_mean | DOUBLE | YES |  |  |  |
| last_3_rushing_yards_mean | DOUBLE | YES |  |  |  |
| last_3_rushing_tds_mean | DOUBLE | YES |  |  |  |
| last_3_rushing_first_downs_mean | DOUBLE | YES |  |  |  |
| last_3_yards_per_carry_mean | DOUBLE | YES |  |  |  |
| last_3_rushing_epa_mean | DOUBLE | YES |  |  |  |
| last_3_rushing_td_rate_mean | DOUBLE | YES |  |  |  |
| last_3_carry_share_mean | DOUBLE | YES |  |  |  |
| last_3_targets_mean | DOUBLE | YES |  |  |  |
| last_3_receptions_mean | DOUBLE | YES |  |  |  |
| last_3_receiving_yards_mean | DOUBLE | YES |  |  |  |
| last_3_receiving_tds_mean | DOUBLE | YES |  |  |  |
| last_3_receiving_air_yards_mean | DOUBLE | YES |  |  |  |
| last_3_receiving_yards_after_catch_mean | DOUBLE | YES |  |  |  |
| last_3_catch_rate_mean | DOUBLE | YES |  |  |  |
| last_3_yards_per_target_mean | DOUBLE | YES |  |  |  |
| last_3_yards_per_reception_mean | DOUBLE | YES |  |  |  |
| last_3_average_depth_of_target_mean | DOUBLE | YES |  |  |  |
| last_3_yac_per_reception_mean | DOUBLE | YES |  |  |  |
| last_3_receiving_epa_mean | DOUBLE | YES |  |  |  |
| last_3_receiving_td_rate_mean | DOUBLE | YES |  |  |  |
| last_3_calculated_target_share_mean | DOUBLE | YES |  |  |  |
| last_3_calculated_air_yards_share_mean | DOUBLE | YES |  |  |  |
| last_3_calculated_wopr_mean | DOUBLE | YES |  |  |  |
| last_3_total_touches_mean | DOUBLE | YES |  |  |  |
| last_3_total_opportunities_mean | DOUBLE | YES |  |  |  |
| last_3_scrimmage_yards_mean | DOUBLE | YES |  |  |  |
| last_3_scrimmage_tds_mean | DOUBLE | YES |  |  |  |
| last_3_yards_per_touch_mean | DOUBLE | YES |  |  |  |
| last_3_touch_share_mean | DOUBLE | YES |  |  |  |
| last_3_opportunity_share_mean | DOUBLE | YES |  |  |  |
| last_3_team_pass_attempts_mean | DOUBLE | YES |  |  |  |
| last_3_team_carries_mean | DOUBLE | YES |  |  |  |
| last_3_team_targets_mean | DOUBLE | YES |  |  |  |
| last_3_team_statistical_play_volume_mean | DOUBLE | YES |  |  |  |
| last_3_team_pass_volume_rate_mean | DOUBLE | YES |  |  |  |
| last_3_team_rush_volume_rate_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_dropbacks_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_scrambles_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_non_scramble_carries_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_pass_attempts_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_carries_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_targets_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_receptions_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_10_carries_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_10_targets_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_carries_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_targets_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_goal_to_go_play_carries_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_goal_to_go_play_targets_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_third_down_carries_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_third_down_targets_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_carries_share_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_targets_share_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_carries_share_mean | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_targets_share_mean | DOUBLE | YES |  |  |  |
| last_5_attempts_mean | DOUBLE | YES |  |  |  |
| last_5_completions_mean | DOUBLE | YES |  |  |  |
| last_5_passing_yards_mean | DOUBLE | YES |  |  |  |
| last_5_passing_tds_mean | DOUBLE | YES |  |  |  |
| last_5_passing_interceptions_mean | DOUBLE | YES |  |  |  |
| last_5_sacks_suffered_mean | DOUBLE | YES |  |  |  |
| last_5_completion_pct_mean | DOUBLE | YES |  |  |  |
| last_5_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| last_5_passing_epa_mean | DOUBLE | YES |  |  |  |
| last_5_passing_cpoe_mean | DOUBLE | YES |  |  |  |
| last_5_passing_td_rate_mean | DOUBLE | YES |  |  |  |
| last_5_pass_attempt_share_mean | DOUBLE | YES |  |  |  |
| last_5_passing_opportunity_share_mean | DOUBLE | YES |  |  |  |
| last_5_carries_mean | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_mean | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_mean | DOUBLE | YES |  |  |  |
| last_5_rushing_first_downs_mean | DOUBLE | YES |  |  |  |
| last_5_yards_per_carry_mean | DOUBLE | YES |  |  |  |
| last_5_rushing_epa_mean | DOUBLE | YES |  |  |  |
| last_5_rushing_td_rate_mean | DOUBLE | YES |  |  |  |
| last_5_carry_share_mean | DOUBLE | YES |  |  |  |
| last_5_targets_mean | DOUBLE | YES |  |  |  |
| last_5_receptions_mean | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_mean | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_mean | DOUBLE | YES |  |  |  |
| last_5_receiving_air_yards_mean | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_after_catch_mean | DOUBLE | YES |  |  |  |
| last_5_catch_rate_mean | DOUBLE | YES |  |  |  |
| last_5_yards_per_target_mean | DOUBLE | YES |  |  |  |
| last_5_yards_per_reception_mean | DOUBLE | YES |  |  |  |
| last_5_average_depth_of_target_mean | DOUBLE | YES |  |  |  |
| last_5_yac_per_reception_mean | DOUBLE | YES |  |  |  |
| last_5_receiving_epa_mean | DOUBLE | YES |  |  |  |
| last_5_receiving_td_rate_mean | DOUBLE | YES |  |  |  |
| last_5_calculated_target_share_mean | DOUBLE | YES |  |  |  |
| last_5_calculated_air_yards_share_mean | DOUBLE | YES |  |  |  |
| last_5_calculated_wopr_mean | DOUBLE | YES |  |  |  |
| last_5_total_touches_mean | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_mean | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_mean | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_mean | DOUBLE | YES |  |  |  |
| last_5_yards_per_touch_mean | DOUBLE | YES |  |  |  |
| last_5_touch_share_mean | DOUBLE | YES |  |  |  |
| last_5_opportunity_share_mean | DOUBLE | YES |  |  |  |
| last_5_team_pass_attempts_mean | DOUBLE | YES |  |  |  |
| last_5_team_carries_mean | DOUBLE | YES |  |  |  |
| last_5_team_targets_mean | DOUBLE | YES |  |  |  |
| last_5_team_statistical_play_volume_mean | DOUBLE | YES |  |  |  |
| last_5_team_pass_volume_rate_mean | DOUBLE | YES |  |  |  |
| last_5_team_rush_volume_rate_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_non_scramble_carries_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_receptions_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_10_carries_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_10_targets_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_goal_to_go_play_carries_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_goal_to_go_play_targets_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_third_down_carries_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_third_down_targets_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_share_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_share_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_share_mean | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_share_mean | DOUBLE | YES |  |  |  |
| last_8_attempts_mean | DOUBLE | YES |  |  |  |
| last_8_completions_mean | DOUBLE | YES |  |  |  |
| last_8_passing_yards_mean | DOUBLE | YES |  |  |  |
| last_8_passing_tds_mean | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_mean | DOUBLE | YES |  |  |  |
| last_8_sacks_suffered_mean | DOUBLE | YES |  |  |  |
| last_8_completion_pct_mean | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| last_8_passing_epa_mean | DOUBLE | YES |  |  |  |
| last_8_passing_cpoe_mean | DOUBLE | YES |  |  |  |
| last_8_passing_td_rate_mean | DOUBLE | YES |  |  |  |
| last_8_pass_attempt_share_mean | DOUBLE | YES |  |  |  |
| last_8_passing_opportunity_share_mean | DOUBLE | YES |  |  |  |
| last_8_carries_mean | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_mean | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_mean | DOUBLE | YES |  |  |  |
| last_8_rushing_first_downs_mean | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_mean | DOUBLE | YES |  |  |  |
| last_8_rushing_epa_mean | DOUBLE | YES |  |  |  |
| last_8_rushing_td_rate_mean | DOUBLE | YES |  |  |  |
| last_8_carry_share_mean | DOUBLE | YES |  |  |  |
| last_8_targets_mean | DOUBLE | YES |  |  |  |
| last_8_receptions_mean | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_mean | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_mean | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_mean | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_after_catch_mean | DOUBLE | YES |  |  |  |
| last_8_catch_rate_mean | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_mean | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_mean | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_mean | DOUBLE | YES |  |  |  |
| last_8_yac_per_reception_mean | DOUBLE | YES |  |  |  |
| last_8_receiving_epa_mean | DOUBLE | YES |  |  |  |
| last_8_receiving_td_rate_mean | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_mean | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_mean | DOUBLE | YES |  |  |  |
| last_8_calculated_wopr_mean | DOUBLE | YES |  |  |  |
| last_8_total_touches_mean | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_mean | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_mean | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_mean | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_mean | DOUBLE | YES |  |  |  |
| last_8_touch_share_mean | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_mean | DOUBLE | YES |  |  |  |
| last_8_team_pass_attempts_mean | DOUBLE | YES |  |  |  |
| last_8_team_carries_mean | DOUBLE | YES |  |  |  |
| last_8_team_targets_mean | DOUBLE | YES |  |  |  |
| last_8_team_statistical_play_volume_mean | DOUBLE | YES |  |  |  |
| last_8_team_pass_volume_rate_mean | DOUBLE | YES |  |  |  |
| last_8_team_rush_volume_rate_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_non_scramble_carries_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_receptions_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_10_carries_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_10_targets_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_goal_to_go_play_carries_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_goal_to_go_play_targets_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_third_down_carries_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_third_down_targets_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_share_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_share_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_share_mean | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_share_mean | DOUBLE | YES |  |  |  |

### `player_features_season`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| std_attempts_mean | DOUBLE | YES |  |  |  |
| std_completions_mean | DOUBLE | YES |  |  |  |
| std_passing_yards_mean | DOUBLE | YES |  |  |  |
| std_passing_tds_mean | DOUBLE | YES |  |  |  |
| std_passing_interceptions_mean | DOUBLE | YES |  |  |  |
| std_sacks_suffered_mean | DOUBLE | YES |  |  |  |
| std_completion_pct_mean | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_mean | DOUBLE | YES |  |  |  |
| std_passing_epa_mean | DOUBLE | YES |  |  |  |
| std_passing_cpoe_mean | DOUBLE | YES |  |  |  |
| std_passing_td_rate_mean | DOUBLE | YES |  |  |  |
| std_pass_attempt_share_mean | DOUBLE | YES |  |  |  |
| std_passing_opportunity_share_mean | DOUBLE | YES |  |  |  |
| std_carries_mean | DOUBLE | YES |  |  |  |
| std_rushing_yards_mean | DOUBLE | YES |  |  |  |
| std_rushing_tds_mean | DOUBLE | YES |  |  |  |
| std_rushing_first_downs_mean | DOUBLE | YES |  |  |  |
| std_yards_per_carry_mean | DOUBLE | YES |  |  |  |
| std_rushing_epa_mean | DOUBLE | YES |  |  |  |
| std_rushing_td_rate_mean | DOUBLE | YES |  |  |  |
| std_carry_share_mean | DOUBLE | YES |  |  |  |
| std_targets_mean | DOUBLE | YES |  |  |  |
| std_receptions_mean | DOUBLE | YES |  |  |  |
| std_receiving_yards_mean | DOUBLE | YES |  |  |  |
| std_receiving_tds_mean | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_mean | DOUBLE | YES |  |  |  |
| std_receiving_yards_after_catch_mean | DOUBLE | YES |  |  |  |
| std_catch_rate_mean | DOUBLE | YES |  |  |  |
| std_yards_per_target_mean | DOUBLE | YES |  |  |  |
| std_yards_per_reception_mean | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_mean | DOUBLE | YES |  |  |  |
| std_yac_per_reception_mean | DOUBLE | YES |  |  |  |
| std_receiving_epa_mean | DOUBLE | YES |  |  |  |
| std_receiving_td_rate_mean | DOUBLE | YES |  |  |  |
| std_calculated_target_share_mean | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_mean | DOUBLE | YES |  |  |  |
| std_calculated_wopr_mean | DOUBLE | YES |  |  |  |
| std_total_touches_mean | DOUBLE | YES |  |  |  |
| std_total_opportunities_mean | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_mean | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_mean | DOUBLE | YES |  |  |  |
| std_yards_per_touch_mean | DOUBLE | YES |  |  |  |
| std_touch_share_mean | DOUBLE | YES |  |  |  |
| std_opportunity_share_mean | DOUBLE | YES |  |  |  |
| std_team_pass_attempts_mean | DOUBLE | YES |  |  |  |
| std_team_carries_mean | DOUBLE | YES |  |  |  |
| std_team_targets_mean | DOUBLE | YES |  |  |  |
| std_team_statistical_play_volume_mean | DOUBLE | YES |  |  |  |
| std_team_pass_volume_rate_mean | DOUBLE | YES |  |  |  |
| std_team_rush_volume_rate_mean | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_mean | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_mean | DOUBLE | YES |  |  |  |
| std_filtered_non_scramble_carries_mean | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_mean | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_mean | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_mean | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_receptions_mean | DOUBLE | YES |  |  |  |
| std_filtered_inside_10_carries_mean | DOUBLE | YES |  |  |  |
| std_filtered_inside_10_targets_mean | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_mean | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_mean | DOUBLE | YES |  |  |  |
| std_filtered_goal_to_go_play_carries_mean | DOUBLE | YES |  |  |  |
| std_filtered_goal_to_go_play_targets_mean | DOUBLE | YES |  |  |  |
| std_filtered_third_down_carries_mean | DOUBLE | YES |  |  |  |
| std_filtered_third_down_targets_mean | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_share_mean | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_share_mean | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_share_mean | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_share_mean | DOUBLE | YES |  |  |  |
| std_passing_attempts_plus_sacks_mean | DOUBLE | YES |  |  |  |
| std_passing_air_yards_mean | DOUBLE | YES |  |  |  |
| std_team_attempts_plus_sacks_mean | DOUBLE | YES |  |  |  |
| std_team_receptions_mean | DOUBLE | YES |  |  |  |
| std_team_receiving_air_yards_mean | DOUBLE | YES |  |  |  |
| std_team_touches_mean | DOUBLE | YES |  |  |  |
| std_team_opportunities_mean | DOUBLE | YES |  |  |  |

### `player_features_variability`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| last_3_attempts_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_attempts_median | DOUBLE | YES |  |  |  |
| last_3_attempts_minimum | DOUBLE | YES |  |  |  |
| last_3_attempts_maximum | DOUBLE | YES |  |  |  |
| last_3_attempts_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_completions_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_completions_median | DOUBLE | YES |  |  |  |
| last_3_completions_minimum | DOUBLE | YES |  |  |  |
| last_3_completions_maximum | DOUBLE | YES |  |  |  |
| last_3_completions_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_passing_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_passing_yards_median | DOUBLE | YES |  |  |  |
| last_3_passing_yards_minimum | DOUBLE | YES |  |  |  |
| last_3_passing_yards_maximum | DOUBLE | YES |  |  |  |
| last_3_passing_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_passing_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_passing_tds_median | DOUBLE | YES |  |  |  |
| last_3_passing_tds_minimum | DOUBLE | YES |  |  |  |
| last_3_passing_tds_maximum | DOUBLE | YES |  |  |  |
| last_3_passing_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_passing_interceptions_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_passing_interceptions_median | DOUBLE | YES |  |  |  |
| last_3_passing_interceptions_minimum | DOUBLE | YES |  |  |  |
| last_3_passing_interceptions_maximum | DOUBLE | YES |  |  |  |
| last_3_passing_yards_per_attempt_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_passing_yards_per_attempt_median | DOUBLE | YES |  |  |  |
| last_3_passing_yards_per_attempt_minimum | DOUBLE | YES |  |  |  |
| last_3_passing_yards_per_attempt_maximum | DOUBLE | YES |  |  |  |
| last_3_completion_pct_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_completion_pct_median | DOUBLE | YES |  |  |  |
| last_3_completion_pct_minimum | DOUBLE | YES |  |  |  |
| last_3_completion_pct_maximum | DOUBLE | YES |  |  |  |
| last_3_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_carries_median | DOUBLE | YES |  |  |  |
| last_3_carries_minimum | DOUBLE | YES |  |  |  |
| last_3_carries_maximum | DOUBLE | YES |  |  |  |
| last_3_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_rushing_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_rushing_yards_median | DOUBLE | YES |  |  |  |
| last_3_rushing_yards_minimum | DOUBLE | YES |  |  |  |
| last_3_rushing_yards_maximum | DOUBLE | YES |  |  |  |
| last_3_rushing_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_rushing_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_rushing_tds_median | DOUBLE | YES |  |  |  |
| last_3_rushing_tds_minimum | DOUBLE | YES |  |  |  |
| last_3_rushing_tds_maximum | DOUBLE | YES |  |  |  |
| last_3_rushing_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_yards_per_carry_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_yards_per_carry_median | DOUBLE | YES |  |  |  |
| last_3_yards_per_carry_minimum | DOUBLE | YES |  |  |  |
| last_3_yards_per_carry_maximum | DOUBLE | YES |  |  |  |
| last_3_carry_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_carry_share_median | DOUBLE | YES |  |  |  |
| last_3_carry_share_minimum | DOUBLE | YES |  |  |  |
| last_3_carry_share_maximum | DOUBLE | YES |  |  |  |
| last_3_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_targets_median | DOUBLE | YES |  |  |  |
| last_3_targets_minimum | DOUBLE | YES |  |  |  |
| last_3_targets_maximum | DOUBLE | YES |  |  |  |
| last_3_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_receptions_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_receptions_median | DOUBLE | YES |  |  |  |
| last_3_receptions_minimum | DOUBLE | YES |  |  |  |
| last_3_receptions_maximum | DOUBLE | YES |  |  |  |
| last_3_receptions_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_receiving_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_receiving_yards_median | DOUBLE | YES |  |  |  |
| last_3_receiving_yards_minimum | DOUBLE | YES |  |  |  |
| last_3_receiving_yards_maximum | DOUBLE | YES |  |  |  |
| last_3_receiving_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_receiving_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_receiving_tds_median | DOUBLE | YES |  |  |  |
| last_3_receiving_tds_minimum | DOUBLE | YES |  |  |  |
| last_3_receiving_tds_maximum | DOUBLE | YES |  |  |  |
| last_3_receiving_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_catch_rate_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_catch_rate_median | DOUBLE | YES |  |  |  |
| last_3_catch_rate_minimum | DOUBLE | YES |  |  |  |
| last_3_catch_rate_maximum | DOUBLE | YES |  |  |  |
| last_3_yards_per_target_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_yards_per_target_median | DOUBLE | YES |  |  |  |
| last_3_yards_per_target_minimum | DOUBLE | YES |  |  |  |
| last_3_yards_per_target_maximum | DOUBLE | YES |  |  |  |
| last_3_yards_per_reception_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_yards_per_reception_median | DOUBLE | YES |  |  |  |
| last_3_yards_per_reception_minimum | DOUBLE | YES |  |  |  |
| last_3_yards_per_reception_maximum | DOUBLE | YES |  |  |  |
| last_3_receiving_air_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_receiving_air_yards_median | DOUBLE | YES |  |  |  |
| last_3_receiving_air_yards_minimum | DOUBLE | YES |  |  |  |
| last_3_receiving_air_yards_maximum | DOUBLE | YES |  |  |  |
| last_3_average_depth_of_target_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_average_depth_of_target_median | DOUBLE | YES |  |  |  |
| last_3_average_depth_of_target_minimum | DOUBLE | YES |  |  |  |
| last_3_average_depth_of_target_maximum | DOUBLE | YES |  |  |  |
| last_3_calculated_target_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_calculated_target_share_median | DOUBLE | YES |  |  |  |
| last_3_calculated_target_share_minimum | DOUBLE | YES |  |  |  |
| last_3_calculated_target_share_maximum | DOUBLE | YES |  |  |  |
| last_3_calculated_air_yards_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_calculated_air_yards_share_median | DOUBLE | YES |  |  |  |
| last_3_calculated_air_yards_share_minimum | DOUBLE | YES |  |  |  |
| last_3_calculated_air_yards_share_maximum | DOUBLE | YES |  |  |  |
| last_3_total_touches_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_total_touches_median | DOUBLE | YES |  |  |  |
| last_3_total_touches_minimum | DOUBLE | YES |  |  |  |
| last_3_total_touches_maximum | DOUBLE | YES |  |  |  |
| last_3_total_touches_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_total_opportunities_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_total_opportunities_median | DOUBLE | YES |  |  |  |
| last_3_total_opportunities_minimum | DOUBLE | YES |  |  |  |
| last_3_total_opportunities_maximum | DOUBLE | YES |  |  |  |
| last_3_total_opportunities_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_scrimmage_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_scrimmage_yards_median | DOUBLE | YES |  |  |  |
| last_3_scrimmage_yards_minimum | DOUBLE | YES |  |  |  |
| last_3_scrimmage_yards_maximum | DOUBLE | YES |  |  |  |
| last_3_scrimmage_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_scrimmage_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_scrimmage_tds_median | DOUBLE | YES |  |  |  |
| last_3_scrimmage_tds_minimum | DOUBLE | YES |  |  |  |
| last_3_scrimmage_tds_maximum | DOUBLE | YES |  |  |  |
| last_3_scrimmage_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_yards_per_touch_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_yards_per_touch_median | DOUBLE | YES |  |  |  |
| last_3_yards_per_touch_minimum | DOUBLE | YES |  |  |  |
| last_3_yards_per_touch_maximum | DOUBLE | YES |  |  |  |
| last_3_touch_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_touch_share_median | DOUBLE | YES |  |  |  |
| last_3_touch_share_minimum | DOUBLE | YES |  |  |  |
| last_3_touch_share_maximum | DOUBLE | YES |  |  |  |
| last_3_opportunity_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_opportunity_share_median | DOUBLE | YES |  |  |  |
| last_3_opportunity_share_minimum | DOUBLE | YES |  |  |  |
| last_3_opportunity_share_maximum | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_dropbacks_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_dropbacks_median | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_dropbacks_minimum | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_dropbacks_maximum | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_dropbacks_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_scrambles_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_scrambles_median | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_scrambles_minimum | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_scrambles_maximum | DOUBLE | YES |  |  |  |
| last_3_filtered_qb_scrambles_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_pass_attempts_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_pass_attempts_median | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_pass_attempts_minimum | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_pass_attempts_maximum | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_pass_attempts_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_carries_median | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_carries_minimum | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_carries_maximum | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_targets_median | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_targets_minimum | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_targets_maximum | DOUBLE | YES |  |  |  |
| last_3_filtered_red_zone_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_carries_median | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_carries_minimum | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_carries_maximum | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_targets_median | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_targets_minimum | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_targets_maximum | DOUBLE | YES |  |  |  |
| last_3_filtered_inside_5_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_attempts_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_attempts_median | DOUBLE | YES |  |  |  |
| last_5_attempts_minimum | DOUBLE | YES |  |  |  |
| last_5_attempts_maximum | DOUBLE | YES |  |  |  |
| last_5_attempts_p25 | DOUBLE | YES |  |  |  |
| last_5_attempts_p75 | DOUBLE | YES |  |  |  |
| last_5_attempts_iqr | DOUBLE | YES |  |  |  |
| last_5_attempts_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_completions_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_completions_median | DOUBLE | YES |  |  |  |
| last_5_completions_minimum | DOUBLE | YES |  |  |  |
| last_5_completions_maximum | DOUBLE | YES |  |  |  |
| last_5_completions_p25 | DOUBLE | YES |  |  |  |
| last_5_completions_p75 | DOUBLE | YES |  |  |  |
| last_5_completions_iqr | DOUBLE | YES |  |  |  |
| last_5_completions_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_passing_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_passing_yards_median | DOUBLE | YES |  |  |  |
| last_5_passing_yards_minimum | DOUBLE | YES |  |  |  |
| last_5_passing_yards_maximum | DOUBLE | YES |  |  |  |
| last_5_passing_yards_p25 | DOUBLE | YES |  |  |  |
| last_5_passing_yards_p75 | DOUBLE | YES |  |  |  |
| last_5_passing_yards_iqr | DOUBLE | YES |  |  |  |
| last_5_passing_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_passing_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_passing_tds_median | DOUBLE | YES |  |  |  |
| last_5_passing_tds_minimum | DOUBLE | YES |  |  |  |
| last_5_passing_tds_maximum | DOUBLE | YES |  |  |  |
| last_5_passing_tds_p25 | DOUBLE | YES |  |  |  |
| last_5_passing_tds_p75 | DOUBLE | YES |  |  |  |
| last_5_passing_tds_iqr | DOUBLE | YES |  |  |  |
| last_5_passing_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_passing_interceptions_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_passing_interceptions_median | DOUBLE | YES |  |  |  |
| last_5_passing_interceptions_minimum | DOUBLE | YES |  |  |  |
| last_5_passing_interceptions_maximum | DOUBLE | YES |  |  |  |
| last_5_passing_interceptions_p25 | DOUBLE | YES |  |  |  |
| last_5_passing_interceptions_p75 | DOUBLE | YES |  |  |  |
| last_5_passing_interceptions_iqr | DOUBLE | YES |  |  |  |
| last_5_passing_yards_per_attempt_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_passing_yards_per_attempt_median | DOUBLE | YES |  |  |  |
| last_5_passing_yards_per_attempt_minimum | DOUBLE | YES |  |  |  |
| last_5_passing_yards_per_attempt_maximum | DOUBLE | YES |  |  |  |
| last_5_passing_yards_per_attempt_p25 | DOUBLE | YES |  |  |  |
| last_5_passing_yards_per_attempt_p75 | DOUBLE | YES |  |  |  |
| last_5_passing_yards_per_attempt_iqr | DOUBLE | YES |  |  |  |
| last_5_completion_pct_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_completion_pct_median | DOUBLE | YES |  |  |  |
| last_5_completion_pct_minimum | DOUBLE | YES |  |  |  |
| last_5_completion_pct_maximum | DOUBLE | YES |  |  |  |
| last_5_completion_pct_p25 | DOUBLE | YES |  |  |  |
| last_5_completion_pct_p75 | DOUBLE | YES |  |  |  |
| last_5_completion_pct_iqr | DOUBLE | YES |  |  |  |
| last_5_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_carries_median | DOUBLE | YES |  |  |  |
| last_5_carries_minimum | DOUBLE | YES |  |  |  |
| last_5_carries_maximum | DOUBLE | YES |  |  |  |
| last_5_carries_p25 | DOUBLE | YES |  |  |  |
| last_5_carries_p75 | DOUBLE | YES |  |  |  |
| last_5_carries_iqr | DOUBLE | YES |  |  |  |
| last_5_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_median | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_minimum | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_maximum | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_p25 | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_p75 | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_iqr | DOUBLE | YES |  |  |  |
| last_5_rushing_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_median | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_minimum | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_maximum | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_p25 | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_p75 | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_iqr | DOUBLE | YES |  |  |  |
| last_5_rushing_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_yards_per_carry_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_yards_per_carry_median | DOUBLE | YES |  |  |  |
| last_5_yards_per_carry_minimum | DOUBLE | YES |  |  |  |
| last_5_yards_per_carry_maximum | DOUBLE | YES |  |  |  |
| last_5_yards_per_carry_p25 | DOUBLE | YES |  |  |  |
| last_5_yards_per_carry_p75 | DOUBLE | YES |  |  |  |
| last_5_yards_per_carry_iqr | DOUBLE | YES |  |  |  |
| last_5_carry_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_carry_share_median | DOUBLE | YES |  |  |  |
| last_5_carry_share_minimum | DOUBLE | YES |  |  |  |
| last_5_carry_share_maximum | DOUBLE | YES |  |  |  |
| last_5_carry_share_p25 | DOUBLE | YES |  |  |  |
| last_5_carry_share_p75 | DOUBLE | YES |  |  |  |
| last_5_carry_share_iqr | DOUBLE | YES |  |  |  |
| last_5_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_targets_median | DOUBLE | YES |  |  |  |
| last_5_targets_minimum | DOUBLE | YES |  |  |  |
| last_5_targets_maximum | DOUBLE | YES |  |  |  |
| last_5_targets_p25 | DOUBLE | YES |  |  |  |
| last_5_targets_p75 | DOUBLE | YES |  |  |  |
| last_5_targets_iqr | DOUBLE | YES |  |  |  |
| last_5_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_receptions_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_receptions_median | DOUBLE | YES |  |  |  |
| last_5_receptions_minimum | DOUBLE | YES |  |  |  |
| last_5_receptions_maximum | DOUBLE | YES |  |  |  |
| last_5_receptions_p25 | DOUBLE | YES |  |  |  |
| last_5_receptions_p75 | DOUBLE | YES |  |  |  |
| last_5_receptions_iqr | DOUBLE | YES |  |  |  |
| last_5_receptions_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_median | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_minimum | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_maximum | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_p25 | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_p75 | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_iqr | DOUBLE | YES |  |  |  |
| last_5_receiving_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_median | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_minimum | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_maximum | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_p25 | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_p75 | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_iqr | DOUBLE | YES |  |  |  |
| last_5_receiving_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_catch_rate_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_catch_rate_median | DOUBLE | YES |  |  |  |
| last_5_catch_rate_minimum | DOUBLE | YES |  |  |  |
| last_5_catch_rate_maximum | DOUBLE | YES |  |  |  |
| last_5_catch_rate_p25 | DOUBLE | YES |  |  |  |
| last_5_catch_rate_p75 | DOUBLE | YES |  |  |  |
| last_5_catch_rate_iqr | DOUBLE | YES |  |  |  |
| last_5_yards_per_target_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_yards_per_target_median | DOUBLE | YES |  |  |  |
| last_5_yards_per_target_minimum | DOUBLE | YES |  |  |  |
| last_5_yards_per_target_maximum | DOUBLE | YES |  |  |  |
| last_5_yards_per_target_p25 | DOUBLE | YES |  |  |  |
| last_5_yards_per_target_p75 | DOUBLE | YES |  |  |  |
| last_5_yards_per_target_iqr | DOUBLE | YES |  |  |  |
| last_5_yards_per_reception_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_yards_per_reception_median | DOUBLE | YES |  |  |  |
| last_5_yards_per_reception_minimum | DOUBLE | YES |  |  |  |
| last_5_yards_per_reception_maximum | DOUBLE | YES |  |  |  |
| last_5_yards_per_reception_p25 | DOUBLE | YES |  |  |  |
| last_5_yards_per_reception_p75 | DOUBLE | YES |  |  |  |
| last_5_yards_per_reception_iqr | DOUBLE | YES |  |  |  |
| last_5_receiving_air_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_receiving_air_yards_median | DOUBLE | YES |  |  |  |
| last_5_receiving_air_yards_minimum | DOUBLE | YES |  |  |  |
| last_5_receiving_air_yards_maximum | DOUBLE | YES |  |  |  |
| last_5_receiving_air_yards_p25 | DOUBLE | YES |  |  |  |
| last_5_receiving_air_yards_p75 | DOUBLE | YES |  |  |  |
| last_5_receiving_air_yards_iqr | DOUBLE | YES |  |  |  |
| last_5_average_depth_of_target_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_average_depth_of_target_median | DOUBLE | YES |  |  |  |
| last_5_average_depth_of_target_minimum | DOUBLE | YES |  |  |  |
| last_5_average_depth_of_target_maximum | DOUBLE | YES |  |  |  |
| last_5_average_depth_of_target_p25 | DOUBLE | YES |  |  |  |
| last_5_average_depth_of_target_p75 | DOUBLE | YES |  |  |  |
| last_5_average_depth_of_target_iqr | DOUBLE | YES |  |  |  |
| last_5_calculated_target_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_calculated_target_share_median | DOUBLE | YES |  |  |  |
| last_5_calculated_target_share_minimum | DOUBLE | YES |  |  |  |
| last_5_calculated_target_share_maximum | DOUBLE | YES |  |  |  |
| last_5_calculated_target_share_p25 | DOUBLE | YES |  |  |  |
| last_5_calculated_target_share_p75 | DOUBLE | YES |  |  |  |
| last_5_calculated_target_share_iqr | DOUBLE | YES |  |  |  |
| last_5_calculated_air_yards_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_calculated_air_yards_share_median | DOUBLE | YES |  |  |  |
| last_5_calculated_air_yards_share_minimum | DOUBLE | YES |  |  |  |
| last_5_calculated_air_yards_share_maximum | DOUBLE | YES |  |  |  |
| last_5_calculated_air_yards_share_p25 | DOUBLE | YES |  |  |  |
| last_5_calculated_air_yards_share_p75 | DOUBLE | YES |  |  |  |
| last_5_calculated_air_yards_share_iqr | DOUBLE | YES |  |  |  |
| last_5_total_touches_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_total_touches_median | DOUBLE | YES |  |  |  |
| last_5_total_touches_minimum | DOUBLE | YES |  |  |  |
| last_5_total_touches_maximum | DOUBLE | YES |  |  |  |
| last_5_total_touches_p25 | DOUBLE | YES |  |  |  |
| last_5_total_touches_p75 | DOUBLE | YES |  |  |  |
| last_5_total_touches_iqr | DOUBLE | YES |  |  |  |
| last_5_total_touches_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_median | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_minimum | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_maximum | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_p25 | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_p75 | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_iqr | DOUBLE | YES |  |  |  |
| last_5_total_opportunities_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_median | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_minimum | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_maximum | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_p25 | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_p75 | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_iqr | DOUBLE | YES |  |  |  |
| last_5_scrimmage_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_median | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_minimum | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_maximum | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_p25 | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_p75 | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_iqr | DOUBLE | YES |  |  |  |
| last_5_scrimmage_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_yards_per_touch_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_yards_per_touch_median | DOUBLE | YES |  |  |  |
| last_5_yards_per_touch_minimum | DOUBLE | YES |  |  |  |
| last_5_yards_per_touch_maximum | DOUBLE | YES |  |  |  |
| last_5_yards_per_touch_p25 | DOUBLE | YES |  |  |  |
| last_5_yards_per_touch_p75 | DOUBLE | YES |  |  |  |
| last_5_yards_per_touch_iqr | DOUBLE | YES |  |  |  |
| last_5_touch_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_touch_share_median | DOUBLE | YES |  |  |  |
| last_5_touch_share_minimum | DOUBLE | YES |  |  |  |
| last_5_touch_share_maximum | DOUBLE | YES |  |  |  |
| last_5_touch_share_p25 | DOUBLE | YES |  |  |  |
| last_5_touch_share_p75 | DOUBLE | YES |  |  |  |
| last_5_touch_share_iqr | DOUBLE | YES |  |  |  |
| last_5_opportunity_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_opportunity_share_median | DOUBLE | YES |  |  |  |
| last_5_opportunity_share_minimum | DOUBLE | YES |  |  |  |
| last_5_opportunity_share_maximum | DOUBLE | YES |  |  |  |
| last_5_opportunity_share_p25 | DOUBLE | YES |  |  |  |
| last_5_opportunity_share_p75 | DOUBLE | YES |  |  |  |
| last_5_opportunity_share_iqr | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_median | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_minimum | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_maximum | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_p25 | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_p75 | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_iqr | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_dropbacks_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_median | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_minimum | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_maximum | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_p25 | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_p75 | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_iqr | DOUBLE | YES |  |  |  |
| last_5_filtered_qb_scrambles_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_median | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_minimum | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_maximum | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_p25 | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_p75 | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_iqr | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_pass_attempts_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_median | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_minimum | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_maximum | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_p25 | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_p75 | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_iqr | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_median | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_minimum | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_maximum | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_p25 | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_p75 | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_iqr | DOUBLE | YES |  |  |  |
| last_5_filtered_red_zone_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_median | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_minimum | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_maximum | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_p25 | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_p75 | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_iqr | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_median | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_minimum | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_maximum | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_p25 | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_p75 | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_iqr | DOUBLE | YES |  |  |  |
| last_5_filtered_inside_5_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_attempts_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_attempts_median | DOUBLE | YES |  |  |  |
| last_8_attempts_minimum | DOUBLE | YES |  |  |  |
| last_8_attempts_maximum | DOUBLE | YES |  |  |  |
| last_8_attempts_p25 | DOUBLE | YES |  |  |  |
| last_8_attempts_p75 | DOUBLE | YES |  |  |  |
| last_8_attempts_iqr | DOUBLE | YES |  |  |  |
| last_8_attempts_p10 | DOUBLE | YES |  |  |  |
| last_8_attempts_p90 | DOUBLE | YES |  |  |  |
| last_8_attempts_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_completions_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_completions_median | DOUBLE | YES |  |  |  |
| last_8_completions_minimum | DOUBLE | YES |  |  |  |
| last_8_completions_maximum | DOUBLE | YES |  |  |  |
| last_8_completions_p25 | DOUBLE | YES |  |  |  |
| last_8_completions_p75 | DOUBLE | YES |  |  |  |
| last_8_completions_iqr | DOUBLE | YES |  |  |  |
| last_8_completions_p10 | DOUBLE | YES |  |  |  |
| last_8_completions_p90 | DOUBLE | YES |  |  |  |
| last_8_completions_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_passing_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_passing_yards_median | DOUBLE | YES |  |  |  |
| last_8_passing_yards_minimum | DOUBLE | YES |  |  |  |
| last_8_passing_yards_maximum | DOUBLE | YES |  |  |  |
| last_8_passing_yards_p25 | DOUBLE | YES |  |  |  |
| last_8_passing_yards_p75 | DOUBLE | YES |  |  |  |
| last_8_passing_yards_iqr | DOUBLE | YES |  |  |  |
| last_8_passing_yards_p10 | DOUBLE | YES |  |  |  |
| last_8_passing_yards_p90 | DOUBLE | YES |  |  |  |
| last_8_passing_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_passing_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_passing_tds_median | DOUBLE | YES |  |  |  |
| last_8_passing_tds_minimum | DOUBLE | YES |  |  |  |
| last_8_passing_tds_maximum | DOUBLE | YES |  |  |  |
| last_8_passing_tds_p25 | DOUBLE | YES |  |  |  |
| last_8_passing_tds_p75 | DOUBLE | YES |  |  |  |
| last_8_passing_tds_iqr | DOUBLE | YES |  |  |  |
| last_8_passing_tds_p10 | DOUBLE | YES |  |  |  |
| last_8_passing_tds_p90 | DOUBLE | YES |  |  |  |
| last_8_passing_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_median | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_minimum | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_maximum | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_p25 | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_p75 | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_iqr | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_p10 | DOUBLE | YES |  |  |  |
| last_8_passing_interceptions_p90 | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_median | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_minimum | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_maximum | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_p25 | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_p75 | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_iqr | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_p10 | DOUBLE | YES |  |  |  |
| last_8_passing_yards_per_attempt_p90 | DOUBLE | YES |  |  |  |
| last_8_completion_pct_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_completion_pct_median | DOUBLE | YES |  |  |  |
| last_8_completion_pct_minimum | DOUBLE | YES |  |  |  |
| last_8_completion_pct_maximum | DOUBLE | YES |  |  |  |
| last_8_completion_pct_p25 | DOUBLE | YES |  |  |  |
| last_8_completion_pct_p75 | DOUBLE | YES |  |  |  |
| last_8_completion_pct_iqr | DOUBLE | YES |  |  |  |
| last_8_completion_pct_p10 | DOUBLE | YES |  |  |  |
| last_8_completion_pct_p90 | DOUBLE | YES |  |  |  |
| last_8_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_carries_median | DOUBLE | YES |  |  |  |
| last_8_carries_minimum | DOUBLE | YES |  |  |  |
| last_8_carries_maximum | DOUBLE | YES |  |  |  |
| last_8_carries_p25 | DOUBLE | YES |  |  |  |
| last_8_carries_p75 | DOUBLE | YES |  |  |  |
| last_8_carries_iqr | DOUBLE | YES |  |  |  |
| last_8_carries_p10 | DOUBLE | YES |  |  |  |
| last_8_carries_p90 | DOUBLE | YES |  |  |  |
| last_8_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_median | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_minimum | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_maximum | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_p25 | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_p75 | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_iqr | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_p10 | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_p90 | DOUBLE | YES |  |  |  |
| last_8_rushing_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_median | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_minimum | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_maximum | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_p25 | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_p75 | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_iqr | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_p10 | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_p90 | DOUBLE | YES |  |  |  |
| last_8_rushing_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_median | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_minimum | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_maximum | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_p25 | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_p75 | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_iqr | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_p10 | DOUBLE | YES |  |  |  |
| last_8_yards_per_carry_p90 | DOUBLE | YES |  |  |  |
| last_8_carry_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_carry_share_median | DOUBLE | YES |  |  |  |
| last_8_carry_share_minimum | DOUBLE | YES |  |  |  |
| last_8_carry_share_maximum | DOUBLE | YES |  |  |  |
| last_8_carry_share_p25 | DOUBLE | YES |  |  |  |
| last_8_carry_share_p75 | DOUBLE | YES |  |  |  |
| last_8_carry_share_iqr | DOUBLE | YES |  |  |  |
| last_8_carry_share_p10 | DOUBLE | YES |  |  |  |
| last_8_carry_share_p90 | DOUBLE | YES |  |  |  |
| last_8_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_targets_median | DOUBLE | YES |  |  |  |
| last_8_targets_minimum | DOUBLE | YES |  |  |  |
| last_8_targets_maximum | DOUBLE | YES |  |  |  |
| last_8_targets_p25 | DOUBLE | YES |  |  |  |
| last_8_targets_p75 | DOUBLE | YES |  |  |  |
| last_8_targets_iqr | DOUBLE | YES |  |  |  |
| last_8_targets_p10 | DOUBLE | YES |  |  |  |
| last_8_targets_p90 | DOUBLE | YES |  |  |  |
| last_8_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_receptions_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_receptions_median | DOUBLE | YES |  |  |  |
| last_8_receptions_minimum | DOUBLE | YES |  |  |  |
| last_8_receptions_maximum | DOUBLE | YES |  |  |  |
| last_8_receptions_p25 | DOUBLE | YES |  |  |  |
| last_8_receptions_p75 | DOUBLE | YES |  |  |  |
| last_8_receptions_iqr | DOUBLE | YES |  |  |  |
| last_8_receptions_p10 | DOUBLE | YES |  |  |  |
| last_8_receptions_p90 | DOUBLE | YES |  |  |  |
| last_8_receptions_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_median | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_minimum | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_maximum | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_p25 | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_p75 | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_iqr | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_p10 | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_p90 | DOUBLE | YES |  |  |  |
| last_8_receiving_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_median | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_minimum | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_maximum | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_p25 | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_p75 | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_iqr | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_p10 | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_p90 | DOUBLE | YES |  |  |  |
| last_8_receiving_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_catch_rate_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_catch_rate_median | DOUBLE | YES |  |  |  |
| last_8_catch_rate_minimum | DOUBLE | YES |  |  |  |
| last_8_catch_rate_maximum | DOUBLE | YES |  |  |  |
| last_8_catch_rate_p25 | DOUBLE | YES |  |  |  |
| last_8_catch_rate_p75 | DOUBLE | YES |  |  |  |
| last_8_catch_rate_iqr | DOUBLE | YES |  |  |  |
| last_8_catch_rate_p10 | DOUBLE | YES |  |  |  |
| last_8_catch_rate_p90 | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_median | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_minimum | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_maximum | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_p25 | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_p75 | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_iqr | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_p10 | DOUBLE | YES |  |  |  |
| last_8_yards_per_target_p90 | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_median | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_minimum | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_maximum | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_p25 | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_p75 | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_iqr | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_p10 | DOUBLE | YES |  |  |  |
| last_8_yards_per_reception_p90 | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_median | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_minimum | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_maximum | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_p25 | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_p75 | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_iqr | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_p10 | DOUBLE | YES |  |  |  |
| last_8_receiving_air_yards_p90 | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_median | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_minimum | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_maximum | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_p25 | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_p75 | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_iqr | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_p10 | DOUBLE | YES |  |  |  |
| last_8_average_depth_of_target_p90 | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_median | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_minimum | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_maximum | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_p25 | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_p75 | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_iqr | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_p10 | DOUBLE | YES |  |  |  |
| last_8_calculated_target_share_p90 | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_median | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_minimum | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_maximum | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_p25 | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_p75 | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_iqr | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_p10 | DOUBLE | YES |  |  |  |
| last_8_calculated_air_yards_share_p90 | DOUBLE | YES |  |  |  |
| last_8_total_touches_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_total_touches_median | DOUBLE | YES |  |  |  |
| last_8_total_touches_minimum | DOUBLE | YES |  |  |  |
| last_8_total_touches_maximum | DOUBLE | YES |  |  |  |
| last_8_total_touches_p25 | DOUBLE | YES |  |  |  |
| last_8_total_touches_p75 | DOUBLE | YES |  |  |  |
| last_8_total_touches_iqr | DOUBLE | YES |  |  |  |
| last_8_total_touches_p10 | DOUBLE | YES |  |  |  |
| last_8_total_touches_p90 | DOUBLE | YES |  |  |  |
| last_8_total_touches_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_median | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_minimum | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_maximum | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_p25 | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_p75 | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_iqr | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_p10 | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_p90 | DOUBLE | YES |  |  |  |
| last_8_total_opportunities_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_median | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_minimum | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_maximum | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_p25 | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_p75 | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_iqr | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_p10 | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_p90 | DOUBLE | YES |  |  |  |
| last_8_scrimmage_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_median | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_minimum | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_maximum | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_p25 | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_p75 | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_iqr | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_p10 | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_p90 | DOUBLE | YES |  |  |  |
| last_8_scrimmage_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_median | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_minimum | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_maximum | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_p25 | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_p75 | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_iqr | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_p10 | DOUBLE | YES |  |  |  |
| last_8_yards_per_touch_p90 | DOUBLE | YES |  |  |  |
| last_8_touch_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_touch_share_median | DOUBLE | YES |  |  |  |
| last_8_touch_share_minimum | DOUBLE | YES |  |  |  |
| last_8_touch_share_maximum | DOUBLE | YES |  |  |  |
| last_8_touch_share_p25 | DOUBLE | YES |  |  |  |
| last_8_touch_share_p75 | DOUBLE | YES |  |  |  |
| last_8_touch_share_iqr | DOUBLE | YES |  |  |  |
| last_8_touch_share_p10 | DOUBLE | YES |  |  |  |
| last_8_touch_share_p90 | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_median | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_minimum | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_maximum | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_p25 | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_p75 | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_iqr | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_p10 | DOUBLE | YES |  |  |  |
| last_8_opportunity_share_p90 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_median | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_minimum | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_maximum | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_p25 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_p75 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_iqr | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_p10 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_p90 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_dropbacks_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_median | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_minimum | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_maximum | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_p25 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_p75 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_iqr | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_p10 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_p90 | DOUBLE | YES |  |  |  |
| last_8_filtered_qb_scrambles_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_median | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_minimum | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_maximum | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_p25 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_p75 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_iqr | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_p10 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_p90 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_pass_attempts_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_median | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_minimum | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_maximum | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_p25 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_p75 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_iqr | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_p10 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_p90 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_median | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_minimum | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_maximum | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_p25 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_p75 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_iqr | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_p10 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_p90 | DOUBLE | YES |  |  |  |
| last_8_filtered_red_zone_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_median | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_minimum | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_maximum | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_p25 | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_p75 | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_iqr | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_p10 | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_p90 | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_standard_deviation | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_median | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_minimum | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_maximum | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_p25 | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_p75 | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_iqr | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_p10 | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_p90 | DOUBLE | YES |  |  |  |
| last_8_filtered_inside_5_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_attempts_standard_deviation | DOUBLE | YES |  |  |  |
| std_attempts_median | DOUBLE | YES |  |  |  |
| std_attempts_minimum | DOUBLE | YES |  |  |  |
| std_attempts_maximum | DOUBLE | YES |  |  |  |
| std_attempts_p25 | DOUBLE | YES |  |  |  |
| std_attempts_p75 | DOUBLE | YES |  |  |  |
| std_attempts_iqr | DOUBLE | YES |  |  |  |
| std_attempts_p10 | DOUBLE | YES |  |  |  |
| std_attempts_p90 | DOUBLE | YES |  |  |  |
| std_attempts_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_completions_standard_deviation | DOUBLE | YES |  |  |  |
| std_completions_median | DOUBLE | YES |  |  |  |
| std_completions_minimum | DOUBLE | YES |  |  |  |
| std_completions_maximum | DOUBLE | YES |  |  |  |
| std_completions_p25 | DOUBLE | YES |  |  |  |
| std_completions_p75 | DOUBLE | YES |  |  |  |
| std_completions_iqr | DOUBLE | YES |  |  |  |
| std_completions_p10 | DOUBLE | YES |  |  |  |
| std_completions_p90 | DOUBLE | YES |  |  |  |
| std_completions_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_passing_yards_standard_deviation | DOUBLE | YES |  |  |  |
| std_passing_yards_median | DOUBLE | YES |  |  |  |
| std_passing_yards_minimum | DOUBLE | YES |  |  |  |
| std_passing_yards_maximum | DOUBLE | YES |  |  |  |
| std_passing_yards_p25 | DOUBLE | YES |  |  |  |
| std_passing_yards_p75 | DOUBLE | YES |  |  |  |
| std_passing_yards_iqr | DOUBLE | YES |  |  |  |
| std_passing_yards_p10 | DOUBLE | YES |  |  |  |
| std_passing_yards_p90 | DOUBLE | YES |  |  |  |
| std_passing_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_passing_tds_standard_deviation | DOUBLE | YES |  |  |  |
| std_passing_tds_median | DOUBLE | YES |  |  |  |
| std_passing_tds_minimum | DOUBLE | YES |  |  |  |
| std_passing_tds_maximum | DOUBLE | YES |  |  |  |
| std_passing_tds_p25 | DOUBLE | YES |  |  |  |
| std_passing_tds_p75 | DOUBLE | YES |  |  |  |
| std_passing_tds_iqr | DOUBLE | YES |  |  |  |
| std_passing_tds_p10 | DOUBLE | YES |  |  |  |
| std_passing_tds_p90 | DOUBLE | YES |  |  |  |
| std_passing_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_passing_interceptions_standard_deviation | DOUBLE | YES |  |  |  |
| std_passing_interceptions_median | DOUBLE | YES |  |  |  |
| std_passing_interceptions_minimum | DOUBLE | YES |  |  |  |
| std_passing_interceptions_maximum | DOUBLE | YES |  |  |  |
| std_passing_interceptions_p25 | DOUBLE | YES |  |  |  |
| std_passing_interceptions_p75 | DOUBLE | YES |  |  |  |
| std_passing_interceptions_iqr | DOUBLE | YES |  |  |  |
| std_passing_interceptions_p10 | DOUBLE | YES |  |  |  |
| std_passing_interceptions_p90 | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_standard_deviation | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_median | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_minimum | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_maximum | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_p25 | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_p75 | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_iqr | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_p10 | DOUBLE | YES |  |  |  |
| std_passing_yards_per_attempt_p90 | DOUBLE | YES |  |  |  |
| std_completion_pct_standard_deviation | DOUBLE | YES |  |  |  |
| std_completion_pct_median | DOUBLE | YES |  |  |  |
| std_completion_pct_minimum | DOUBLE | YES |  |  |  |
| std_completion_pct_maximum | DOUBLE | YES |  |  |  |
| std_completion_pct_p25 | DOUBLE | YES |  |  |  |
| std_completion_pct_p75 | DOUBLE | YES |  |  |  |
| std_completion_pct_iqr | DOUBLE | YES |  |  |  |
| std_completion_pct_p10 | DOUBLE | YES |  |  |  |
| std_completion_pct_p90 | DOUBLE | YES |  |  |  |
| std_carries_standard_deviation | DOUBLE | YES |  |  |  |
| std_carries_median | DOUBLE | YES |  |  |  |
| std_carries_minimum | DOUBLE | YES |  |  |  |
| std_carries_maximum | DOUBLE | YES |  |  |  |
| std_carries_p25 | DOUBLE | YES |  |  |  |
| std_carries_p75 | DOUBLE | YES |  |  |  |
| std_carries_iqr | DOUBLE | YES |  |  |  |
| std_carries_p10 | DOUBLE | YES |  |  |  |
| std_carries_p90 | DOUBLE | YES |  |  |  |
| std_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_rushing_yards_standard_deviation | DOUBLE | YES |  |  |  |
| std_rushing_yards_median | DOUBLE | YES |  |  |  |
| std_rushing_yards_minimum | DOUBLE | YES |  |  |  |
| std_rushing_yards_maximum | DOUBLE | YES |  |  |  |
| std_rushing_yards_p25 | DOUBLE | YES |  |  |  |
| std_rushing_yards_p75 | DOUBLE | YES |  |  |  |
| std_rushing_yards_iqr | DOUBLE | YES |  |  |  |
| std_rushing_yards_p10 | DOUBLE | YES |  |  |  |
| std_rushing_yards_p90 | DOUBLE | YES |  |  |  |
| std_rushing_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_rushing_tds_standard_deviation | DOUBLE | YES |  |  |  |
| std_rushing_tds_median | DOUBLE | YES |  |  |  |
| std_rushing_tds_minimum | DOUBLE | YES |  |  |  |
| std_rushing_tds_maximum | DOUBLE | YES |  |  |  |
| std_rushing_tds_p25 | DOUBLE | YES |  |  |  |
| std_rushing_tds_p75 | DOUBLE | YES |  |  |  |
| std_rushing_tds_iqr | DOUBLE | YES |  |  |  |
| std_rushing_tds_p10 | DOUBLE | YES |  |  |  |
| std_rushing_tds_p90 | DOUBLE | YES |  |  |  |
| std_rushing_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_yards_per_carry_standard_deviation | DOUBLE | YES |  |  |  |
| std_yards_per_carry_median | DOUBLE | YES |  |  |  |
| std_yards_per_carry_minimum | DOUBLE | YES |  |  |  |
| std_yards_per_carry_maximum | DOUBLE | YES |  |  |  |
| std_yards_per_carry_p25 | DOUBLE | YES |  |  |  |
| std_yards_per_carry_p75 | DOUBLE | YES |  |  |  |
| std_yards_per_carry_iqr | DOUBLE | YES |  |  |  |
| std_yards_per_carry_p10 | DOUBLE | YES |  |  |  |
| std_yards_per_carry_p90 | DOUBLE | YES |  |  |  |
| std_carry_share_standard_deviation | DOUBLE | YES |  |  |  |
| std_carry_share_median | DOUBLE | YES |  |  |  |
| std_carry_share_minimum | DOUBLE | YES |  |  |  |
| std_carry_share_maximum | DOUBLE | YES |  |  |  |
| std_carry_share_p25 | DOUBLE | YES |  |  |  |
| std_carry_share_p75 | DOUBLE | YES |  |  |  |
| std_carry_share_iqr | DOUBLE | YES |  |  |  |
| std_carry_share_p10 | DOUBLE | YES |  |  |  |
| std_carry_share_p90 | DOUBLE | YES |  |  |  |
| std_targets_standard_deviation | DOUBLE | YES |  |  |  |
| std_targets_median | DOUBLE | YES |  |  |  |
| std_targets_minimum | DOUBLE | YES |  |  |  |
| std_targets_maximum | DOUBLE | YES |  |  |  |
| std_targets_p25 | DOUBLE | YES |  |  |  |
| std_targets_p75 | DOUBLE | YES |  |  |  |
| std_targets_iqr | DOUBLE | YES |  |  |  |
| std_targets_p10 | DOUBLE | YES |  |  |  |
| std_targets_p90 | DOUBLE | YES |  |  |  |
| std_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_receptions_standard_deviation | DOUBLE | YES |  |  |  |
| std_receptions_median | DOUBLE | YES |  |  |  |
| std_receptions_minimum | DOUBLE | YES |  |  |  |
| std_receptions_maximum | DOUBLE | YES |  |  |  |
| std_receptions_p25 | DOUBLE | YES |  |  |  |
| std_receptions_p75 | DOUBLE | YES |  |  |  |
| std_receptions_iqr | DOUBLE | YES |  |  |  |
| std_receptions_p10 | DOUBLE | YES |  |  |  |
| std_receptions_p90 | DOUBLE | YES |  |  |  |
| std_receptions_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_receiving_yards_standard_deviation | DOUBLE | YES |  |  |  |
| std_receiving_yards_median | DOUBLE | YES |  |  |  |
| std_receiving_yards_minimum | DOUBLE | YES |  |  |  |
| std_receiving_yards_maximum | DOUBLE | YES |  |  |  |
| std_receiving_yards_p25 | DOUBLE | YES |  |  |  |
| std_receiving_yards_p75 | DOUBLE | YES |  |  |  |
| std_receiving_yards_iqr | DOUBLE | YES |  |  |  |
| std_receiving_yards_p10 | DOUBLE | YES |  |  |  |
| std_receiving_yards_p90 | DOUBLE | YES |  |  |  |
| std_receiving_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_receiving_tds_standard_deviation | DOUBLE | YES |  |  |  |
| std_receiving_tds_median | DOUBLE | YES |  |  |  |
| std_receiving_tds_minimum | DOUBLE | YES |  |  |  |
| std_receiving_tds_maximum | DOUBLE | YES |  |  |  |
| std_receiving_tds_p25 | DOUBLE | YES |  |  |  |
| std_receiving_tds_p75 | DOUBLE | YES |  |  |  |
| std_receiving_tds_iqr | DOUBLE | YES |  |  |  |
| std_receiving_tds_p10 | DOUBLE | YES |  |  |  |
| std_receiving_tds_p90 | DOUBLE | YES |  |  |  |
| std_receiving_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_catch_rate_standard_deviation | DOUBLE | YES |  |  |  |
| std_catch_rate_median | DOUBLE | YES |  |  |  |
| std_catch_rate_minimum | DOUBLE | YES |  |  |  |
| std_catch_rate_maximum | DOUBLE | YES |  |  |  |
| std_catch_rate_p25 | DOUBLE | YES |  |  |  |
| std_catch_rate_p75 | DOUBLE | YES |  |  |  |
| std_catch_rate_iqr | DOUBLE | YES |  |  |  |
| std_catch_rate_p10 | DOUBLE | YES |  |  |  |
| std_catch_rate_p90 | DOUBLE | YES |  |  |  |
| std_yards_per_target_standard_deviation | DOUBLE | YES |  |  |  |
| std_yards_per_target_median | DOUBLE | YES |  |  |  |
| std_yards_per_target_minimum | DOUBLE | YES |  |  |  |
| std_yards_per_target_maximum | DOUBLE | YES |  |  |  |
| std_yards_per_target_p25 | DOUBLE | YES |  |  |  |
| std_yards_per_target_p75 | DOUBLE | YES |  |  |  |
| std_yards_per_target_iqr | DOUBLE | YES |  |  |  |
| std_yards_per_target_p10 | DOUBLE | YES |  |  |  |
| std_yards_per_target_p90 | DOUBLE | YES |  |  |  |
| std_yards_per_reception_standard_deviation | DOUBLE | YES |  |  |  |
| std_yards_per_reception_median | DOUBLE | YES |  |  |  |
| std_yards_per_reception_minimum | DOUBLE | YES |  |  |  |
| std_yards_per_reception_maximum | DOUBLE | YES |  |  |  |
| std_yards_per_reception_p25 | DOUBLE | YES |  |  |  |
| std_yards_per_reception_p75 | DOUBLE | YES |  |  |  |
| std_yards_per_reception_iqr | DOUBLE | YES |  |  |  |
| std_yards_per_reception_p10 | DOUBLE | YES |  |  |  |
| std_yards_per_reception_p90 | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_standard_deviation | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_median | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_minimum | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_maximum | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_p25 | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_p75 | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_iqr | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_p10 | DOUBLE | YES |  |  |  |
| std_receiving_air_yards_p90 | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_standard_deviation | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_median | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_minimum | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_maximum | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_p25 | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_p75 | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_iqr | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_p10 | DOUBLE | YES |  |  |  |
| std_average_depth_of_target_p90 | DOUBLE | YES |  |  |  |
| std_calculated_target_share_standard_deviation | DOUBLE | YES |  |  |  |
| std_calculated_target_share_median | DOUBLE | YES |  |  |  |
| std_calculated_target_share_minimum | DOUBLE | YES |  |  |  |
| std_calculated_target_share_maximum | DOUBLE | YES |  |  |  |
| std_calculated_target_share_p25 | DOUBLE | YES |  |  |  |
| std_calculated_target_share_p75 | DOUBLE | YES |  |  |  |
| std_calculated_target_share_iqr | DOUBLE | YES |  |  |  |
| std_calculated_target_share_p10 | DOUBLE | YES |  |  |  |
| std_calculated_target_share_p90 | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_standard_deviation | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_median | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_minimum | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_maximum | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_p25 | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_p75 | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_iqr | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_p10 | DOUBLE | YES |  |  |  |
| std_calculated_air_yards_share_p90 | DOUBLE | YES |  |  |  |
| std_total_touches_standard_deviation | DOUBLE | YES |  |  |  |
| std_total_touches_median | DOUBLE | YES |  |  |  |
| std_total_touches_minimum | DOUBLE | YES |  |  |  |
| std_total_touches_maximum | DOUBLE | YES |  |  |  |
| std_total_touches_p25 | DOUBLE | YES |  |  |  |
| std_total_touches_p75 | DOUBLE | YES |  |  |  |
| std_total_touches_iqr | DOUBLE | YES |  |  |  |
| std_total_touches_p10 | DOUBLE | YES |  |  |  |
| std_total_touches_p90 | DOUBLE | YES |  |  |  |
| std_total_touches_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_total_opportunities_standard_deviation | DOUBLE | YES |  |  |  |
| std_total_opportunities_median | DOUBLE | YES |  |  |  |
| std_total_opportunities_minimum | DOUBLE | YES |  |  |  |
| std_total_opportunities_maximum | DOUBLE | YES |  |  |  |
| std_total_opportunities_p25 | DOUBLE | YES |  |  |  |
| std_total_opportunities_p75 | DOUBLE | YES |  |  |  |
| std_total_opportunities_iqr | DOUBLE | YES |  |  |  |
| std_total_opportunities_p10 | DOUBLE | YES |  |  |  |
| std_total_opportunities_p90 | DOUBLE | YES |  |  |  |
| std_total_opportunities_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_standard_deviation | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_median | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_minimum | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_maximum | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_p25 | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_p75 | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_iqr | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_p10 | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_p90 | DOUBLE | YES |  |  |  |
| std_scrimmage_yards_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_standard_deviation | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_median | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_minimum | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_maximum | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_p25 | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_p75 | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_iqr | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_p10 | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_p90 | DOUBLE | YES |  |  |  |
| std_scrimmage_tds_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_yards_per_touch_standard_deviation | DOUBLE | YES |  |  |  |
| std_yards_per_touch_median | DOUBLE | YES |  |  |  |
| std_yards_per_touch_minimum | DOUBLE | YES |  |  |  |
| std_yards_per_touch_maximum | DOUBLE | YES |  |  |  |
| std_yards_per_touch_p25 | DOUBLE | YES |  |  |  |
| std_yards_per_touch_p75 | DOUBLE | YES |  |  |  |
| std_yards_per_touch_iqr | DOUBLE | YES |  |  |  |
| std_yards_per_touch_p10 | DOUBLE | YES |  |  |  |
| std_yards_per_touch_p90 | DOUBLE | YES |  |  |  |
| std_touch_share_standard_deviation | DOUBLE | YES |  |  |  |
| std_touch_share_median | DOUBLE | YES |  |  |  |
| std_touch_share_minimum | DOUBLE | YES |  |  |  |
| std_touch_share_maximum | DOUBLE | YES |  |  |  |
| std_touch_share_p25 | DOUBLE | YES |  |  |  |
| std_touch_share_p75 | DOUBLE | YES |  |  |  |
| std_touch_share_iqr | DOUBLE | YES |  |  |  |
| std_touch_share_p10 | DOUBLE | YES |  |  |  |
| std_touch_share_p90 | DOUBLE | YES |  |  |  |
| std_opportunity_share_standard_deviation | DOUBLE | YES |  |  |  |
| std_opportunity_share_median | DOUBLE | YES |  |  |  |
| std_opportunity_share_minimum | DOUBLE | YES |  |  |  |
| std_opportunity_share_maximum | DOUBLE | YES |  |  |  |
| std_opportunity_share_p25 | DOUBLE | YES |  |  |  |
| std_opportunity_share_p75 | DOUBLE | YES |  |  |  |
| std_opportunity_share_iqr | DOUBLE | YES |  |  |  |
| std_opportunity_share_p10 | DOUBLE | YES |  |  |  |
| std_opportunity_share_p90 | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_standard_deviation | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_median | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_minimum | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_maximum | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_p25 | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_p75 | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_iqr | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_p10 | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_p90 | DOUBLE | YES |  |  |  |
| std_filtered_qb_dropbacks_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_standard_deviation | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_median | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_minimum | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_maximum | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_p25 | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_p75 | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_iqr | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_p10 | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_p90 | DOUBLE | YES |  |  |  |
| std_filtered_qb_scrambles_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_standard_deviation | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_median | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_minimum | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_maximum | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_p25 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_p75 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_iqr | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_p10 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_p90 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_pass_attempts_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_standard_deviation | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_median | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_minimum | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_maximum | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_p25 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_p75 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_iqr | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_p10 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_p90 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_standard_deviation | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_median | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_minimum | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_maximum | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_p25 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_p75 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_iqr | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_p10 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_p90 | DOUBLE | YES |  |  |  |
| std_filtered_red_zone_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_standard_deviation | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_median | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_minimum | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_maximum | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_p25 | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_p75 | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_iqr | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_p10 | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_p90 | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_carries_coefficient_of_variation | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_standard_deviation | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_median | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_minimum | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_maximum | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_p25 | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_p75 | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_iqr | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_p10 | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_p90 | DOUBLE | YES |  |  |  |
| std_filtered_inside_5_targets_coefficient_of_variation | DOUBLE | YES |  |  |  |

### `player_features_weighted`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| std_weighted_completion_pct | DOUBLE | YES |  |  |  |
| std_weighted_passing_yards_per_attempt | DOUBLE | YES |  |  |  |
| std_weighted_passing_td_rate | DOUBLE | YES |  |  |  |
| std_weighted_interception_rate | DOUBLE | YES |  |  |  |
| std_weighted_sack_rate | DOUBLE | YES |  |  |  |
| std_weighted_yards_per_carry | DOUBLE | YES |  |  |  |
| std_weighted_rushing_td_rate | DOUBLE | YES |  |  |  |
| std_weighted_catch_rate | DOUBLE | YES |  |  |  |
| std_weighted_yards_per_target | DOUBLE | YES |  |  |  |
| std_weighted_yards_per_reception | DOUBLE | YES |  |  |  |
| std_weighted_average_depth_of_target | DOUBLE | YES |  |  |  |
| std_weighted_yac_per_reception | DOUBLE | YES |  |  |  |
| std_weighted_receiving_td_rate | DOUBLE | YES |  |  |  |
| std_weighted_yards_per_touch | DOUBLE | YES |  |  |  |
| std_weighted_pass_attempt_share | DOUBLE | YES |  |  |  |
| std_weighted_passing_opportunity_share | DOUBLE | YES |  |  |  |
| std_weighted_carry_share | DOUBLE | YES |  |  |  |
| std_weighted_target_share | DOUBLE | YES |  |  |  |
| std_weighted_reception_share | DOUBLE | YES |  |  |  |
| std_weighted_air_yards_share | DOUBLE | YES |  |  |  |
| std_weighted_touch_share | DOUBLE | YES |  |  |  |
| std_weighted_opportunity_share | DOUBLE | YES |  |  |  |
| std_weighted_wopr | DOUBLE | YES |  |  |  |

### `player_historical_actuals`

Records: 65129

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| player_id | VARCHAR | NO | PRI |  |  |
| team_normalized | VARCHAR | NO | PRI |  |  |
| passing_interceptions | INTEGER | YES |  |  |  |
| passing_tds | INTEGER | YES |  |  |  |
| passing_yards | INTEGER | YES |  |  |  |
| receiving_tds | INTEGER | YES |  |  |  |
| receiving_yards | INTEGER | YES |  |  |  |
| receptions | INTEGER | YES |  |  |  |
| rushing_tds | INTEGER | YES |  |  |  |
| rushing_yards | INTEGER | YES |  |  |  |
| scrimmage_tds | INTEGER | YES |  |  |  |
| scrimmage_yards | INTEGER | YES |  |  |  |

### `player_stats`

Records: 196445

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| player_id | VARCHAR | YES |  |  |  |
| player_name | VARCHAR | YES |  |  |  |
| player_display_name | VARCHAR | YES |  |  |  |
| position | VARCHAR | YES |  |  |  |
| position_group | VARCHAR | YES |  |  |  |
| headshot_url | VARCHAR | YES |  |  |  |
| season | INTEGER | YES |  |  |  |
| week | INTEGER | YES |  |  |  |
| season_type | VARCHAR | YES |  |  |  |
| game_id | VARCHAR | YES |  |  |  |
| team | VARCHAR | YES |  |  |  |
| opponent_team | VARCHAR | YES |  |  |  |
| completions | INTEGER | YES |  |  |  |
| attempts | INTEGER | YES |  |  |  |
| passing_yards | INTEGER | YES |  |  |  |
| passing_tds | INTEGER | YES |  |  |  |
| passing_interceptions | INTEGER | YES |  |  |  |
| sacks_suffered | INTEGER | YES |  |  |  |
| sack_yards_lost | INTEGER | YES |  |  |  |
| sack_fumbles | INTEGER | YES |  |  |  |
| sack_fumbles_lost | INTEGER | YES |  |  |  |
| passing_air_yards | INTEGER | YES |  |  |  |
| passing_yards_after_catch | INTEGER | YES |  |  |  |
| passing_first_downs | INTEGER | YES |  |  |  |
| passing_epa | DOUBLE | YES |  |  |  |
| passing_cpoe | DOUBLE | YES |  |  |  |
| passing_2pt_conversions | INTEGER | YES |  |  |  |
| pacr | DOUBLE | YES |  |  |  |
| passing_10 | INTEGER | YES |  |  |  |
| passing_16 | INTEGER | YES |  |  |  |
| passing_20 | INTEGER | YES |  |  |  |
| passing_40 | INTEGER | YES |  |  |  |
| carries | INTEGER | YES |  |  |  |
| rushing_yards | INTEGER | YES |  |  |  |
| rushing_tds | INTEGER | YES |  |  |  |
| rushing_fumbles | INTEGER | YES |  |  |  |
| rushing_fumbles_lost | INTEGER | YES |  |  |  |
| rushing_first_downs | INTEGER | YES |  |  |  |
| rushing_epa | DOUBLE | YES |  |  |  |
| rushing_2pt_conversions | INTEGER | YES |  |  |  |
| rushing_10 | INTEGER | YES |  |  |  |
| rushing_12 | INTEGER | YES |  |  |  |
| rushing_20 | INTEGER | YES |  |  |  |
| rushing_40 | INTEGER | YES |  |  |  |
| receptions | INTEGER | YES |  |  |  |
| targets | INTEGER | YES |  |  |  |
| receiving_yards | INTEGER | YES |  |  |  |
| receiving_tds | INTEGER | YES |  |  |  |
| receiving_fumbles | INTEGER | YES |  |  |  |
| receiving_fumbles_lost | INTEGER | YES |  |  |  |
| receiving_air_yards | INTEGER | YES |  |  |  |
| receiving_yards_after_catch | INTEGER | YES |  |  |  |
| receiving_first_downs | INTEGER | YES |  |  |  |
| receiving_epa | DOUBLE | YES |  |  |  |
| receiving_2pt_conversions | INTEGER | YES |  |  |  |
| receiving_10 | INTEGER | YES |  |  |  |
| receiving_16 | INTEGER | YES |  |  |  |
| receiving_20 | INTEGER | YES |  |  |  |
| receiving_40 | INTEGER | YES |  |  |  |
| racr | DOUBLE | YES |  |  |  |
| target_share | DOUBLE | YES |  |  |  |
| air_yards_share | DOUBLE | YES |  |  |  |
| wopr | DOUBLE | YES |  |  |  |
| special_teams_tds | INTEGER | YES |  |  |  |
| def_tackles_solo | INTEGER | YES |  |  |  |
| def_tackles_with_assist | INTEGER | YES |  |  |  |
| def_tackle_assists | INTEGER | YES |  |  |  |
| def_tackles_for_loss | INTEGER | YES |  |  |  |
| def_tackles_for_loss_yards | INTEGER | YES |  |  |  |
| def_fumbles_forced | INTEGER | YES |  |  |  |
| def_sacks | DOUBLE | YES |  |  |  |
| def_sack_yards | DOUBLE | YES |  |  |  |
| def_qb_hits | INTEGER | YES |  |  |  |
| def_interceptions | INTEGER | YES |  |  |  |
| def_interception_yards | INTEGER | YES |  |  |  |
| def_pass_defended | INTEGER | YES |  |  |  |
| def_tds | INTEGER | YES |  |  |  |
| def_fumbles | INTEGER | YES |  |  |  |
| def_safeties | INTEGER | YES |  |  |  |
| def_punt_blocks | INTEGER | YES |  |  |  |
| def_pat_blocks | INTEGER | YES |  |  |  |
| def_fg_blocks | INTEGER | YES |  |  |  |
| def_2pt_atts | INTEGER | YES |  |  |  |
| def_2pt_made | INTEGER | YES |  |  |  |
| misc_yards | INTEGER | YES |  |  |  |
| fumble_recovery_own | INTEGER | YES |  |  |  |
| fumble_recovery_yards_own | INTEGER | YES |  |  |  |
| fumble_recovery_opp | INTEGER | YES |  |  |  |
| fumble_recovery_yards_opp | INTEGER | YES |  |  |  |
| fumble_recovery_tds | INTEGER | YES |  |  |  |
| penalties | INTEGER | YES |  |  |  |
| penalty_yards | INTEGER | YES |  |  |  |
| fumbles_forced_by_opp | INTEGER | YES |  |  |  |
| fumbles_not_forced | INTEGER | YES |  |  |  |
| fumbles_out_of_bounds | INTEGER | YES |  |  |  |
| fumbles_total | INTEGER | YES |  |  |  |
| fumbles_lost_total | INTEGER | YES |  |  |  |
| punt_returns | INTEGER | YES |  |  |  |
| punt_return_yards | INTEGER | YES |  |  |  |
| kickoff_returns | INTEGER | YES |  |  |  |
| kickoff_return_yards | INTEGER | YES |  |  |  |
| fg_made | INTEGER | YES |  |  |  |
| fg_att | INTEGER | YES |  |  |  |
| fg_missed | INTEGER | YES |  |  |  |
| fg_blocked | INTEGER | YES |  |  |  |
| fg_long | DOUBLE | YES |  |  |  |
| fg_pct | DOUBLE | YES |  |  |  |
| fg_made_0_19 | INTEGER | YES |  |  |  |
| fg_made_20_29 | INTEGER | YES |  |  |  |
| fg_made_30_39 | INTEGER | YES |  |  |  |
| fg_made_40_49 | INTEGER | YES |  |  |  |
| fg_made_50_59 | INTEGER | YES |  |  |  |
| fg_made_60_ | INTEGER | YES |  |  |  |
| fg_missed_0_19 | INTEGER | YES |  |  |  |
| fg_missed_20_29 | INTEGER | YES |  |  |  |
| fg_missed_30_39 | INTEGER | YES |  |  |  |
| fg_missed_40_49 | INTEGER | YES |  |  |  |
| fg_missed_50_59 | INTEGER | YES |  |  |  |
| fg_missed_60_ | INTEGER | YES |  |  |  |
| fg_made_list | VARCHAR | YES |  |  |  |
| fg_missed_list | VARCHAR | YES |  |  |  |
| fg_blocked_list | VARCHAR | YES |  |  |  |
| fg_made_distance | INTEGER | YES |  |  |  |
| fg_missed_distance | INTEGER | YES |  |  |  |
| fg_blocked_distance | INTEGER | YES |  |  |  |
| pat_made | INTEGER | YES |  |  |  |
| pat_att | INTEGER | YES |  |  |  |
| pat_missed | INTEGER | YES |  |  |  |
| pat_blocked | INTEGER | YES |  |  |  |
| pat_pct | DOUBLE | YES |  |  |  |
| gwfg_made | INTEGER | YES |  |  |  |
| gwfg_att | INTEGER | YES |  |  |  |
| gwfg_missed | INTEGER | YES |  |  |  |
| gwfg_blocked | INTEGER | YES |  |  |  |
| gwfg_distance | INTEGER | YES |  |  |  |
| pt_att | INTEGER | YES |  |  |  |
| pt_blocked | INTEGER | YES |  |  |  |
| pt_long | DOUBLE | YES |  |  |  |
| pt_yards | INTEGER | YES |  |  |  |
| pt_inside_20 | INTEGER | YES |  |  |  |
| pt_out_of_bounds | INTEGER | YES |  |  |  |
| pt_downed | INTEGER | YES |  |  |  |
| pt_touchback | INTEGER | YES |  |  |  |
| pt_fair_caught | INTEGER | YES |  |  |  |
| pt_returned | INTEGER | YES |  |  |  |
| pt_return_yards | INTEGER | YES |  |  |  |
| pt_return_tds | INTEGER | YES |  |  |  |
| pt_net_yards | INTEGER | YES |  |  |  |
| fantasy_points | DOUBLE | YES |  |  |  |
| fantasy_points_ppr | DOUBLE | YES |  |  |  |

### `prediction_feature_snapshots`

Records: 256

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| snapshot_id | VARCHAR | NO | PRI |  |  |
| game_id | VARCHAR | NO | PRI |  |  |
| feature_cutoff_utc | VARCHAR | NO |  |  |  |
| feature_schema_version | VARCHAR | NO |  |  |  |
| feature_row_json | VARCHAR | NO |  |  |  |

### `prediction_forecast_grades`

Records: 0

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| forecast_id | VARCHAR | NO | PRI |  |  |
| graded_at_utc | VARCHAR | NO |  |  |  |
| home_win | INTEGER | NO |  |  |  |
| brier_score | DOUBLE | NO |  |  |  |
| log_loss | DOUBLE | NO |  |  |  |
| calibration_bin | VARCHAR | YES |  |  |  |
| clv | DOUBLE | YES |  |  |  |
| payload_json | VARCHAR | NO |  |  |  |
| closing_market_source | VARCHAR | YES |  |  |  |
| closing_market_probability | DOUBLE | YES |  |  |  |
| closing_quote_ts_utc | VARCHAR | YES |  |  |  |
| closing_snapshot_json | VARCHAR | YES |  |  |  |

### `prediction_forecast_log`

Records: 16

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| forecast_id | VARCHAR | NO | PRI |  |  |
| game_id | VARCHAR | NO |  |  |  |
| issued_at_utc | VARCHAR | NO |  |  |  |
| kickoff_utc | VARCHAR | NO |  |  |  |
| feature_cutoff_utc | VARCHAR | NO |  |  |  |
| snapshot_id | VARCHAR | NO |  |  |  |
| model_version | VARCHAR | NO |  |  |  |
| p_home_win | DOUBLE | NO |  |  |  |
| market_source | VARCHAR | YES |  |  |  |
| market_probability | DOUBLE | YES |  |  |  |
| edge | DOUBLE | YES |  |  |  |
| fee_component | DOUBLE | YES |  |  |  |
| half_spread_component | DOUBLE | YES |  |  |  |
| calibration_bound_component | DOUBLE | YES |  |  |  |
| decision | VARCHAR | NO |  |  |  |
| payload_json | VARCHAR | NO |  |  |  |
| fee_schedule_source | VARCHAR | YES |  |  |  |
| fee_verified_on | VARCHAR | YES |  |  |  |
| fee_config_version | VARCHAR | YES |  |  |  |
| data_version | VARCHAR | YES |  |  |  |

### `prediction_market_snapshots`

Records: 0

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| market_snapshot_id | VARCHAR | NO | PRI |  |  |
| source | VARCHAR | NO |  |  |  |
| game_id | VARCHAR | NO |  |  |  |
| market_ticker | VARCHAR | YES |  |  |  |
| series_ticker | VARCHAR | YES |  |  |  |
| market_description | VARCHAR | YES |  |  |  |
| home_team_side | VARCHAR | YES |  |  |  |
| snapshot_kind | VARCHAR | NO |  |  |  |
| quote_ts_utc | VARCHAR | NO |  |  |  |
| retrieved_at_utc | VARCHAR | YES |  |  |  |
| entered_by | VARCHAR | YES |  |  |  |
| yes_bid | DOUBLE | YES |  |  |  |
| yes_ask | DOUBLE | YES |  |  |  |
| no_bid | DOUBLE | YES |  |  |  |
| no_ask | DOUBLE | YES |  |  |  |
| yes_bid_size | DOUBLE | YES |  |  |  |
| yes_ask_size | DOUBLE | YES |  |  |  |
| no_bid_size | DOUBLE | YES |  |  |  |
| no_ask_size | DOUBLE | YES |  |  |  |
| last_price | DOUBLE | YES |  |  |  |
| volume | DOUBLE | YES |  |  |  |
| open_interest | DOUBLE | YES |  |  |  |
| p_market_home | DOUBLE | YES |  |  |  |
| mid | DOUBLE | YES |  |  |  |
| spread | DOUBLE | YES |  |  |  |
| payload_json | VARCHAR | NO |  |  |  |

### `prediction_pbp_archive`

Records: 556553

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | YES |  |  |  |
| season_type | VARCHAR | YES |  |  |  |
| week | INTEGER | YES |  |  |  |
| game_id | VARCHAR | YES |  |  |  |
| play_id | DOUBLE | YES |  |  |  |
| game_date | VARCHAR | YES |  |  |  |
| home_team | VARCHAR | YES |  |  |  |
| away_team | VARCHAR | YES |  |  |  |
| posteam | VARCHAR | YES |  |  |  |
| defteam | VARCHAR | YES |  |  |  |
| posteam_type | VARCHAR | YES |  |  |  |
| qtr | INTEGER | YES |  |  |  |
| quarter_seconds_remaining | DOUBLE | YES |  |  |  |
| half_seconds_remaining | DOUBLE | YES |  |  |  |
| game_seconds_remaining | DOUBLE | YES |  |  |  |
| score_differential | DOUBLE | YES |  |  |  |
| wp | DOUBLE | YES |  |  |  |
| def_wp | DOUBLE | YES |  |  |  |
| home_wp | DOUBLE | YES |  |  |  |
| play_type | VARCHAR | YES |  |  |  |
| epa | DOUBLE | YES |  |  |  |
| success | DOUBLE | YES |  |  |  |
| yards_gained | DOUBLE | YES |  |  |  |
| pass_attempt | DOUBLE | YES |  |  |  |
| rush_attempt | DOUBLE | YES |  |  |  |
| qb_dropback | DOUBLE | YES |  |  |  |
| qb_kneel | DOUBLE | YES |  |  |  |
| qb_spike | DOUBLE | YES |  |  |  |
| qb_scramble | DOUBLE | YES |  |  |  |
| sack | DOUBLE | YES |  |  |  |
| interception | DOUBLE | YES |  |  |  |
| fumble_lost | DOUBLE | YES |  |  |  |
| two_point_attempt | DOUBLE | YES |  |  |  |
| play_deleted | DOUBLE | YES |  |  |  |
| play | DOUBLE | YES |  |  |  |
| penalty | DOUBLE | YES |  |  |  |
| passer_player_id | VARCHAR | YES |  |  |  |
| receiver_player_id | VARCHAR | YES |  |  |  |
| rusher_player_id | VARCHAR | YES |  |  |  |
| passing_yards | DOUBLE | YES |  |  |  |
| receiving_yards | DOUBLE | YES |  |  |  |
| rushing_yards | DOUBLE | YES |  |  |  |
| complete_pass | DOUBLE | YES |  |  |  |
| pass_touchdown | DOUBLE | YES |  |  |  |
| rush_touchdown | DOUBLE | YES |  |  |  |
| qb_epa | DOUBLE | YES |  |  |  |
| cp | DOUBLE | YES |  |  |  |
| cpoe | DOUBLE | YES |  |  |  |
| air_yards | DOUBLE | YES |  |  |  |
| pass_location | VARCHAR | YES |  |  |  |
| yards_after_catch | DOUBLE | YES |  |  |  |
| source_file_sha256 | VARCHAR | NO |  |  |  |
| source_version | VARCHAR | NO |  |  |  |
| retrieved_at_utc | VARCHAR | NO |  |  |  |

### `prediction_pbp_archive_manifest`

Records: 12

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| source_file_sha256 | VARCHAR | NO | PRI |  |  |
| source_version | VARCHAR | NO |  |  |  |
| source_filename | VARCHAR | NO |  |  |  |
| retrieved_at_utc | VARCHAR | NO |  |  |  |
| source_size_bytes | BIGINT | NO |  |  |  |
| source_row_count | BIGINT | NO |  |  |  |
| archived_row_count | BIGINT | NO |  |  |  |
| archive_schema_version | VARCHAR | NO |  |  |  |
| projected_columns_json | VARCHAR | NO |  |  |  |
| physical_schema_json | VARCHAR | NO |  |  |  |
| completed_at_utc | VARCHAR | NO |  |  |  |

### `prediction_pbp_supplement`

Records: 520482

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO |  |  |  |
| game_id | VARCHAR | NO |  |  |  |
| play_id | DOUBLE | NO |  |  |  |
| down | DOUBLE | YES |  |  |  |
| ydstogo | DOUBLE | YES |  |  |  |
| yardline_100 | DOUBLE | YES |  |  |  |
| goal_to_go | DOUBLE | YES |  |  |  |
| qb_hit | DOUBLE | YES |  |  |  |
| shotgun | DOUBLE | YES |  |  |  |
| no_huddle | DOUBLE | YES |  |  |  |
| xpass | DOUBLE | YES |  |  |  |
| pass_oe | DOUBLE | YES |  |  |  |
| source_file_sha256 | VARCHAR | NO |  |  |  |

### `prediction_pbp_supplement_manifest`

Records: 11

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| source_file_sha256 | VARCHAR | NO | PRI |  |  |
| source_version | VARCHAR | NO |  |  |  |
| retrieved_at_utc | VARCHAR | NO |  |  |  |
| source_size_bytes | BIGINT | NO |  |  |  |
| source_row_count | BIGINT | NO |  |  |  |
| archived_row_count | BIGINT | NO |  |  |  |
| columns_json | VARCHAR | NO |  |  |  |
| physical_schema_json | VARCHAR | NO |  |  |  |
| schema_version | VARCHAR | NO |  |  |  |
| completed_at_utc | VARCHAR | NO |  |  |  |

### `prediction_pbp_supplement_rearchive_progress`

Records: 0

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | NO | PRI |  |  |
| source_file_sha256 | VARCHAR | NO |  |  |  |
| next_row | BIGINT | NO |  |  |  |

### `prediction_snapshot_manifest`

Records: 4

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| snapshot_id | VARCHAR | NO | PRI |  |  |
| snapshot_week | VARCHAR | NO |  |  |  |
| captured_at_utc | VARCHAR | NO |  |  |  |
| schema_version | VARCHAR | NO |  |  |  |
| source_hash | VARCHAR | NO |  |  |  |
| source_metadata_json | VARCHAR | NO |  |  |  |
| row_counts_json | VARCHAR | NO |  |  |  |
| feature_row_count | INTEGER | NO |  |  |  |

### `prediction_snapshot_records`

Records: 149993

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| snapshot_id | VARCHAR | NO | PRI |  |  |
| dataset_name | VARCHAR | NO | PRI |  |  |
| record_key | VARCHAR | NO | PRI |  |  |
| source_available_at_utc | VARCHAR | YES |  |  |  |
| payload_json | VARCHAR | NO |  |  |  |

### `rosters`

Records: 3100

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | YES |  |  |  |
| team | VARCHAR | YES |  |  |  |
| position | VARCHAR | YES |  |  |  |
| depth_chart_position | VARCHAR | YES |  |  |  |
| jersey_number | DOUBLE | YES |  |  |  |
| status | VARCHAR | YES |  |  |  |
| full_name | VARCHAR | YES |  |  |  |
| first_name | VARCHAR | YES |  |  |  |
| last_name | VARCHAR | YES |  |  |  |
| birth_date | TIMESTAMP_MS | YES |  |  |  |
| height | DOUBLE | YES |  |  |  |
| weight | INTEGER | YES |  |  |  |
| college | VARCHAR | YES |  |  |  |
| gsis_id | VARCHAR | YES |  |  |  |
| espn_id | VARCHAR | YES |  |  |  |
| sportradar_id | VARCHAR | YES |  |  |  |
| yahoo_id | VARCHAR | YES |  |  |  |
| rotowire_id | VARCHAR | YES |  |  |  |
| pff_id | VARCHAR | YES |  |  |  |
| pfr_id | VARCHAR | YES |  |  |  |
| fantasy_data_id | VARCHAR | YES |  |  |  |
| sleeper_id | VARCHAR | YES |  |  |  |
| years_exp | INTEGER | YES |  |  |  |
| headshot_url | VARCHAR | YES |  |  |  |
| ngs_position | VARCHAR | YES |  |  |  |
| week | INTEGER | YES |  |  |  |
| game_type | VARCHAR | YES |  |  |  |
| status_description_abbr | VARCHAR | YES |  |  |  |
| football_name | VARCHAR | YES |  |  |  |
| esb_id | VARCHAR | YES |  |  |  |
| gsis_it_id | VARCHAR | YES |  |  |  |
| smart_id | VARCHAR | YES |  |  |  |
| entry_year | INTEGER | YES |  |  |  |
| rookie_year | INTEGER | YES |  |  |  |
| draft_club | VARCHAR | YES |  |  |  |
| draft_number | DOUBLE | YES |  |  |  |

### `schedules`

Records: 3033

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| game_id | VARCHAR | YES |  |  |  |
| season | INTEGER | YES |  |  |  |
| game_type | VARCHAR | YES |  |  |  |
| week | INTEGER | YES |  |  |  |
| gameday | VARCHAR | YES |  |  |  |
| weekday | VARCHAR | YES |  |  |  |
| gametime | VARCHAR | YES |  |  |  |
| away_team | VARCHAR | YES |  |  |  |
| away_score | INTEGER | YES |  |  |  |
| home_team | VARCHAR | YES |  |  |  |
| home_score | INTEGER | YES |  |  |  |
| location | VARCHAR | YES |  |  |  |
| result | INTEGER | YES |  |  |  |
| total | INTEGER | YES |  |  |  |
| overtime | INTEGER | YES |  |  |  |
| old_game_id | VARCHAR | YES |  |  |  |
| gsis | INTEGER | YES |  |  |  |
| nfl_detail_id | VARCHAR | YES |  |  |  |
| pfr | VARCHAR | YES |  |  |  |
| pff | DOUBLE | YES |  |  |  |
| espn | VARCHAR | YES |  |  |  |
| ftn | DOUBLE | YES |  |  |  |
| away_rest | INTEGER | YES |  |  |  |
| home_rest | INTEGER | YES |  |  |  |
| away_moneyline | DOUBLE | YES |  |  |  |
| home_moneyline | DOUBLE | YES |  |  |  |
| spread_line | DOUBLE | YES |  |  |  |
| away_spread_odds | DOUBLE | YES |  |  |  |
| home_spread_odds | DOUBLE | YES |  |  |  |
| total_line | DOUBLE | YES |  |  |  |
| under_odds | DOUBLE | YES |  |  |  |
| over_odds | DOUBLE | YES |  |  |  |
| div_game | INTEGER | YES |  |  |  |
| roof | VARCHAR | YES |  |  |  |
| surface | VARCHAR | YES |  |  |  |
| temp | DOUBLE | YES |  |  |  |
| wind | DOUBLE | YES |  |  |  |
| away_qb_id | VARCHAR | YES |  |  |  |
| home_qb_id | VARCHAR | YES |  |  |  |
| away_qb_name | VARCHAR | YES |  |  |  |
| home_qb_name | VARCHAR | YES |  |  |  |
| away_coach | VARCHAR | YES |  |  |  |
| home_coach | VARCHAR | YES |  |  |  |
| referee | VARCHAR | YES |  |  |  |
| stadium_id | VARCHAR | YES |  |  |  |
| stadium | VARCHAR | YES |  |  |  |

### `team_stats`

Records: 5938

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| season | INTEGER | YES |  |  |  |
| week | INTEGER | YES |  |  |  |
| team | VARCHAR | YES |  |  |  |
| season_type | VARCHAR | YES |  |  |  |
| game_id | VARCHAR | YES |  |  |  |
| opponent_team | VARCHAR | YES |  |  |  |
| completions | INTEGER | YES |  |  |  |
| attempts | INTEGER | YES |  |  |  |
| passing_yards | INTEGER | YES |  |  |  |
| passing_tds | INTEGER | YES |  |  |  |
| passing_interceptions | INTEGER | YES |  |  |  |
| sacks_suffered | INTEGER | YES |  |  |  |
| sack_yards_lost | INTEGER | YES |  |  |  |
| sack_fumbles | INTEGER | YES |  |  |  |
| sack_fumbles_lost | INTEGER | YES |  |  |  |
| passing_air_yards | INTEGER | YES |  |  |  |
| passing_yards_after_catch | INTEGER | YES |  |  |  |
| passing_first_downs | INTEGER | YES |  |  |  |
| passing_epa | DOUBLE | YES |  |  |  |
| passing_cpoe | DOUBLE | YES |  |  |  |
| passing_2pt_conversions | INTEGER | YES |  |  |  |
| passing_10 | INTEGER | YES |  |  |  |
| passing_16 | INTEGER | YES |  |  |  |
| passing_20 | INTEGER | YES |  |  |  |
| passing_40 | INTEGER | YES |  |  |  |
| carries | INTEGER | YES |  |  |  |
| rushing_yards | INTEGER | YES |  |  |  |
| rushing_tds | INTEGER | YES |  |  |  |
| rushing_fumbles | INTEGER | YES |  |  |  |
| rushing_fumbles_lost | INTEGER | YES |  |  |  |
| rushing_first_downs | INTEGER | YES |  |  |  |
| rushing_epa | DOUBLE | YES |  |  |  |
| rushing_2pt_conversions | INTEGER | YES |  |  |  |
| rushing_10 | INTEGER | YES |  |  |  |
| rushing_12 | INTEGER | YES |  |  |  |
| rushing_20 | INTEGER | YES |  |  |  |
| rushing_40 | INTEGER | YES |  |  |  |
| receptions | INTEGER | YES |  |  |  |
| targets | INTEGER | YES |  |  |  |
| receiving_yards | INTEGER | YES |  |  |  |
| receiving_tds | INTEGER | YES |  |  |  |
| receiving_fumbles | INTEGER | YES |  |  |  |
| receiving_fumbles_lost | INTEGER | YES |  |  |  |
| receiving_air_yards | INTEGER | YES |  |  |  |
| receiving_yards_after_catch | INTEGER | YES |  |  |  |
| receiving_first_downs | INTEGER | YES |  |  |  |
| receiving_epa | DOUBLE | YES |  |  |  |
| receiving_2pt_conversions | INTEGER | YES |  |  |  |
| receiving_10 | INTEGER | YES |  |  |  |
| receiving_16 | INTEGER | YES |  |  |  |
| receiving_20 | INTEGER | YES |  |  |  |
| receiving_40 | INTEGER | YES |  |  |  |
| special_teams_tds | INTEGER | YES |  |  |  |
| def_tackles_solo | INTEGER | YES |  |  |  |
| def_tackles_with_assist | INTEGER | YES |  |  |  |
| def_tackle_assists | INTEGER | YES |  |  |  |
| def_tackles_for_loss | INTEGER | YES |  |  |  |
| def_tackles_for_loss_yards | INTEGER | YES |  |  |  |
| def_fumbles_forced | INTEGER | YES |  |  |  |
| def_sacks | DOUBLE | YES |  |  |  |
| def_sack_yards | DOUBLE | YES |  |  |  |
| def_qb_hits | INTEGER | YES |  |  |  |
| def_interceptions | INTEGER | YES |  |  |  |
| def_interception_yards | INTEGER | YES |  |  |  |
| def_pass_defended | INTEGER | YES |  |  |  |
| def_tds | INTEGER | YES |  |  |  |
| def_fumbles | INTEGER | YES |  |  |  |
| def_safeties | INTEGER | YES |  |  |  |
| def_punt_blocks | INTEGER | YES |  |  |  |
| def_pat_blocks | INTEGER | YES |  |  |  |
| def_fg_blocks | INTEGER | YES |  |  |  |
| def_2pt_atts | INTEGER | YES |  |  |  |
| def_2pt_made | INTEGER | YES |  |  |  |
| misc_yards | INTEGER | YES |  |  |  |
| fumble_recovery_own | INTEGER | YES |  |  |  |
| fumble_recovery_yards_own | INTEGER | YES |  |  |  |
| fumble_recovery_opp | INTEGER | YES |  |  |  |
| fumble_recovery_yards_opp | INTEGER | YES |  |  |  |
| fumble_recovery_tds | INTEGER | YES |  |  |  |
| penalties | INTEGER | YES |  |  |  |
| penalty_yards | INTEGER | YES |  |  |  |
| timeouts | INTEGER | YES |  |  |  |
| fumbles_forced_by_opp | INTEGER | YES |  |  |  |
| fumbles_not_forced | INTEGER | YES |  |  |  |
| fumbles_out_of_bounds | INTEGER | YES |  |  |  |
| fumbles_total | INTEGER | YES |  |  |  |
| fumbles_lost_total | INTEGER | YES |  |  |  |
| punt_returns | INTEGER | YES |  |  |  |
| punt_return_yards | INTEGER | YES |  |  |  |
| kickoff_returns | INTEGER | YES |  |  |  |
| kickoff_return_yards | INTEGER | YES |  |  |  |
| fg_made | INTEGER | YES |  |  |  |
| fg_att | INTEGER | YES |  |  |  |
| fg_missed | INTEGER | YES |  |  |  |
| fg_blocked | INTEGER | YES |  |  |  |
| fg_long | DOUBLE | YES |  |  |  |
| fg_pct | DOUBLE | YES |  |  |  |
| fg_made_0_19 | INTEGER | YES |  |  |  |
| fg_made_20_29 | INTEGER | YES |  |  |  |
| fg_made_30_39 | INTEGER | YES |  |  |  |
| fg_made_40_49 | INTEGER | YES |  |  |  |
| fg_made_50_59 | INTEGER | YES |  |  |  |
| fg_made_60_ | INTEGER | YES |  |  |  |
| fg_missed_0_19 | INTEGER | YES |  |  |  |
| fg_missed_20_29 | INTEGER | YES |  |  |  |
| fg_missed_30_39 | INTEGER | YES |  |  |  |
| fg_missed_40_49 | INTEGER | YES |  |  |  |
| fg_missed_50_59 | INTEGER | YES |  |  |  |
| fg_missed_60_ | INTEGER | YES |  |  |  |
| fg_made_list | VARCHAR | YES |  |  |  |
| fg_missed_list | VARCHAR | YES |  |  |  |
| fg_blocked_list | VARCHAR | YES |  |  |  |
| fg_made_distance | INTEGER | YES |  |  |  |
| fg_missed_distance | INTEGER | YES |  |  |  |
| fg_blocked_distance | INTEGER | YES |  |  |  |
| pat_made | INTEGER | YES |  |  |  |
| pat_att | INTEGER | YES |  |  |  |
| pat_missed | INTEGER | YES |  |  |  |
| pat_blocked | INTEGER | YES |  |  |  |
| pat_pct | DOUBLE | YES |  |  |  |
| gwfg_made | INTEGER | YES |  |  |  |
| gwfg_att | INTEGER | YES |  |  |  |
| gwfg_missed | INTEGER | YES |  |  |  |
| gwfg_blocked | INTEGER | YES |  |  |  |
| gwfg_distance | INTEGER | YES |  |  |  |
| pt_att | INTEGER | YES |  |  |  |
| pt_blocked | INTEGER | YES |  |  |  |
| pt_long | DOUBLE | YES |  |  |  |
| pt_yards | INTEGER | YES |  |  |  |
| pt_inside_20 | INTEGER | YES |  |  |  |
| pt_out_of_bounds | INTEGER | YES |  |  |  |
| pt_downed | INTEGER | YES |  |  |  |
| pt_touchback | INTEGER | YES |  |  |  |
| pt_fair_caught | INTEGER | YES |  |  |  |
| pt_returned | INTEGER | YES |  |  |  |
| pt_return_yards | INTEGER | YES |  |  |  |
| pt_return_tds | INTEGER | YES |  |  |  |
| pt_net_yards | INTEGER | YES |  |  |  |

### `teams`

Records: 36

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| team_abbr | VARCHAR | YES |  |  |  |
| team_name | VARCHAR | YES |  |  |  |
| team_id | VARCHAR | YES |  |  |  |
| team_nick | VARCHAR | YES |  |  |  |
| team_conf | VARCHAR | YES |  |  |  |
| team_division | VARCHAR | YES |  |  |  |
| team_color | VARCHAR | YES |  |  |  |
| team_color2 | VARCHAR | YES |  |  |  |
| team_color3 | VARCHAR | YES |  |  |  |
| team_color4 | VARCHAR | YES |  |  |  |
| team_logo_wikipedia | VARCHAR | YES |  |  |  |
| team_logo_espn | VARCHAR | YES |  |  |  |
| team_wordmark | VARCHAR | YES |  |  |  |
| team_conference_logo | VARCHAR | YES |  |  |  |
| team_league_logo | VARCHAR | YES |  |  |  |
| team_logo_squared | VARCHAR | YES |  |  |  |

### `weather_archive_manifest`

Records: 1820

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| archive_id | VARCHAR | NO | PRI |  |  |
| game_id | VARCHAR | NO |  |  |  |
| physical_venue_id | VARCHAR | NO |  |  |  |
| provider | VARCHAR | NO |  |  |  |
| weather_model | VARCHAR | NO |  |  |  |
| source_url | VARCHAR | NO |  |  |  |
| retrieved_at_utc | TIMESTAMP WITH TIME ZONE | NO |  |  |  |
| requested_latitude | DOUBLE | YES |  |  |  |
| requested_longitude | DOUBLE | YES |  |  |  |
| returned_latitude | DOUBLE | YES |  |  |  |
| returned_longitude | DOUBLE | YES |  |  |  |
| returned_elevation_m | DOUBLE | YES |  |  |  |
| archive_start_date | DATE | YES |  |  |  |
| archive_end_date | DATE | YES |  |  |  |
| hourly_records | INTEGER | YES |  |  |  |
| data_type | VARCHAR | NO |  |  |  |
| pregame_forecast_eligible | BOOLEAN | YES |  | false |  |
| retrieval_status | VARCHAR | NO |  |  |  |

### `weather_forecast_manifest`

Records: 1

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| forecast_id | VARCHAR | NO | PRI |  |  |
| game_id | VARCHAR | NO |  |  |  |
| physical_venue_id | VARCHAR | NO |  |  |  |
| provider | VARCHAR | NO |  |  |  |
| model_selection | VARCHAR | NO |  |  |  |
| model_run_time_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| source_url | VARCHAR | NO |  |  |  |
| requested_at_utc | TIMESTAMP WITH TIME ZONE | NO |  |  |  |
| retrieved_at_utc | TIMESTAMP WITH TIME ZONE | NO |  |  |  |
| requested_latitude | DOUBLE | YES |  |  |  |
| requested_longitude | DOUBLE | YES |  |  |  |
| returned_latitude | DOUBLE | YES |  |  |  |
| returned_longitude | DOUBLE | YES |  |  |  |
| returned_elevation_m | DOUBLE | YES |  |  |  |
| forecast_start_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| forecast_end_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| prediction_cutoff_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| hourly_records | INTEGER | YES |  |  |  |
| response_sha256 | VARCHAR | NO |  |  |  |
| data_type | VARCHAR | NO |  |  |  |
| retrieval_status | VARCHAR | NO |  |  |  |
| metadata_verification_status | VARCHAR | YES |  |  |  |
| metadata_snapshot_sha256 | VARCHAR | YES |  |  |  |
| pregame_forecast_eligible | BOOLEAN | YES |  | false |  |

### `weather_historical_forecast_manifest`

Records: 6

| Column | Data type | Nullable | Key | Default | Extra |
| --- | --- | --- | --- | --- | --- |
| forecast_id | VARCHAR | NO | PRI |  |  |
| game_id | VARCHAR | NO |  |  |  |
| season | INTEGER | NO |  |  |  |
| week | INTEGER | NO |  |  |  |
| physical_venue_id | VARCHAR | NO |  |  |  |
| provider | VARCHAR | NO |  |  |  |
| requested_model | VARCHAR | NO |  |  |  |
| requested_model_run_time_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| verified_model_run_time_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| requested_at_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| retrieved_at_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| stored_at_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| source_url | VARCHAR | NO |  |  |  |
| response_sha256 | VARCHAR | NO |  |  |  |
| response_bytes | INTEGER | NO |  |  |  |
| raw_response | BLOB | NO |  |  |  |
| requested_latitude | DOUBLE | YES |  |  |  |
| requested_longitude | DOUBLE | YES |  |  |  |
| returned_latitude | DOUBLE | YES |  |  |  |
| returned_longitude | DOUBLE | YES |  |  |  |
| returned_elevation_m | DOUBLE | YES |  |  |  |
| forecast_start_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| forecast_end_utc | TIMESTAMP WITH TIME ZONE | YES |  |  |  |
| source_hourly_records | INTEGER | YES |  |  |  |
| game_window_hourly_records | INTEGER | YES |  |  |  |
| weather_data_type | VARCHAR | NO |  |  |  |
| storage_schema_version | VARCHAR | YES |  |  |  |
| source_metadata_json | VARCHAR | YES |  |  |  |
| publication_evidence_verified | BOOLEAN | YES |  |  |  |
| pregame_forecast_eligible | BOOLEAN | YES |  |  |  |
| model_training_eligible | BOOLEAN | YES |  |  |  |

## Identity and archive version rules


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


