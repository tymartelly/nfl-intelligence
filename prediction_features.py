"""Memory-bounded, as-of-week team features from archived nflverse PBP."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np
import pandas as pd
from scipy.special import expit

from prediction_pbp_archive import feature_filter_version
from prediction_pipeline import home_win_target, parse_kickoff_utc
from team_aliases import normalize_team


def _feature_play_base_sql(alias: str = "") -> str:
    """Return the shared validity/kneel/spike/two-point play predicate."""

    prefix = f"{alias}." if alias else ""
    return f"""
COALESCE({prefix}qb_kneel, 0) = 0
AND COALESCE({prefix}qb_spike, 0) = 0
AND COALESCE({prefix}two_point_attempt, 0) = 0
AND COALESCE({prefix}play_deleted, 0) = 0
AND COALESCE({prefix}play, 0) = 1
AND {prefix}play_type IN ('pass', 'run')
"""


def _garbage_time_keep_sql(alias: str = "") -> str:
    """Return the shared null-preserving, non-Vegas garbage-time predicate."""

    prefix = f"{alias}." if alias else ""
    return f"""
COALESCE({prefix}qtr, 0) NOT IN (3, 4)
OR {prefix}wp IS NULL
OR ({prefix}wp >= 0.10 AND {prefix}wp <= 0.90)
"""


@dataclass(frozen=True)
class TeamFeatureConfig:
    """Opponent-adjustment settings selected on development seasons only."""

    offense_half_life_weeks: float | None
    defense_half_life_weeks: float | None
    shrinkage_team_games: float
    prior_season_carryover: float = 0.0

    def __post_init__(self) -> None:
        allowed_half_lives = {None, 3.0, 6.0, 9.0, 12.0}
        if self.offense_half_life_weeks not in allowed_half_lives:
            raise ValueError("Unsupported offensive half-life.")
        if self.defense_half_life_weeks not in allowed_half_lives:
            raise ValueError("Unsupported defensive half-life.")
        if self.shrinkage_team_games not in {3.0, 5.0, 8.0, 12.0}:
            raise ValueError("Unsupported team-game shrinkage value.")
        if self.prior_season_carryover != 0.0:
            raise ValueError(
                "Only zero prior-season carryover is currently approved; "
                "nonzero carryover needs a confirmed tuning grid."
            )


@dataclass(frozen=True)
class PbpDiagnostics:
    """Counts for source validation and the shared feature-play filter."""

    source_hashes: Mapping[int, str]
    source_retrieved_at_utc: Mapping[int, str]
    invalid_game_rows: int
    invalid_team_rows: int
    invalid_location_rows: int
    null_wp_plays: Mapping[int, int]
    garbage_time_plays_excluded: Mapping[int, int]
    penalty_marked_plays: Mapping[int, int]


_TEAM_GAME_QUERY = f"""
WITH latest_archive AS (
    SELECT season, source_file_sha256
    FROM prediction_pbp_archive_manifest
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY season
        ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC
    ) = 1
),
raw_scrimmage AS (
    SELECT
        p.season,
        p.week,
        p.game_id,
        p.posteam,
        p.defteam,
        p.posteam_type,
        p.play_type,
        p.qtr,
        p.wp,
        p.epa,
        p.success,
        p.interception,
        p.fumble_lost,
        p.qb_kneel,
        p.qb_spike,
        p.two_point_attempt,
        p.play_deleted,
        p.play,
        p.penalty,
        p.source_file_sha256,
        s.game_type,
        s.home_score,
        s.away_score,
        s.location
    FROM prediction_pbp_archive p
    JOIN latest_archive a
      ON a.season = p.season
     AND a.source_file_sha256 = p.source_file_sha256
    LEFT JOIN schedules s
      ON s.season = p.season
     AND s.game_id = p.game_id
    WHERE p.season BETWEEN ? AND ?
      AND p.season_type = 'REG'
      AND p.play_type IN ('pass', 'run')
),
valid_ids AS (
    SELECT *
    FROM raw_scrimmage
    WHERE game_type = 'REG'
      AND home_score IS NOT NULL
      AND away_score IS NOT NULL
      AND game_id IS NOT NULL
      AND TRIM(game_id) <> ''
      AND posteam IS NOT NULL
      AND TRIM(posteam) <> ''
      AND defteam IS NOT NULL
      AND TRIM(defteam) <> ''
      AND posteam_type IN ('home', 'away')
),
base_plays AS (
    SELECT *
    FROM valid_ids
    WHERE {_feature_play_base_sql()}
),
feature_plays AS (
    SELECT *
    FROM base_plays
    WHERE {_garbage_time_keep_sql()}
)
SELECT
    season,
    week,
    game_id,
    posteam,
    defteam,
    posteam_type,
    location,
    source_file_sha256,
    COUNT(*) AS offensive_plays,
    COUNT(*) FILTER (
        WHERE epa IS NOT NULL AND isfinite(epa)
    ) AS epa_plays,
    SUM(CASE
        WHEN epa IS NOT NULL AND isfinite(epa) THEN epa
        ELSE 0
    END) AS epa_sum,
    COUNT(*) FILTER (WHERE success IN (0, 1)) AS success_plays,
    SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) AS successful_plays,
    SUM(CASE WHEN interception = 1 THEN 1 ELSE 0 END)
      + SUM(CASE WHEN fumble_lost = 1 THEN 1 ELSE 0 END) AS turnovers,
    SUM(CASE WHEN penalty = 1 THEN 1 ELSE 0 END) AS penalty_marked_plays,
    COUNT(*) FILTER (WHERE wp IS NULL) AS null_wp_plays
