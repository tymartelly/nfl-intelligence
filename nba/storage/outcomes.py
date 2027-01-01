"""NBA historical prediction outcomes."""

OUTCOME_SQL = """
CREATE OR REPLACE VIEW nba_player_game_outcomes AS

WITH eligible AS (
    SELECT *,
        (
            CAST(points >= 10 AS INTEGER)
            + CAST(rebounds >= 10 AS INTEGER)
            + CAST(assists >= 10 AS INTEGER)
            + CAST(steals >= 10 AS INTEGER)
            + CAST(blocks >= 10 AS INTEGER)
        ) AS double_digit_categories

    FROM nba_player_game_traditional

    WHERE participation_status = 'PLAYED'
      AND minutes > 0
)

SELECT
    season,
    game_id,
    team_id,
    player_id,
    minutes,

    points AS pts,
    assists AS ast,
    rebounds AS reb,

    points + rebounds + assists AS pra,

    three_pointers_made AS fg3m,
    steals AS stl,
    blocks AS blk,

    CASE
        WHEN double_digit_categories IS NULL THEN NULL
        WHEN double_digit_categories >= 2 THEN 1
        ELSE 0
    END AS dd,

    CASE
        WHEN double_digit_categories IS NULL THEN NULL
        WHEN double_digit_categories >= 3 THEN 1
        ELSE 0
    END AS td,

    source_sha256,
    retrieved_at,
    publication_time,
    temporal_status

FROM eligible;
"""


def create_outcome_view(connection):
    connection.execute(OUTCOME_SQL)
