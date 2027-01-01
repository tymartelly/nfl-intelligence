
# NFL Intelligence

An independent NFL football analytics and statistical
research platform built with Python, Streamlit,
DuckDB, and nflverse.

## Current Version

V2.0.0

## Features

- Unified Games, Statistics, Rosters, Research Lab, and Data Quality navigation
- Historical NFL data from 2016 onward
- Current-season statistics
- Team performance analytics
- Defensive rankings
- Player statistics and game logs
- Same-page weekly games, completed-game details, box scores, scoring, and play-by-play
- Historical team efficiency and passing/rushing splits
- Position-specific player research, season summaries, and detailed game logs
- Historical game play-by-play, quarter scoring, and source-aware exports
- Dataset availability, licensing, freshness, and data-quality reporting
- Reproducible fictional-team and statistical experiments
- Interactive statistical charts
- Automated data synchronization
- Database integrity monitoring
- Data validation and quality reports
- Automated application testing

## Technology Stack

- Python
- Streamlit
- DuckDB
- nflverse
- nflreadpy
- Polars
- Pandas
- Plotly
- Pytest

## Local Installation

Install the required dependencies:

    python -m pip install -r requirements.txt

Bootstrap or synchronize the database:

    python sync_all.py

For a new database, `bootstrap.py` runs the existing synchronization,
cleanup, and validation modules.

    python bootstrap.py

Run the website:

    python -m streamlit run app.py

## Testing

    python -m pytest tests -v

Current full-suite result: 310 passed, 0 failed, 0 skipped.

## Navigation, scope and calibration

Pages: Games, Statistics (Teams, Players, Game Efficiency, Forecasts,
Research Tools), Rosters, Research Lab, Data Quality, Upcoming Game
Predictor, Player Prediction Dashboard, Individual Player Analysis.

The Player Prediction Dashboard covers all 25 position-targets (historical
research mode only; operational authorization is denied). Current-source
staging (`stage_current_sources.py`) and roster verification
(`verify_prospective_snapshots.py`) write evidence to `data/source_verification/`.
Prospective snapshots are unauthenticated candidates; outcomes are stored by
`OutcomeEvidenceStore` and scored by `prospective_evaluation.py`, which never
treats duplicates, fixtures or unverified provenance as independent evidence.
The 38-item status matrix is in `docs/OPERATIONAL_READINESS.md`.

Scope is defined in `SCOPE.md`. The original objective, estimating individual
player performance in upcoming games, is not yet met: historical research,
calibration and prospective evidence capture are supporting components. The
Player Prediction Dashboard shows historical research estimates only; they are not predictions and operational
use is not authorized. Calibration uses the 80th percentile of absolute 2023
residuals with integer-support bounds; all 50 model-season evaluations fall
in the 75-85% band, but the data is not independent of earlier examination.

Reproducible install: `pip install -r requirements.lock.txt`.
Start: `.venv\Scripts\python.exe -m streamlit run app.py`.
Tests: `.venv\Scripts\python.exe -m pytest -q`.

## Streamlit Cloud

- Set the entry point to `app.py`.
- Use Python 3.11 or newer.
- `app.py` installs the latest manually published data release before starting
  the existing website.
- To publish the latest local data, run
  `.venv\Scripts\python.exe -m public_data.publish`. The command exports only
  the 2026 NFL and 2026-27 NBA seasons, preserves existing prediction records,
  and stops if their saved snapshots are incomplete or do not match verified
  source revisions.
- To publish the recovered Week 17 NFL snapshot without rebuilding statistics
  or predictions, use the same command with `--frozen-week16`. It reuses the
  checksum-verified filtered databases, restores the original prediction
  timestamps, installs the matching verified NFL inputs, and labels NFL
  statistical coverage through Week 16.
- Keep `.streamlit/secrets.toml`, databases, logs, reports, and backups out
  of Git.
- Provide outbound access to GitHub Releases for deployment bootstrap.
- Do not treat the educational simulation or historical efficiency pages as
  forecasts, betting tools, or wagering recommendations.

## Synchronization and cache behavior

