"""Historical player-game matchup identity spine."""

import pandas as pd

from central_feature_registry import (
    query,
    PLAYER_KEYS,
)

from team_identity import normalize_team

VERSION = "1.0.0"

KEYS = list(PLAYER_KEYS)

POSITIONS = ("QB", "RB", "WR", "TE")

PREGAME_CUTOFF_MINUTES = 60


def load_player_context(season=None):

    sql = """
        SELECT
            season,
            game_id,
            player_id,
            team_normalized,
            week,
            season_type,
            player_display_name,
            model_position,
            opponent_team,
            game_order_timestamp
        FROM player_feature_context
    """

    params = []

    if season is not None:

        sql += " WHERE season = ?"
        params.append(season)

    return query(sql, params)


def load_player_availability(season=None):

    sql = """
        SELECT
            season,
            game_id,
            player_id,
            team_normalized,
            pregame_feature_eligible
                AS source_pregame_eligible,
            model_training_eligible
                AS source_training_eligible,
            availability_status
                AS source_availability_status,
            availability_reason
                AS source_availability_reason
        FROM player_feature_availability
    """

    params = []

    if season is not None:

        sql += " WHERE season = ?"
        params.append(season)

    return query(sql, params)


def load_team_context(season=None):

    sql = """
        SELECT
            season,
            game_id,
            offense_team,
            opponent_team,
            offense_home,
            game_type,
            game_order_timestamp
        FROM environment_feature_context
    """

    params = []

    if season is not None:

        sql += " WHERE season = ?"
        params.append(season)

    return query(sql, params)


def load_defense_context(season=None):

    sql = """
        SELECT
            season,
            game_id,
            defense_team,
            opponent_team,
            game_type,
            game_order_timestamp
        FROM defense_feature_context
    """

    params = []

    if season is not None:

        sql += " WHERE season = ?"
        params.append(season)

    return query(sql, params)


def validate_keys(frame, keys, label):

    if frame[keys].isna().any().any():

        raise ValueError(
            f"Missing identifiers: {label}"
        )

    if frame.duplicated(keys).any():

        raise ValueError(
            f"Duplicate identifiers: {label}"
        )


def normalize_team_values(series):

    return series.map(
        lambda value: (
            normalize_team(value)
            if pd.notna(value)
            else pd.NA
        )
    )


def attach_cutoff(frame):

    frame = frame.copy()

    timestamps = pd.to_datetime(
        frame["game_order_timestamp"],
        errors="coerce",
    )

    # Existing schedule timestamps represent
    # Eastern local time, not UTC.

    if timestamps.dt.tz is None:

        timestamps = timestamps.dt.tz_localize(
            "America/New_York",
            ambiguous="NaT",
            nonexistent="NaT",
        )

    frame["reference_kickoff_utc"] = (
        timestamps.dt.tz_convert("UTC")
    )

    frame["reference_cutoff_utc"] = (
        frame["reference_kickoff_utc"]
        - pd.Timedelta(
            minutes=PREGAME_CUTOFF_MINUTES
        )
    )

    frame["reference_timestamp_available"] = (
        frame["reference_cutoff_utc"].notna()
    )

    # Derived schedule timestamps do not prove
    # historical point-in-time availability.

    frame["schedule_publication_verified"] = False

    return frame


