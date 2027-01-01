"""Experimental chronological NBA playing-role classification."""

import numpy as np
import pandas as pd

from nba.config import NBA_SEASON

POSITIONS = ("PG", "SG", "SF", "PF", "C")

MIN_GAMES = 3
MIN_MINUTES = 60
MIN_SCORE_MARGIN = 0.10


def classify_roles(
    conn, candidates=None, as_of=None,
    history_as_of=None,
):

    prospective = candidates is not None

    if prospective:

        if as_of is None:
            raise ValueError("Prospective cutoff required")

        as_of = pd.Timestamp(as_of)

        if as_of.tzinfo is None:
            raise ValueError("Timezone-aware cutoff required")

        candidates = candidates.copy()

        if not candidates["season"].eq(NBA_SEASON).all():
            raise ValueError("Unexpected season")

        if candidates.duplicated(
            ["game_id", "player_id"]
        ).any():
            raise ValueError("Duplicate candidate keys")

        if not (
            pd.to_datetime(
                candidates["scheduled_tipoff_utc"],
                utc=True,
            ) > as_of
        ).all():
            raise ValueError("Candidate game already started")

        candidates["game_date"] = pd.to_datetime(
            candidates["game_date"]
        ).dt.normalize()

    elif as_of is not None:

        raise ValueError("Unexpected historical cutoff")


    if history_as_of is not None:

        if prospective:
            raise ValueError(
                "Use as_of for prospective candidates"
            )

        history_as_of = pd.Timestamp(history_as_of)

        if history_as_of.tzinfo is None:
            raise ValueError(
                "Timezone-aware history cutoff required"
            )

    cutoff = (
        as_of.to_pydatetime()
        if prospective
        else (
            history_as_of.to_pydatetime()
            if history_as_of is not None
            else None
        )
    )



    history = conn.execute("""
        WITH cutoff AS (
            SELECT CAST(? AS TIMESTAMPTZ) AS ts
        )

        SELECT
            p.player_id,
            p.game_id,
            s.game_date,
            p.minutes,
            p.source_position,
            p.assists,
            p.rebounds,
            p.blocks,
            p.three_pointers_attempted,
            a.assist_percentage,
            t.touches,
            t.passes,
            t.rebound_chances_total,
            t.defended_at_rim_field_goals_attempted,
            sc.percentage_points_paint

        FROM nba_player_game_traditional p

        JOIN nba_schedule s
          ON p.game_id = s.game_id
         AND p.season = s.season

        LEFT JOIN nba_player_game_advanced a
          ON p.game_id = a.game_id
         AND p.player_id = a.player_id
         AND p.season = a.season
         AND (
             (SELECT ts FROM cutoff) IS NULL
             OR a.retrieved_at <= (
                 SELECT ts FROM cutoff
             )
         )

        LEFT JOIN nba_player_game_tracking t
          ON p.game_id = t.game_id
         AND p.player_id = t.player_id
         AND p.season = t.season
         AND (
             (SELECT ts FROM cutoff) IS NULL
             OR t.retrieved_at <= (
                 SELECT ts FROM cutoff
             )
         )

        LEFT JOIN nba_player_game_scoring sc
          ON p.game_id = sc.game_id
         AND p.player_id = sc.player_id
         AND p.season = sc.season
         AND (
             (SELECT ts FROM cutoff) IS NULL
             OR sc.retrieved_at <= (
                 SELECT ts FROM cutoff
             )
         )

        WHERE p.season = ?
          AND s.game_status = '3'
          AND p.participation_status = 'PLAYED'
          AND p.minutes > 0
          AND (
              (SELECT ts FROM cutoff) IS NULL
              OR (
                  p.retrieved_at <= (SELECT ts FROM cutoff)
                  AND s.retrieved_at <= (SELECT ts FROM cutoff)
                  AND s.game_date < CAST(
                      (SELECT ts FROM cutoff)
                      AT TIME ZONE 'UTC' AS DATE
                  )
              )
          )

        ORDER BY s.game_date, p.game_id, p.player_id

    """, [cutoff, NBA_SEASON]).df()

    history["game_date"] = pd.to_datetime(
        history["game_date"]
    ).dt.normalize()

    candidate_rows = candidates if prospective else history

    results = []

    for date in sorted(candidate_rows["game_date"].unique()):

        prior = history[
            history["game_date"] < date
        ].copy()

        daily_candidates = candidate_rows[
            candidate_rows["game_date"] == date
        ]

        if prior.empty:
            continue

        metrics = [
            "assists",
            "rebounds",
            "blocks",
            "three_pointers_attempted",
            "touches",
            "passes",
            "rebound_chances_total",
            "defended_at_rim_field_goals_attempted",
        ]

        grouped = prior.groupby("player_id")

        profiles = grouped.agg(
            games=("game_id", "nunique"),
            minutes=("minutes", "sum"),
            assist_pct=("assist_percentage", "mean"),
            paint_pct=("percentage_points_paint", "mean"),
        )

        for metric in metrics:

            valid = prior[
                prior[metric].notna()
            ]

            numerator = valid.groupby(
                "player_id"
            )[metric].sum()

            denominator = valid.groupby(
                "player_id"
            )["minutes"].sum()

            profiles[metric] = (
                36 * numerator / denominator
            )

        profiles = profiles[
            (profiles["games"] >= MIN_GAMES)
            & (profiles["minutes"] >= MIN_MINUTES)
        ].copy()

        required = metrics + [
            "assist_pct", "paint_pct"
        ]

        profiles = profiles.dropna(
            subset=required
        )

        if len(profiles) < 20:
            continue

        # Percentiles calculated exclusively
        # from data preceding the candidate date.

        r = profiles[required].rank(pct=True)

        playmaking = (
            r["assists"]
            + r["assist_pct"]
            + r["passes"]
            + r["touches"]
        ) / 4

        perimeter = r["three_pointers_attempted"]

        rebounding = (
            r["rebounds"]
            + r["rebound_chances_total"]
        ) / 2

        interior = r["paint_pct"]

        rim = (
            r["blocks"]
            + r[
                "defended_at_rim_field_goals_attempted"
            ]
        ) / 2

        scores = pd.DataFrame({
            "PG": (
                0.70 * playmaking
                + 0.15 * perimeter
                + 0.15 * (1 - rebounding)
            ),
            "SG": (
                0.55 * perimeter
                + 0.25 * playmaking
                + 0.20 * (1 - interior)
            ),
            "SF": (
                0.40 * (1 - abs(rebounding - 0.5) * 2)
                + 0.30 * perimeter
                + 0.30 * (1 - abs(playmaking - 0.5) * 2)
            ),
            "PF": (
                0.45 * rebounding
                + 0.30 * interior
                + 0.25 * perimeter
            ),
            "C": (
                0.40 * rebounding
                + 0.35 * rim
                + 0.25 * interior
            ),
        })

        for row in daily_candidates.itertuples():

            player_id = row.player_id

            if player_id not in scores.index:
                continue

            # Historical source labels only.
            # Never use the candidate game's position.

            labels = prior.loc[
                prior["player_id"] == player_id,
                "source_position",
            ].dropna().astype(str).str.strip().str.upper()

            labels = labels[
                labels.isin([
                    "G", "F", "C",
                    "PG", "SG", "SF", "PF",
                    "G-F", "F-G", "F-C", "C-F",
                ])
            ]

            source_label = (
                labels.iloc[-1]
                if not labels.empty
                else None
            )

            allowed = {
                "G": ["PG", "SG"],
                "F": ["SF", "PF"],
                "C": ["C"],
                "G-F": ["PG", "SG", "SF", "PF"],
                "F-G": ["PG", "SG", "SF", "PF"],
                "F-C": ["SF", "PF", "C"],
                "C-F": ["SF", "PF", "C"],
            }.get(source_label, list(POSITIONS))

            if source_label in POSITIONS:
                allowed = [source_label]

            ranked = scores.loc[
                player_id, allowed
            ].sort_values(ascending=False)

            margin = (
                float(ranked.iloc[0] - ranked.iloc[1])
                if len(ranked) > 1
                else None
            )

            if len(ranked) == 1:

                position = ranked.index[0]
                method = "PRIOR_SOURCE_POSITION"

            elif margin >= MIN_SCORE_MARGIN:

                position = ranked.index[0]
                method = "HEURISTIC_ROLE"

            else:

                position = None
                method = "AMBIGUOUS_ROLE"

            results.append({
                "season": NBA_SEASON,
                "game_id": row.game_id,
                "player_id": player_id,
                "game_date": date,
                "prior_source_position": source_label,
                "estimated_position": position,
                "classification_method": method,
                "role_score": float(ranked.iloc[0]),
                "score_margin": margin,
                "prior_games": int(
                    profiles.loc[player_id, "games"]
                ),
                "prior_minutes": float(
                    profiles.loc[player_id, "minutes"]
                ),
                "validation_status":
                    "EXPERIMENTAL_UNVALIDATED",
            })


    columns = [
        "season", "game_id", "player_id",
        "game_date", "prior_source_position",
        "estimated_position", "classification_method",
        "role_score", "score_margin", "prior_games",
        "prior_minutes", "validation_status",
    ]

    return pd.DataFrame(results, columns=columns)