Database replacements are transactional. Source synchronization failures
preserve previously valid tables where the existing update helpers complete
rollback or replacement safely. The play-by-play cache expires after one hour. Source status and database
details are available from the Data Quality destination.

## Disclaimer

NFL Intelligence is an independent football
statistics and educational research project.
It is not affiliated with the National Football League.

## Historical metric definitions

- Team records use regular-season schedule rows with both scores
  recorded. Wins, losses, ties, points, and point differential are
  calculated from the schedule.
- Passing and rushing totals use regular-season team or player records
  associated with completed games. Completion percentage is completions
  divided by attempts. Yards per carry is rushing yards divided by
  carries.
- Player receiving totals use receptions, targets, receiving yards,
  and receiving touchdowns from regular-season player records.
- Defensive aggregations use regular-season defensive fields from
  team or player records and are not adjusted for opponent strength.
- The efficiency dashboard follows the shared season selection (default
  2026), uses that season's nflverse play-by-play, and keeps completed
  regular-season games. It excludes quarterback kneels and spikes. It
  never substitutes another season, preseason, or postseason data.
- Total plays counts eligible pass/run records, including plays whose
  recorded statistic values are missing. Passing and rushing plays count
  eligible records of the corresponding type.
- EPA per play is the mean of finite recorded EPA values; its denominator
  is the count of eligible plays with finite, non-missing EPA. It is not
  official DVOA.
- Success rate is the count of success values equal to 1 divided by the
  count of valid success values (0 or 1). Missing and other values are
  unavailable and excluded from this denominator.
- Explosive play rate counts pass plays gaining at least 20 yards and run
  plays gaining at least 10 yards. Its denominator is eligible plays with
  finite, non-missing yards gained.
- Yards per play is the mean of finite recorded yards gained, equivalent
  to total recorded yards divided by eligible plays with finite,
  non-missing yards gained. Passing and rushing yards are sums of recorded
  yards for eligible pass and run plays respectively; a split with no
  recorded yards is unavailable, not zero.
- Offense and defense each include one record for every eligible play,
  attributed to the offense and defending team. League reference rates
  are computed over all eligible plays, not as an unweighted mean of team
  rates. Team sample warnings appear below 150 offensive or defensive
  plays. The CSV exports include the season and latest included week.
- Historical franchise aliases such as SD, OAK, STL, LAR, and WSH are
  normalized to current abbreviations.
- Duplicate play IDs, missing play IDs, and plays with invalid team
  combinations are excluded or rejected. A source table may still
  contain missing or unavailable values; the application does not
  fabricate them.

## Educational simulation assumptions

- The football simulation uses fictional teams and synthetic players.
  It is independent of NFL matchups, betting markets, and forecasts.
- Each regulation quarter is 15 minutes. A tied fourth quarter starts
  one simplified 10-minute overtime period.
- Play generation is reproducible for a non-negative integer seed.
- Passing, rushing, turnovers, punts, field goals, touchdowns, extra
  points, safeties, and clock updates are synthetic educational
  abstractions, not calibrated NFL projections.
- Official passing attempts exclude sacks. Sacks count as dropbacks
  but not passing attempts and do not reduce quarterback gross passing
  yards. Sack yards lost are negative for player accounting and are
  reported as a positive lost-yards value. Net team passing yards equal
  gross passing yards minus sack yards lost; receiving yards remain
  the sum of yards on completed passes.
- The simulator does not model all real-game situations or official
  overtime rules, and it does not fabricate unavailable statistics.

## Historical research documentation

- [Historical research requirements audit](HISTORICAL_RESEARCH_AUDIT.md)
  records implemented, partial, missing-data, and out-of-scope requirements.
- [Database governance and data dictionary](DATABASE_GOVERNANCE.md)
  documents DuckDB lineage, natural keys, null semantics, and update rules.
- Snap-count source-specific redistribution terms and original-source
  participation rights are not verified; those datasets must not be
  redistributed externally based only on the nflverse repository license.
- FTN charting and post-2022 FTN participation are excluded by default.

## 2026 Matchup Breakdown

The Games page's **Matchup Breakdown** tab reuses the selected 2026 season,
week, and game. It is available for completed games only. Both offense/defense
views, all-32-team rate ranks, league references, and passing distributions use
completed 2026 regular-season games strictly before the selected game's week.
The selected game and later weeks are excluded. There is no include-selected-
game view.

