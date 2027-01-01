"""Dataset source, availability, license, and provenance registry."""

from __future__ import annotations

from typing import Any

from data_freshness import get_dataset_freshness
from database import (
    get_connection,
    initialize_database,
    save_dataset_availability,
)
from database import get_read_connection

_SOURCE_URL = "https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html"

DATASET_DEFINITIONS: tuple[dict[str, Any], ...] = (
    {
        "dataset_name": "schedules",
        "table": "schedules",
        "freshness_name": "schedules",
        "original_provider": "NFL schedules via nflverse",
        "license": "CC-BY 4.0 per nflverse-data repository",
        "attribution_requirements": "Attribute nflverse and the originating NFL data source.",
        "commercial_use_restrictions": "Apply CC-BY 4.0 terms; verify any source-specific conditions before redistribution.",
        "update_frequency": "Approximately every five minutes during the season.",
        "missing_fields": "Quarter-by-quarter scores are not in the local schedule table.",
        "approved_fallback": "None for unavailable source fields.",
        "blocked_components": "Completed-game selection and scoring records when schedule fields are missing.",
        "source_url": _SOURCE_URL,
        "license_review_status": "Repository license verified; source-specific terms not independently reviewed.",
    },
    {
        "dataset_name": "team_stats",
        "table": "team_stats",
        "freshness_name": "team_stats",
        "original_provider": "NFL team statistics via nflverse",
        "license": "CC-BY 4.0 per nflverse-data repository",
        "attribution_requirements": "Attribute nflverse and the originating NFL data source.",
        "commercial_use_restrictions": "Apply CC-BY 4.0 terms; verify any source-specific conditions before redistribution.",
        "update_frequency": "Nightly during the season, with later statistical corrections.",
        "missing_fields": "Field-level nulls are reported by validation; no fabricated values.",
        "approved_fallback": "None; unavailable fields remain missing.",
        "blocked_components": "Only statistics whose required fields are missing.",
        "source_url": _SOURCE_URL,
        "license_review_status": "Repository license verified; source-specific terms not independently reviewed.",
    },
    {
        "dataset_name": "player_stats",
        "table": "player_stats",
        "freshness_name": "player_stats",
        "original_provider": "NFL player statistics via nflverse",
        "license": "CC-BY 4.0 per nflverse-data repository",
        "attribution_requirements": "Attribute nflverse and the originating NFL data source.",
        "commercial_use_restrictions": "Apply CC-BY 4.0 terms; verify any source-specific conditions before redistribution.",
        "update_frequency": "Nightly during the season, with later statistical corrections.",
        "missing_fields": "Field-level nulls are reported by validation; games without a player record are not inferred.",
        "approved_fallback": "None; unavailable fields remain missing.",
        "blocked_components": "Player metrics whose required fields or stable identifiers are missing.",
        "source_url": _SOURCE_URL,
        "license_review_status": "Repository license verified; source-specific terms not independently reviewed.",
    },
    {
        "dataset_name": "rosters",
        "table": "rosters",
        "freshness_name": "rosters",
        "original_provider": "NFL roster data via nflverse",
        "license": "CC-BY 4.0 per nflverse-data repository",
        "attribution_requirements": "Attribute nflverse and the originating data source.",
        "commercial_use_restrictions": "Apply CC-BY 4.0 terms; verify any source-specific conditions before redistribution.",
        "update_frequency": "Daily.",
        "missing_fields": "Historical roster seasons are not synchronized into the local database.",
        "approved_fallback": "Documented nflreadpy load_rosters(seasons=[season]) loader; join by stable identifiers only.",
        "blocked_components": "Historical PFR snap-count joins when a unique PFR-to-GSIS mapping is unavailable.",
        "source_url": _SOURCE_URL,
        "license_review_status": "Repository license verified; source-specific terms not independently reviewed.",
    },
    {
        "dataset_name": "depth_charts",
        "freshness_name": "depth_charts",
        "original_provider": "NFL depth charts via nflverse",
        "license": "Dataset-specific terms not independently reviewed.",
        "attribution_requirements": "Attribute nflverse and the originating data source.",
        "commercial_use_restrictions": "Do not redistribute externally until dataset-specific terms are verified.",
        "update_frequency": "Provider snapshots; the loader does not document a fixed update interval.",
        "missing_fields": "The loader has no week field; the selected chart is the latest timestamp before kickoff.",
        "approved_fallback": "None; no depth-chart position is inferred from statistics.",
        "blocked_components": "Starting quarterback selection when no pre-kickoff 2026 depth chart is available.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_depth_charts.html",
        "license_review_status": "Dataset-specific terms unverified.",
    },
    {
        "dataset_name": "play_by_play",
        "freshness_name": "play_by_play",
        "original_provider": "NFL play-by-play curated by nflverse",
        "license": "CC-BY 4.0 per nflverse-data repository",
        "attribution_requirements": "Attribute nflverse and the originating NFL data source.",
        "commercial_use_restrictions": "Apply CC-BY 4.0 terms; verify any source-specific conditions before redistribution.",
        "update_frequency": "Nightly after game days, with additional game-day updates and later corrections.",
        "missing_fields": "Source columns are validated per feature; play-by-play is not persisted as a large local table.",
        "approved_fallback": "None; no previous-season substitution.",
        "blocked_components": "EPA, play efficiency, and historical play details when the source or required fields are unavailable.",
        "source_url": _SOURCE_URL,
        "license_review_status": "Repository license verified; source-specific terms not independently reviewed.",
    },
    {
        "dataset_name": "nextgen_stats_passing",
        "freshness_name": "nextgen_stats_passing",
        "original_provider": "NFL Next Gen Stats via nflverse",
        "license": "CC-BY 4.0 per nflverse-data repository; original-source terms require separate verification.",
        "attribution_requirements": "Attribute NFL Next Gen Stats via nflverse.",
        "commercial_use_restrictions": "Verify source-specific terms before redistribution.",
        "update_frequency": "Current season updates nightly according to nflreadpy documentation.",
        "missing_fields": "NGS has weekly player rows and no game ID; joins use GSIS player ID, team, and week.",
        "approved_fallback": "None; no previous-season substitution.",
        "blocked_components": "Metrics are limited to recorded passing fields and completed 2026 regular-season team-weeks.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_nextgen_stats.html",
        "license_review_status": "Repository license verified; original-source terms not independently verified.",
    },
    {
        "dataset_name": "nextgen_stats_receiving",
        "freshness_name": "nextgen_stats_receiving",
        "original_provider": "NFL Next Gen Stats via nflverse",
        "license": "CC-BY 4.0 per nflverse-data repository; original-source terms require separate verification.",
        "attribution_requirements": "Attribute NFL Next Gen Stats via nflverse.",
        "commercial_use_restrictions": "Verify source-specific terms before redistribution.",
        "update_frequency": "Current season updates nightly according to nflreadpy documentation.",
        "missing_fields": "NGS has weekly player rows and no game ID; joins use GSIS player ID, team, and week.",
        "approved_fallback": "None; no previous-season substitution.",
        "blocked_components": "Metrics are limited to recorded receiving fields and completed 2026 regular-season team-weeks.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_nextgen_stats.html",
        "license_review_status": "Repository license verified; original-source terms not independently verified.",
    },
    {
        "dataset_name": "nextgen_stats_rushing",
        "freshness_name": "nextgen_stats_rushing",
        "original_provider": "NFL Next Gen Stats via nflverse",
        "license": "CC-BY 4.0 per nflverse-data repository; original-source terms require separate verification.",
        "attribution_requirements": "Attribute NFL Next Gen Stats via nflverse.",
        "commercial_use_restrictions": "Verify source-specific terms before redistribution.",
        "update_frequency": "Current season updates nightly according to nflreadpy documentation.",
        "missing_fields": "NGS has weekly player rows and no game ID; joins use GSIS player ID, team, and week.",
        "approved_fallback": "None; no previous-season substitution.",
        "blocked_components": "Metrics are limited to recorded rushing fields and completed 2026 regular-season team-weeks.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_nextgen_stats.html",
        "license_review_status": "Repository license verified; original-source terms not independently verified.",
    },
    {
        "dataset_name": "snap_counts",
        "freshness_name": "snap_counts",
        "original_provider": "Pro Football Reference via nflverse",
        "license": "Dataset-specific terms not stated in the loader reference; repository license does not resolve upstream rights.",
        "attribution_requirements": "Attribute Pro Football Reference via nflverse.",
        "commercial_use_restrictions": "Do not redistribute externally until dataset-specific terms are verified.",
        "update_frequency": "Multiple times daily according to the nflverse availability schedule.",
        "missing_fields": "Player records without a unique PFR-to-GSIS identifier mapping remain missing.",
        "approved_fallback": "None; names are not used to join snap counts.",
        "blocked_components": "Snap summaries for unmapped players or games.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_snap_counts.html",
        "license_review_status": "Dataset-specific terms unverified.",
    },
    {
        "dataset_name": "participation_ngs",
        "freshness_name": "participation",
        "original_provider": "NFL Next Gen Stats via nflverse (2022 and earlier)",
        "license": "CC-BY 4.0 per nflverse-data repository; original-source terms require separate verification.",
        "attribution_requirements": "Attribute NFL Next Gen Stats via nflverse.",
        "commercial_use_restrictions": "Verify source-specific terms before redistribution.",
        "update_frequency": "Historical dataset; loader documentation does not promise a recurring update cadence.",
        "missing_fields": "Only seasons through 2022 are eligible for this integration; unavailable fields remain missing.",
        "approved_fallback": "None for seasons or fields without verified NGS records.",
        "blocked_components": "Per-player play participation when the player ID is absent from the source record.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_participation.html",
        "license_review_status": "Original-source terms unverified.",
    },
    {
        "dataset_name": "participation_ftn",
        "freshness_name": None,
        "original_provider": "FTN Data via nflverse",
        "license": "CC-BY-SA 4.0",
        "attribution_requirements": "Attribute FTN Data via nflverse.",
        "commercial_use_restrictions": "Excluded from the default historical research integration pending separate licensing review.",
        "update_frequency": "Released after all postseason games are completed.",
        "missing_fields": "All FTN participation fields are excluded from default ingestion.",
        "approved_fallback": "No FTN fallback; pre-2023 NGS participation is a separate dataset.",
        "blocked_components": "Post-2022 player participation, coverage, alignment, and defender-assignment analyses.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_participation.html",
        "license_review_status": "CC-BY-SA 4.0 verified; excluded by default policy.",
    },
    {
        "dataset_name": "coverage_charting",
        "freshness_name": None,
        "original_provider": "FTN charting data",
        "license": "CC-BY-SA 4.0",
        "attribution_requirements": "FTN attribution and share-alike terms would apply.",
        "commercial_use_restrictions": "Excluded from production and this historical research implementation by default policy.",
        "update_frequency": "No approved workflow is configured.",
        "missing_fields": "Coverage/man-zone, Cover-N, slot/alignment, and defender assignments are not loaded.",
        "approved_fallback": "None; do not infer charting fields from unrelated statistics.",
        "blocked_components": "Coverage and assignment analyses.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_ftn_charting.html",
        "license_review_status": "Excluded by default policy.",
    },
    {
        "dataset_name": "line_metrics",
        "freshness_name": None,
        "original_provider": "No approved source integrated",
        "license": "MISSING",
        "attribution_requirements": "MISSING",
        "commercial_use_restrictions": "MISSING",
        "update_frequency": "MISSING",
        "missing_fields": "Pass-rush win rate and offensive/defensive line metrics are not available in the approved local data flow.",
        "approved_fallback": "None.",
        "blocked_components": "Line matchup and pass-rush win-rate analysis.",
        "source_url": _SOURCE_URL,
        "license_review_status": "MISSING",
    },
    {
        "dataset_name": "pfr_advanced_stats",
        "freshness_name": None,
        "original_provider": "Pro Football Reference via nflverse",
        "license": "Dataset-specific terms not verified.",
        "attribution_requirements": "Attribute Pro Football Reference via nflverse if later approved.",
        "commercial_use_restrictions": "Not integrated or displayed until dataset-specific terms are verified.",
        "update_frequency": "MISSING; not monitored by the current application.",
        "available_seasons": "2026 loader response observed during schema validation; not persisted",
        "missing_fields": "2026 loader schemas were inspected, but data is not persisted; PFR IDs are not GSIS IDs.",
        "approved_fallback": "None; do not join player records by name.",
        "blocked_components": "Pressure, missed-tackle, and contact metrics.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_pfr_advstats.html",
        "license_review_status": "Dataset-specific terms unverified; integration blocked.",
    },
    {
        "dataset_name": "injuries",
        "freshness_name": "injuries",
        "original_provider": "NFL injury reports via nflverse loader",
        "license": "Dataset-specific terms not reviewed.",
        "attribution_requirements": "Attribute nflverse and the underlying source when used.",
        "commercial_use_restrictions": "Do not redistribute externally until dataset-specific terms are verified.",
        "update_frequency": "Provider injury reports; the loader does not document a fixed update interval.",
        "missing_fields": "The loader response does not expose a source publication timestamp; missing player IDs and report statuses remain missing.",
        "approved_fallback": "None; no player availability is inferred from practice participation.",
        "blocked_components": "Injury rows are unavailable if the 2026 loader or required columns are missing.",
        "source_url": "https://nflreadr.nflverse.com/reference/load_injuries.html",
        "license_review_status": "Dataset-specific terms unverified.",
    },
    {
        "dataset_name": "weather",
        "table": "game_weather_history",
        "freshness_name": None,
        "original_provider": "Open-Meteo Historical Weather API / ERA5",
        "license": "Open-Meteo and underlying ERA5 terms; full review pending.",
        "attribution_requirements": "Attribute Open-Meteo and Copernicus Climate Change Service / ERA5.",
        "commercial_use_restrictions": "Free API usage subject to provider terms; commercial usage requires separate review.",
        "update_frequency": "Manual historical synchronization with a seven-day availability buffer.",
        "missing_fields": "Wind gusts unavailable under the current ERA5 configuration. Stadium coverage is incomplete.",
        "approved_fallback": "None; unavailable weather variables remain missing.",
        "blocked_components": "Historical reanalysis is not eligible as pregame forecast data. Upcoming weather forecasts are not integrated.",
        "source_url": "https://open-meteo.com/en/docs/historical-weather-api",
        "license_review_status": "Historical pilot approved; full licensing review pending.",
    },
    
    {
        "dataset_name": "market_data",
        "freshness_name": None,
        "original_provider": "No market data provider",
        "license": "MISSING",
        "attribution_requirements": "MISSING",
        "commercial_use_restrictions": "Excluded from this historical research scope.",
        "update_frequency": "MISSING",
        "missing_fields": "No market data is retrieved.",
        "approved_fallback": "None.",
        "blocked_components": "Market, wagering, recommendation, and forecast functionality is excluded.",
        "source_url": _SOURCE_URL,
        "license_review_status": "Not applicable; no market integration.",
    },
)