FROM feature_plays
GROUP BY
    season, week, game_id, posteam, defteam, posteam_type, location,
    source_file_sha256
"""

_SOURCE_VALIDATION_QUERY = """
WITH latest_archive AS (
    SELECT season, source_file_sha256
    FROM prediction_pbp_archive_manifest
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY season
        ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC
    ) = 1
)
SELECT
    COUNT(*) FILTER (
        WHERE s.game_id IS NULL OR s.game_type <> 'REG'
    ) AS invalid_game_rows,
    COUNT(*) FILTER (
        WHERE (p.posteam IS NULL OR TRIM(p.posteam) = '')
           OR (p.defteam IS NULL OR TRIM(p.defteam) = '')
           OR p.posteam_type NOT IN ('home', 'away')
    ) AS invalid_team_rows,
    COUNT(*) FILTER (
        WHERE COALESCE(s.location, '') NOT IN ('Home', 'Neutral')
    ) AS invalid_location_rows
FROM prediction_pbp_archive p
JOIN latest_archive a
  ON a.season = p.season
 AND a.source_file_sha256 = p.source_file_sha256
LEFT JOIN schedules s
  ON s.season = p.season
 AND s.game_id = p.game_id
WHERE p.season BETWEEN ? AND ?
  AND p.season_type = 'REG'
  AND p.play_type IN ('pass', 'run')