### Sources and availability

- Play-by-play is loaded through the existing cached
  `nflreadpy.load_pbp(seasons=[2026])` path and validated against completed
  regular-season game IDs in DuckDB. Processed week windows and comparison
  tables are cached; the raw 2026 play-by-play source is loaded once per cache
  refresh and reused when changing games in the same week.
- `nflreadpy.load_pbp` does not expose a column-projection option, so its
  upstream Parquet read remains wide. The matchup pipeline narrows columns
  before analysis and pandas conversion, avoiding the previous downstream
  wide-frame allocation.
- Team/player game records and the schedule are sourced from the local DuckDB
  tables synchronized from nflverse. The UI displays the actual play-by-play
  retrieval timestamp from the existing freshness registry.
- Quarterback depth comes from `nflreadpy.load_depth_charts(seasons=[2026])`;
  the most recent 2026 chart timestamp before kickoff is used. A QB reported
  Out for the selected week is skipped in favor of the next available chart
  rank.
- Injury designations come from
  `nflreadpy.load_injuries(seasons=[2026])`, filtered to the selected 2026
  regular-season week. The UI shows the actual retrieval timestamp; the
  provider does not return a separate publication timestamp.
- The source loaders are cached for one hour and local query results for
  fifteen minutes, keyed to the database path and synchronization timestamps.
  nflverse attribution is shown in the UI and source metadata is included in
  exports. Dataset-specific redistribution terms for depth charts and injury
  reports are unverified, so injury player rows are not included in downloads.

## Research Tools (Statistics → Research Tools)

Read-only descriptive metrics from the local `prediction_pbp_archive`
(`research_pbp.py`, `research_metrics.py`, `research_tools_dashboard.py`).
All metrics use the shared garbage-time filter (Q3–Q4 with wp < 0.10 or > 0.90
excluded; overtime included; null wp kept and counted) and never use Vegas
fields. They do not feed the frozen Elo model. Rank 1 = best.

- Success rate, CPOE and aDOT (team and QB; QBs need 100 dropbacks).
- WEPA-style: weights in `config/wepa_style_weights.json`; not the published WEPA.
- Defense vs position: opponent-adjusted, shrunk by n/(n+k); preliminary
  because position labels are not point-in-time.
- Pressure proxy: sack rate, QB-hit rate and a combined (sack or hit) rate;
  QB-hit and PROE need the supplemental archive below, otherwise they show N/A.
- Matchup sheet (two teams, offense vs defense, 32-team ranks, target zones)
  and hit-rate sheet (user-typed line; no betting data is fetched).
- Supplemental columns (down, ydstogo, yardline_100, goal_to_go, qb_hit,
  shotgun, no_huddle, xpass, pass_oe) are archived separately, one season per
  command, in `prediction_pbp_supplement` so the frozen forecast archive and
  data versions are untouched:
  `python -m pbp_supplement_archive --season 2016` (repeat per season; it
  refuses to run at or above 60% system memory use and skips seasons already
  archived without any request).
- The separately approved re-archive uses
  `config/pbp_supplement_rearchive.json`: a 95% RAM ceiling (pause above it),
  a 97% hard stop (roll back the incomplete season), one DuckDB thread,
  64 MiB DuckDB memory, and 2,048 rows per checkpointed chunk. Run
  `python -m pbp_supplement_rearchive --season 2016`, one season at a time.
  Staged files are retained; completed chunks resume after a pause. Reported
  peak RAM is the highest sampled value, not a continuous system-wide peak.
  These settings do not change the normal 60% guard.
- **Upcoming Game Predictor:** the local-only page displays the next eligible
  schedule week and a manual contract EV/Kelly calculator. Candidate and Elo
  comparison outputs remain unavailable: the archived historical game-ending
  records do not establish completion times for a cutoff-safe backtest. The
  calculator uses only user-entered probabilities, prices and fees; its theme
  cap does not track positions. No forecasts are generated by the page.
- DVOA and PFF grades are not built (proprietary / subscription).

## Offline prediction research pipeline