def build_matchup_spine(season=None):

    players = load_player_context(season)

    availability = load_player_availability(
        season
    )

    teams = load_team_context(season)

    defense = load_defense_context(season)

    validate_keys(players, KEYS, "players")

    validate_keys(
        availability,
        KEYS,
        "availability",
    )

    players["team_normalized"] = (
        normalize_team_values(
            players["team_normalized"]
        )
    )

    players["opponent_team"] = (
        normalize_team_values(
            players["opponent_team"]
        )
    )

    availability["team_normalized"] = (
        normalize_team_values(
            availability["team_normalized"]
        )
    )

    teams["offense_team"] = (
        normalize_team_values(
            teams["offense_team"]
        )
    )

    teams["opponent_team"] = (
        normalize_team_values(
            teams["opponent_team"]
        )
    )

    defense["defense_team"] = (
        normalize_team_values(
            defense["defense_team"]
        )
    )

    defense["opponent_team"] = (
        normalize_team_values(
            defense["opponent_team"]
        )
    )

    validate_keys(players, KEYS, "normalized players")

    validate_keys(
        availability,
        KEYS,
        "normalized availability",
    )

    validate_keys(
        teams,
        ["season", "game_id", "offense_team"],
        "team context",
    )

    validate_keys(
        defense,
        ["season", "game_id", "defense_team"],
        "defense context",
    )

    teams = teams.rename(columns={
        "offense_team": "team_normalized",
        "opponent_team": "team_context_opponent",
        "game_type": "team_context_game_type",
        "game_order_timestamp":
            "team_context_timestamp",
    })

    defense = defense.rename(columns={
        "defense_team": "opponent_team",
        "opponent_team": "defense_context_opponent",
        "game_type": "defense_context_game_type",
        "game_order_timestamp":
            "defense_context_timestamp",
    })

    spine = players.merge(
        availability,
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator="availability_join",
    )

    spine = spine.merge(
        teams,
        on=[
            "season",
            "game_id",
            "team_normalized",
        ],
        how="left",
        validate="many_to_one",
        indicator="team_context_join",
    )

    spine = spine.merge(
        defense,
        on=[
            "season",
            "game_id",
            "opponent_team",
        ],
        how="left",
        validate="many_to_one",
        indicator="defense_context_join",
    )

    spine["availability_matched"] = (
        spine["availability_join"].eq("both")
    )

    spine["team_context_matched"] = (
        spine["team_context_join"].eq("both")
    )

    spine["defense_context_matched"] = (
        spine["defense_context_join"].eq("both")
    )

    spine["team_opponent_consistent"] = (
        spine["opponent_team"]
        .eq(spine["team_context_opponent"])
        .fillna(False)
    )

    spine["defense_opponent_consistent"] = (
        spine["team_normalized"]
        .eq(spine["defense_context_opponent"])
        .fillna(False)
    )

    spine["position_supported"] = (
        spine["model_position"].isin(POSITIONS)
    )

    reference_time = pd.to_datetime(
        spine["game_order_timestamp"],
        errors="coerce",
    )

    team_time = pd.to_datetime(
        spine["team_context_timestamp"],
        errors="coerce",
    )

    defense_time = pd.to_datetime(
        spine["defense_context_timestamp"],
        errors="coerce",
    )

    spine["game_timestamp_consistent"] = (
        reference_time.notna()
        & reference_time.eq(team_time)
        & reference_time.eq(defense_time)
    )

    spine = attach_cutoff(spine)

    spine["matchup_identity_valid"] = (
        spine["availability_matched"]
        & spine["team_context_matched"]
        & spine["defense_context_matched"]
        & spine["team_opponent_consistent"]
        & spine["defense_opponent_consistent"]
        & spine["position_supported"]
        & spine["game_timestamp_consistent"]
        & spine["reference_timestamp_available"]
        & spine["team_normalized"].ne(
            spine["opponent_team"]
        )
    ).fillna(False)

    spine["central_schema_version"] = VERSION

    spine["dataset_type"] = (
        "historical_player_game_research"
    )

    spine["historical_participant_selected"] = True

    spine["research_only"] = True

    spine["publication_time_verified"] = False

    spine["pregame_feature_eligible"] = False

    spine["model_training_eligible"] = False

    spine = spine.drop(columns=[
        "availability_join",
        "team_context_join",
        "defense_context_join",
    ])

    validate_keys(
        spine,
        KEYS,
        "central matchup spine",
    )

    if len(spine) != len(players):

        raise ValueError(
            "Player-game row count changed"
        )

    return spine.sort_values(
        [
            "game_order_timestamp",
            "game_id",
            "player_id",
        ]
    ).reset_index(drop=True)


def summarize_matchup_spine(spine):

    return {
        "records": len(spine),
        "unique_players":
            spine["player_id"].nunique(),
        "unique_games":
            spine["game_id"].nunique(),
        "valid_matchup_identities":
            int(spine["matchup_identity_valid"].sum()),
        "invalid_matchup_identities":
            int((~spine["matchup_identity_valid"]).sum()),
        "team_context_matches":
            int(spine["team_context_matched"].sum()),
        "defense_context_matches":
            int(spine["defense_context_matched"].sum()),
        "availability_matches":
            int(spine["availability_matched"].sum()),
        "pregame_eligible":
            int(spine["pregame_feature_eligible"].sum()),
        "training_eligible":
            int(spine["model_training_eligible"].sum()),
    }
