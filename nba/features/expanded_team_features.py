import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

SEASON = "2026-27"

def ratio(a, b):
    return a / b if pd.notna(b) and b > 0 else np.nan


def load_team_history(conn, as_of=None):

    query = """
        SELECT
            t.game_id,
            t.team_id,
            s.game_date,
            s.scheduled_tipoff_utc,
            t.team_id = s.home_team_id AS is_home,
            o.team_id AS opponent_id,
            t.points,
            o.points AS opponent_points,
            a.possessions,
            a.pace,
            a.offensive_rating,
            a.defensive_rating,
            a.defensive_rebound_percentage,
            t.field_goals_attempted AS fga,
            t.field_goals_made AS fgm,
            t.three_pointers_attempted AS fg3a,
            t.three_pointers_made AS fg3m,
            t.free_throws_attempted AS fta,
            t.total_team_turnovers AS turnovers,
            t.assists,
            t.rebounds,
            o.field_goals_attempted AS opp_fga,
            o.field_goals_made AS opp_fgm,
            o.three_pointers_attempted AS opp_fg3a,
            o.three_pointers_made AS opp_fg3m,
            o.total_team_turnovers AS opp_turnovers,
            tr.defended_at_rim_field_goals_made AS rim_fgm,
            tr.defended_at_rim_field_goals_attempted AS rim_fga,
            m.points_paint,
            m.opp_points_paint,
            m.points_fast_break,
            m.points_second_chance,
            m.points_off_turnovers
        FROM nba_team_game_traditional t
        JOIN nba_schedule s
          ON t.game_id = s.game_id
          AND t.season = s.season
        JOIN nba_team_game_traditional o
          ON t.game_id = o.game_id
          AND t.season = o.season
          AND t.team_id <> o.team_id
        JOIN nba_team_game_advanced a
          ON t.game_id = a.game_id
          AND t.team_id = a.team_id
          AND t.season = a.season
        LEFT JOIN nba_team_game_tracking tr
          ON t.game_id = tr.game_id
          AND t.team_id = tr.team_id
          AND t.season = tr.season
        LEFT JOIN nba_team_game_miscellaneous m
          ON t.game_id = m.game_id
          AND t.team_id = m.team_id
          AND t.season = m.season
        WHERE t.season = ?
          AND s.game_status = 3
          AND a.possessions > 0
    """

    params = [SEASON]

    if as_of is not None:

        cutoff = pd.Timestamp(as_of)

        if cutoff.tzinfo is None:
            raise ValueError("Timezone-aware cutoff required")

        query += """
          AND s.retrieved_at <= ?
          AND t.retrieved_at <= ?
          AND o.retrieved_at <= ?
          AND a.retrieved_at <= ?
          AND t.turnover_log_retrieved_at <= ?
          AND o.turnover_log_retrieved_at <= ?
          AND (tr.game_id IS NULL OR tr.retrieved_at <= ?)
          AND (m.game_id IS NULL OR m.retrieved_at <= ?)
          AND s.scheduled_tipoff_utc < ?
        """

        params.extend([cutoff.to_pydatetime()] * 9)

    df = conn.execute(query, params).df()

    df["game_date"] = pd.to_datetime(
        df["game_date"]
    ).dt.normalize()

    assert df["game_id"].str.startswith("00226").all()
    assert not df.duplicated(["game_id", "team_id"]).any()

    return df.sort_values(["game_date", "game_id"])


def adjusted_ratings(history):

    teams = sorted(set(history["team_id"]))
    n = len(teams)

    if n == 0:
        return {}, np.nan, np.nan

    lookup = {team: i for i, team in enumerate(teams)}

    x = np.zeros((len(history), 2 * n + 1))

    for i, row in enumerate(history.itertuples(index=False)):

        x[i, lookup[row.team_id]] = 1
        x[i, n + lookup[row.opponent_id]] = 1
        x[i, -1] = 1 if row.is_home else -1

    y = (
        100 * history["points"] / history["possessions"]
    ).to_numpy()

    model = Ridge(alpha=10.0)

    model.fit(
        x,
        y,
        sample_weight=history["possessions"].to_numpy() / 100,
    )

    ratings = {}

    for team, index in lookup.items():

        ratings[team] = {
            "ortg": model.intercept_ + model.coef_[index],
            "drtg": model.intercept_ + model.coef_[n + index],
        }

        ratings[team]["net"] = (
            ratings[team]["ortg"] - ratings[team]["drtg"]
        )

    return ratings, model.intercept_, model.coef_[-1]


