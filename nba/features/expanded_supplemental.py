import ast
import numpy as np
import pandas as pd
from pathlib import Path

from nba.features.position_roles import classify_roles
from nba.features.expanded_defense_vs_position import (
    build_possession_dvp,
)

KEYS = ["game_id", "player_id"]
SEASON = "2026-27"


def ratio(a, b):
    return a / b if pd.notna(b) and b > 0 else np.nan


def build_positional_context(
    conn, history, candidates, cutoff
):

    historical_roles = classify_roles(
        conn,
        history_as_of=cutoff,
    )

    upcoming_roles = classify_roles(
        conn,
        candidates=candidates,
        as_of=cutoff,
    )

    roles = pd.concat(
        [historical_roles, upcoming_roles],
        ignore_index=True,
    )

    assert not roles.duplicated(KEYS).any()

    result = build_possession_dvp(
        history,
        candidates,
        roles,
    )

    result = result.merge(
        upcoming_roles[
            KEYS + ["estimated_position"]
        ],
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    result["estimated_position"] = (
        result["estimated_position"]
        .fillna("UNRESOLVED")
    )

    return result


def build_opportunity_context(
    history, candidates, features
):

    results = []

    for candidate in candidates.itertuples(index=False):

        date = pd.Timestamp(candidate.game_date)

        league = history[
            history["game_date"].lt(date)
        ]

        prior = league[
            league["player_id"].eq(
                candidate.player_id
            )
        ]

        row = {
            "game_id": candidate.game_id,
            "player_id": candidate.player_id,
        }

        row["v2_opportunity_latest_date"] = (
            prior["game_date"].max()
        )

        if prior.empty:
            results.append(row)
            continue

        def shooting_totals(frame):

            columns = [
                "points",
                "field_goals_attempted",
                "field_goals_made",
                "three_pointers_made",
                "free_throws_attempted",
            ]

            return frame.dropna(
                subset=columns
            )[columns].sum()

        p = shooting_totals(prior)
        l = shooting_totals(league)

        league_ts = ratio(
            l["points"],
            2 * (
                l["field_goals_attempted"]
                + 0.44 * l["free_throws_attempted"]
            ),
        )

        league_efg = ratio(
            l["field_goals_made"]
            + 0.5 * l["three_pointers_made"],
            l["field_goals_attempted"],
        )

        attempts = (
            p["field_goals_attempted"]
            + 0.44 * p["free_throws_attempted"]
        )

        row["v2_shrunk_true_shooting"] = ratio(
            p["points"] / 2 + 50 * league_ts,
            attempts + 50,
        )

        row["v2_shrunk_effective_fg"] = ratio(
            p["field_goals_made"]
            + 0.5 * p["three_pointers_made"]
            + 50 * league_efg,
            p["field_goals_attempted"] + 50,
        )

        row["v2_starter_frequency_corrected"] = (
            prior["source_position"]
            .fillna("")
            .astype(str)
            .str.strip()
            .ne("")
            .mean()
        )

        for numerator, denominator, name in [
            (
                "rebounds",
                "rebound_chances_total",
                "v2_rebound_conversion_paired",
            ),
            (
                "assists",
                "passes",
                "v2_assists_per_pass_paired",
            ),
        ]:

            paired = prior.dropna(
                subset=[numerator, denominator]
            )

            row[name] = ratio(
                paired[numerator].sum(),
                paired[denominator].sum(),
            )

        for stat in [
            "rebound_chances_total",
            "passes",
            "touches",
            "secondary_assists",
        ]:

            paired = prior.dropna(
                subset=[stat, "minutes"]
            )

            row[f"rate_{stat}"] = ratio(
                paired[stat].sum(),
                paired["minutes"].sum(),
            )

        results.append(row)

    output = pd.DataFrame(results)

    output = output.merge(
        features[KEYS + ["v2_minutes_ewm"]],
        on=KEYS,
        validate="one_to_one",
    )

    for stat in [
        "rebound_chances_total",
        "passes",
        "touches",
        "secondary_assists",
    ]:

        column = f"rate_{stat}"

        if column not in output:
            output[column] = np.nan

        output[f"v2_expected_{stat}"] = (
            output[column]
            * output["v2_minutes_ewm"]
        )

    for column in [
        "v2_rebound_conversion_paired",
        "v2_assists_per_pass_paired",
    ]:
        if column not in output:
            output[column] = np.nan

    output["v2_expected_rebounds_opportunity"] = (
        output["v2_expected_rebound_chances_total"]
        * output["v2_rebound_conversion_paired"]
    )

    output["v2_expected_assists_opportunity"] = (
        output["v2_expected_passes"]
        * output["v2_assists_per_pass_paired"]
    )

    return output[
        KEYS + [
            c for c in output
            if c.startswith("v2_")
            and c != "v2_minutes_ewm"
        ]
    ]


def build_competitive_defense(
    conn, candidates, cutoff
):

    path = Path(
        "data/nba/reports/nba19_context/"
        "competitive_defensive_shot_profiles.csv"
    )

    profiles = pd.read_csv(
        path,
        dtype={"game_id": str},
    )

    assert profiles["game_id"].str.startswith(
        "00226"
    ).all()

    assert not profiles.duplicated(
        ["game_id", "defending_team_id"]
    ).any()

    profiles["latest_retrieval"] = pd.to_datetime(
        profiles["latest_retrieval"],
        utc=True,
    )

    profiles["game_date"] = pd.to_datetime(
        profiles["game_date"]
    ).dt.normalize()

    schedule = conn.execute("""
        SELECT game_id, game_date
        FROM nba_schedule
        WHERE season = ?
          AND game_status = 3
          AND retrieved_at <= ?
          AND scheduled_tipoff_utc < ?
    """, [
        SEASON,
        cutoff.to_pydatetime(),
        cutoff.to_pydatetime(),
    ]).df()

    profiles = profiles[
        profiles["latest_retrieval"].le(cutoff)
        & profiles["game_id"].isin(
            schedule["game_id"]
        )
    ]

    results = []

    for c in candidates.itertuples(index=False):

        prior = profiles[
            profiles["defending_team_id"].eq(
                c.opponent_id
            )
            & profiles["game_date"].lt(
                c.game_date
            )
        ]

        totals = prior.sum(numeric_only=True)

        def total(column):
            return totals.get(column, np.nan)

        row = {
            "game_id": c.game_id,
            "player_id": c.player_id,
            "v2_competitive_defense_games":
                prior["game_id"].nunique(),
            "v2_competitive_defense_latest_date":
                prior["game_date"].max(),
        }

        for name, numerator, denominator in [
            (
                "fg_pct",
                "field_goals_allowed",
                "field_goal_attempts_allowed",
            ),
            (
                "three_pct",
                "three_made_allowed",
                "three_attempts_allowed",
            ),
            (
                "rim_pct",
                "rim_made_allowed",
                "rim_attempts_allowed",
            ),
            (
                "three_attempt_share",
                "three_attempts_allowed",
                "field_goal_attempts_allowed",
            ),
            (
                "rim_attempt_share",
                "rim_attempts_allowed",
                "field_goal_attempts_allowed",
            ),
        ]:

            row[
                f"v2_competitive_defense_{name}"
            ] = ratio(
                total(numerator),
                total(denominator),
            )

        results.append(row)

    return pd.DataFrame(results)


def build_travel_context(
    conn, candidates, cutoff
):

    # Extract only the static venue registry.
    # Do not execute the standalone travel script.

    source = Path(
        "nba/features/expanded_travel_features.py"
    ).read_text(encoding="utf-8-sig")

    tree = ast.parse(source)

    venues = next(
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(t, ast.Name)
            and t.id == "VENUES"
            for t in node.targets
        )
    )

    teams = conn.execute("""
        SELECT team_id, abbreviation
        FROM nba_teams
    """).df()

    codes = dict(zip(
        teams["team_id"],
        teams["abbreviation"],
    ))

    schedule = conn.execute("""
        SELECT
            game_id,
            game_date,
            scheduled_tipoff_utc,
            home_team_id,
            away_team_id
        FROM nba_schedule
        WHERE season = ?
          AND game_status = 3
          AND retrieved_at <= ?
          AND scheduled_tipoff_utc < ?
        ORDER BY scheduled_tipoff_utc
    """, [
        SEASON,
        cutoff.to_pydatetime(),
        cutoff.to_pydatetime(),
    ]).df()

    schedule["game_date"] = pd.to_datetime(
        schedule["game_date"]
    ).dt.normalize()

    def distance(a, b):

        lat1, lon1 = np.radians(a[:2])
        lat2, lon2 = np.radians(b[:2])

        h = (
            np.sin((lat2-lat1)/2)**2
            + np.cos(lat1)*np.cos(lat2)
            * np.sin((lon2-lon1)/2)**2
        )

        return float(
            6371 * 2 * np.arcsin(
                np.sqrt(np.clip(h, 0, 1))
            )
        )

    results = []

    for c in candidates.itertuples(index=False):

        home_id = (
            c.team_id if c.is_home
            else c.opponent_id
        )

        venue = venues[codes[home_id]]

        prior = schedule[
            (
                schedule["home_team_id"].eq(c.team_id)
                | schedule["away_team_id"].eq(c.team_id)
            )
            & schedule["game_date"].lt(c.game_date)
        ]

        row = {
            "game_id": c.game_id,
            "player_id": c.player_id,
            "v2_travel_is_home": int(c.is_home),
            "v2_venue_elevation_m": venue[2],
            "v2_high_altitude": int(venue[2] >= 1200),
            "v2_travel_latest_history_date": pd.NaT,
            "v2_travel_distance_km": np.nan,
            "v2_elevation_change_m": np.nan,
            "v2_travel_distance_last7_km": np.nan,
            "v2_schedule_rest_days": np.nan,
            "v2_schedule_back_to_back": np.nan,
            "v2_schedule_third_in_four": np.nan,
            "v2_schedule_fourth_in_six": np.nan,
        }

        if not prior.empty:

            last = prior.iloc[-1]

            previous = venues[
                codes[last["home_team_id"]]
            ]

            days = (
                c.game_date - last["game_date"]
            ).days

            recent = prior[
                prior["game_date"].ge(
                    c.game_date
                    - pd.Timedelta(days=7)
                )
            ]

            locations = [
                venues[codes[t]]
                for t in recent["home_team_id"]
            ] + [venue]

            row.update({
                "v2_travel_latest_history_date":
                    last["game_date"],
                "v2_travel_distance_km":
                    distance(previous, venue),
                "v2_elevation_change_m":
                    venue[2] - previous[2],
                "v2_schedule_rest_days":
                    max(days - 1, 0),
                "v2_schedule_back_to_back":
                    int(days == 1),
                "v2_schedule_third_in_four":
                    int(
                        prior["game_date"].ge(
                            c.game_date
                            - pd.Timedelta(days=3)
                        ).sum() >= 2
                    ),
                "v2_schedule_fourth_in_six":
                    int(
                        prior["game_date"].ge(
                            c.game_date
                            - pd.Timedelta(days=5)
                        ).sum() >= 3
                    ),
                "v2_travel_distance_last7_km":
                    sum(
                        distance(a, b)
                        for a, b in zip(
                            locations[:-1],
                            locations[1:],
                        )
                    ),
            })

        results.append(row)

    return pd.DataFrame(results)


def extend_pregame_features(
    conn, history, candidates, output, cutoff
):

    frames = [
        (
            "Positional defense",
            build_positional_context(
                conn, history, candidates, cutoff
            ),
        ),
        (
            "Shooting and opportunities",
            build_opportunity_context(
                history, candidates, output
            ),
        ),
        (
            "Competitive defensive shots",
            build_competitive_defense(
                conn, candidates, cutoff
            ),
        ),
        (
            "Travel and rest",
            build_travel_context(
                conn, candidates, cutoff
            ),
        ),
    ]

    for name, frame in frames:

        assert not frame.duplicated(KEYS).any()

        assert len(frame) == len(candidates)

        overlap = (
            set(output.columns)
            & set(frame.columns)
        ) - set(KEYS)

        assert not overlap, (name, overlap)

        output = output.merge(
            frame,
            on=KEYS,
            how="left",
            validate="one_to_one",
        )

        print(
            "PASS:", name,
            len(frame.columns) - 2,
            "columns"
        )

    return output

