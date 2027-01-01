"""Explicit NBA research model feature registry."""

TARGETS = (
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td",
)

FEATURE_GROUPS = {

    "offensive_rating": (
        "prior_player_offensive_rating",
        "prior_team_offensive_rating",
    ),

    "defensive_rating": (
        "prior_player_defensive_rating",
        "prior_team_defensive_rating",
    ),

    "opponent_strength": (
        "prior_opponent_team_games",
        "opponent_defensive_rating",
        "opponent_offensive_rating",
        "opponent_points_allowed",
        "opponent_assists_allowed",
        "opponent_rebounds_allowed",
        "opponent_threes_allowed",
        "opponent_blocks_allowed",
        "opponent_steals_allowed",
        "opponent_total_turnovers",
    ),

    "usage": (
        "prior_usage_percentage",
        "prior_fga",
        "prior_three_attempts",
        "prior_fta",
    ),

    "minutes": (
        "projected_minutes_baseline",
        "season_minutes_mean",
        "season_minutes_std",
        "last_3_minutes_mean",
        "last_5_minutes_mean",
        "last_10_minutes_mean",
    ),

    "pace": (
        "prior_team_pace",
        "opponent_pace",
    ),

    "shooting_efficiency": (
        "prior_true_shooting_percentage",
        "prior_effective_fg_percentage",
    ),

    "rebounding_opportunities": (
        "prior_rebound_percentage",
        "prior_rebound_chances",
        "prior_offensive_rebound_chances",
        "prior_defensive_rebound_chances",
    ),

    "playmaking_opportunities": (
        "prior_assist_percentage",
        "prior_touches",
        "prior_passes",
        "prior_secondary_assists",
    ),

    "historical_matchups": (
        "prior_opponent_games",
        "prior_opponent_pts",
        "prior_opponent_ast",
        "prior_opponent_reb",
        "prior_opponent_pra",
        "matchup_prior_games",
        "matchup_prior_defenders",
        "matchup_prior_possessions",
        "matchup_points_per100",
        "matchup_assists_per100",
        "matchup_turnovers_per100",
        "matchup_blocks_per100",
        "matchup_fg_percentage",
        "matchup_three_percentage",
    ),

    "team_tendencies": (
        "prior_team_games",
        "prior_team_points",
        "prior_team_assists",
        "prior_team_fga",
        "prior_team_three_attempts",
    ),

    "season_performance": (
        "prior_player_games",
    ) + tuple(
        f"season_{target}_{stat}"
        for target in TARGETS
        for stat in ("mean", "std")
    ),

    "recent_performance": tuple(
        f"last_{window}_{target}_mean"
        for window in (3, 5, 10)
        for target in TARGETS
    ),

    "game_context": (
        "is_home",
        "days_since_last_player_game",
        "days_since_last_team_game",
        "days_since_last_opponent_game",
        "player_back_to_back",
        "team_back_to_back",
        "opponent_back_to_back",
        "team_rest_advantage",
        "player_games_last_7_days",
        "team_games_last_7_days",
        "opponent_games_last_7_days",
    ),

    "defense_vs_position": (
        "dvp_prior_player_games",
        "dvp_prior_games",
        "dvp_prior_minutes",
        "dvp_points_per36",
        "dvp_assists_per36",
        "dvp_rebounds_per36",
        "dvp_pra_per36",
        "dvp_threes_per36",
        "dvp_steals_per36",
        "dvp_blocks_per36",
    ),
}

SUPPLEMENTAL_FEATURES = (
    "prior_deflections",
    "prior_contested_shots",
)

RESEARCH_CANDIDATE_FEATURES = tuple(dict.fromkeys(
    feature
    for group in FEATURE_GROUPS.values()
    for feature in group
)) + SUPPLEMENTAL_FEATURES

QUARANTINED_FEATURES = (
    "validated_position",
    "estimated_position",
    "injury_availability_feature",
    "injury_status",
    "matchupPotentialAssists",
    "matchup_potential_assists_raw",
)

STRICT_APPROVED_FEATURES = ()

TRAINING_APPROVED = False
