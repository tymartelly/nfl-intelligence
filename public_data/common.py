"""Shared constants for the manually published public data snapshot."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REPO = "tymartelly/nfl-intelligence"
RELEASE_TAG = "public-data"
MANIFEST_NAME = "manifest.json"

SEASONS = {
    "NFL": ("2026",),
    "NBA": ("2026-27",),
}

NBA_POINTER = ROOT / "data" / "nba" / "reports" / "nba13_working_database.json"

# asset name -> repository-relative path where the app reads the file
ASSET_TARGETS = {
    "nfl_intelligence.duckdb": "data/nfl_intelligence.duckdb",
    "nfl_current.duckdb": "data/current/nfl_current.duckdb",
    "nba_working.duckdb": "data/nba/staging/nba_working.duckdb",
    "nba13_working_database.json": "data/nba/reports/nba13_working_database.json",
    "nba13_preview_latest.json": "data/nba/reports/nba13_preview_latest.json",
    "nba_core_manifest.json": "data/nba/manifests/core_public.json",
    "nba_core_schedule.json": "data/nba/raw/2026-27/public/league_schedule.json",
    "nba08_holdout_latest.json": "data/nba/reports/nba08_holdout_latest.json",
    "nba09_unified_latest.json": "data/nba/reports/nba09_unified_latest.json",
    "nba10_probability_latest.json": "data/nba/reports/nba10_probability_latest.json",
    "full_season_research_latest.json": "data/nba/reports/full_season_research_latest.json",
    "historical_calibration_latest.json": "data/nba/reports/historical_calibration_latest.json",
    "interval_calibration_latest.json": "data/nba/reports/interval_calibration_latest.json",
    "nba_data_quality_restrictions.json": "data/nba/reports/data_quality_restrictions.json",
    "nba_participation_exception.json": "data/nba/reports/participation_exception.json",
    "nba_temporal_validation.json": "data/nba/reports/full_season_temporal_validation.json",
    "nba07_source_availability.json": "data/nba/reports/nba07_source_availability.json",
    "nba07_permanent_validation.json": "data/nba/reports/nba07_permanent_validation.json",
    "nba_depth_chart_latest.json": "data/nba/depth_charts/latest_candidate.json",
    "nba_depth_chart_positions.csv": "data/nba/depth_charts/public_assets/current/player_positions.csv",
    "nba_depth_chart_rosters.csv": "data/nba/depth_charts/public_assets/current/espn_rosters.csv",
    "nba_depth_chart_charts.csv": "data/nba/depth_charts/public_assets/current/espn_depth_charts.csv",
    "nba_latest_normalized_injuries.json": "data/nba/automation/latest_normalized_injuries.json",
    "nba_latest_injury_download.json": "data/nba/automation/latest_injury_download.json",
    "nba_injury_availability.csv": "data/nba/automation/normalized_injuries/public_assets/current/official_pregame_availability.csv",
    "nba_injury_report_pdf.pdf": "data/nba/automation/injury_reports/public_assets/current/injury_report.pdf",
    "nba_full_game_dvp_latest.json": "data/nba/defensive_matchups/latest_candidate.json",
    "nba_full_game_dvp.csv": "data/nba/defensive_matchups/public_assets/current/full_game_dvp.csv",
    "nba_preview_candidates.csv": "data/nba/reports/prospective_preview/current/candidates.csv",
    "nba_preview_features.csv": "data/nba/reports/prospective_preview/current/features.csv",
    "nba_preview_probabilities.csv": "data/nba/reports/prospective_preview/current/probabilities.csv",
    "nba_preview_projections.csv": "data/nba/reports/prospective_preview/current/projections.csv",
    "nba_preview_roles.csv": "data/nba/reports/prospective_preview/current/roles.csv",
    "nba_probability_category_metrics.csv": "data/nba/reports/public_assets/joint_probability/category_metrics.csv",
    "nba_probability_reliability.csv": "data/nba/reports/public_assets/joint_probability/probability_reliability.csv",
    "nba_probability_residual_library.csv": "data/nba/reports/public_assets/joint_probability/residual_library.csv",
    "nba_probability_threshold_metrics.csv": "data/nba/reports/public_assets/joint_probability/threshold_metrics.csv",
    "nba_unified_holdout_metrics.csv": "data/nba/reports/public_assets/unified_projection/unified_holdout_metrics.csv",
    "nba_unified_holdout_projections.csv": "data/nba/reports/public_assets/unified_projection/unified_holdout_projections.csv",
    "nba_holdout_comparison.csv": "data/nba/reports/public_assets/experimental_holdout/holdout_comparison.csv",
    "nba_research_feature_coverage.csv": "data/nba/reports/public_assets/full_season_research/feature_coverage.csv",
    "nba_research_historical_features.csv": "data/nba/reports/public_assets/full_season_research/historical_features.csv",
    "nba_research_historical_roles.csv": "data/nba/reports/public_assets/full_season_research/historical_role_classifications.csv",
    "nba_calibration_configuration.json": "data/nba/reports/public_assets/interval_calibration/calibration_configuration.json",
    "nba_calibration_conditional_library.csv": "data/nba/reports/public_assets/interval_calibration/frozen_conditional_library.csv",
    "nba_calibration_original_library.csv": "data/nba/reports/public_assets/interval_calibration/frozen_original_library.csv",
    "nfl_refresh_verification.json": "data/current/feature_rebuilds/step7/latest_refresh_verification.json",
    "nfl_rosters_source_report.json": "data/source_verification/20270101_030100_135014/staged_source_verification.json",
    "nfl_rosters.csv": "data/source_verification/20270101_030100_135014/staged/rosters.csv",
    "nfl_depth_charts.csv": "data/source_verification/20270101_030100_135014/staged/depth_charts.csv",
    "nfl_injuries_source_report.json": "data/source_verification/20261231_163023_333428/staged_source_verification.json",
    "nfl_injuries.csv": "data/source_verification/20261231_163023_333428/staged/injuries.csv",
    "nfl_freshness.json": "data/top_picks/shared/nfl_freshness.json",
    "nfl.json": "data/top_picks/shared/nfl.json",
    "nba.json": "data/top_picks/shared/nba.json",
}
