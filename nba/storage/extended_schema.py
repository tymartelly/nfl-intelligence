"""Extended NBA game statistics storage."""

from nba.storage.statistical_schema import (
    COMMON_COLUMNS,
    LINEAGE_COLUMNS,
)

TRACKING_FIELDS = """
    speed DOUBLE,
    distance DOUBLE,
    rebound_chances_offensive DOUBLE,
    rebound_chances_defensive DOUBLE,
    rebound_chances_total DOUBLE,
    touches DOUBLE,
    secondary_assists DOUBLE,
    free_throw_assists DOUBLE,
    passes DOUBLE,
    assists DOUBLE,
    contested_field_goals_made DOUBLE,
    contested_field_goals_attempted DOUBLE,
    contested_field_goal_percentage DOUBLE,
    uncontested_field_goals_made DOUBLE,
    uncontested_field_goals_attempted DOUBLE,
    uncontested_field_goal_percentage DOUBLE,
    field_goal_percentage DOUBLE,
    defended_at_rim_field_goals_made DOUBLE,
    defended_at_rim_field_goals_attempted DOUBLE,
    defended_at_rim_field_goal_percentage DOUBLE,
"""

HUSTLE_FIELDS = """
    points DOUBLE,
    contested_shots DOUBLE,
    contested_shots_2pt DOUBLE,
    contested_shots_3pt DOUBLE,
    deflections DOUBLE,
    charges_drawn DOUBLE,
    screen_assists DOUBLE,
    screen_assist_points DOUBLE,
    loose_balls_recovered_offensive DOUBLE,
    loose_balls_recovered_defensive DOUBLE,
    loose_balls_recovered_total DOUBLE,
    offensive_box_outs DOUBLE,
    defensive_box_outs DOUBLE,
    box_out_player_team_rebounds DOUBLE,
    box_out_player_rebounds DOUBLE,
    box_outs DOUBLE,
"""

SCORING_FIELDS = """
    percentage_field_goals_attempted_2pt DOUBLE,
    percentage_field_goals_attempted_3pt DOUBLE,
    percentage_points_2pt DOUBLE,
    percentage_points_midrange_2pt DOUBLE,
    percentage_points_3pt DOUBLE,
    percentage_points_fast_break DOUBLE,
    percentage_points_free_throw DOUBLE,
    percentage_points_off_turnovers DOUBLE,
    percentage_points_paint DOUBLE,
    percentage_assisted_2pt DOUBLE,
    percentage_unassisted_2pt DOUBLE,
    percentage_assisted_3pt DOUBLE,
    percentage_unassisted_3pt DOUBLE,
    percentage_assisted_fgm DOUBLE,
    percentage_unassisted_fgm DOUBLE,
"""

FOUR_FACTORS_FIELDS = """
    effective_field_goal_percentage DOUBLE,
    free_throw_attempt_rate DOUBLE,
    team_turnover_percentage DOUBLE,
    offensive_rebound_percentage DOUBLE,
    opp_effective_field_goal_percentage DOUBLE,
    opp_free_throw_attempt_rate DOUBLE,
    opp_team_turnover_percentage DOUBLE,
    opp_offensive_rebound_percentage DOUBLE,
"""

MISCELLANEOUS_FIELDS = """
    points_off_turnovers DOUBLE,
    points_second_chance DOUBLE,
    points_fast_break DOUBLE,
    points_paint DOUBLE,
    opp_points_off_turnovers DOUBLE,
    opp_points_second_chance DOUBLE,
    opp_points_fast_break DOUBLE,
    opp_points_paint DOUBLE,
    blocks DOUBLE,
    blocks_against DOUBLE,
    fouls_personal DOUBLE,
    fouls_drawn DOUBLE,
"""