def build_team_features(history, candidates):

    candidates = candidates.copy()

    candidates["game_date"] = pd.to_datetime(
        candidates["game_date"]
    ).dt.normalize()

    assert candidates["season"].eq(SEASON).all()
    assert candidates["game_id"].str.startswith("00226").all()

    keys = [
        "season", "game_id", "team_id",
        "opponent_id", "game_date"
    ]

    games = candidates[keys].drop_duplicates()

    results = []

    for date, daily_games in games.groupby("game_date"):

        prior = history[history["game_date"] < date]

        ratings, league_rating, home_effect = adjusted_ratings(prior)

        league_pace = prior["pace"].mean()

        for game in daily_games.itertuples(index=False):

            row = {key: getattr(game, key) for key in keys}

            team = prior[prior["team_id"] == game.team_id]
            opp = prior[prior["team_id"] == game.opponent_id]

            row["v2_team_prior_games"] = len(team)
            row["v2_opp_prior_games"] = len(opp)

            if team.empty or opp.empty:
                results.append(row)
                continue

            t = ratings[game.team_id]
            o = ratings[game.opponent_id]

            row["v2_team_adjusted_ortg"] = t["ortg"]
            row["v2_team_adjusted_drtg"] = t["drtg"]
            row["v2_team_adjusted_net"] = t["net"]

            row["v2_opp_adjusted_ortg"] = o["ortg"]
            row["v2_opp_adjusted_drtg"] = o["drtg"]
            row["v2_opp_adjusted_net"] = o["net"]

            row["v2_net_rating_difference"] = t["net"] - o["net"]

            expected_pace = (
                team["pace"].mean() + opp["pace"].mean()
            ) / 2

            row["v2_expected_pace"] = expected_pace
            row["v2_league_pace"] = league_pace

            expected_ortg = t["ortg"] + o["drtg"] - league_rating
            expected_opp_ortg = o["ortg"] + t["drtg"] - league_rating

            row["v2_expected_team_points_neutral"] = (
                expected_ortg * expected_pace / 100
            )

            row["v2_expected_opp_points_neutral"] = (
                expected_opp_ortg * expected_pace / 100
            )

            margin = (
                (expected_ortg - expected_opp_ortg)
                * expected_pace / 100
            )

            row["v2_expected_margin_neutral"] = margin
            row["v2_absolute_margin_neutral"] = abs(margin)
            row["v2_home_rating_effect"] = home_effect

            row["v2_opp_three_pct_allowed"] = ratio(
                opp["opp_fg3m"].sum(),
                opp["opp_fg3a"].sum(),
            )

            row["v2_opp_three_attempts_allowed_per100"] = ratio(
                100 * opp["opp_fg3a"].sum(),
                opp["possessions"].sum(),
            )

            row["v2_opp_rim_fg_pct_allowed"] = ratio(
                opp["rim_fgm"].sum(min_count=1),
                opp["rim_fga"].sum(min_count=1),
            )

            row["v2_opp_defensive_rebound_pct"] = (
                opp["defensive_rebound_percentage"].mean()
            )

            row["v2_opp_paint_points_allowed_per100"] = ratio(
                100 * opp["opp_points_paint"].sum(min_count=1),
                opp["possessions"].sum(),
            )

            row["v2_expected_opp_missed_shots"] = (
                ratio(
                    (opp["fga"] - opp["fgm"]).sum(),
                    opp["possessions"].sum(),
                ) * expected_pace
            )

            for stat in [
                "points", "assists", "rebounds",
                "fga", "fg3a", "fta", "turnovers",
                "points_paint", "points_fast_break",
                "points_second_chance",
                "points_off_turnovers",
            ]:

                row[f"v2_team_{stat}_per100"] = ratio(
                    100 * team[stat].sum(min_count=1),
                    team["possessions"].sum(),
                )

            row["v2_team_three_attempt_share"] = ratio(
                team["fg3a"].sum(),
                team["fga"].sum(),
            )

            row["v2_opp_turnovers_per100"] = ratio(
                100 * opp["turnovers"].sum(),
                opp["possessions"].sum(),
            )

            for label, frame in [("team", team), ("opp", opp)]:

                days = (date - frame["game_date"]).dt.days

                row[f"v2_{label}_rest_days"] = days.min()
                row[f"v2_{label}_back_to_back"] = int(days.min() == 1)
                row[f"v2_{label}_games_last3days"] = int((days <= 3).sum())
                row[f"v2_{label}_games_last7days"] = int((days <= 7).sum())

            row["v2_team_latest_history_date"] = team["game_date"].max()
            row["v2_opp_latest_history_date"] = opp["game_date"].max()

            results.append(row)

    return candidates.merge(
        pd.DataFrame(results),
        on=keys,
        how="left",
        validate="many_to_one",
    )

