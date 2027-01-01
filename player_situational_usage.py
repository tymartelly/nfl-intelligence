
import pandas as pd

from research_pbp import load_filtered_plays
from prediction_pbp_archive import feature_filter_version
from team_identity import normalize_team
from player_usage import safe_divide


SITUATIONAL_SCHEMA_VERSION = "1.0.0"

PLAY_COLUMNS = (
    "season",
    "week",
    "game_id",
    "posteam",
    "defteam",
    "qtr",
    "wp",
    "play_type",
    "pass_attempt",
    "rush_attempt",
    "qb_dropback",
    "qb_scramble",
    "sack",
    "passer_player_id",
    "receiver_player_id",
    "rusher_player_id",
    "complete_pass",
    "yardline_100",
    "goal_to_go",
    "down",
    "ydstogo",
)

KEYS = [
    "season",
    "game_id",
    "team_normalized",
    "player_id",
]


def prepare_plays(plays):
    """Prepare filtered historical plays."""

    plays = plays.copy()

    required = [
        "yardline_100",
        "goal_to_go",
        "down",
    ]

    missing = [
        column for column in required
        if column not in plays.columns
    ]

    if missing:
        raise ValueError(
            f"Missing situational columns: {missing}"
        )

    plays["team_normalized"] = (
        plays["posteam"].map(normalize_team)
    )

    yardline = pd.to_numeric(
        plays["yardline_100"],
        errors="coerce",
    )

    yardline = yardline.where(
        yardline.between(1, 99)
    )

    plays["red_zone"] = (
        yardline.le(20)
        .astype("boolean")
        .mask(yardline.isna())
    )

    plays["inside_10"] = (
        yardline.le(10)
        .astype("boolean")
        .mask(yardline.isna())
    )

    plays["inside_5"] = (
        yardline.le(5)
        .astype("boolean")
        .mask(yardline.isna())
    )

    for source, destination in [
        ("goal_to_go", "goal_to_go_play"),
        ("down", "third_down"),
    ]:
        values = pd.to_numeric(
            plays[source],
            errors="coerce",
        )

        expected = (
            1 if source == "goal_to_go" else 3
        )

        plays[destination] = (
            values.eq(expected)
            .astype("boolean")
            .mask(values.isna())
        )

    return plays


def aggregate_events(
    plays,
    player_column,
    event_mask,
    event_name,
    situations=(),
):
    """Aggregate one type of attributed opportunity."""

    events = plays.loc[
        event_mask.fillna(False)
    ].copy()

    events["player_id"] = (
        events[player_column]
        .astype("string")
        .str.strip()
    )

    valid = (
        events["player_id"].notna()
        & events["player_id"].ne("")
        & events["team_normalized"].notna()
    )

    missing_identifiers = int(
        (~valid).sum()
    )

    events = events.loc[valid].copy()

    events[event_name] = 1

    metric_columns = [event_name]

    for situation in situations:

        name = f"{situation}_{event_name}"

        events[name] = (
            events[situation].astype("Int64")
        )

        metric_columns.append(name)

    grouped = events.groupby(
        KEYS,
        dropna=False,
    )

    result = grouped[
        metric_columns
    ].sum(min_count=1)

    # Do not report incomplete situational counts
    # as if every event had known field position.
    for column in metric_columns[1:]:

        known = grouped[column].count()
        expected = grouped.size()

        result.loc[
            known.ne(expected),
            column,
        ] = pd.NA

    return (
        result.reset_index(),
        missing_identifiers,
    )