MATCHUP_SQL = f"""
CREATE TABLE IF NOT EXISTS nba_player_game_matchups (
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    game_id VARCHAR NOT NULL CHECK (
        starts_with(game_id, '00226')
    ),
    source_team_id BIGINT NOT NULL,
    offensive_player_id BIGINT NOT NULL,
    defensive_player_id BIGINT NOT NULL,
    matchup_minutes DOUBLE,
    matchup_minutes_sort DOUBLE,
    partial_possessions DOUBLE,
    percentage_defender_total_time DOUBLE,
    percentage_offensive_total_time DOUBLE,
    percentage_total_time_both_on DOUBLE,
    switches_on DOUBLE,
    player_points DOUBLE,
    team_points DOUBLE,
    matchup_assists DOUBLE,
    matchup_potential_assists_raw DOUBLE,
    matchup_turnovers DOUBLE,
    matchup_blocks DOUBLE,
    matchup_field_goals_made DOUBLE,
    matchup_field_goals_attempted DOUBLE,
    matchup_field_goal_percentage DOUBLE,
    matchup_three_pointers_made DOUBLE,
    matchup_three_pointers_attempted DOUBLE,
    matchup_three_pointers_percentage DOUBLE,
    help_blocks DOUBLE,
    help_field_goals_made DOUBLE,
    help_field_goals_attempted DOUBLE,
    help_field_goal_percentage DOUBLE,
    matchup_free_throws_made DOUBLE,
    matchup_free_throws_attempted DOUBLE,
    shooting_fouls DOUBLE,
    {LINEAGE_COLUMNS}
    CHECK (
        offensive_player_id != defensive_player_id
    ),
    PRIMARY KEY (
        season,
        game_id,
        offensive_player_id,
        defensive_player_id
    )
);
"""

PLAY_BY_PLAY_SQL = f"""
CREATE TABLE IF NOT EXISTS nba_play_by_play (
    season VARCHAR NOT NULL CHECK (season = '2026-27'),
    game_id VARCHAR NOT NULL CHECK (
        starts_with(game_id, '00226')
    ),
    source_row_number BIGINT NOT NULL,
    action_id BIGINT,
    action_number BIGINT,
    period INTEGER,
    game_clock VARCHAR,
    team_id BIGINT,
    player_id BIGINT,
    player_name VARCHAR,
    player_name_initial VARCHAR,
    team_tricode VARCHAR,
    x_legacy DOUBLE,
    y_legacy DOUBLE,
    shot_distance DOUBLE,
    shot_result VARCHAR,
    is_field_goal BOOLEAN,
    score_home INTEGER,
    score_away INTEGER,
    points_total INTEGER,
    location VARCHAR,
    description VARCHAR,
    action_type VARCHAR,
    sub_type VARCHAR,
    video_available BOOLEAN,
    shot_value INTEGER,
    {LINEAGE_COLUMNS}
    PRIMARY KEY (
        season,
        game_id,
        source_sha256,
        source_row_number
    )
);
"""

DATASETS = {
    "tracking": TRACKING_FIELDS,
    "hustle": HUSTLE_FIELDS,
    "scoring": SCORING_FIELDS,
    "four_factors": FOUR_FACTORS_FIELDS,
    "miscellaneous": MISCELLANEOUS_FIELDS,
}

EXTENDED_TABLES = {
    "nba_player_game_matchups",
    "nba_play_by_play",
}

for dataset in DATASETS:

    EXTENDED_TABLES.add(
        f"nba_player_game_{dataset}"
    )

    EXTENDED_TABLES.add(
        f"nba_team_game_{dataset}"
    )


def create_extended_schema(connection):

    connection.execute("BEGIN TRANSACTION")

    try:

        for dataset, fields in DATASETS.items():

            connection.execute(f"""
                CREATE TABLE IF NOT EXISTS
                nba_player_game_{dataset} (
                    {COMMON_COLUMNS}
                    player_id BIGINT NOT NULL,
                    {fields}
                    {LINEAGE_COLUMNS}
                    PRIMARY KEY (
                        season, game_id, player_id
                    )
                );
            """)

            connection.execute(f"""
                CREATE TABLE IF NOT EXISTS
                nba_team_game_{dataset} (
                    {COMMON_COLUMNS}
                    {fields}
                    {LINEAGE_COLUMNS}
                    PRIMARY KEY (
                        season, game_id, team_id
                    )
                );
            """)

        connection.execute(MATCHUP_SQL)
        connection.execute(PLAY_BY_PLAY_SQL)

        connection.execute("COMMIT")

    except Exception:

        connection.execute("ROLLBACK")
        raise
