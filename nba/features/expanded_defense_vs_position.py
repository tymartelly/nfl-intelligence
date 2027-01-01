import numpy as np
import pandas as pd

SEASON = "2026-27"

STATS = [
    "points",
    "assists",
    "rebounds",
    "pra",
    "three_pointers_made",
    "steals",
    "blocks",
]

POSITIONS = ["PG", "SG", "SF", "PF", "C"]


def build_possession_dvp(history, candidates, roles):

    keys = ["game_id", "player_id"]

    history = history.copy()
    candidates = candidates.copy()
    roles = roles.copy()

    for frame in [history, candidates, roles]:
        frame["game_id"] = frame["game_id"].astype(str)

        assert frame["game_id"].str.startswith("00226").all()
        assert not frame.duplicated(keys).any()

    assert history["season"].eq(SEASON).all()
    assert candidates["season"].eq(SEASON).all()

    history["game_date"] = pd.to_datetime(
        history["game_date"]
    ).dt.normalize()

    candidates["game_date"] = pd.to_datetime(
        candidates["game_date"]
    ).dt.normalize()

    history["pra"] = (
        history["points"]
        + history["rebounds"]
        + history["assists"]
    )

    role_columns = [
        c for c in ["estimated_position", "position", "role"]
        if c in roles.columns
    ]

    if not role_columns:
        raise ValueError(
            f"Position column unavailable: {list(roles.columns)}"
        )

    position_column = role_columns[0]

    role_map = roles[
        keys + [position_column]
    ].rename(
        columns={position_column: "dvp_position"}
    )

    history = history.merge(
        role_map,
        on=keys,
        how="left",
        validate="one_to_one",
    )

    candidates = candidates.merge(
        role_map,
        on=keys,
        how="left",
        validate="one_to_one",
    )

    history = history[
        history["dvp_position"].isin(POSITIONS)
        & history["possessions"].gt(0)
    ].copy()

    results = []

    for date, daily in candidates.groupby("game_date"):

        prior = history[
            history["game_date"] < date
        ]

        groups = prior.groupby(
            ["opponent_id", "dvp_position"]
        )

        league_groups = prior.groupby("dvp_position")

        for candidate in daily.itertuples(index=False):

            row = {
                "game_id": candidate.game_id,
                "player_id": candidate.player_id,
                "v2_dvp_sample_players": 0,
                "v2_dvp_sample_games": 0,
                "v2_dvp_sample_possessions": 0.0,
                "v2_dvp_latest_history_date": pd.NaT,
            }

            for stat in STATS:
                row[f"v2_dvp_{stat}_per100"] = np.nan
                row[f"v2_dvp_{stat}_relative"] = np.nan

            key = (
                candidate.opponent_id,
                candidate.dvp_position,
            )

            if key not in groups.groups:
                results.append(row)
                continue

            sample = groups.get_group(key)

            league = league_groups.get_group(
                candidate.dvp_position
            )

            possessions = sample["possessions"].sum()

            row["v2_dvp_sample_players"] = len(sample)
            row["v2_dvp_sample_games"] = (
                sample["game_id"].nunique()
            )

            row["v2_dvp_sample_possessions"] = possessions

            row["v2_dvp_latest_history_date"] = (
                sample["game_date"].max()
            )

            for stat in STATS:

                valid = sample[stat].notna()
                league_valid = league[stat].notna()

                sample_poss = sample.loc[
                    valid, "possessions"
                ].sum()

                league_poss = league.loc[
                    league_valid, "possessions"
                ].sum()

                if sample_poss <= 0 or league_poss <= 0:
                    continue

                league_rate = (
                    100 * league.loc[
                        league_valid, stat
                    ].sum() / league_poss
                )

                # Shrink small samples toward the league role rate.
                prior_possessions = 300

                rate = (
                    100 * sample.loc[valid, stat].sum()
                    + prior_possessions * league_rate
                ) / (sample_poss + prior_possessions)

                row[f"v2_dvp_{stat}_per100"] = rate

                if league_rate > 0:
                    row[f"v2_dvp_{stat}_relative"] = (
                        rate / league_rate
                    )

            results.append(row)

    output = pd.DataFrame(results)

    assert len(output) == len(candidates)
    assert not output.duplicated(keys).any()

    return output

