# Architecture

## Entry point

`app.py` is the Streamlit entry point. It initializes DuckDB, keeps the
shared season and navigation state, and exposes five destinations:
Games, Statistics, Rosters, Research Lab, and Data Quality.

Games combines the weekly schedule with same-page game details. Statistics
groups team overview/offense/defense/advanced views, player research, and
game efficiency. The Research Lab uses synthetic inputs only.

## Data flow

- `database.py` owns DuckDB connections, schema initialization, registry
  updates, and transactional table replacements.
- `sync_*.py` modules retrieve nflverse data and write it through database
  helpers.
- `bootstrap.py` initializes an empty or incomplete database.
- `validate_data.py` performs integrity checks and writes JSON reports.
- `data_freshness.py` verifies source metadata and workflow status.
- `quality_dashboard.py` presents validation and freshness information.
- `dataset_registry.py` combines local data coverage with source, licensing,
  attribution, and availability metadata.

## Historical statistics

Historical team and player modules join statistics to completed schedule
rows. Team aliases are normalized by `team_aliases.py`. Missing source values
are not fabricated.

`historical_player_data.py` loads documented snap counts and pre-2023 NGS
participation on demand, joining players by stable identifiers.
`historical_game_center.py` provides completed-game PBP, derived quarter
scores, scoring-event details, and research exports.

## Efficiency

`efficiency_provider.py` retrieves cached play-by-play data and restricts it
to completed regular-season games. `efficiency_stats.py` calculates
descriptive yards, EPA, and success statistics. The shared season selector
defaults to 2026; a selected season is loaded directly without fallback.

## Simulation

`simulation/` contains fictional game-state, clock, drive, scoring, play,
statistics, validation, and export modules. `simulation_lab.py` presents
fictional football simulations and synthetic statistical experiments without
NFL schedules or real-game box scores.

## Synchronization and cache behavior

- Database writes use DuckDB transactions so failed replacements roll back.
- The play-by-play provider cache uses a one-hour TTL.
- Streamlit source data should be refreshed explicitly or after cache expiry.
- Provider timestamps represent verified upstream metadata or actual PBP
  retrieval, not dashboard view time.
