"""Compare the vectorized research dataset with the per-game contextual builder.

Read-only verification of training-serving consistency on real archived data.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import contextual_extra_sources as extra
import contextual_pregame_features as contextual
import contextual_research_dataset as dataset
import database
from player_feature_data import build_pregame_features
from research_pbp import load_filtered_plays

ROOT = Path(__file__).resolve().parent
PROTECTED = ROOT / "data" / "nfl_intelligence.duckdb"
SEASONS = (2026,)
ROWS_PER_SEASON = 80


def _same(batch_value, per_game_value):
    if per_game_value is None:
        return bool(pd.isna(batch_value))
    return bool(
        not pd.isna(batch_value)
        and np.isclose(float(batch_value), float(per_game_value), rtol=1e-9, atol=1e-12)
    )


def main(seasons=SEASONS, rows_per_season=ROWS_PER_SEASON):
    database.CURRENT_DB_PATH = PROTECTED
    cache = {}

    def cached_plays(season, columns=None, database_path=None):
        if season not in cache:
            cache[season] = load_filtered_plays(
                season, columns=columns, database_path=PROTECTED,
            )
        return cache[season]

    contextual.load_filtered_plays = cached_plays
    summary = {"seasons": {}, "mismatches": [], "comparisons": 0, "present_comparisons": 0}
    for season in seasons:
        sources = {
            "ngs": extra.load_ngs(season), "depth": extra.load_depth_history(season),
        }
        features, _, _ = dataset.build_season_dataset(season, PROTECTED, cached_plays, sources)
        late = features[features["week"].ge(3)]
        sample = pd.concat([
            late[late["position"].eq(position)].sample(
                n=max(2, rows_per_season // 4), random_state=season + len(position)
            )
            for position in dataset.POSITIONS
        ])
        postseason = features[features["game_type"].ne("REG")]
        if not postseason.empty:
            sample = pd.concat([sample, postseason.sample(n=2, random_state=season)])
        rematches = late[late["player_matchup_receiving_yards_per_game__season_to_date"].notna()]
        if not rematches.empty:
            sample = pd.concat([sample, rematches.sample(n=min(2, len(rematches)), random_state=season)])
        sample = sample.drop_duplicates(["game_id", "player_id"])
        compared = present = 0
        for _, row in sample.iterrows():
            for window in contextual.WINDOWS:
                result = contextual.build_contextual_research_features(
                    row["game_id"], row["player_id"], row["team"], row["cutoff_utc"],
                    position=row["position"], window=window, season=season,
                    extra_sources=sources,
                )
                per_game = {item["feature_id"]: item for item in result["features"]}
                for feature_id, _, windowed in dataset.FEATURE_SPECS:
                    column = dataset.column_name(feature_id, windowed, window)
                    if feature_id not in per_game:
                        expected = None
                    else:
                        expected = per_game[feature_id]["value"]
                    compared += 1
                    present += expected is not None
                    if not _same(row[column], expected):
                        summary["mismatches"].append({
                            "season": season, "game_id": row["game_id"],
                            "player_id": row["player_id"], "window": window,
                            "feature": feature_id, "batch": None if pd.isna(row[column]) else float(row[column]),
                            "per_game": expected,
                        })
            try:
                expected_rolling = build_pregame_features(
                    row["game_id"], row["player_id"], row["cutoff_utc"],
                    season=season, database_path=PROTECTED,
                )["features"]
            except ValueError:
                expected_rolling = {name: None for name in dataset.ROLLING_FEATURES}
            for name in dataset.ROLLING_FEATURES:
                compared += 1
                present += expected_rolling[name] is not None
                if not _same(row[name], expected_rolling[name]):
                    summary["mismatches"].append({
                        "season": season, "game_id": row["game_id"],
                        "player_id": row["player_id"], "feature": name,
                        "batch": None if pd.isna(row[name]) else float(row[name]),
                        "per_game": expected_rolling[name],
                    })
        summary["seasons"][season] = {
            "rows_sampled": int(len(sample)), "comparisons": compared,
            "present_comparisons": present,
        }
        summary["comparisons"] += compared
        summary["present_comparisons"] += present
        print(season, summary["seasons"][season], "mismatches so far", len(summary["mismatches"]),
              flush=True)
    summary["created_at_utc"] = datetime.now(timezone.utc).isoformat()
    summary["tolerance"] = {"rtol": 1e-9, "atol": 1e-12}
    summary["parity"] = not summary["mismatches"]
    out = ROOT / "research_evaluations" / "contextual_dataset_parity" / (
        datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    )
    out.mkdir(parents=True, exist_ok=False)
    (out / "parity.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "mismatches"}, indent=2))
    print("mismatches:", summary["mismatches"][:10])
    return 0 if summary["parity"] else 1


if __name__ == "__main__":
    sys.exit(main())