The pipeline is separate from the Streamlit app, Games page, Simulation Lab,
and wagering functionality. It is local-only, leakage-aware research. Pregame
forecasts are available only through the explicit manual Elo command below;
there is no automatic or website forecast publishing.

### Game and feature schema

`prediction_feature_snapshots` stores one row per game and source snapshot:

- Game identity: `game_id`, `season`, `week`, `home_team`, `away_team`.
- Schedule timing: `kickoff_utc` and `feature_cutoff_utc` (exactly kickoff
  minus 60 minutes).
- Schema/provenance: `feature_schema_version`, `pbp_filter_version`,
  `features`, `availability`, `feature_available_at`, `support`, source hashes,
  and PBP play-filter diagnostics.
- Target: `target_home_win`, null for incomplete games and ties.

Features are home-minus-away differences except `home_field` (1 at the
designated home venue, 0 at a neutral site). Missing inputs remain null.
Available team inputs are opponent-adjusted EPA/play and success rate on
offense and defense, turnovers per prior game, rest days, home field, and a
custom EPA rating. The rating is explicitly not DVOA. Expected-starter QB/player
production, QB changes, injuries, positional defense, and head-to-head are
separate groups and are not silently replaced with volume-based guesses.

The kickoff parser treats nflverse `gametime` as Eastern and applies
`America/New_York`. The existing franchise-code normalizer is reused.

### Snapshot and market schemas

- `prediction_snapshot_manifest` records ISO week, capture time, content hash,
  source timestamps, row counts, and schema version.
- `prediction_snapshot_records` copies local 2025-2026 schedule, team, player,
  roster, and available PBP archive-manifest rows in bounded batches. Raw PBP is
  retained in the append-only, source-hash-versioned
  `prediction_pbp_archive`; weekly snapshots reference each source hash rather
  than duplicating the play rows.
- `prediction_market_snapshots` is restricted to `forecast_cutoff` quotes.
  Kalshi uses verified ticker/series mappings; FanDuel Predicts remains manual
  entry only. Closing quotes are grading-only and belong in
  `prediction_forecast_grades`, never in a feature or cutoff-market snapshot.
- Forecast and grade tables include immutable source, fee-configuration, and
  closing-quote provenance. Manual Elo forecasts append records with an issue
  time, model version, data version, source snapshot, and preliminary status.
  No forecast is generated by synchronization or application startup.

`sync_all.py` and bootstrap capture local weekly snapshots after successful
synchronization; snapshot capture makes no network requests. PBP archive
versions are append-only and carry SHA-256, retrieval time, source version, and
schema metadata.

### Backtest policy

The backtest uses completed regular-season games only and excludes ties.
Features for a target week use completed games from strictly earlier weeks; all
games in a target week are predicted before any same-week Elo updates. The
development folds are expanding-season folds. The latest season (2025) is held
out for one final evaluation after development-only parameter and feature-group
selection. A final-season result is marked preliminary because the downloaded
historical source files are current vintages, not point-in-time copies from
each historical 60-minute cutoff.

Logistic regularization uses `C` in `{0.1, 1, 10}`. Team-effect tuning
evaluates the full 100-setting grid: separate offense/defense half-lives from
`{3, 6, 9, 12, none}` weeks and shrinkage `K` from `{3, 5, 8, 12}` team-games.
Model configurations use a one-standard-error rule favoring no decay, shared
decay settings, stronger shrinkage, and stronger logistic regularization.
Features are retained only when adding their group improves development
out-of-sample log loss. Nonzero prior-season team-rating carryover is not
enabled without a confirmed grid.

The Elo baseline is tuned on development seasons only; same-week outcomes are
applied after all that week's predictions. Its candidate grid is K
`{16, 24, 32, 40}`, home advantage `{0, 40, 60, 80}` rating points, and
seasonal reversion `{0.25, 0.5}`. The final report includes Brier score, log
loss, five fixed-width calibration bins (sparse adjacent bins merge to a
minimum of 20 games), and a development-only calibration-error upper bound.
That bound uses 1,000 deterministic bootstrap draws, season-week blocks when
estimated within-week residual correlation is positive, and a 0.03 floor.

