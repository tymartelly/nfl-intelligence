import numpy as np
import pandas as pd

SEASON = "2026-27"

SPLIT_STATS = [
    "minutes",
    "usage_percentage",
    "points",
    "assists",
    "rebounds",
]

MIN_SAMPLE = 3
SHRINKAGE_GAMES = 5


def load_participation(conn, as_of=None):

    query = """
        SELECT
            p.season,
            p.game_id,
            p.player_id,
            p.team_id,
            s.game_date,
            p.participation_status
        FROM nba_player_game_traditional p
        JOIN nba_schedule s
          ON p.game_id = s.game_id
          AND p.season = s.season
        WHERE p.season = ?
          AND s.game_status = 3
    """

    params = [SEASON]

    if as_of is not None:

        cutoff = pd.Timestamp(as_of)

        if cutoff.tzinfo is None:
            raise ValueError(
                "Timezone-aware cutoff required"
            )

        query += """
          AND p.retrieved_at <= ?
          AND s.retrieved_at <= ?
          AND s.scheduled_tipoff_utc < ?
        """

        params.extend(
            [cutoff.to_pydatetime()] * 3
        )

    df = conn.execute(query, params).df()

    df["game_date"] = pd.to_datetime(
        df["game_date"]
    ).dt.normalize()

    assert df["game_id"].str.startswith("00226").all()

    assert not df.duplicated(
        ["game_id", "player_id", "team_id"]
    ).any()

    return df


def build_teammate_features(
    history,
    participation,
    candidates,
):

    history = history.copy()
    candidates = candidates.copy()
    participation = participation.copy()

    for frame in [
        history, candidates, participation
    ]:

        assert frame["season"].eq(SEASON).all()

        assert frame["game_id"].str.startswith(
            "00226"
        ).all()

        frame["game_date"] = pd.to_datetime(
            frame["game_date"]
        ).dt.normalize()

    results = []

    for date, daily in candidates.groupby("game_date"):

        prior = history[
            history["game_date"] < date
        ]

        statuses = participation[
            participation["game_date"] < date
        ]

        for team_id, team_candidates in daily.groupby(
            "team_id"
        ):

            team = prior[
                prior["team_id"] == team_id
            ]

            team_status = statuses[
                statuses["team_id"] == team_id
            ]

            rankings = team.groupby("player_id").agg(
                usage=("usage_percentage", "mean"),
                games=("game_id", "nunique"),
                last_date=("game_date", "max"),
            )

            rankings = rankings[
                (rankings["games"] >= 5)
                & rankings["usage"].notna()
                & (
                    rankings["last_date"]
                    >= date - pd.Timedelta(days=14)
                )
            ].sort_values(
                "usage", ascending=False
            )

            for candidate in team_candidates.itertuples(
                index=False
            ):

                row = {
                    "game_id": candidate.game_id,
                    "player_id": candidate.player_id,
                }

                own = team[
                    team["player_id"] == candidate.player_id
                ]

                teammates = rankings.drop(
                    candidate.player_id,
                    errors="ignore",
                ).head(3)

                row["v2_teammate_candidates"] = len(
                    teammates
                )

                for rank, teammate_id in enumerate(
                    teammates.index, start=1
                ):

                    prefix = f"v2_teammate_{rank}"

                    # Identity retained for audit, not model input.
                    row[f"{prefix}_id"] = int(
                        teammate_id
                    )

                    row[f"{prefix}_usage"] = float(
                        teammates.loc[
                            teammate_id, "usage"
                        ]
                    )

                    teammate_status = team_status[
                        team_status["player_id"]
                        == teammate_id
                    ][
                        ["game_id", "participation_status"]
                    ]

                    joined = own.merge(
                        teammate_status,
                        on="game_id",
                        how="inner",
                        validate="one_to_one",
                    )

                    played = joined[
                        joined["participation_status"]
                        == "PLAYED"
                    ]

                    absent = joined[
                        joined["participation_status"]
                        == "DNP"
                    ]

                    row[f"{prefix}_with_games"] = len(
                        played
                    )

                    row[f"{prefix}_without_games"] = len(
                        absent
                    )

                    for stat in SPLIT_STATS:

                        with_values = played[stat].dropna()
                        without_values = absent[stat].dropna()

                        delta = np.nan

                        if (
                            len(with_values) >= MIN_SAMPLE
                            and len(without_values) >= MIN_SAMPLE
                        ):

                            n = len(without_values)

                            raw_delta = (
                                without_values.mean()
                                - with_values.mean()
                            )

                            delta = (
                                raw_delta * n
                                / (n + SHRINKAGE_GAMES)
                            )

                        row[
                            f"{prefix}_{stat}_without_delta"
                        ] = delta

                if not own.empty:

                    row["v2_teammate_latest_history_date"] = (
                        own["game_date"].max()
                    )

                results.append(row)

    output = pd.DataFrame(results)

    assert len(output) == len(candidates)

    assert not output.duplicated(
        ["game_id", "player_id"]
    ).any()

    return output

