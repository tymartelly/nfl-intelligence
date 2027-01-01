
import numpy as np
import pandas as pd

WEIGHTS = {
    "dvp": 0.60,
    "defensive_rating": 0.15,
    "defensive_strength": 0.25,
}

TARGETS = (
    "pts", "ast", "reb", "pra",
    "fg3m", "stl", "blk", "dd", "td"
)

POSITION_GROUPS = {
    "PG": "G",
    "SG": "G",
    "SF": "F",
    "PF": "F",
    "C": "C",
}


def favorability_percentile(values):

    values = pd.to_numeric(
        values, errors="coerce"
    )

    count = values.notna().sum()

    if count < 2:
        return values * np.nan

    return (
        (values.rank(method="average") - 1)
        / (count - 1)
        * 100
    )


def build_defensive_grades(conn, game_date, cutoff):

    # Current season only.
    # Exclude the selected game and all later games.
    # Exclude records retrieved after the cutoff.

    players = conn.execute(
        '''
        SELECT
            p.game_id,
            p.player_id,
            p.team_id,
            CASE
                WHEN p.team_id = s.home_team_id
                THEN s.away_team_id
                ELSE s.home_team_id
            END AS opponent_id,
            p.source_position AS position,
            p.minutes,
            p.points AS pts,
            p.assists AS ast,
            p.rebounds AS reb,
            p.points + p.assists + p.rebounds AS pra,
            p.three_pointers_made AS fg3m,
            p.steals AS stl,
            p.blocks AS blk
        FROM nba_player_game_traditional p
        JOIN nba_schedule s
          ON p.game_id = s.game_id
        WHERE p.season = '2026-27'
          AND s.season = '2026-27'
          AND s.game_status = 3
          AND s.game_date < CAST(? AS DATE)
          AND p.retrieved_at <= CAST(? AS TIMESTAMPTZ)
          AND p.participation_status = 'PLAYED'
          AND p.minutes > 0
        ''',
        [str(game_date), str(cutoff)],
    ).df()

    teams = conn.execute(
        '''
        SELECT
            a.game_id,
            a.team_id,
            a.defensive_rating,
            a.defensive_rebound_percentage,
            f.opp_effective_field_goal_percentage,
            t.turnovers,
            o.points AS pts,
            o.assists AS ast,
            o.rebounds AS reb,
            o.points + o.assists + o.rebounds AS pra,
            o.three_pointers_made AS fg3m,
            o.steals AS stl,
            o.blocks AS blk,
            o.three_pointers_made * 1.0 /
                NULLIF(o.three_pointers_attempted, 0)
                AS opponent_three_pct
        FROM nba_team_game_advanced a
        JOIN nba_schedule s
          ON a.game_id = s.game_id
        JOIN nba_team_game_traditional t
          ON a.game_id = t.game_id
         AND a.team_id = t.team_id
        JOIN nba_team_game_traditional o
          ON a.game_id = o.game_id
         AND a.team_id <> o.team_id
        JOIN nba_team_game_four_factors f
          ON a.game_id = f.game_id
         AND a.team_id = f.team_id
        WHERE a.season = '2026-27'
          AND s.season = '2026-27'
          AND t.season = '2026-27'
          AND o.season = '2026-27'
          AND f.season = '2026-27'
          AND s.game_status = 3
          AND s.game_date < CAST(? AS DATE)
          AND a.retrieved_at <= CAST(? AS TIMESTAMPTZ)
          AND t.retrieved_at <= CAST(? AS TIMESTAMPTZ)
          AND o.retrieved_at <= CAST(? AS TIMESTAMPTZ)
          AND f.retrieved_at <= CAST(? AS TIMESTAMPTZ)
        ''',
        [str(game_date)] + [str(cutoff)] * 4,
    ).df()

    if players.empty or teams.empty:
        return pd.DataFrame()

    numeric_targets = TARGETS[:7]

    # Double-double and triple-double events.
    qualifying = (
        players[["pts", "ast", "reb", "stl", "blk"]]
        .ge(10)
        .sum(axis=1)
    )

    players["dd"] = qualifying.ge(2).astype(float)
    players["td"] = qualifying.ge(3).astype(float)

    # Team defensive ratings and category-specific
    # opponent allowances.

    team_stats = teams.groupby("team_id").mean(
        numeric_only=True
    )

    team_games = teams.groupby("team_id")[
        "game_id"
    ].nunique()

    team_stats = team_stats.loc[
        team_games[team_games >= 5].index
    ]

    if len(team_stats) != 30:
        return pd.DataFrame()

    drtg_grade = favorability_percentile(
        team_stats["defensive_rating"]
    )

    strength = {}

    for target in numeric_targets:

        strength[target] = favorability_percentile(
            team_stats[target]
        )

    # Additional category-specific defensive evidence.

    strength["pts"] = (
        strength["pts"]
        + favorability_percentile(
            team_stats[
                "opp_effective_field_goal_percentage"
            ]
        )
    ) / 2

    strength["reb"] = (
        strength["reb"]
        + favorability_percentile(
            -team_stats[
                "defensive_rebound_percentage"
            ]
        )
    ) / 2

    strength["fg3m"] = (
        strength["fg3m"]
        + favorability_percentile(
            team_stats["opponent_three_pct"]
        )
    ) / 2

    strength["stl"] = (
        strength["stl"]
        + favorability_percentile(
            team_stats["turnovers"]
        )
    ) / 2

    strength["pra"] = (
        strength["pts"]
        + strength["ast"]
        + strength["reb"]
    ) / 3

    for target in ("dd", "td"):

        event_rates = players.groupby(
            "opponent_id"
        )[target].mean()

        strength[target] = favorability_percentile(
            event_rates.reindex(team_stats.index)
        )

    records = []

    for position in ("G", "F", "C", "ALL"):

        subset = (
            players
            if position == "ALL"
            else players[
                players["position"].eq(position)
            ]
        )

        counts = subset.groupby(
            "opponent_id"
        )["game_id"].nunique()

        totals = subset.groupby(
            "opponent_id"
        )[list(TARGETS) + ["minutes"]].sum()

        totals = totals.reindex(team_stats.index)

        for target in TARGETS:

            if target in ("dd", "td"):

                allowance = subset.groupby(
                    "opponent_id"
                )[target].mean()

                allowance = allowance.reindex(
                    team_stats.index
                )

                unit = "event rate"

            else:

                allowance = (
                    totals[target]
                    / totals["minutes"].replace(0, np.nan)
                    * 36
                )

                unit = "per 36 minutes"

            allowance = allowance.where(
                counts.reindex(team_stats.index) >= 5
            )

            # Require complete league coverage
            # before assigning a league-wide rank.

            if allowance.notna().sum() != 30:
                continue

            dvp_grade = favorability_percentile(
                allowance
            )

            rank = allowance.rank(
                ascending=False,
                method="min"
            )

            for team_id in team_stats.index:

                components = {
                    "dvp": dvp_grade.loc[team_id],
                    "defensive_rating":
                        drtg_grade.loc[team_id],
                    "defensive_strength":
                        strength[target].loc[team_id],
                }

                if not all(
                    np.isfinite(v)
                    for v in components.values()
                ):
                    continue

                grade = sum(
                    WEIGHTS[k] * components[k]
                    for k in WEIGHTS
                )

                records.append({
                    "opponent_id": int(team_id),
                    "position_group": position,
                    "target": target,
                    "grade": float(grade),
                    "dvp_grade": float(components["dvp"]),
                    "drtg_grade": float(
                        components["defensive_rating"]
                    ),
                    "strength_grade": float(
                        components["defensive_strength"]
                    ),
                    "allowance": float(
                        allowance.loc[team_id]
                    ),
                    "allowance_unit": unit,
                    "dvp_rank": int(rank.loc[team_id]),
                    "games": int(counts.loc[team_id]),
                    "validation_status":
                        "PROVISIONAL_MATCHUP_GRADE",
                })

    return pd.DataFrame(records)


def get_grade(grades, opponent_id, position, target):

    if grades.empty:
        return None

    group = POSITION_GROUPS.get(position, "ALL")

    for candidate in dict.fromkeys([group, "ALL"]):

        match = grades[
            grades["opponent_id"].eq(int(opponent_id))
            & grades["position_group"].eq(candidate)
            & grades["target"].eq(target)
        ]

        if len(match) == 1:

            result = match.iloc[0].to_dict()

            result["team_level_fallback"] = (
                candidate == "ALL"
            )

            return result

    return None
