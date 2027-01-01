"""NBA injury and position storage."""

CONTEXT_TABLES = {
    "nba_injury_snapshots",
    "nba_player_positions",
}

CONTEXT_SQL = """
CREATE TABLE IF NOT EXISTS nba_injury_snapshots (
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    source VARCHAR NOT NULL,
    source_player_id VARCHAR NOT NULL,
    player_id BIGINT,
    player_name VARCHAR,
    source_team VARCHAR,
    source_status VARCHAR,
    normalized_status VARCHAR,
    status_quality VARCHAR,
    injury_description VARCHAR,
    retrieved_at TIMESTAMPTZ NOT NULL,
    publication_time TIMESTAMPTZ,
    source_sha256 VARCHAR NOT NULL,
    historical_training_eligible BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (
        season, source, source_player_id, retrieved_at
    )
);

CREATE TABLE IF NOT EXISTS nba_player_positions (
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    player_id BIGINT NOT NULL,
    source_position VARCHAR,
    inferred_position VARCHAR CHECK (
        inferred_position IN ('PG','SG','SF','PF','C')
    ),
    classification_method VARCHAR NOT NULL,
    confidence DOUBLE CHECK (
        confidence BETWEEN 0 AND 1
    ),
    evidence_cutoff TIMESTAMPTZ,
    retrieved_at TIMESTAMPTZ NOT NULL,
    source VARCHAR NOT NULL,
    source_sha256 VARCHAR NOT NULL,
    temporal_status VARCHAR NOT NULL DEFAULT 'UNVERIFIED',
    CHECK (
        inferred_position IS NULL
        OR evidence_cutoff IS NOT NULL
    ),
    PRIMARY KEY (
        season, player_id, source,
        classification_method, retrieved_at
    )
);
"""


def create_context_schema(connection):
    connection.execute("BEGIN TRANSACTION")

    try:
        connection.execute(CONTEXT_SQL)
        connection.execute("COMMIT")

    except Exception:
        connection.execute("ROLLBACK")
        raise
