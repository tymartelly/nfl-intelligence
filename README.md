
# NFL Intelligence

An independent NFL football analytics and statistical
research platform built with Python, Streamlit,
DuckDB, and nflverse.

## Current Version

V0.16.0

## Features

- Historical NFL data from 2016 onward
- Current-season statistics
- Team performance analytics
- Defensive rankings
- Player statistics and game logs
- NFL Game Center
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

Initialize the database:

    python sync_data.py
    python sync_statistics.py
    python sync_players.py

Run the website:

    python -m streamlit run app.py

## Testing

    python -m pytest tests -v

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
- The efficiency dashboard uses nflverse play-by-play pass and run
  plays from completed regular-season games. Yards per play excludes
  missing yard values. Success rate uses only success values of 0 or 1.
  EPA mean and sum are unadjusted recorded values and are not official
  DVOA.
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
