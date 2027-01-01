"""Read-only player feature data interface for historical research."""

import duckdb
import pandas as pd

from database import CURRENT_DB_PATH
from player_rolling_features import (
    FEATURE_MAP,
    build_rolling_features,
)
from prediction_pipeline import parse_kickoff_utc


def _now_utc():
    return pd.Timestamp.now(tz="UTC")


def load_historical_feature_records(season):
    if not CURRENT_DB_PATH.is_file():
        raise FileNotFoundError(CURRENT_DB_PATH)

    with duckdb.connect(
        str(CURRENT_DB_PATH),
        read_only=True,
    ) as con:

        records = con.execute("""
            SELECT
                c.season,
                c.game_id,
                c.player_id,
                c.reference_kickoff_utc,
                p.attempts,
                p.completions,
                p.passing_yards,
                p.carries,
                p.rushing_yards,
                p.targets,
                p.receptions,
                p.receiving_yards
            FROM central_feature_context c
            INNER JOIN player_stats p
                ON c.season = p.season
                AND c.game_id = p.game_id
                AND c.player_id = p.player_id
            WHERE c.season = ?
        """, [season]).df()

    if records.empty:
        raise ValueError("No historical records available")

    return build_rolling_features(records)


def build_pregame_features(
    game_id,
    player_id,
    cutoff_utc,
    season=None,
    database_path=CURRENT_DB_PATH,
):
    """Build one player's prior-observation feature vector.

    Games at or after the cutoff or current time, the target game, and other
    seasons are excluded. Scheduled kickoff alone does not authenticate when
    statistics were published or when a game was completed.
    """
    if not isinstance(game_id, str) or not game_id.strip():
        raise ValueError("Invalid game_id")
    if not isinstance(player_id, str) or not player_id.strip():
        raise ValueError("Invalid player_id")

    cutoff = pd.Timestamp(cutoff_utc)
    if pd.isna(cutoff):
        raise ValueError("Invalid cutoff timestamp")
    if cutoff.tzinfo is None:
        cutoff = cutoff.tz_localize("UTC")
    else:
        cutoff = cutoff.tz_convert("UTC")
    observation_cutoff = min(cutoff, _now_utc())

    if not database_path.is_file():
        raise FileNotFoundError(database_path)

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as con:
        target = con.execute(
            """
            SELECT season, gameday, gametime
            FROM schedules
            WHERE game_id = ?
            """,
            [game_id],
        ).fetchone()

        if target is None:
            raise ValueError("Unknown upcoming game")

        target_season = int(target[0])
        if season is not None and int(season) != target_season:
            raise ValueError("Game season mismatch")

        kickoff = pd.Timestamp(parse_kickoff_utc({
            "gameday": target[1],
            "gametime": target[2],
        }))
        if cutoff >= kickoff:
            raise ValueError("Feature cutoff must be before kickoff")

        records = con.execute(
            """
            SELECT
                p.season,
                p.game_id,
                p.player_id,
                s.gameday,
                s.gametime,
                p.attempts,
                p.completions,
                p.passing_yards,
                p.carries,
                p.rushing_yards,
                p.targets,
                p.receptions,
                p.receiving_yards
            FROM player_stats p
            JOIN schedules s
              ON p.season = s.season
             AND p.game_id = s.game_id
            WHERE p.season = ?
              AND p.player_id = ?
              AND p.game_id != ?
            """,
            [target_season, player_id, game_id],
        ).df()

    if records.empty:
        raise ValueError("No prior observations available")

    local_kickoff = pd.to_datetime(
        records["gameday"].astype(str)
        + " "
        + records["gametime"].astype(str),
        errors="raise",
    )
    records["reference_kickoff_utc"] = (
        local_kickoff.dt.tz_localize(
            "America/New_York",
            ambiguous="raise",
            nonexistent="raise",
        ).dt.tz_convert("UTC")
    )
    if records["reference_kickoff_utc"].isna().any():
        raise ValueError("Missing prior game kickoff")
    records = records[
        records["reference_kickoff_utc"].notna()
        & (records["reference_kickoff_utc"] < observation_cutoff)
    ].copy()

    if records.empty:
        raise ValueError("No cutoff-eligible prior observations")

    rolling = build_rolling_features(records)

    prior = rolling.sort_values(
        ["reference_kickoff_utc", "game_id"]
    ).tail(3)

    features = {
        feature: (
            None
            if prior[metric].dropna().empty
            else float(prior[metric].tail(3).mean())
        )
        for feature, metric in FEATURE_MAP.items()
    }

    return {
        "game_id": game_id,
        "player_id": player_id,
        "season": target_season,
        "cutoff_utc": cutoff.isoformat(),
        "observation_cutoff_utc": observation_cutoff.isoformat(),
        "prior_observation_count": len(records),
        "feature_source_observations": prior[
            ["season", "game_id", "player_id", *FEATURE_MAP.values()]
        ].to_dict("records"),
        "features": features,
    }



def load_extended_research_history(season):
    """Reconstruct statistical history for chronological research.

    This interface does not authenticate historical publication,
    verify official game completion, or authorize predictions.
    """
    import pandas as pd

    existing = load_historical_feature_records(season)

    with duckdb.connect(
        str(CURRENT_DB_PATH),
        read_only=True,
    ) as con:

        additional = con.execute("""
            SELECT
                p.season,
                p.game_id,
                p.player_id,
                s.gameday,
                s.gametime,
                p.attempts,
                p.completions,
                p.passing_yards,
                p.carries,
                p.rushing_yards,
                p.targets,
                p.receptions,
                p.receiving_yards
            FROM player_stats p
            JOIN schedules s
              ON p.season = s.season
             AND p.game_id = s.game_id
            WHERE p.season = ?
              AND p.position_group IN (
                  'QB','RB','WR','TE'
              )
              AND s.home_score IS NOT NULL
              AND s.away_score IS NOT NULL
              AND (
                  (p.team = s.home_team
                   AND p.opponent_team = s.away_team)
                  OR
                  (p.team = s.away_team
                   AND p.opponent_team = s.home_team)
              )
              AND NOT EXISTS (
                  SELECT 1
                  FROM central_feature_context c
                  WHERE c.season = p.season
                    AND c.game_id = p.game_id
              )
        """, [season]).df()

    keys = ["season", "game_id", "player_id"]

    columns = [
        *keys,
        "reference_kickoff_utc",
        *FEATURE_MAP.values(),
    ]

    if not additional.empty:

        additional["reference_kickoff_utc"] = (
            pd.to_datetime(
                additional["gameday"].astype(str)
                + " "
                + additional["gametime"].astype(str),
                errors="raise",
            )
            .dt.tz_localize("America/New_York")
            .dt.tz_convert("UTC")
        )

        combined = pd.concat(
            [
                existing[columns],
                additional[columns],
            ],
            ignore_index=True,
        )

    else:
        combined = existing[columns].copy()

    result = build_rolling_features(combined)

    result["research_only"] = True
    result["publication_time_verified"] = False
    result["pregame_feature_eligible"] = False
    result["model_training_eligible"] = False

    return result
