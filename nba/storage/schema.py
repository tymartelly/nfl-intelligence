"""NBA statistical database schema."""

SCHEMA_VERSION = "2"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS nba_teams (
    team_id BIGINT PRIMARY KEY,
    abbreviation VARCHAR NOT NULL UNIQUE,
    team_name VARCHAR NOT NULL,
    city VARCHAR,
    source VARCHAR NOT NULL,
    retrieved_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS nba_players (
    player_id BIGINT PRIMARY KEY,
    player_name VARCHAR NOT NULL,
    source VARCHAR NOT NULL,
    retrieved_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS nba_roster_snapshots (
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    player_id BIGINT NOT NULL,
    team_id BIGINT NOT NULL,
    source_position VARCHAR,
    source VARCHAR NOT NULL,
    retrieved_at TIMESTAMPTZ NOT NULL,
    source_sha256 VARCHAR NOT NULL,
    PRIMARY KEY (
        season,
        player_id,
        team_id,
        retrieved_at,
        source
    )
);

CREATE TABLE IF NOT EXISTS nba_player_team_history (
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    player_id BIGINT NOT NULL,
    team_id BIGINT NOT NULL,
    first_observed_game DATE NOT NULL,
    last_observed_game DATE NOT NULL,
    games_observed INTEGER NOT NULL CHECK (games_observed > 0),
    CHECK (last_observed_game >= first_observed_game),
    PRIMARY KEY (season, player_id, team_id)
);

CREATE TABLE IF NOT EXISTS nba_schedule (
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    game_id VARCHAR PRIMARY KEY,
    game_date DATE NOT NULL,
    scheduled_tipoff_utc TIMESTAMPTZ,
    home_team_id BIGINT NOT NULL,
    away_team_id BIGINT NOT NULL,
    game_status INTEGER,
    home_score INTEGER,
    away_score INTEGER,
    retrieved_at TIMESTAMPTZ NOT NULL,
    source_sha256 VARCHAR NOT NULL,
    CHECK (home_team_id != away_team_id),
    CHECK (starts_with(game_id, '00226'))
);

CREATE TABLE IF NOT EXISTS nba_source_lineage (
    dataset_name VARCHAR NOT NULL,
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    source VARCHAR NOT NULL,
    source_path VARCHAR NOT NULL,
    source_sha256 VARCHAR NOT NULL,
    retrieved_at TIMESTAMPTZ NOT NULL,
    publication_time TIMESTAMPTZ,
    row_count BIGINT CHECK (row_count >= 0),
    temporal_status VARCHAR NOT NULL
        DEFAULT 'UNVERIFIED',
    PRIMARY KEY (
        dataset_name,
        source_sha256,
        retrieved_at
    )
);
"""

FOUNDATION_TABLES = {
    "nba_teams",
    "nba_players",
    "nba_roster_snapshots",
    "nba_player_team_history",
    "nba_schedule",
    "nba_source_lineage",
}


def create_schema(connection):
    connection.execute("BEGIN TRANSACTION")

    try:
        connection.execute(SCHEMA_SQL)
        connection.execute("COMMIT")

    except Exception:
        connection.execute("ROLLBACK")
        raise