"""

_LATEST_HASHES_QUERY = """
SELECT season, source_file_sha256, retrieved_at_utc
FROM prediction_pbp_archive_manifest
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY season
    ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC
) = 1
"""


def _half_life_weights(weeks: pd.Series, target_week: int, half_life: float | None) -> np.ndarray:
    """Apply the agreed play-count times recency weighting."""

    if half_life is None:
        return np.ones(len(weeks), dtype=float)
    age = target_week - weeks.to_numpy(dtype=float)
    return np.power(2.0, -age / half_life)


def _fit_epa_effects(
    rows: pd.DataFrame,
    teams: list[str],
    prior_epa: float,
    offense_half_life: float | None,
    defense_half_life: float | None,
    target_week: int,
    shrinkage_team_games: float,
) -> np.ndarray:
    """Fit ridge EPA effects with separate offensive/defensive recency."""

    eligible = rows.loc[rows["epa_plays"] > 0].copy()
    team_index = {team: index for index, team in enumerate(teams)}
    offense_matrix = np.zeros((len(eligible), 2 + len(teams)), dtype=float)
    defense_matrix = np.zeros((len(eligible), len(teams)), dtype=float)
    offense_matrix[:, 0] = 1.0
    for row_index, row in enumerate(eligible.itertuples(index=False)):
        offense_matrix[row_index, 1 + team_index[row.posteam]] = 1.0
        defense_matrix[row_index, team_index[row.defteam]] = 1.0
        offense_matrix[row_index, -1] = row.home_context
    offense_recency = _half_life_weights(
        eligible["week"],
        target_week,
        offense_half_life,
    )
    defense_recency = _half_life_weights(
        eligible["week"],
        target_week,
        defense_half_life,
    )
    plays = eligible["epa_plays"].to_numpy(dtype=float)
    outcomes = (
        eligible["epa_mean"].to_numpy(dtype=float)
        - prior_epa
    )
    offense_lambda = shrinkage_team_games * float(
        np.average(plays, weights=offense_recency)
    )
    defense_lambda = shrinkage_team_games * float(
        np.average(plays, weights=defense_recency)
    )
    offense_penalty_mask = np.zeros(offense_matrix.shape[1], dtype=float)
    offense_penalty_mask[1 : 1 + len(teams)] = 1.0
    defense_penalty = np.eye(len(teams)) * defense_lambda
    offense_effects = np.zeros(offense_matrix.shape[1], dtype=float)
    defense_effects = np.zeros(len(teams), dtype=float)
    try:
        for _ in range(100):
            previous_offense = offense_effects.copy()
            previous_defense = defense_effects.copy()
            offense_weights = plays * offense_recency
            offense_target = outcomes - defense_matrix @ defense_effects
            offense_effects = np.linalg.solve(
                offense_matrix.T
                @ (offense_weights[:, None] * offense_matrix)
                + np.diag(offense_penalty_mask * offense_lambda),
                offense_matrix.T @ (offense_weights * offense_target),
            )
            defense_weights = plays * defense_recency
            defense_target = outcomes - offense_matrix @ offense_effects
            defense_effects = np.linalg.solve(
                defense_matrix.T
                @ (defense_weights[:, None] * defense_matrix)
                + defense_penalty,
                defense_matrix.T @ (defense_weights * defense_target),
            )
            delta = max(
                float(np.max(np.abs(offense_effects - previous_offense))),
                float(np.max(np.abs(defense_effects - previous_defense))),
            )
            if delta < 1e-6:
                break
        else:
            raise ValueError("EPA team-effect fit did not converge.")
    except np.linalg.LinAlgError as error:
        raise ValueError("EPA team-effect fit is singular.") from error
    combined = np.zeros(2 + 2 * len(teams), dtype=float)
    combined[0] = offense_effects[0]
    combined[1 : 1 + len(teams)] = offense_effects[1 : 1 + len(teams)]
    combined[1 + len(teams) : 1 + 2 * len(teams)] = defense_effects
    combined[-1] = offense_effects[-1]
    return combined


def _fit_logistic_block(
    matrix: np.ndarray,
    offset: np.ndarray,
    recency: np.ndarray,
    attempts: np.ndarray,
    successes: np.ndarray,
    penalty_mask: np.ndarray,
    ridge_lambda: float,
    initial: np.ndarray,
) -> np.ndarray:
    """Fit one offset binomial-logistic coefficient block by IRLS."""

    coefficients = initial.copy()
    penalty = np.diag(penalty_mask * ridge_lambda)
    for _ in range(50):
        linear = offset + matrix @ coefficients
        probability = expit(linear)
        variance = np.maximum(probability * (1.0 - probability), 1e-8)
        working_weights = recency * attempts * variance
        working_response = (
            linear
            + (successes - attempts * probability)
            / (attempts * variance)
            - offset
        )
        try:
            updated = np.linalg.solve(
                matrix.T @ (working_weights[:, None] * matrix) + penalty,
                matrix.T @ (working_weights * working_response),
            )
        except np.linalg.LinAlgError as error:
            raise ValueError("Success-rate team-effect fit is singular.") from error
        if np.max(np.abs(updated - coefficients)) < 1e-8:
            return updated
        coefficients = updated
    raise ValueError("Success-rate team-effect fit did not converge.")


def _fit_success_effects(
    rows: pd.DataFrame,
    teams: list[str],
    prior_success: float,
    offense_half_life: float | None,
    defense_half_life: float | None,
    target_week: int,
    shrinkage_team_games: float,
) -> np.ndarray:
    """Fit binomial-logistic effects with separate offense/defense decay."""

    eligible = rows.loc[rows["success_plays"] > 0].copy()
    team_index = {team: index for index, team in enumerate(teams)}
    offense_matrix = np.zeros((len(eligible), 2 + len(teams)), dtype=float)
    defense_matrix = np.zeros((len(eligible), len(teams)), dtype=float)
    offense_matrix[:, 0] = 1.0
    for row_index, row in enumerate(eligible.itertuples(index=False)):
        offense_matrix[row_index, 1 + team_index[row.posteam]] = 1.0
        defense_matrix[row_index, team_index[row.defteam]] = 1.0
        offense_matrix[row_index, -1] = row.home_context
    offense_recency = _half_life_weights(
        eligible["week"],
        target_week,
        offense_half_life,
    )
    defense_recency = _half_life_weights(
        eligible["week"],
        target_week,
        defense_half_life,
    )
    attempts = eligible["success_plays"].to_numpy(dtype=float)
    successes = eligible["successful_plays"].to_numpy(dtype=float)
    offense_lambda = shrinkage_team_games * float(
        np.average(attempts, weights=offense_recency)
    )
    defense_lambda = shrinkage_team_games * float(
        np.average(attempts, weights=defense_recency)
    )
    prior_logit = float(np.log(prior_success / (1.0 - prior_success)))
    offense_penalty_mask = np.zeros(offense_matrix.shape[1], dtype=float)
    offense_penalty_mask[1 : 1 + len(teams)] = 1.0
    defense_penalty_mask = np.ones(len(teams), dtype=float)
    offense_effects = np.zeros(offense_matrix.shape[1], dtype=float)
    defense_effects = np.zeros(len(teams), dtype=float)
    for _ in range(50):
        previous_offense = offense_effects.copy()
        previous_defense = defense_effects.copy()
        offense_offset = prior_logit + defense_matrix @ defense_effects
        offense_effects = _fit_logistic_block(
            offense_matrix,
            offense_offset,
            offense_recency,
            attempts,
            successes,
            offense_penalty_mask,
            offense_lambda,
            offense_effects,
        )
        defense_offset = prior_logit + offense_matrix @ offense_effects
        defense_effects = _fit_logistic_block(
            defense_matrix,
            defense_offset,
            defense_recency,
            attempts,
            successes,
            defense_penalty_mask,
            defense_lambda,
            defense_effects,
        )
        delta = max(
            float(np.max(np.abs(offense_effects - previous_offense))),
            float(np.max(np.abs(defense_effects - previous_defense))),
        )
        if delta < 1e-6:
            combined = np.zeros(2 + 2 * len(teams), dtype=float)
            combined[0] = offense_effects[0]
            combined[1 : 1 + len(teams)] = (
                offense_effects[1 : 1 + len(teams)]
            )
            combined[1 + len(teams) : 1 + 2 * len(teams)] = defense_effects
            combined[-1] = offense_effects[-1]
            return combined
    raise ValueError("Success-rate team-effect fit did not converge.")


def _league_prior(
    team_games: pd.DataFrame,
    before_season: int,
) -> tuple[float, float] | None:
    """Compute play-weighted league means from completed earlier seasons."""

    previous = team_games.loc[team_games["season"] < before_season]
    epa_count = int(previous["epa_plays"].sum())
    success_count = int(previous["success_plays"].sum())
    if epa_count == 0 or success_count == 0:
        return None
    epa = float(previous["epa_sum"].sum() / epa_count)
    success = float(previous["successful_plays"].sum() / success_count)
    if not 0.0 < success < 1.0:
        return None
    return epa, success


def _prior_team_summaries(
    team_games: pd.DataFrame,
    max_week: int = 18,
) -> dict[tuple[int, int, str], dict[str, float | int] | None]:
    """Precompute per-team cumulative support and turnovers before each week."""

    output: dict[tuple[int, int, str], dict[str, float | int] | None] = {}
    grouped = team_games.groupby(["season", "posteam"], sort=False)
    for (season, team), rows in grouped:
        weekly = rows.groupby("week", as_index=True).agg(
            games=("game_id", "nunique"),
            offensive_plays=("offensive_plays", "sum"),
            epa_plays=("epa_plays", "sum"),
            success_plays=("success_plays", "sum"),
            turnovers=("turnovers", "sum"),
        ).sort_index()
        weeks = weekly.index.to_numpy(dtype=int)
        cumulative = {
            column: np.concatenate((
                [0.0],
                weekly[column].to_numpy(dtype=float).cumsum(),
            ))
            for column in (
                "games",
                "offensive_plays",
                "epa_plays",
                "success_plays",
                "turnovers",
            )
        }
        for target_week in range(1, max_week + 1):
            position = int(np.searchsorted(weeks, target_week, side="left"))
            games = int(cumulative["games"][position])
            if games == 0:
                summary = None
            else:
                summary = {
                    "games": games,
                    "offensive_plays": int(
                        cumulative["offensive_plays"][position]
                    ),
                    "epa_plays": int(cumulative["epa_plays"][position]),
                    "success_plays": int(
                        cumulative["success_plays"][position]
                    ),
                    "turnovers_per_game": float(
                        cumulative["turnovers"][position] / games
                    ),
                }
            output[(int(season), target_week, str(team))] = summary
    return output


def _team_effects_for_week(
    team_games: pd.DataFrame,
    season: int,
    week: int,
    season_teams: list[str],
    config: TeamFeatureConfig,
    prior: tuple[float, float] | None,
) -> dict[str, dict[str, float]] | None:
    """Fit weekly opponent-adjusted effects using earlier weeks only."""

    history = team_games.loc[
        (team_games["season"] == season)
        & (team_games["week"] < week)
    ].copy()
    if prior is None:
        return None
    if history.empty:
        return {
            team: {
                "offense_epa": 0.0,
                "defense_epa_allowed": 0.0,
                "offense_success": prior[1],
                "defense_success_allowed": prior[1],
            }
            for team in season_teams
        }
    history["posteam"] = history["posteam"].map(normalize_team)
    history["defteam"] = history["defteam"].map(normalize_team)
    history = history.dropna(subset=["posteam", "defteam"])
    if history.empty:
        return None
    teams = sorted(
        set(history["posteam"])
        | set(history["defteam"])
        | set(season_teams)
    )

    epa_effects = _fit_epa_effects(
        history,
        teams,
        prior[0],
        config.offense_half_life_weeks,
        config.defense_half_life_weeks,
        week,
        config.shrinkage_team_games,
    )
    success_effects = _fit_success_effects(
        history,
        teams,
        prior[1],
        config.offense_half_life_weeks,
        config.defense_half_life_weeks,
        week,
        config.shrinkage_team_games,
    )
    index = {team: position for position, team in enumerate(teams)}
    offense_offset = 1
    defense_offset = 1 + len(teams)
    baseline_logit = float(np.log(prior[1] / (1.0 - prior[1])))
    success_intercept = success_effects[0]
    return {
        team: {
            "offense_epa": float(epa_effects[1 + index[team]]),
            "defense_epa_allowed": float(
                epa_effects[defense_offset + index[team]]
            ),
            "offense_success": float(expit(
                baseline_logit
                + success_intercept
                + success_effects[offense_offset + index[team]]
            )),
            "defense_success_allowed": float(expit(
                baseline_logit
                + success_intercept
                + success_effects[defense_offset + index[team]]
            )),
        }
        for team in teams
    }


def _rate_differences(
    effects: Mapping[str, Mapping[str, float]] | None,
    home_team: str,
    away_team: str,
) -> dict[str, float] | None:
    """Convert fitted team effects to home-minus-away features."""

    if effects is None or home_team not in effects or away_team not in effects:
        return None
    home = effects[home_team]
    away = effects[away_team]
    return {
        "offense_adj_epa_per_play_diff": (
            home["offense_epa"] - away["offense_epa"]
        ),
        "defense_adj_epa_allowed_per_play_diff": (
            home["defense_epa_allowed"] - away["defense_epa_allowed"]
        ),
        "offense_adj_success_rate_diff": (
            home["offense_success"] - away["offense_success"]
        ),
        "defense_adj_success_rate_allowed_diff": (
            home["defense_success_allowed"] - away["defense_success_allowed"]
        ),
        "custom_epa_rating_diff": (
            (home["offense_epa"] - home["defense_epa_allowed"])
            - (away["offense_epa"] - away["defense_epa_allowed"])
        ),
    }


def _source_versions(
    connection: Any,
    start_season: int,
    end_season: int,
) -> tuple[dict[int, str], dict[int, str]]:
    """Return the selected source hash and retrieval time per season."""

    rows = connection.execute(
        _LATEST_HASHES_QUERY
    ).fetchall()
    filtered = [
        row for row in rows
        if start_season <= int(row[0]) <= end_season
    ]
    return (
        {int(season): str(source_hash) for season, source_hash, _ in filtered},
        {int(season): str(retrieved) for season, _, retrieved in filtered},
    )


def build_team_game_table(
    connection: Any,
    *,
    start_season: int = 2016,
    end_season: int = 2025,
) -> tuple[pd.DataFrame, PbpDiagnostics]:
    """Aggregate only completed regular-season feature plays in bounded SQL.

    The raw archive remains untouched. Penalty-marked records are retained
    when nflverse marks them as valid plays; deleted/no-play records are not.
    """

    if start_season < 2016 or end_season > 2026 or start_season > end_season:
        raise ValueError("Season range must be within the archived 2016-2026.")
    counts = connection.execute(
        _SOURCE_VALIDATION_QUERY,
        [start_season, end_season],
    ).fetchone()
    invalid_games = int(counts[0] or 0)
    invalid_teams = int(counts[1] or 0)
    invalid_locations = int(counts[2] or 0)
    if invalid_games or invalid_teams or invalid_locations:
        raise ValueError(
            "PBP/schedule contains invalid regular-season identifiers: "
            f"{invalid_games} game rows, {invalid_teams} team rows, "
            f"{invalid_locations} venue rows."
        )

    frame = connection.execute(
        _TEAM_GAME_QUERY,
        [start_season, end_season],
    ).df()
    if frame.empty:
        raise ValueError("No completed regular-season PBP feature plays found.")
    frame["posteam"] = frame["posteam"].map(normalize_team)
    frame["defteam"] = frame["defteam"].map(normalize_team)
    frame["home_context"] = np.where(
        frame["location"].str.lower().eq("neutral"),
        0.0,
        np.where(frame["posteam_type"].eq("home"), 1.0, -1.0),
    )
    frame["epa_mean"] = frame["epa_sum"].div(
        frame["epa_plays"].replace(0, np.nan)
    )
    frame["success_rate"] = frame["successful_plays"].div(
        frame["success_plays"].replace(0, np.nan)
    )
    null_wp = {
        int(season): int(group["null_wp_plays"].sum())
        for season, group in frame.groupby("season", sort=True)
    }

    garbage_query = f"""
    WITH latest_archive AS (
        SELECT season, source_file_sha256
        FROM prediction_pbp_archive_manifest
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY season
            ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC
        ) = 1
    )
    SELECT p.season, COUNT(*) AS excluded
    FROM prediction_pbp_archive p
    JOIN latest_archive a
      ON a.season = p.season
     AND a.source_file_sha256 = p.source_file_sha256
    JOIN schedules s
      ON s.season = p.season AND s.game_id = p.game_id
    WHERE p.season BETWEEN ? AND ?
      AND p.season_type = 'REG'
      AND s.game_type = 'REG'
      AND s.home_score IS NOT NULL AND s.away_score IS NOT NULL
      AND p.play_type IN ('pass', 'run')
      AND {_feature_play_base_sql("p")}
      AND p.wp IS NOT NULL
      AND NOT ({_garbage_time_keep_sql("p")})
    GROUP BY p.season
    """
    garbage_time = {
        int(season): int(excluded)
        for season, excluded in connection.execute(
            garbage_query,
            [start_season, end_season],
        ).fetchall()
    }
    penalty_marked = {
        int(season): int(group["penalty_marked_plays"].sum())
        for season, group in frame.groupby("season", sort=True)
    }
    source_hashes, source_retrieved_at = _source_versions(
        connection,
        start_season,
        end_season,
    )
    missing_versions = [
        season
        for season in range(start_season, end_season + 1)
        if season not in source_hashes
    ]
    if missing_versions:
        raise ValueError(
            "Missing PBP source versions for seasons: "
            f"{missing_versions}"
        )
    diagnostics = PbpDiagnostics(
        source_hashes=source_hashes,
        source_retrieved_at_utc=source_retrieved_at,
        invalid_game_rows=invalid_games,
        invalid_team_rows=invalid_teams,
        invalid_location_rows=invalid_locations,
        null_wp_plays=null_wp,
        garbage_time_plays_excluded=garbage_time,
        penalty_marked_plays=penalty_marked,
    )
    return frame, diagnostics


def build_historical_feature_rows_from_data(
    team_games: pd.DataFrame,
    schedules: pd.DataFrame,
    diagnostics: PbpDiagnostics,
    config: TeamFeatureConfig,
) -> tuple[pd.DataFrame, PbpDiagnostics]:
    """Transform pre-aggregated inputs into home-minus-away feature rows."""

    if team_games.empty or schedules.empty:
        raise ValueError("Completed team-game statistics and schedules are required.")
    schedules["season"] = schedules["season"].astype(int)
    schedules["week"] = schedules["week"].astype(int)
    priors = {
        season: _league_prior(team_games, season)
        for season in sorted(schedules["season"].unique())
    }
    support_by_week = _prior_team_summaries(team_games)
    season_teams = {
        int(season): sorted(
            {
                normalize_team(team)
                for team in group["home_team"].tolist()
                + group["away_team"].tolist()
                if team is not None
            }
        )
        for season, group in schedules.groupby("season", sort=True)
    }
    effects_by_week: dict[
        tuple[int, int],
        dict[str, dict[str, float]] | None,
    ] = {}
    rows: list[dict[str, Any]] = []
    for game in schedules.to_dict("records"):
        season = int(game["season"])
        week = int(game["week"])
        home_team = normalize_team(game["home_team"])
        away_team = normalize_team(game["away_team"])
        season_week = (season, week)
        if season_week not in effects_by_week:
            effects_by_week[season_week] = _team_effects_for_week(
                team_games,
                season,
                week,
                season_teams[season],
                config,
                priors[season],
            )
        ratings = _rate_differences(
            effects_by_week[season_week],
            home_team,
            away_team,
        )
        home_summary = support_by_week.get((season, week, home_team))
        away_summary = support_by_week.get((season, week, away_team))
        home_turnovers = (
            float(home_summary["turnovers_per_game"])
            if home_summary is not None
            else None
        )
        away_turnovers = (
            float(away_summary["turnovers_per_game"])
            if away_summary is not None
            else None
        )
        rest_home = pd.to_numeric(game["home_rest"], errors="coerce")
        rest_away = pd.to_numeric(game["away_rest"], errors="coerce")
        location = str(game["location"] or "").strip().lower()
        try:
            kickoff = parse_kickoff_utc(game)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid schedule kickoff for {game['game_id']}.")
        values: dict[str, float | None] = {
            "home_field": 1.0 if location == "home" else (
                0.0 if location == "neutral" else None
            ),
            "rest_days_diff": (
                float(rest_home - rest_away)
                if pd.notna(rest_home) and pd.notna(rest_away)
                else None
            ),
            "turnovers_per_game_diff": (
                float(home_turnovers - away_turnovers)
                if home_turnovers is not None and away_turnovers is not None
                else None
            ),
        }
        for feature in (
            "offense_adj_epa_per_play_diff",
            "defense_adj_epa_allowed_per_play_diff",
            "offense_adj_success_rate_diff",
            "defense_adj_success_rate_allowed_diff",
            "custom_epa_rating_diff",
        ):
            values[feature] = ratings.get(feature) if ratings else None

        support = {
            "home": (
                {key: value for key, value in home_summary.items()
                 if key != "turnovers_per_game"}
                if home_summary is not None
                else {"games": 0, "offensive_plays": 0, "epa_plays": 0,
                      "success_plays": 0}
            ),
            "away": (
                {key: value for key, value in away_summary.items()
                 if key != "turnovers_per_game"}
                if away_summary is not None
                else {"games": 0, "offensive_plays": 0, "epa_plays": 0,
                      "success_plays": 0}
            ),
            "null_wp_plays_by_prior_season": {
                str(year): count
                for year, count in diagnostics.null_wp_plays.items()
                if year < season
            },
        }
        cutoff = kickoff - pd.Timedelta(minutes=60)
        row: dict[str, Any] = {
            "game_id": str(game["game_id"]),
            "season": season,
            "week": week,
            "kickoff_utc": kickoff.isoformat(),
            "feature_cutoff_utc": cutoff.isoformat(),
            "feature_available_at": {
                name: None for name, value in values.items() if value is not None
            },
            "home_team": home_team,
            "away_team": away_team,
            "target_home_win": home_win_target(
                game["home_score"],
                game["away_score"],
            ),
            **values,
            "source_vintage_verified": False,
            "pbp_filter_version": feature_filter_version(),
            "pbp_source_hashes": dict(diagnostics.source_hashes),
            "support": support,
        }
        rows.append(row)
    output = pd.DataFrame(rows)
    if output.empty:
        raise ValueError("No completed regular-season target games found.")
    if output["game_id"].isna().any() or output["game_id"].duplicated().any():
        raise ValueError("Schedule game identifiers must be unique and present.")
    return output, diagnostics


def build_historical_feature_rows(
    connection: Any,
    config: TeamFeatureConfig,
    *,
    start_season: int = 2016,
    end_season: int = 2025,
) -> tuple[pd.DataFrame, PbpDiagnostics]:
    """Build features using completed prior weeks and the shared PBP filter.

    Current upstream archives were retrieved after many historical kickoffs,
    so rows are explicitly marked as not point-in-time source-vintage
    verified. This output is for preliminary walk-forward research only.
    """

    team_games, diagnostics = build_team_game_table(
        connection,
        start_season=start_season,
        end_season=end_season,
    )
    schedules = connection.execute(
        """
        SELECT
            game_id, season, week, game_type, gameday, gametime,
            home_team, away_team, home_score, away_score,
            home_rest, away_rest, location
        FROM schedules
        WHERE season BETWEEN ? AND ?
          AND game_type = 'REG'
          AND home_score IS NOT NULL
          AND away_score IS NOT NULL
        ORDER BY season, week, game_id
        """,
        [start_season, end_season],
    ).df()
    return build_historical_feature_rows_from_data(
        team_games,
        schedules,
        diagnostics,
        config,
    )


def default_team_feature_groups() -> dict[str, tuple[str, ...]]:
    """Return groups available from the archived PBP and schedule inputs."""

    return {
        "team_efficiency": (
            "offense_adj_epa_per_play_diff",
            "defense_adj_epa_allowed_per_play_diff",
            "offense_adj_success_rate_diff",
            "defense_adj_success_rate_allowed_diff",
            "custom_epa_rating_diff",
        ),
        "turnovers": ("turnovers_per_game_diff",),
        "rest_days": ("rest_days_diff",),
    }


def default_team_feature_config_grid() -> tuple[TeamFeatureConfig, ...]:
    """Return the confirmed 100-setting recency/shrinkage grid."""

    half_lives = (3.0, 6.0, 9.0, 12.0, None)
    shrinkage = (3.0, 5.0, 8.0, 12.0)
    return tuple(
        TeamFeatureConfig(offense_half_life, defense_half_life, k_value)
        for offense_half_life in half_lives
        for defense_half_life in half_lives
        for k_value in shrinkage
    )
