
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
