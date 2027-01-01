"""Traditional and advanced NBA game statistics."""

STATISTICAL_TABLES = {
    "nba_player_game_traditional",
    "nba_team_game_traditional",
    "nba_player_game_advanced",
    "nba_team_game_advanced",
}

COMMON_COLUMNS = """
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    game_id VARCHAR NOT NULL CHECK (starts_with(game_id, '00226')),
    team_id BIGINT NOT NULL,
    minutes DOUBLE CHECK (minutes >= 0),
"""

LINEAGE_COLUMNS = """
    source_sha256 VARCHAR NOT NULL,
    retrieved_at TIMESTAMPTZ NOT NULL,
    publication_time TIMESTAMPTZ,
    temporal_status VARCHAR NOT NULL DEFAULT 'UNVERIFIED',
"""

TRADITIONAL_COLUMNS = """
    points INTEGER CHECK (points >= 0),
    assists INTEGER CHECK (assists >= 0),
    rebounds INTEGER CHECK (rebounds >= 0),
    offensive_rebounds INTEGER CHECK (offensive_rebounds >= 0),
    defensive_rebounds INTEGER CHECK (defensive_rebounds >= 0),
    steals INTEGER CHECK (steals >= 0),
    blocks INTEGER CHECK (blocks >= 0),
    turnovers INTEGER CHECK (turnovers >= 0),
    personal_fouls INTEGER CHECK (personal_fouls >= 0),
    field_goals_made INTEGER CHECK (field_goals_made >= 0),
    field_goals_attempted INTEGER CHECK (field_goals_attempted >= 0),
    three_pointers_made INTEGER CHECK (three_pointers_made >= 0),
    three_pointers_attempted INTEGER CHECK (three_pointers_attempted >= 0),
    free_throws_made INTEGER CHECK (free_throws_made >= 0),
    free_throws_attempted INTEGER CHECK (free_throws_attempted >= 0),
    plus_minus DOUBLE,
"""

TRADITIONAL_CHECKS = """
    CHECK (field_goals_made <= field_goals_attempted),
    CHECK (three_pointers_made <= three_pointers_attempted),
    CHECK (free_throws_made <= free_throws_attempted),
    CHECK (three_pointers_made <= field_goals_made),
    CHECK (three_pointers_attempted <= field_goals_attempted),
"""

ADVANCED_COLUMNS = """
    offensive_rating DOUBLE,
    defensive_rating DOUBLE,
    net_rating DOUBLE,
    assist_percentage DOUBLE,
    assist_to_turnover DOUBLE,
    assist_ratio DOUBLE,
    offensive_rebound_percentage DOUBLE,
    defensive_rebound_percentage DOUBLE,
    rebound_percentage DOUBLE,
    turnover_ratio DOUBLE,
    effective_field_goal_percentage DOUBLE,
    true_shooting_percentage DOUBLE,
    usage_percentage DOUBLE,
    pace DOUBLE CHECK (pace >= 0),
    possessions DOUBLE CHECK (possessions >= 0),
    player_impact_estimate DOUBLE,
"""

STATISTICAL_SQL = f"""
CREATE TABLE IF NOT EXISTS nba_player_game_traditional (
    {COMMON_COLUMNS}
    player_id BIGINT NOT NULL,
    source_position VARCHAR,
    participation_status VARCHAR NOT NULL DEFAULT 'UNKNOWN',
    source_comment VARCHAR,
    {TRADITIONAL_COLUMNS}
    {LINEAGE_COLUMNS}
    {TRADITIONAL_CHECKS}
    PRIMARY KEY (season, game_id, player_id)
);

CREATE TABLE IF NOT EXISTS nba_team_game_traditional (
    {COMMON_COLUMNS}
    {TRADITIONAL_COLUMNS}
    {LINEAGE_COLUMNS}
    {TRADITIONAL_CHECKS}
    PRIMARY KEY (season, game_id, team_id)
);

CREATE TABLE IF NOT EXISTS nba_player_game_advanced (
    {COMMON_COLUMNS}
    player_id BIGINT NOT NULL,
    {ADVANCED_COLUMNS}
    {LINEAGE_COLUMNS}
    PRIMARY KEY (season, game_id, player_id)
);

CREATE TABLE IF NOT EXISTS nba_team_game_advanced (
    {COMMON_COLUMNS}
    {ADVANCED_COLUMNS}
    {LINEAGE_COLUMNS}
    PRIMARY KEY (season, game_id, team_id)
);
"""


def create_statistical_schema(connection):

    connection.execute("BEGIN TRANSACTION")

    try:
        connection.execute(STATISTICAL_SQL)
        connection.execute("COMMIT")

    except Exception:
        connection.execute("ROLLBACK")
        raise
