import pandas as pd

from nba.features.expanded_player_features import (
    load_history,
    build_player_features,
)

from nba.features.expanded_team_features import (
    load_team_history,
    build_team_features,
)

from nba.features.expanded_rotation_features import (
    build_rotation_features,
)

from nba.features.expanded_teammate_features import (
    load_participation,
    build_teammate_features,
)

from nba.features.expanded_availability import (
    apply_availability,
    attach_teammate_absences,
)

SEASON = "2026-27"

KEYS = [
    "game_id",
    "player_id",
]

def build_expanded_pregame_features(
    conn,
    candidates,
    injuries,
    as_of,
):

    cutoff = pd.Timestamp(as_of)

    if cutoff.tzinfo is None:
        raise ValueError(
            "Timezone-aware cutoff required"
        )

    cutoff = cutoff.tz_convert("UTC")

    candidates = candidates.copy()

    assert not candidates.empty

    assert candidates["season"].eq(
        SEASON
    ).all()

    assert candidates["game_id"].str.startswith(
        "00226"
    ).all()

    assert not candidates.duplicated(
        KEYS
    ).any()

    tipoffs = pd.to_datetime(
        candidates["scheduled_tipoff_utc"],
        utc=True,
    )

    assert tipoffs.gt(cutoff).all()

    candidates["game_date"] = pd.to_datetime(
        candidates["game_date"]
    ).dt.normalize()

    print("Loading cutoff-safe player history...")

    history = load_history(
        conn,
        as_of=cutoff,
    )

    print("Loading cutoff-safe team history...")

    team_history = load_team_history(
        conn,
        as_of=cutoff,
    )

    participation = load_participation(
        conn,
        as_of=cutoff,
    )

    output = candidates.copy()

    def merge_features(frame, name):

        nonlocal output

        assert not frame.duplicated(
            KEYS
        ).any(), name

        columns = KEYS + [
            column for column in frame.columns
            if column.startswith("v2_")
        ]

        new_columns = set(columns) - set(KEYS)

        overlap = new_columns.intersection(
            output.columns
        )

        assert not overlap, (
            name, sorted(overlap)
        )

        before = len(output)

        output = output.merge(
            frame[columns],
            on=KEYS,
            how="left",
            validate="one_to_one",
        )

        assert len(output) == before

        print(
            "PASS:", name,
            len(new_columns), "columns"
        )

    player = build_player_features(
        history,
        candidates,
    )

    merge_features(
        player,
        "Player statistics",
    )

    rotation = build_rotation_features(
        history,
        candidates,
    )

    merge_features(
        rotation,
        "Rotation and rolling rates",
    )

    teammate = build_teammate_features(
        history,
        participation,
        candidates,
    )

    merge_features(
        teammate,
        "Teammate participation splits",
    )

    team = build_team_features(
        team_history,
        candidates,
    )

    merge_features(
        team,
        "Opponent-adjusted team context",
    )

    availability = apply_availability(
        candidates,
        injuries,
        cutoff,
    )

    availability_columns = KEYS + [
        "official_availability",
        "availability_verified",
        "confirmed_out",
        "minutes_restriction_verified",
    ]

    output = output.merge(
        availability[availability_columns],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    output = attach_teammate_absences(
        output,
        availability,
    )

    output["research_projected_minutes"] = (
        output["v2_minutes_ewm"]
    )

    output["projection_eligible"] = (
        output["v2_prior_games"].ge(5)
        & ~output["confirmed_out"]
    )

    output["feature_cutoff_utc"] = cutoff

    output["validation_status"] = (
        "EXPERIMENTAL_RESEARCH_ONLY"
    )


    from nba.features.expanded_supplemental import (
        extend_pregame_features,
    )

    output = extend_pregame_features(
        conn, history, candidates, output, cutoff
    )

    # Verify historical features never include
    # the candidate game date or a later date.

    date_columns = [
        column for column in output.columns
        if column.startswith("v2_")
        and "latest" in column
        and "date" in column
    ]

    for column in date_columns:

        dates = pd.to_datetime(
            output[column],
            errors="raise",
        )

        valid = dates.notna()

        assert (
            dates[valid]
            < output.loc[valid, "game_date"]
        ).all(), column

    assert len(output) == len(candidates)

    assert not output.duplicated(
        KEYS
    ).any()

    print(
        "PASS: Chronological feature checks",
        len(date_columns),
    )

    return output