No schedule moneylines, spreads, totals, or closing quotes enter feature
construction or model selection. No market snapshots currently exist, so
market Brier skill, CLV, and fee-adjusted edge are N/A. No-vig probabilities
are normalized from the two team-contract midpoints. If fee data is
unverified, only gross edge is available; no fee-adjusted decision is shown.
Closing quotes are reserved for later grading. Kelly sizing is omitted.

### Manual frozen-Elo forecasts

The opt-in command reads the local DuckDB only and does not download data:

    python -m prediction_forecast --generate

It selects the earliest upcoming 2026 regular-season week and prints the game,
Eastern kickoff, and home-win probability. Forecasts are issued only at least
60 minutes before kickoff. The frozen Elo configuration is K=24, home
advantage=0, season reversion=0.5, base rating=1500, and scale=400, selected
from the development-only Elo tuning. Ratings start in 2016 and update from
completed regular-season schedule outcomes through weeks before the target
week. Eligible future games in the target week use the same pre-week ratings;
no same-week result is applied.

The Elo calculation uses schedule results, not PBP statistics. The data
version nevertheless records the weekly source snapshot, the exact schedule
history hash, and the latest archived PBP hash for each season. Each forecast
is appended to `prediction_forecast_log` with its issue time, frozen model
version and parameters, data version, and snapshot ID. The generic forecast
writer remains disabled; only the explicit CLI opts into local forecast
storage.

CSV output is not created unless an explicit new path is supplied:

    python -m prediction_forecast --generate --save-csv data/forecasts/week.csv

Existing files are never overwritten. Forecasts are marked
`preliminary_source_vintage_unverified`: historical source vintages were not
retrieved point-in-time, so the results must not be treated as validated
forecasts. The command does not use markets, publish results, or connect to
the website.

Logging is idempotent: a game already logged for the same model version and
the same data version or snapshot ID is skipped, so repeated runs add no rows.
`--dry-run` prints the table and writes nothing (not even a snapshot). For
scheduled local runs, `python run_forecasts.py` (optionally `--dry-run`)
appends the run time, latest completed week used, games forecast, and any
warnings to `logs\forecast_runs.log`, and exits non-zero on failure. It uses
only the local database; completed results are refreshed only by the separate
data sync.

The app's **Statistics → Forecasts** section reads the local forecast log and
grade table only. It displays the latest issued week, completed graded
forecasts, and a separate fixed 2025 holdout-score tab. It never runs the
forecast command or contacts a network service; an empty log includes the
manual generation command.

### Data and metric availability

The local DuckDB archive contains nflverse PBP for 2016-2026: 520,325 raw rows
across 11 season-version hashes. Raw archive rows are unfiltered. Feature
construction uses only the latest source hash per season, regular-season PBP
joined to completed regular-season schedules, valid pass/run plays, and
non-null team/game identifiers. It excludes kneels, spikes, two-point attempts,
deleted/no-play records, and Q3-Q4 plays whose pre-play non-Vegas `wp` is below
0.10 or above 0.90. Plays with null `wp` are retained and counted; overtime is
not removed. A valid play marked with a penalty is retained. The same filter
version is persisted with feature snapshots and used for training and scoring.

EPA effects use team-game EPA means weighted by valid EPA plays and
`2^(-weeks_ago / half_life)`. The additive model includes league prior, offense
effect, defense-allowed effect, and home context; team effects are ridge
penalized. Success effects use valid `success` values (0/1) in a binomial
logistic model with the same play-count and separate offensive/defensive
recency weighting. The league prior is play-weighted data from earlier seasons
only; 2016 has no prior-season rate baseline. Ridge strength is converted from
team-games to play units as `K * recency-weighted mean valid plays per
team-game`; team effects, but not the intercept or home-context term, are
penalized. The custom net EPA rating is offensive EPA effect minus defensive
EPA allowed effect; it is not official DVOA.

Turnovers/game counts interceptions plus lost fumbles on eligible filtered
plays, divided by prior completed team-games. Rest days and home/neutral status
come from the local schedule. Starter-specific features are unavailable
without archived as-of depth charts and expected-starter identifiers.
Historical player-position features require their confirmed shrinkage grid and
verified source-vintage inputs; that grid was not available in the resumed
context, so positional and head-to-head groups are excluded. Injury/inactive
snapshots, verified historical market quotes, and fee schedules are also
unavailable. The report must not describe any of these inputs as zero.

