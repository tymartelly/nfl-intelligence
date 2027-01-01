import numpy as np
import pandas as pd

SEASON = "2026-27"
HALF_LIFE_DAYS = 7
MIN_PRIOR_GAMES = 5

RATE_COLUMNS = [
    "points",
    "assists",
    "rebounds",
    "three_pointers_made",
    "steals",
    "blocks",
    "field_goals_attempted",
    "three_pointers_attempted",
    "free_throws_attempted",
    "touches",
    "passes",
    "secondary_assists",
    "rebound_chances_total",
]

def safe_ratio(numerator, denominator):

    if not np.isfinite(denominator) or denominator <= 0:
        return np.nan

    return numerator / denominator


def load_history(conn, as_of=None):

    query = """
        SELECT
            p.season,
            p.game_id,
            p.player_id,
            p.team_id,
            s.game_date,
            s.scheduled_tipoff_utc,
            CASE
                WHEN p.team_id = s.home_team_id
                THEN s.away_team_id
                ELSE s.home_team_id
            END AS opponent_id,
            p.team_id = s.home_team_id AS is_home,
            p.minutes,
            p.source_position,
            p.points,
            p.assists,
            p.rebounds,
            p.three_pointers_made,
            p.steals,
            p.blocks,
            p.field_goals_made,
            p.field_goals_attempted,
            p.three_pointers_attempted,
            p.free_throws_attempted,
            a.usage_percentage,
            a.possessions,
            a.assist_percentage,
            a.rebound_percentage,
            tr.touches,
            tr.passes,
            tr.secondary_assists,
            tr.rebound_chances_total
        FROM nba_player_game_traditional p
        JOIN nba_schedule s
            ON p.game_id = s.game_id
            AND p.season = s.season
        LEFT JOIN nba_player_game_advanced a
            ON p.game_id = a.game_id
            AND p.player_id = a.player_id
            AND p.team_id = a.team_id
            AND p.season = a.season
        LEFT JOIN nba_player_game_tracking tr
            ON p.game_id = tr.game_id
            AND p.player_id = tr.player_id
            AND p.team_id = tr.team_id
            AND p.season = tr.season
        WHERE p.season = ?
          AND p.participation_status = 'PLAYED'
          AND p.minutes > 0
          AND s.game_status = 3
    """

    params = [SEASON]

    if as_of is not None:

        cutoff = pd.Timestamp(as_of)

        if cutoff.tzinfo is None:
            raise ValueError("Timezone-aware cutoff required")

        query += """
          AND p.retrieved_at <= ?
          AND s.retrieved_at <= ?
          AND (a.game_id IS NULL OR a.retrieved_at <= ?)
          AND (tr.game_id IS NULL OR tr.retrieved_at <= ?)
          AND s.scheduled_tipoff_utc < ?
        """

        params.extend([cutoff.to_pydatetime()] * 5)

    history = conn.execute(query, params).df()

    history["game_date"] = pd.to_datetime(
        history["game_date"]
    ).dt.normalize()

    if history.duplicated(["game_id", "player_id"]).any():
        raise ValueError("Duplicate player-game history")

    if not history["game_id"].str.startswith("00226").all():
        raise ValueError("Non-current-season game detected")

    return history.sort_values(
        ["player_id", "game_date", "game_id"]
    )


def build_player_features(history, candidates):

    candidates = candidates.copy()

    candidates["game_date"] = pd.to_datetime(
        candidates["game_date"]
    ).dt.normalize()

    if not candidates["season"].eq(SEASON).all():
        raise ValueError("Invalid candidate season")

    if not candidates["game_id"].str.startswith("00226").all():
        raise ValueError("Invalid candidate game ID")

    if candidates.duplicated(["game_id", "player_id"]).any():
        raise ValueError("Duplicate candidates")

    groups = {
        player_id: group
        for player_id, group in history.groupby("player_id")
    }

    results = []

    for candidate in candidates.itertuples(index=False):

        row = {
            "season": candidate.season,
            "game_id": candidate.game_id,
            "player_id": candidate.player_id,
            "team_id": candidate.team_id,
            "opponent_id": candidate.opponent_id,
            "game_date": candidate.game_date,
        }

        player_history = groups.get(candidate.player_id)

        if player_history is None:
            row["v2_prior_games"] = 0
            results.append(row)
            continue

        prior = player_history[
            player_history["game_date"] < candidate.game_date
        ].copy()

        row["v2_prior_games"] = len(prior)

        if prior.empty:
            results.append(row)
            continue

        age = (
            candidate.game_date - prior["game_date"]
        ).dt.days.to_numpy(dtype=float)

        weights = np.exp2(-age / HALF_LIFE_DAYS)

        def weighted_mean(column):

            values = prior[column].to_numpy(dtype=float)
            valid = np.isfinite(values)

            if not valid.any():
                return np.nan

            return np.average(
                values[valid],
                weights=weights[valid],
            )

        row["v2_minutes_ewm"] = weighted_mean("minutes")
        row["v2_minutes_mean"] = prior["minutes"].mean()
        row["v2_minutes_std"] = prior["minutes"].std()
        row["v2_minutes_last5"] = prior["minutes"].tail(5).mean()
        row["v2_starter_frequency"] = (
            prior["source_position"].notna().mean()
        )

        row["v2_usage_ewm"] = weighted_mean("usage_percentage")
        row["v2_assist_pct_ewm"] = weighted_mean("assist_percentage")
        row["v2_rebound_pct_ewm"] = weighted_mean("rebound_percentage")

        for stat in RATE_COLUMNS:

            values = prior[stat].to_numpy(dtype=float)
            minutes = prior["minutes"].to_numpy(dtype=float)

            valid = (
                np.isfinite(values)
                & np.isfinite(minutes)
                & (minutes > 0)
            )

            rate = safe_ratio(
                np.sum(values[valid] * weights[valid]),
                np.sum(minutes[valid] * weights[valid]),
            )

            row[f"v2_{stat}_ewm_per_min"] = rate
            row[f"v2_{stat}_ewm_per36"] = rate * 36
            row[f"v2_{stat}_mean"] = prior[stat].mean()
            row[f"v2_{stat}_std"] = prior[stat].std()

        fga = prior["field_goals_attempted"].sum()
        fgm = prior["field_goals_made"].sum()
        fg3m = prior["three_pointers_made"].sum()
        fta = prior["free_throws_attempted"].sum()
        pts = prior["points"].sum()

        row["v2_true_shooting"] = safe_ratio(
            pts, 2 * (fga + 0.44 * fta)
        )

        row["v2_effective_fg"] = safe_ratio(
            fgm + 0.5 * fg3m, fga
        )

        row["v2_rebound_chance_conversion"] = safe_ratio(
            prior["rebounds"].sum(),
            prior["rebound_chances_total"].sum(min_count=1),
        )

        row["v2_assists_per_pass"] = safe_ratio(
            prior["assists"].sum(),
            prior["passes"].sum(min_count=1),
        )

        same_opponent = prior[
            prior["opponent_id"] == candidate.opponent_id
        ]

        row["v2_h2h_games"] = len(same_opponent)

        for stat in ["points", "assists", "rebounds"]:

            # Shrink small matchup samples toward season mean.
            n = len(same_opponent)

            row[f"v2_h2h_{stat}_shrunk"] = (
                same_opponent[stat].sum()
                + 5 * prior[stat].mean()
            ) / (n + 5)

        row["v2_latest_history_date"] = prior["game_date"].max()

        results.append(row)

    output = pd.DataFrame(results)

    if len(output) != len(candidates):
        raise ValueError("Candidate coverage mismatch")

    return output

