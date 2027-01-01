"""Shared rolling player features for chronological research."""

import pandas as pd

ROLLING_WINDOWS = (3, 5, 8)

FEATURE_MAP = {
    "last_3_attempts_mean": "attempts",
    "last_3_completions_mean": "completions",
    "last_3_passing_yards_mean": "passing_yards",
    "last_3_carries_mean": "carries",
    "last_3_rushing_yards_mean": "rushing_yards",
    "last_3_targets_mean": "targets",
    "last_3_receptions_mean": "receptions",
    "last_3_receiving_yards_mean": "receiving_yards",
}


def get_rolling_metrics():
    return ['attempts', 'average_depth_of_target', 'calculated_air_yards_share', 'calculated_target_share', 'calculated_wopr', 'carries', 'carry_share', 'catch_rate', 'completion_pct', 'completions', 'filtered_goal_to_go_play_carries', 'filtered_goal_to_go_play_targets', 'filtered_inside_10_carries', 'filtered_inside_10_targets', 'filtered_inside_5_carries', 'filtered_inside_5_carries_share', 'filtered_inside_5_targets', 'filtered_inside_5_targets_share', 'filtered_non_scramble_carries', 'filtered_qb_dropbacks', 'filtered_qb_scrambles', 'filtered_red_zone_carries', 'filtered_red_zone_carries_share', 'filtered_red_zone_pass_attempts', 'filtered_red_zone_receptions', 'filtered_red_zone_targets', 'filtered_red_zone_targets_share', 'filtered_third_down_carries', 'filtered_third_down_targets', 'opportunity_share', 'pass_attempt_share', 'passing_cpoe', 'passing_epa', 'passing_interceptions', 'passing_opportunity_share', 'passing_td_rate', 'passing_tds', 'passing_yards', 'passing_yards_per_attempt', 'receiving_air_yards', 'receiving_epa', 'receiving_td_rate', 'receiving_tds', 'receiving_yards', 'receiving_yards_after_catch', 'receptions', 'rushing_epa', 'rushing_first_downs', 'rushing_td_rate', 'rushing_tds', 'rushing_yards', 'sacks_suffered', 'scrimmage_tds', 'scrimmage_yards', 'targets', 'team_carries', 'team_pass_attempts', 'team_pass_volume_rate', 'team_rush_volume_rate', 'team_statistical_play_volume', 'team_targets', 'total_opportunities', 'total_touches', 'touch_share', 'yac_per_reception', 'yards_per_carry', 'yards_per_reception', 'yards_per_target', 'yards_per_touch']



def calculate_rolling_features(records):
    """Compatibility interface for historical rolling features.

    The target game is excluded by computing each metric from prior
    player-game observations only. This function intentionally leaves
    missing observations empty for a player's first game.
    """
    frame = records.copy()

    required = ["season", "game_id", "player_id"]
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if frame[required].isna().any().any():
        raise ValueError("Missing record identifiers")

    if frame.duplicated(required).any():
        raise ValueError("Duplicate player-game records")

    missing_metrics = [
        metric for metric in get_rolling_metrics()
        if metric not in frame.columns
    ]
    if missing_metrics:
        raise ValueError(
            f"Missing rolling source metrics: {missing_metrics}"
        )

    if "reference_kickoff_utc" in frame.columns:
        timestamp = pd.to_datetime(
            frame["reference_kickoff_utc"],
            utc=True,
            errors="raise",
        )
    elif "game_order_timestamp" in frame.columns:
        timestamp = pd.to_datetime(
            frame["game_order_timestamp"],
            utc=True,
            errors="raise",
        )
    elif "gameday" in frame.columns:
        gametime = (
            frame["gametime"]
            if "gametime" in frame.columns
            else "12:00"
        )
        timestamp = pd.to_datetime(
            frame["gameday"].astype(str)
            + " "
            + gametime.astype(str),
            utc=True,
            errors="raise",
        )
    else:
        raise ValueError(
            "Missing game ordering timestamp: "
            "reference_kickoff_utc, game_order_timestamp, or gameday"
        )

    frame["reference_kickoff_utc"] = timestamp
    frame = frame.sort_values([
        "player_id",
        "season",
        "reference_kickoff_utc",
        "game_id",
    ]).reset_index(drop=True)

    groups = ["player_id", "season"]
    for window in ROLLING_WINDOWS:
        for metric in get_rolling_metrics():
            feature = f"last_{window}_{metric}_mean"
            frame[feature] = (
                frame.groupby(groups, sort=False)[metric]
                .transform(
                    lambda values, window=window: values.shift(1)
                    .rolling(window, min_periods=1)
                    .mean()
                )
            )

    for feature, metric in FEATURE_MAP.items():
        frame[feature] = frame[
            f"last_3_{metric}_mean"
        ]


    # Count only observations preceding the reference game.
    groups = ["player_id", "season"]

    frame["prior_games_recorded"] = (
        frame.groupby(groups, sort=False).cumcount()
    )

    count_metrics = [
        "attempts",
        "completions",
        "passing_yards",
        "carries",
        "rushing_yards",
        "targets",
        "receptions",
        "receiving_yards",
    ]

    for window in ROLLING_WINDOWS:

        frame[f"last_{window}_games_available"] = (
            frame["prior_games_recorded"].clip(upper=window)
        )

        for metric in count_metrics:

            frame[f"last_{window}_{metric}_sample_count"] = (
                frame.groupby(groups, sort=False)[metric]
                .transform(
                    lambda values, window=window:
                    values.shift(1)
                    .rolling(window, min_periods=1)
                    .count()
                )
                .fillna(0)
                .astype("int64")
            )


    # Complete rolling coverage using module-level pandas.
    frame = frame.copy()

    grouped = frame.groupby(
        ["player_id", "season"],
        sort=False
    )

    coverage_columns = {}
    prior_games = grouped.cumcount()

    coverage_columns["prior_games_recorded"] = prior_games

    for window in (3, 5, 8):

        coverage_columns[
            f"last_{window}_games_available"
        ] = prior_games.clip(upper=window)

        for metric in get_rolling_metrics():

            if metric not in frame.columns:
                raise ValueError(
                    f"Missing source metric: {metric}"
                )

            name = f"last_{window}_{metric}_sample_count"

            coverage_columns[name] = grouped[metric].transform(
                lambda values: values.shift(1).rolling(
                    window,
                    min_periods=1
                ).count().fillna(0)
            )

    coverage = pd.DataFrame(
        coverage_columns,
        index=frame.index
    )

    frame = pd.concat(
        [
            frame.drop(
                columns=list(coverage_columns),
                errors="ignore"
            ),
            coverage
        ],
        axis=1
    ).copy()

    return frame