Run the local walk-forward evaluation with:

    python -m prediction_backtest

The command prints an aggregate report and does not save forecasts or modify
the Streamlit app.

### Statistical definitions and denominators

- **Total, passing, and rushing plays:** eligible pass/run play records after
  2026, regular-season, completed-game, team-identifier, kneel, and spike
  filtering. A play recorded as `play_type=pass` remains a passing play when it
  is a sack.
- **EPA/play:** sum of finite play EPA divided by the number of plays with
  finite EPA.
- **Success rate:** successful plays (`success=1`) divided by plays with
  `success` equal to 0 or 1.
- **Explosive play rate:** pass plays gaining at least 20 yards or run plays
  gaining at least 10 yards, divided by plays with finite `yards_gained`.
- **Yards/play:** sum of finite `yards_gained` divided by plays with finite
  `yards_gained`. Pass-play yard totals include recorded sack yardage; rushing
  yard totals sum recorded run-play yards.
- **Sample warning:** selected offense or defense is flagged below 150
  eligible plays. A rate rank is produced only when the metric is present for
  all 32 teams and every team has at least 150 applicable valid observations.
  Offensive rates rank higher values as better; defensive allowed rates rank
  lower values as better. Volume totals are not ranked.
- **Passing distribution:** candidate records are pass attempts. Records with
  `sack=1` are explicitly excluded. Remaining attempts are chartable only when
  `air_yards` is finite and `pass_location` is left, middle, or right. Depth is
  short `[0, 10)`, intermediate `[10, 20)`, deep `>=20`, and behind the line
  `<0` (one bucket with no direction split). Shares use all chartable attempts,
  including behind-the-line attempts, as the denominator. The omitted count
  and share use all non-sack attempts as their denominator. The UI warns when
  more than 5% are omitted and shows N/A for any cell with fewer than 10
  attempts. JSON preserves raw counts and unrounded share fractions (0–1).
- Missing source values remain `null` in JSON and N/A in the UI; they are not
  replaced with zero.

Pressure and coverage classifications are unavailable from approved verified
fields. Sacks and QB hits are not pressure proxies. `run_gap` identifies a run
lane/location and does not establish a gap-versus-zone blocking scheme. FTN
charting classifications remain excluded. Player target grades, projected
lines, and other predictive estimates are not part of this descriptive
interface.

### JSON export schema

The downloadable JSON uses schema version `matchup-efficiency-v1` and contains:

- `game`: selected completed 2026 game identity and matchup metadata.
- `scope`: 2026 regular-season window, selected week, latest included week,
  completed game count, and `selected_game_included: false`.
- `source`: provider and actual retrieval timestamp.
- `comparisons`: away offense/home defense and home offense/away defense;
  metric records contain `value`, `unit`, `numerator`, `denominator`,
  `sample_size`, `rank`, `available`, and `definition`.
- `league_averages`: pooled overall, passing, and rushing references from the
  same pre-game window.
- `passing_distributions`: offense and opponent-distribution-allowed buckets;
  each bucket stores attempts and its unrounded share, plus omitted attempts,
  omitted share, and sacks excluded.
- `advanced_availability` and `definitions`.

Unavailable numeric values serialize as `null`. Passing shares are fractions
from 0 to 1; the UI formats them as percentages and suppresses percentages
below the 10-attempt cell threshold.

### Manual verification

Open Games, keep Season at 2026, select a completed game and open
**Matchup Breakdown**. Confirm that the default comparison excludes the
selected game and later weeks, and that ranks use the same window across all
32 teams. Switch between both comparison views and verify offense/defense
labels, values, denominators, and league references. Check the passing grid,
sack exclusion note, omitted count/share warning, and N/A behavior for cells
below 10 attempts. Change the selected game and confirm its header, cutoff,
comparison values, and distributions update. Inspect the charting-availability
table and retrieve the CSV, JSON, PNG, and PDF exports; verify JSON share
fractions remain unrounded and no player estimates or grades are included.