ADVANCED_METRIC_DEFINITIONS: tuple[dict[str, str], ...] = (
    {
        "metric": "EPA per play",
        "dataset_name": "play_by_play",
        "required_columns": "season, season_type, game_id, play_id, play_type, epa",
        "definition": "Mean recorded EPA over eligible completed-game pass and run plays with finite EPA; a custom EPA metric, not official DVOA.",
        "license_status": "CC-BY 4.0 per nflverse-data repository; source-specific terms not independently reviewed.",
        "missing_data_limitations": "Unavailable when 2026 play-by-play or finite EPA values are missing.",
    },
    {
        "metric": "Success rate",
        "dataset_name": "play_by_play",
        "required_columns": "season, season_type, game_id, play_id, play_type, success",
        "definition": "Successful eligible plays divided by eligible plays with a recorded 0/1 success value.",
        "license_status": "CC-BY 4.0 per nflverse-data repository; source-specific terms not independently reviewed.",
        "missing_data_limitations": "Rows with null or non-binary success values are excluded from the denominator.",
    },
    {
        "metric": "Explosive play rate",
        "dataset_name": "play_by_play",
        "required_columns": "season, season_type, game_id, play_id, play_type, yards_gained",
        "definition": "Pass plays gaining at least 20 yards or rush plays gaining at least 10 yards, divided by eligible plays with recorded yards.",
        "license_status": "CC-BY 4.0 per nflverse-data repository; source-specific terms not independently reviewed.",
        "missing_data_limitations": "Rows with missing yards are excluded from the denominator; thresholds are this dashboard's definition.",
    },
    {
        "metric": "Yards per play",
        "dataset_name": "play_by_play",
        "required_columns": "season, season_type, game_id, play_id, play_type, yards_gained",
        "definition": "Mean recorded yards gained over eligible completed-game pass and run plays with finite yards.",
        "license_status": "CC-BY 4.0 per nflverse-data repository; source-specific terms not independently reviewed.",
        "missing_data_limitations": "Rows with missing or non-finite yards are excluded from the denominator.",
    },
    {
        "metric": "Average time to throw",
        "dataset_name": "nextgen_stats_passing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_time_to_throw",
        "definition": "NGS average time from snap to throw on pass attempts, excluding sacks.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; records are weekly and have no source game ID.",
    },
    {
        "metric": "Average completed air yards",
        "dataset_name": "nextgen_stats_passing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_completed_air_yards",
        "definition": "NGS average air yards on completed passes.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; provider values remain missing when unavailable.",
    },
    {
        "metric": "Average intended air yards",
        "dataset_name": "nextgen_stats_passing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_intended_air_yards",
        "definition": "NGS average air yards on all pass attempts.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; provider values remain missing when unavailable.",
    },
    {
        "metric": "Passing aggressiveness",
        "dataset_name": "nextgen_stats_passing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, aggressiveness",
        "definition": "NGS percentage of pass attempts into tight coverage, defined as a defender within one yard of the receiver at completion or incompletion.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; this is the provider's recorded percentage.",
    },
    {
        "metric": "Expected completion percentage",
        "dataset_name": "nextgen_stats_passing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, expected_completion_percentage",
        "definition": "NGS expected completion percentage using the passer's completion probability on each play.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; this is the provider's recorded percentage.",
    },
    {
        "metric": "Completion percentage above expectation",
        "dataset_name": "nextgen_stats_passing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, completion_percentage_above_expectation",
        "definition": "NGS actual completion percentage compared with its expected completion percentage.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; this is the provider's recorded metric.",
    },
    {
        "metric": "Average receiver separation",
        "dataset_name": "nextgen_stats_receiving",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_separation",
        "definition": "NGS distance in yards between a receiver and the nearest defender at catch or incompletion.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its target threshold; weekly source records have no game ID.",
    },
    {
        "metric": "Average receiver cushion",
        "dataset_name": "nextgen_stats_receiving",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_cushion",
        "definition": "NGS distance in yards between a receiver and the defender they are lined up against at snap on targets.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its target threshold; weekly source records have no game ID.",
    },
    {
        "metric": "Share of intended air yards",
        "dataset_name": "nextgen_stats_receiving",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, percent_share_of_intended_air_yards",
        "definition": "NGS sum of the receiver's intended air yards divided by the team's total intended air yards, represented as a percentage.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its target threshold; weekly source records have no game ID.",
    },
    {
        "metric": "Catch percentage",
        "dataset_name": "nextgen_stats_receiving",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, catch_percentage",
        "definition": "NGS receptions divided by targets, represented as a percentage.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its target threshold; targets and receptions are provider-recorded.",
    },
    {
        "metric": "Average yards after catch",
        "dataset_name": "nextgen_stats_receiving",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_yac",
        "definition": "NGS average yards gained after catch by a receiver.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its target threshold; provider values remain missing when unavailable.",
    },
    {
        "metric": "Average expected yards after catch",
        "dataset_name": "nextgen_stats_receiving",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_expected_yac",
        "definition": "NGS average expected yards after catch using tracking context such as openness, speed, and defenders or blockers in space.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its target threshold; provider model output is not recomputed.",
    },
    {
        "metric": "Yards after catch above expectation",
        "dataset_name": "nextgen_stats_receiving",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_yac_above_expectation",
        "definition": "NGS receiver yards after catch compared with expected yards after catch.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its target threshold; this is the provider's recorded metric.",
    },
    {
        "metric": "Rushing efficiency",
        "dataset_name": "nextgen_stats_rushing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, efficiency",
        "definition": "NGS total distance traveled on rush plays divided by rushing yards gained; lower values indicate a more north-south running style.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; provider values remain missing when unavailable.",
    },
    {
        "metric": "Rushing attempts against eight or more defenders",
        "dataset_name": "nextgen_stats_rushing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, percent_attempts_gte_eight_defenders",
        "definition": "NGS percentage of rushing attempts faced with eight or more defenders in the box.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; this is the provider's recorded percentage.",
    },
    {
        "metric": "Average time to line of scrimmage",
        "dataset_name": "nextgen_stats_rushing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_time_to_los",
        "definition": "NGS average time spent behind the line of scrimmage before crossing it on rushing plays where the player is the rusher.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; provider values remain missing when unavailable.",
    },
    {
        "metric": "Average rushing yards",
        "dataset_name": "nextgen_stats_rushing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, avg_rush_yards",
        "definition": "NGS average rushing yards gained per rushing attempt.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; this is the provider's recorded average.",
    },
    {
        "metric": "Expected rushing yards",
        "dataset_name": "nextgen_stats_rushing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, expected_rush_yards",
        "definition": "NGS expected rushing yards based on the provider's Big Data Bowl model.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS provider model output is not recomputed and may be absent below attempt thresholds.",
    },
    {
        "metric": "Rushing yards over expected",
        "dataset_name": "nextgen_stats_rushing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, rush_yards_over_expected",
        "definition": "NGS rushing yards gained compared with expected rushing yards.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS provider model output is not recomputed and may be absent below attempt thresholds.",
    },
    {
        "metric": "Rushing yards over expected per attempt",
        "dataset_name": "nextgen_stats_rushing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, rush_yards_over_expected_per_att",
        "definition": "NGS average rushing yards above expected per attempt.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS omits players below its attempt threshold; this is the provider's recorded metric.",
    },
    {
        "metric": "Rushing percentage over expected",
        "dataset_name": "nextgen_stats_rushing",
        "required_columns": "season, season_type, week, player_gsis_id, team_abbr, rush_pct_over_expected",
        "definition": "NGS provider-reported rushing percentage over expected.",
        "license_status": "CC-BY 4.0 repository license; original-source terms not independently verified.",
        "missing_data_limitations": "NGS provider model output is not recomputed and may be absent below attempt thresholds.",
    },
    {
        "metric": "Offensive, defensive, and special-teams snaps",
        "dataset_name": "snap_counts",
        "required_columns": "season, game_type, week, game_id, pfr_player_id, offense_snaps, defense_snaps, st_snaps",
        "definition": "PFR-recorded player snap counts by team unit for an individual game.",
        "license_status": "Dataset-specific terms are unverified; do not redistribute externally until reviewed.",
        "missing_data_limitations": "Player joins require a unique PFR-to-GSIS mapping; no names are used as keys.",
    },
    {
        "metric": "Pressure and missed-tackle metrics",
        "dataset_name": "pfr_advanced_stats",
        "required_columns": "MISSING: source-specific columns are not approved for integration.",
        "definition": "PFR advanced-stat loader fields are not displayed by this application.",
        "license_status": "Dataset-specific terms unverified; integration blocked.",
        "missing_data_limitations": "No approved persisted records or stable GSIS player identifiers in this integration.",
    },
    {
        "metric": "Coverage, alignment, and defender assignments",
        "dataset_name": "coverage_charting",
        "required_columns": "MISSING: FTN charting columns are excluded.",
        "definition": "Not calculated; no approved coverage-charting source is integrated.",
        "license_status": "FTN CC-BY-SA 4.0; excluded by default policy.",
        "missing_data_limitations": "Coverage, man/zone, alignment, and assignment fields remain unavailable.",
    },
    {
        "metric": "Pass-rush win rate and line-play metrics",
        "dataset_name": "line_metrics",
        "required_columns": "MISSING: no approved source columns.",
        "definition": "Not calculated; no approved line-play dataset is integrated.",
        "license_status": "MISSING: no approved source or license.",
        "missing_data_limitations": "Do not infer line-play measurements from unrelated box-score data.",
    },
)