def build_player_rolling_features(
    start_season=2026,
    end_season=2026,
    database_path=None,
):
    """Build integrated current-season rolling features."""
    import duckdb
    from pathlib import Path
    from database import CURRENT_DB_PATH
    from player_feature_base import build_player_feature_base
    from player_opportunity import build_player_opportunity

    if int(start_season) != 2026 or int(end_season) != 2026:
        raise ValueError("Only the 2026 season is permitted.")

    database_path = Path(
        database_path or CURRENT_DB_PATH
    ).resolve()

    if database_path != Path(CURRENT_DB_PATH).resolve():
        raise ValueError("Expected mutable current database.")

    base_globals = build_player_feature_base.__globals__

    original = base_globals["build_player_opportunity"]

    def current_opportunity(*args, **kwargs):
        kwargs["database_path"] = database_path
        return build_player_opportunity(*args, **kwargs)

    try:
        base_globals["build_player_opportunity"] = current_opportunity

        records, diagnostics = build_player_feature_base(
            start_season=2026,
            end_season=2026
        )

    finally:
        base_globals["build_player_opportunity"] = original

    with duckdb.connect(
        str(database_path),
        read_only=True
    ) as conn:

        schedule = conn.execute("""
            SELECT season, game_id, week,
                   gameday, gametime
            FROM schedules
            WHERE season = 2026
              AND game_type = 'REG'
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
        """).df()

    records = records.drop(
        columns=[
            "week", "gameday", "gametime",
            "game_order_timestamp"
        ],
        errors="ignore"
    ).merge(
        schedule,
        on=["season", "game_id"],
        how="inner",
        validate="many_to_one"
    )

    local_time = pd.to_datetime(
        records["gameday"].astype(str)
        + " "
        + records["gametime"].astype(str),
        errors="raise"
    )

    records["game_order_timestamp"] = (
        local_time.dt.tz_localize(
            "America/New_York",
            ambiguous="raise",
            nonexistent="raise"
        ).dt.tz_convert("UTC")
    )

    assert not records.empty
    assert records["season"].eq(2026).all()

    missing = set(get_rolling_metrics()) - set(records.columns)

    if missing:
        raise ValueError(
            f"Missing integrated metrics: {sorted(missing)}"
        )

    records = calculate_rolling_features(records)

    diagnostics.update({
        "source_player_game_records": len(records),
        "rolling_feature_records": len(records),
        "feature_rows": len(records),
        "start_season": 2026,
        "end_season": 2026,
        "latest_week": int(records["week"].max()),
    })

    return records, diagnostics



def build_rolling_features(records):
    frame = records.copy()

    keys = ["season", "game_id", "player_id"]

    required = [
        *keys,
        "reference_kickoff_utc",
        *FEATURE_MAP.values(),
    ]

    missing = set(required) - set(frame.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if frame[keys].isna().any().any():
        raise ValueError("Missing record identifiers")

    if frame.duplicated(keys).any():
        raise ValueError("Duplicate player-game records")

    frame["reference_kickoff_utc"] = pd.to_datetime(
        frame["reference_kickoff_utc"],
        utc=True,
        errors="raise",
    )

    if frame["reference_kickoff_utc"].isna().any():
        raise ValueError("Missing kickoff timestamp")

    frame = frame.sort_values([
        "player_id",
        "season",
        "reference_kickoff_utc",
        "game_id",
    ]).reset_index(drop=True)

    groups = ["player_id", "season"]

    for feature, metric in FEATURE_MAP.items():
        frame[feature] = (
            frame.groupby(groups, sort=False)[metric]
            .transform(
                lambda values: values.shift(1)
                .rolling(3, min_periods=1)
                .mean()
            )
        )

    return frame
