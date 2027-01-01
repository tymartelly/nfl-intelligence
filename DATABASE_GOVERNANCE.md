# Database governance and historical data dictionary

## Scope and reproducibility

DuckDB is the local store for nflverse schedule, team, player, roster, and
team-identity tables. Source-owned schemas are retained as loaded through
`nflreadpy`; their columns can change with upstream releases. The descriptions
below document the local schema observed during this implementation and the
stable fields used by the application. Check the installed database with
`DESCRIBE <table>` before writing schema-dependent queries.

Play-by-play is loaded on demand, filtered in memory, and cached by Streamlit
for one hour. It is not copied into a second large DuckDB table. Snap counts
and eligible Next Gen Stats participation are also loaded on demand and cached;
the application stores their retrieval metadata, not duplicate source rows.

## Tables, keys, lineage, and update rules

| Table | Natural key used by validation and joins | Lineage and update rule |
|---|---|---|
| `teams` | `team_abbr` | Team identity and branding loaded from nflverse; replaced with the latest successful team synchronization. |
| `schedules` | `game_id` | NFL schedule and game records from nflverse; completed-game queries require both scores and regular-season type where applicable. |
| `team_stats` | (`game_id`, `team`) | Recorded nflverse team statistics; regular-season statistics are joined to schedules by game ID, season, week, and normalized team abbreviation. |
| `player_stats` | (`game_id`, `team`, `player_id`) | Recorded nflverse player statistics; joins use stable player IDs and normalized team abbreviations, never player names. |
| `rosters` | (`season`, `team`, `gsis_id`) where identifiers exist | nflverse roster source; local roster synchronization and the on-demand documented roster loader support stable PFR-to-GSIS mapping. |
| `data_registry` | `table_name` (primary key) | Local table name, row count, and last successful local database update timestamp. |
| `dataset_freshness` | `dataset_name` (primary key) | Last retrieval timestamp, provider update timestamp, workflow status, coverage, classification, and details. Updated when a freshness check or recorded data retrieval completes. |
| `dataset_availability` | `dataset_name` (primary key) | Provider, licensing/attribution, available seasons, latest week, retrieval metadata, missing fields, workflow and availability classification. Refreshed from the registry catalog and local coverage. |

The source-owned fact tables do not declare database primary-key constraints.
The natural keys above are checked by validation queries; duplicate findings
are surfaced rather than silently deduplicated. `save_table` uses transactional
replacement and updates `data_registry` only after a successful table write.
A failed synchronization must leave the prior valid table intact.

## Column groups, units, and null semantics

### `teams`

Identity and branding columns include `team_abbr`, `team_id`, `team_name`,
`team_nick`, conference/division, colors, logos, and wordmark. These are
descriptive labels and URLs, not game statistics. Missing branding is rendered
as unavailable; it does not affect a game-stat calculation.

### `schedules`

Stable fields include `game_id`, `season`, `game_type`, `week`, game date/time,
`home_team`, `away_team`, `home_score`, and `away_score`. The source also
provides identifiers and game context such as location, stadium, roof,
surface, weather, team rest, coaches, and officials. Quarter scoring is not
stored in this local schedule schema; it is derived from play-by-play score
changes and reconciled to the final score.

The provider schema also contains historical line/odds columns. They are
retained as source data only; this project does not build or use wagering,
market, or recommendation functionality. Scores are points, season/week are
integers, and identifiers/team codes are strings. Null score fields mean the
game is not recorded as completed; they are not zero-point scores.

### `team_stats`

Key columns are `season`, `week`, `season_type`, `game_id`, `team`, and
`opponent_team`. Remaining source columns are recorded passing, rushing,
receiving, defense, special-teams, penalty, fumble, and field-goal statistics.
Examples include attempts/completions, yards, touchdowns, interceptions,
EPA, defensive tackles/sacks, returns, field-goal and extra-point attempts,
and punts. Counts are integers and source-provided rates/expected-value fields
are floating point. Yardage is in yards; scores/touchdowns are counts. EPA
and percentage scaling follow the provider's source definition and are not
recast as official DVOA.

Source nulls remain null through calculation. A missing statistic is not
coerced to zero. A completed game is included only when schedule scores and
required game/team identifiers are present.

### `player_stats`

Key columns are `player_id`, `player_name`, `player_display_name`, `position`,
`position_group`, `season`, `week`, `season_type`, `game_id`, `team`, and
`opponent_team`. Source statistic groups cover passing, rushing, receiving,
defense, kicking, punting, kick/punt returns, fumbles, and source-provided
rates/expected-value fields. Fantasy-point columns are retained source fields
and are not used for player-prop recommendations.

Counts are recorded as integers, yardage as yards, and source rates/efficiency
fields as floating-point values. The application summarizes only fields
relevant to the selected position. A missing player-game record is not
inferred from a roster or converted into a zero-stat game. The season's
`games` count is explicitly labeled as games with statistic records.

### `rosters`

Roster columns include `season`, `team`, `position`, `full_name`, stable
provider IDs (`gsis_id`, `pfr_id`, and other IDs), roster status, jersey
number, height/weight, college, experience, draft fields, and headshot URL.
Height and weight retain nflverse-provided units; they are not transformed by
this application. Player joins use stable IDs. Ambiguous PFR-to-GSIS mappings
are excluded from snap-count joins; names are never used as a fallback key.

### Metadata tables

`data_registry` columns: `table_name VARCHAR`, `row_count BIGINT`,
`updated_at TIMESTAMP`.

`dataset_freshness` columns: `dataset_name VARCHAR`, `retrieved_at VARCHAR`,
`provider_updated_at VARCHAR`, `workflow_status VARCHAR`,
`latest_season INTEGER`, `latest_week INTEGER`, `row_count BIGINT`,
`classification VARCHAR`, `checked_at VARCHAR`, and `details VARCHAR`.
Timestamps are stored as source/local timestamp strings; missing timestamps
remain null.

`dataset_availability` columns: `dataset_name`, `original_provider`,
`license`, `attribution_requirements`, `commercial_use_restrictions`,
`available_seasons`, `latest_available_week`, `retrieval_timestamp`,
`provider_updated_at`, `update_frequency`, `workflow_status`, `missing_fields`,
`availability_classification`, `approved_fallback`, `blocked_components`,
`source_url`, `license_review_status`, `local_record_count`, and `updated_at`.
Text fields are `VARCHAR`, `latest_available_week` and `local_record_count`
are integer/bigint values, and `updated_at` is a local database timestamp.
`MISSING` means no verified value is available; an undocumented source fact is
not inferred.

## Transformations and snapshots

- Schedule and statistics joins require matching season/week and completed
  regular-season schedule records; team aliases are normalized through
  `team_aliases.py`.
- Historical EPA, success, explosive-play, and yards rates use the explicit
  definitions in the application and README. They are descriptive
  transformations, not official DVOA.
- Historical participation is loaded only for pre-2023 NGS seasons. FTN
  participation and charting are excluded by default.
- Database facts are maintained as the latest synchronized tables, not as
  immutable point-in-time snapshots. Validation reports are timestamped JSON
  artifacts, and the dataset registry retains current availability metadata.
  There is no per-row transformation-version column or automatic historical
  database snapshot retention policy.
- Reproducing a result requires the selected season/week, source retrieval
  timestamp, current provider data, and the code version. The UI and exports
  include season/coverage/source/retrieval metadata where those values are
  available; unknown timestamps are labeled `MISSING`.