def build_advanced_metric_availability(
    dataset_records: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Combine documented metric definitions with observed dataset provenance."""

    registry = {
        record["dataset_name"]: record
        for record in dataset_records
    }
    results = []
    for metric in ADVANCED_METRIC_DEFINITIONS:
        dataset = registry.get(metric["dataset_name"], {})
        seasons = str(dataset.get("available_seasons") or "")
        retrieval_timestamp = dataset.get("retrieval_timestamp")
        observed_2026 = (
            retrieval_timestamp is not None
            and "2026" in seasons
        )
        results.append({
            "metric": metric["metric"],
            "availability_classification": (
                "CONFIRMED" if observed_2026 else "MISSING"
            ),
            "dataset_and_source": (
                f"{metric['dataset_name']} · "
                f"{dataset.get('original_provider', 'No approved source integrated')}"
            ),
            "supported_seasons": seasons or "MISSING",
            "definition": metric["definition"],
            "required_columns": metric["required_columns"],
            "license_status": metric["license_status"],
            "retrieval_timestamp": retrieval_timestamp or "MISSING",
            "workflow_status": (
                dataset.get("workflow_status")
                or "Not checked"
            ),
            "source_freshness": (
                dataset.get("availability_classification")
                or "MISSING"
            ),
            "missing_data_limitations": metric["missing_data_limitations"],
        })
    return results


def _weather_dataset_details() -> dict[str, Any]:
    """Read historical and live weather coverage."""

    from weather_forecast_eligibility import (
        load_latest_eligible_forecasts,
    )

    forecast_count = 0
    forecast_hourly_count = 0
    forecast_game_count = 0
    forecast_coverage = None
    forecast_retrieval = None
    eligible_count = 0

    with get_read_connection() as conn:

        tables = {
            row[0]
            for row in conn.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        required_tables = {
            "game_weather_history",
            "game_weather_hourly",
            "weather_archive_manifest",
        }

        forecast_tables = {
            "weather_forecast_manifest",
            "game_weather_forecast_hourly",
            "game_weather_forecasts",
        }

        if not required_tables.issubset(tables):
            return {
                "row_count": 0,
                "first_season": None,
                "latest_season": None,
                "latest_week": None,
                "retrieval_timestamp": None,
                "workflow_status": (
                    "Weather archive not initialized"
                ),
            }

        result = conn.execute("""
            SELECT
                COUNT(DISTINCT game_id),
                MIN(season),
                MAX(season),
                MAX(
                    CASE
                        WHEN season = (
                            SELECT MAX(season)
                            FROM game_weather_history
                        )
                        THEN week
                    END
                ),
                COUNT(DISTINCT physical_venue_id),
                ROUND(AVG(coverage_pct), 2),
                COUNT(*) FILTER (
                    WHERE pregame_forecast_eligible
                )
            FROM game_weather_history
        """).fetchall()[0]

        hourly_count = conn.execute("""
            SELECT COUNT(*)
            FROM game_weather_hourly
        """).fetchall()[0][0]

        retrieval_timestamp = conn.execute("""
            SELECT MAX(retrieved_at_utc)
            FROM weather_archive_manifest
        """).fetchall()[0][0]

        forecast_initialized = (
            forecast_tables.issubset(tables)
        )

        if forecast_initialized:

            forecast_result = conn.execute("""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT game_id),
                    ROUND(AVG(coverage_pct), 2)
                FROM game_weather_forecasts
            """).fetchall()[0]

            (
                forecast_count,
                forecast_game_count,
                forecast_coverage,
            ) = forecast_result

            forecast_hourly_count = conn.execute("""
                SELECT COUNT(*)
                FROM game_weather_forecast_hourly
            """).fetchall()[0][0]

            forecast_retrieval = conn.execute("""
                SELECT MAX(retrieved_at_utc)
                FROM weather_forecast_manifest
            """).fetchall()[0][0]

    (
        game_count,
        first_season,
        latest_season,
        latest_week,
        venue_count,
        coverage_pct,
        incorrectly_eligible,
    ) = result

    eligibility_status = "not evaluated"

    if forecast_initialized and forecast_count:

        try:
            eligible = load_latest_eligible_forecasts()
            eligible_count = len(eligible)

            eligibility_status = (
                f"{eligible_count:,} currently eligible games"
            )

        except Exception as error:
            eligibility_status = (
                f"Eligibility evaluation failed: "
                f"{type(error).__name__}"
            )

    if incorrectly_eligible:

        workflow_status = (
            "WARNING: Historical weather incorrectly "
            "marked as pregame eligible"
        )

    elif game_count:

        workflow_status = (
            f"Historical archive operational; "
            f"{game_count:,} games; "
            f"{hourly_count:,} historical hourly records; "
            f"{venue_count} physical venues; "
            f"{coverage_pct}% historical feature coverage"
        )

    else:
        workflow_status = (
            "Weather archive initialized but empty"
        )

    if forecast_initialized:

        workflow_status += (
            f"; Live forecast storage operational; "
            f"{forecast_count:,} forecast snapshots; "
            f"{forecast_game_count:,} forecast games; "
            f"{forecast_hourly_count:,} forecast hourly records"
        )

        if forecast_coverage is not None:
            workflow_status += (
                f"; {forecast_coverage}% forecast feature coverage"
            )

        workflow_status += (
            f"; {eligibility_status}"
        )

    else:
        workflow_status += (
            "; Live forecast storage not initialized"
        )

    workflow_status += (
        "; Production prediction integration disabled"
    )

    timestamps = [
        timestamp
        for timestamp in [
            retrieval_timestamp,
            forecast_retrieval,
        ]
        if timestamp is not None
    ]

    latest_retrieval = (
        max(timestamps) if timestamps else None
    )

    return {
        "row_count": game_count,
        "first_season": first_season,
        "latest_season": latest_season,
        "latest_week": latest_week,
        "retrieval_timestamp": (
            str(latest_retrieval)
            if latest_retrieval is not None
            else None
        ),
        "workflow_status": workflow_status,
    }
def _local_dataset_details(table_name: str) -> dict[str, Any]:
    """Read local row, season, and week coverage for a known table."""

    if table_name == "game_weather_history":
        return _weather_dataset_details()
    allowed_tables = {"schedules", "team_stats", "player_stats", "rosters"}
    if table_name not in allowed_tables:
        raise ValueError(f"Unsupported registry table: {table_name}")

    with get_read_connection() as conn:
        columns = {
            row[0]
            for row in conn.execute(f"DESCRIBE {table_name}").fetchall()
        }
        week_expression = "NULL"
        if "week" in columns:
            week_expression = "MAX(week)"
            if (
                table_name == "schedules"
                and {"game_type", "home_score", "away_score"}.issubset(columns)
            ):
                week_expression = """
                    MAX(CASE
                        WHEN season = (SELECT MAX(season) FROM schedules)
                         AND game_type = 'REG'
                         AND home_score IS NOT NULL
                         AND away_score IS NOT NULL
                        THEN week
                    END)
                """
            elif (
                table_name in {"team_stats", "player_stats"}
                and "season_type" in columns
            ):
                week_expression = f"""
                    MAX(CASE
                        WHEN season = (SELECT MAX(season) FROM {table_name})
                         AND season_type = 'REG'
                        THEN week
                    END)
                """
        result = conn.execute(f"""
            SELECT
                COUNT(*) AS row_count,
                MIN(season) AS first_season,
                MAX(season) AS latest_season,
                {week_expression} AS latest_week
            FROM {table_name}
        """).fetchone()
        registry = conn.execute("""
            SELECT updated_at
            FROM data_registry
            WHERE table_name = ?
        """, [table_name]).fetchone()

    count, first_season, latest_season, latest_week = result
    return {
        "row_count": count,
        "first_season": first_season,
        "latest_season": latest_season,
        "latest_week": latest_week,
        "retrieval_timestamp": str(registry[0]) if registry else None,
    }


def _classify_availability(
    source_metadata: dict[str, Any] | None,
    local_record_count: int | None,
) -> str:
    """Map freshness and recorded data presence to the five research labels."""

    if source_metadata:
        freshness = source_metadata.get("classification")
        if freshness == "current":
            return "CONFIRMED"
        if freshness in {"delayed", "stale"}:
            return "STALE"
        if freshness in {"unavailable", "unverified"}:
            return "STALE" if local_record_count else "MISSING"
    if local_record_count:
        return "CONFIRMED"
    return "MISSING"


def refresh_dataset_registry() -> list[dict[str, Any]]:
    """Persist catalog metadata combined with verified local coverage."""

    initialize_database()
    existing_freshness = {
        item["dataset_name"]: item
        for item in get_dataset_freshness()
    }
    records: list[dict[str, Any]] = []

    for definition in DATASET_DEFINITIONS:
        table_name = definition.get("table")
        local = (
            _local_dataset_details(table_name)
            if table_name
            else {}
        )
        freshness_name = definition.get("freshness_name")
        source = (
            existing_freshness.get(freshness_name)
            if freshness_name
            else None
        )
        seasons = (
            f"{local['first_season']}-{local['latest_season']}"
            if local.get("first_season") is not None
            else definition.get("available_seasons")
        )
        if definition["dataset_name"] == "participation_ngs":
            seasons = "2016-2022 (loader documented; retrieval not implied)"
        elif definition["dataset_name"] == "participation_ftn":
            seasons = "2023 onward (excluded by default)"
        elif definition["dataset_name"] == "snap_counts":
            seasons = "2012 onward (loader documented; retrieval not implied)"
        elif definition["dataset_name"].startswith("nextgen_stats_"):
            seasons = "2016 onward (loader documented; retrieval not implied)"
        elif definition["dataset_name"] == "play_by_play":
            seasons = (
                seasons
                or "1999 onward (loader documented; retrieval not implied)"
            )
        elif definition["dataset_name"] == "rosters":
            seasons = (
                seasons
                or "1920 onward (loader documented; retrieval not implied)"
            )

        if (
            table_name is None
            and source
            and source.get("latest_season") is not None
        ):
            marker = "; retrieved seasons:"
            if seasons and marker in seasons:
                description, observed_text = seasons.split(marker, 1)
                observed_seasons = {
                    int(value.strip())
                    for value in observed_text.split(",")
                    if value.strip().isdigit()
                }
            else:
                description = (seasons or "").replace(
                    " (loader documented; retrieval not implied)",
                    " (loader documented)",
                )
                observed_seasons = set()
            observed_seasons.add(int(source["latest_season"]))
            observed_text = ", ".join(
                str(value) for value in sorted(observed_seasons)
            )
            seasons = (
                f"{description}{marker} {observed_text}"
                if description
                else f"retrieved seasons: {observed_text}"
            )

        retrieval_timestamp = (
            source.get("retrieved_at")
            if source and source.get("retrieved_at")
            else local.get("retrieval_timestamp")
        )
        record_count = (
            local.get("row_count")
            if table_name
            else (source.get("row_count") if source else None)
        )
        latest_week = (
            source.get("latest_week")
            if source and source.get("latest_week") is not None
            else local.get("latest_week")
        )
        record = {
            "dataset_name": definition["dataset_name"],
            "original_provider": definition["original_provider"],
            "license": definition["license"],
            "attribution_requirements": definition["attribution_requirements"],
            "commercial_use_restrictions": definition["commercial_use_restrictions"],
            "available_seasons": seasons,
            "latest_available_week": latest_week,
            "retrieval_timestamp": retrieval_timestamp,
            "provider_updated_at": (
                source.get("provider_updated_at")
                if source
                else None
            ),
            "update_frequency": definition["update_frequency"],
            "workflow_status": (
                "Excluded by default policy"
                if definition["dataset_name"] in {
                    "participation_ftn",
                    "coverage_charting",
                }
                else (
                    local.get("workflow_status")
                    or (
                        source.get("workflow_status")
                        if source
                        else None
                    )
                    or "Not checked"
                )
            ),
            "missing_fields": definition["missing_fields"],
            "availability_classification": _classify_availability(
                source,
                record_count,
            ),
            "approved_fallback": definition["approved_fallback"],
            "blocked_components": definition["blocked_components"],
            "source_url": definition["source_url"],
            "license_review_status": definition["license_review_status"],
            "local_record_count": record_count,
        }
        records.append(record)

    save_dataset_availability(records)
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM dataset_availability
            ORDER BY dataset_name
        """).fetchall()
        columns = [
            item[0]
            for item in conn.execute(
                "DESCRIBE dataset_availability"
            ).fetchall()
        ]
    return [dict(zip(columns, row)) for row in rows]


