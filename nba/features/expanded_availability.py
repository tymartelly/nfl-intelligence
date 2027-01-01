import pandas as pd
import numpy as np

SEASON = "2026-27"
KEYS = ["game_id", "player_id"]

VALID_STATUSES = {
    "AVAILABLE",
    "OUT",
    "QUESTIONABLE",
    "DOUBTFUL",
    "PROBABLE",
}

def apply_availability(
    candidates,
    injuries,
    as_of,
    max_age_minutes=60,
):

    cutoff = pd.Timestamp(as_of)

    if cutoff.tzinfo is None:
        raise ValueError(
            "Timezone-aware cutoff required"
        )

    cutoff = cutoff.tz_convert("UTC")

    output = candidates.copy()

    assert output["season"].eq(SEASON).all()

    assert output["game_id"].str.startswith(
        "00226"
    ).all()

    assert not output.duplicated(KEYS).any()

    output["official_availability"] = "UNKNOWN"
    output["availability_verified"] = False
    output["confirmed_out"] = False
    output["minutes_restriction_verified"] = False

    if injuries.empty:
        return output

    injury = injuries.copy()

    assert injury["season"].eq(SEASON).all()

    assert injury["source"].eq(
        "OFFICIAL_NBA_PDF"
    ).all()

    for column in (
        "retrieved_at",
        "report_timestamp_utc",
    ):

        injury[column] = pd.to_datetime(
            injury[column], utc=True
        )

    injury = injury[
        injury["identity_status"].eq("MATCHED")
        & injury["pregame_eligible"].eq(True)
        & injury["status"].isin(VALID_STATUSES)
        & injury["retrieved_at"].le(cutoff)
        & injury["report_timestamp_utc"].le(
            injury["retrieved_at"]
        )
        & injury["report_timestamp_utc"].ge(
            cutoff - pd.Timedelta(
                minutes=max_age_minutes
            )
        )
    ].copy()

    if injury.empty:
        return output

    injury = injury.merge(
        output[
            KEYS + [
                "team_id",
                "scheduled_tipoff_utc",
            ]
        ],
        on=KEYS,
        how="inner",
        suffixes=("", "_candidate"),
        validate="many_to_one",
    )

    tipoff = pd.to_datetime(
        injury["scheduled_tipoff_utc_candidate"]
        if "scheduled_tipoff_utc_candidate" in injury
        else injury["scheduled_tipoff_utc"],
        utc=True,
    )

    injury = injury[
        tipoff.gt(cutoff)
        & injury["retrieved_at"].lt(tipoff)
    ].copy()

    if "team_id_candidate" in injury:

        injury = injury[
            injury["team_id"].eq(
                injury["team_id_candidate"]
            )
        ]

    injury = injury[
        injury["report_timestamp_utc"].eq(
            injury.groupby(KEYS)[
                "report_timestamp_utc"
            ].transform("max")
        )
    ]

    conflicts = injury.groupby(
        KEYS
    )["status"].nunique()

    valid_keys = conflicts[
        conflicts.eq(1)
    ].reset_index()[KEYS]

    injury = injury.merge(
        valid_keys, on=KEYS
    ).drop_duplicates(KEYS)

    lookup = injury.set_index(
        KEYS
    )["status"].to_dict()

    output["official_availability"] = [
        lookup.get((g, p), "UNKNOWN")
        for g, p in zip(
            output["game_id"],
            output["player_id"],
        )
    ]

    output["availability_verified"] = (
        output["official_availability"].ne(
            "UNKNOWN"
        )
    )

    output["confirmed_out"] = (
        output["official_availability"].eq(
            "OUT"
        )
    )

    return output


def attach_teammate_absences(
    features,
    availability,
):

    output = features.copy()

    assert not availability.duplicated(
        KEYS
    ).any()

    absent = availability[
        availability["confirmed_out"]
        & availability["availability_verified"]
    ]

    absent_keys = set(zip(
        absent["game_id"],
        absent["team_id"],
        absent["player_id"],
    ))

    for rank in (1, 2, 3):

        prefix = f"v2_teammate_{rank}"
        identity = f"{prefix}_id"

        if identity in output:

            output[
                f"{prefix}_confirmed_out"
            ] = [
                pd.notna(p)
                and (g, t, p) in absent_keys
                for g, t, p in zip(
                    output["game_id"],
                    output["team_id"],
                    output[identity],
                )
            ]

        else:

            output[
                f"{prefix}_confirmed_out"
            ] = False

        for stat in (
            "minutes",
            "usage_percentage",
            "points",
            "assists",
            "rebounds",
        ):

            delta = (
                f"{prefix}_{stat}_without_delta"
            )

            if delta not in output:
                output[delta] = np.nan

            output[
                f"{prefix}_{stat}_active_delta"
            ] = output[delta].where(
                output[
                    f"{prefix}_confirmed_out"
                ],
                np.nan,
            )

    output[
        "confirmed_high_usage_absences"
    ] = sum(
        output[
            f"v2_teammate_{rank}_confirmed_out"
        ].astype(int)
        for rank in (1, 2, 3)
    )

    return output