def build_season_situational_usage(season):
    """Build regular-season competitive-play usage."""

    loaded = load_filtered_plays(
        season,
        columns=PLAY_COLUMNS,
    )

    plays = prepare_plays(loaded.plays)

    situations = (
        "red_zone",
        "inside_10",
        "inside_5",
        "goal_to_go_play",
        "third_down",
    )

    pass_attempt = plays["pass_attempt"].eq(1)

    rush_attempt = plays["rush_attempt"].eq(1)

    scramble = plays["qb_scramble"].eq(1)

    dropback = plays["qb_dropback"].eq(1)

    receiver_present = (
        plays["receiver_player_id"]
        .astype("string")
        .str.strip()
        .fillna("")
        .ne("")
    )

    event_definitions = [
        (
            "passer_player_id",
            pass_attempt,
            "pass_attempts",
            situations,
        ),
        (
            "rusher_player_id",
            rush_attempt,
            "carries",
            situations,
        ),
        (
            "receiver_player_id",
            pass_attempt & receiver_present,
            "targets",
            situations,
        ),
        (
            "receiver_player_id",
            pass_attempt
            & plays["complete_pass"].eq(1),
            "receptions",
            situations,
        ),
        (
            "passer_player_id",
            dropback & ~scramble,
            "non_scramble_dropbacks",
            (),
        ),
        (
            "rusher_player_id",
            dropback & scramble,
            "scramble_dropbacks",
            (),
        ),
        (
            "rusher_player_id",
            rush_attempt & scramble,
            "qb_scrambles",
            situations,
        ),
        (
            "rusher_player_id",
            rush_attempt
            & plays["qb_scramble"].eq(0),
            "non_scramble_carries",
            situations,
        ),
        (
            "passer_player_id",
            plays["sack"].eq(1),
            "sacks_suffered",
            (),
        ),
    ]

    results = []
    missing_ids = {}

    for (
        player_column,
        event_mask,
        event_name,
        event_situations,
    ) in event_definitions:

        frame, missing = aggregate_events(
            plays,
            player_column,
            event_mask,
            event_name,
            event_situations,
        )

        results.append(frame)
        missing_ids[event_name] = missing

    # Use the union of attributed player-game keys.
    # An absent event category is distinct from an
    # event category with incomplete situational data.

    combined = pd.concat(
        [frame[KEYS] for frame in results],
        ignore_index=True,
    ).drop_duplicates()

    for frame in results:

        metrics = [
            column for column in frame.columns
            if column not in KEYS
        ]

        combined = combined.merge(
            frame,
            on=KEYS,
            how="left",
            validate="one_to_one",
            indicator=True,
        )

        absent = combined["_merge"].eq("left_only")

        combined.loc[absent, metrics] = 0

        combined = combined.drop(
            columns="_merge"
        )

    combined["qb_dropbacks"] = (
        combined["non_scramble_dropbacks"]
        + combined["scramble_dropbacks"]
    )

    # Calculate attributed team opportunity shares.
    # Missing field-position data must not be
    # silently ignored in the denominator.

    team_keys = [
        "season",
        "game_id",
        "team_normalized",
    ]

    for metric in [
        "red_zone_carries",
        "red_zone_targets",
        "inside_10_carries",
        "inside_10_targets",
        "inside_5_carries",
        "inside_5_targets",
        "goal_to_go_play_carries",
        "goal_to_go_play_targets",
    ]:

        grouped = combined.groupby(team_keys)[metric]

        denominator = grouped.transform(
            lambda values: values.sum(
                min_count=len(values)
            )
        )

        combined[f"team_attributed_{metric}"] = (
            denominator
        )

        combined[f"{metric}_share"] = safe_divide(
            combined[metric],
            denominator,
        )

    combined["situational_schema_version"] = (
        SITUATIONAL_SCHEMA_VERSION
    )

    combined["situational_filter_version"] = (
        feature_filter_version()
    )

    combined["situational_source"] = (
        loaded.source.source
    )

    combined["situational_data_version"] = (
        loaded.source.data_version
    )

    combined["situational_supplement_version"] = (
        loaded.supplement_data_version
    )

    combined["situational_retrieved_at_utc"] = (
        loaded.source.retrieved_at_utc
    )

    combined["situational_game_scope"] = "REG"

    combined["situational_data_type"] = (
        "historical_filtered_actual"
    )

    combined["pregame_feature_eligible"] = False

    diagnostics = {
        "season": season,
        "base_plays": loaded.diagnostics.base_plays,
        "filtered_plays": len(plays),
        "garbage_time_excluded": (
            loaded.diagnostics.garbage_time_excluded
        ),
        "null_wp_kept": (
            loaded.diagnostics.null_wp_kept
        ),
        "missing_yardline": int(
            plays["red_zone"].isna().sum()
        ),
        "missing_goal_to_go": int(
            plays["goal_to_go_play"].isna().sum()
        ),
        "missing_down": int(
            plays["third_down"].isna().sum()
        ),
        "missing_event_identifiers": missing_ids,
        "pass_attempts_without_receiver_id": int(
            (pass_attempt & ~receiver_present).sum()
        ),
        "player_game_records": len(combined),
    }

    return combined, diagnostics


def build_player_situational_usage(
    start_season=2016,
    end_season=2026,
):
    """Build historical usage one season at a time."""

    frames = []
    diagnostics = []

    for season in range(
        start_season,
        end_season + 1,
    ):

        frame, season_diagnostics = (
            build_season_situational_usage(season)
        )

        frames.append(frame)
        diagnostics.append(season_diagnostics)

    players = pd.concat(
        frames,
        ignore_index=True,
    )

    if players.duplicated(KEYS).any():
        raise ValueError(
            "Duplicate situational player-game records"
        )

    return players, diagnostics