def record_dataset_observation(
    dataset_name: str,
    *,
    retrieved_at: str,
    latest_season: int | None,
    latest_week: int | None,
    row_count: int,
    workflow_status: str = "Retrieved; provider workflow not checked",
) -> None:
    """Record an on-demand retrieval without claiming provider freshness."""

    registry = refresh_dataset_registry()
    record = next(
        (
            item
            for item in registry
            if item["dataset_name"] == dataset_name
        ),
        None,
    )
    if record is None:
        raise ValueError(f"Unknown dataset registry entry: {dataset_name}")

    if latest_season is not None:
        available_seasons = record.get("available_seasons") or ""
        marker = "; retrieved seasons:"
        if marker in available_seasons:
            description, observed_text = available_seasons.split(marker, 1)
            observed = {
                int(value.strip())
                for value in observed_text.split(",")
                if value.strip().isdigit()
            }
        elif available_seasons.isdigit():
            description = ""
            observed = {int(available_seasons)}
        else:
            description = available_seasons.replace(
                " (loader documented; retrieval not implied)",
                " (loader documented)",
            )
            observed = set()
        observed.add(latest_season)
        observed_list = ", ".join(
            str(value) for value in sorted(observed)
        )
        record["available_seasons"] = (
            f"{description}{marker} {observed_list}"
            if description
            else f"retrieved seasons: {observed_list}"
        )
    record["latest_available_week"] = latest_week
    record["retrieval_timestamp"] = retrieved_at
    record["local_record_count"] = row_count
    record["workflow_status"] = workflow_status
    record["availability_classification"] = "CONFIRMED"
    save_dataset_availability([record])


def dataset_registry_json() -> str:
    """Serialize the current dataset availability registry as JSON."""

    import json

    return json.dumps(refresh_dataset_registry(), indent=2, default=str)
