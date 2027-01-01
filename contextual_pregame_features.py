"""Retrospective, non-authorized same-season contextual feature construction.

The serving default is the 2026 season. Every statistic is drawn from the
target game's own season, so rolling windows never cross a season boundary.
"""

import duckdb
import numpy as np
import pandas as pd
import json
from pathlib import Path

import database
from prediction_pipeline import parse_kickoff_utc
from research_pbp import load_filtered_plays
from team_identity import normalize_team

VERSION = "contextual-research-v4"
SERVING_SEASON = 2026
CUTOFF_MINUTES = 60
ROOF_CLASSES = {"outdoors": 0.0, "open": 1.0, "closed": 1.0, "dome": 2.0}
SOURCE_VERIFICATION_ROOT = Path(__file__).resolve().parent / "data" / "source_verification"
BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/"
SOURCE_EVIDENCE_PATHS = {
    "play_by_play": "pbp/play_by_play_{season}.csv",
    "schedules": "schedules/games.csv",
    "rosters": "rosters/roster_{season}.csv",
    "injuries": "injuries/injuries_{season}.csv",
    "depth_charts": "depth_charts/depth_charts_{season}.csv",
    "nextgen_stats_passing": "nextgen_stats/nextgen_stats_passing_{season}.csv",
    "nextgen_stats_receiving": "nextgen_stats/nextgen_stats_receiving_{season}.csv",
    "nextgen_stats_rushing": "nextgen_stats/nextgen_stats_rushing_{season}.csv",
}

PBP_COLUMNS = (
    "season", "game_id", "play_id", "posteam", "defteam", "play_type",
    "epa", "success", "yards_gained", "qb_dropback", "pass_attempt",
    "sack", "passer_player_id", "receiver_player_id", "rusher_player_id",
    "qb_hit", "yardline_100",
)
OPTIONAL_PBP_COLUMNS = {"qb_hit", "yardline_100"}
WINDOWS = {
    "last_1": 1,
    "last_3": 3,
    "last_5": 5,
    "last_8": 8,
    "season_to_date": None,
}
UNAVAILABLE_GROUPS = {
    "weather": "No cutoff-eligible, venue-verified forecast for this game.",
    "wind": "No cutoff-eligible, venue-verified wind forecast for this game.",
    "stadium_and_roof": "Cutoff-verifiable venue, surface and roof evidence is unavailable.",
    "expected_snaps": "No authorized expected-snap estimator with eligible inputs.",
    "expected_playing_time": "No authorized expected-participation estimator with eligible inputs.",
    "starting_role_changes": "Comparable, timestamped starter-transition evidence is unavailable.",
    "next_gen_stats": "Cutoff-bound, versioned 2026 player-game NGS source is unavailable.",
    "elo": "A valid same-season rating cannot be reconstructed for this game.",
}
PARTIAL_GROUPS = {
    "defense_against_positions": "Only recorded, complete position-game aggregates are summarized.",
    "opponent_pressure": "Sack and quarterback-hit rates are not pressure rates.",
    "offensive_tendencies": "Pass and run shares exclude pace and full-game volume.",
    "target_share": "The denominator includes only passes with identified receivers.",
    "red_zone_usage": "Opportunity shares do not include expected opportunity counts.",
    "historical_matchup": "Only same-team, same-season meetings in the selected window are summarized.",
    "expected_snaps": "Historical snap averages are descriptive, not expected future snaps.",
    "expected_playing_time": "Historical snap shares are descriptive, not expected future playing time.",
    "starting_role_changes": "Depth-chart rank is projected, not a confirmed starter transition.",
    "elo": "Neutral-start, pre-week research rating; completion and publication are unverified.",
    "stadium_and_roof": "Venue metadata does not verify game-day roof or surface.",
    "season_average": "Season-to-date averages summarize prior outcomes and do not guarantee role or game context stability.",
}


def _load_staged_source_evidence(season, cutoff, staging_root=SOURCE_VERIFICATION_ROOT):
    """Best staged source records observed at or before ``cutoff``."""
    cutoff = pd.Timestamp(cutoff)
    if pd.isna(cutoff) or cutoff.tzinfo is None:
        raise ValueError("Timezone-aware cutoff required")
    cutoff = min(cutoff.tz_convert("UTC"), pd.Timestamp.now(tz="UTC"))
    candidates = {}
    for report_path in Path(staging_root).glob("*/staged_source_verification.json"):
        report = json.loads(report_path.read_text(encoding="utf-8"))
        for item in report.get("results", []):
            dataset = item.get("dataset")
            template = SOURCE_EVIDENCE_PATHS.get(dataset)
            if not template:
                continue
            expected_url = BASE_URL + template.format(season=season)
            if item.get("url") != expected_url:
                continue
            if item.get("staged_status") != "staged_verified":
                continue
            if item.get("missing_required_columns"):
                continue
            if int(item.get("duplicate_key_rows") or 0) != 0:
                continue
            retrieved = pd.to_datetime(item.get("retrieved_at_utc"), utc=True, errors="coerce")
            modified = pd.to_datetime(item.get("source_last_modified_utc"), utc=True, errors="coerce")
            if pd.isna(retrieved) or retrieved > cutoff:
                continue
            if pd.isna(modified) or modified > cutoff:
                continue
            best = candidates.get(dataset)
            if best is None or retrieved > best["retrieved_at"]:
                candidates[dataset] = {
                    "dataset": dataset,
                    "url": expected_url,
                    "content_sha256": item.get("content_sha256"),
                    "retrieved_at": retrieved,
                    "source_last_modified": modified,
                }
    return candidates


def _season_reset_elo(prior, target, teams, season):
    """Neutral-start pre-week ratings; inputs are not authenticated results."""
    if "week" not in prior.columns or "week" not in target.index:
        return {}, [], "Schedule week is unavailable."
    if target["season"] != season or not prior["season"].eq(season).all():
        raise ValueError("Cross-season Elo input")
    target_week = pd.to_numeric(target["week"], errors="raise")
    if pd.isna(target_week) or target_week < 1:
        return {}, [], "Target week is unavailable."
    weeks = pd.to_numeric(prior["week"], errors="raise")
    if weeks.isna().any() or (weeks < 1).any():
        return {}, [], "Prior schedule weeks are incomplete."
    games = prior[weeks.lt(target_week)].sort_values(["week", "kickoff_utc", "game_id"])
    ratings = {}
    counts = {}
    for _, week_games in games.groupby("week", sort=True):
        updates = {}
        for game in week_games.itertuples(index=False):
            home, away = game.home_id, game.away_id
            if pd.isna(home) or pd.isna(away) or not home or not away or home == away:
                raise ValueError("Invalid Elo game team identifiers")
            home_score, away_score = float(game.home_score), float(game.away_score)
            if not np.isfinite(home_score) or not np.isfinite(away_score) or min(home_score, away_score) < 0:
                raise ValueError("Invalid Elo game scores")
            home_rating, away_rating = ratings.get(home, 1500.0), ratings.get(away, 1500.0)
            expected = 1.0 / (1.0 + 10.0 ** ((away_rating - home_rating) / 400.0))
            actual = 1.0 if home_score > away_score else 0.0 if home_score < away_score else 0.5
            update = 24.0 * (actual - expected)
            updates[home] = updates.get(home, 0.0) + update
            updates[away] = updates.get(away, 0.0) - update
            counts[home] = counts.get(home, 0) + 1
            counts[away] = counts.get(away, 0) + 1
        for name, update in updates.items():
            ratings[name] = ratings.get(name, 1500.0) + update
    result = {name: ratings[name] for name in teams if counts.get(name, 0)}
    return result, games["game_id"].tolist(), None


def build_contextual_research_features(
    game_id, player_id, team, cutoff_utc, *, position, window="season_to_date",
    season=SERVING_SEASON, extra_sources=None,
):
    """Build labeled retrospective candidates, never inference-approved inputs.

    ``season`` must be the target game's own season; every observation comes
    from that season only. ``extra_sources`` may supply retrospective
    ``{"ngs": (frames, provenance), "depth": (frame, provenance)}``; without it
    only cutoff-bound serving sources are used.
    """
    if type(season) is not int or season < 2016:
        raise ValueError("Valid season required")
    if not isinstance(game_id, str) or not game_id.strip():
        raise ValueError("Game identifier required")
    if not isinstance(player_id, str) or not player_id.strip():
        raise ValueError("Player identifier required")
    if position not in ("QB", "RB", "WR", "TE"):
        raise ValueError("Supported player position required")
    if window not in WINDOWS:
        raise ValueError("Unsupported contextual window")
    requested_games = WINDOWS[window]
    team = normalize_team(team)
    if team is None:
        raise ValueError("Team identifier required")
    cutoff = pd.Timestamp(cutoff_utc)
    if pd.isna(cutoff) or cutoff.tzinfo is None:
        raise ValueError("Timezone-aware cutoff required")
    cutoff = cutoff.tz_convert("UTC")
    effective_cutoff = min(cutoff, pd.Timestamp.now(tz="UTC"))

    with duckdb.connect(str(database.CURRENT_DB_PATH), read_only=True) as con:
        tables = {
            row[0] for row in con.execute("""
                SELECT table_name FROM information_schema.tables
                WHERE table_schema = 'main'
            """).fetchall()
        }
        schedule_columns = {
            row[0] for row in con.execute("""
                SELECT column_name FROM information_schema.columns
                WHERE table_name = 'schedules'
            """).fetchall()
        }
        optional_schedule = [
            name for name in ("week", "stadium_id", "stadium", "roof", "surface")
            if name in schedule_columns
        ]
        schedule = con.execute("""
            SELECT season, game_id, gameday, gametime, home_team, away_team,
                   home_score, away_score, location
        """ + (", " + ", ".join(optional_schedule) if optional_schedule else "") + """
            FROM schedules WHERE season = ?
        """, [season]).df()
        manifests = con.execute("""
            SELECT source_file_sha256, source_version, retrieved_at_utc
            FROM prediction_pbp_archive_manifest WHERE season = ?
            ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC LIMIT 1
        """, [season]).fetchall()
        columns = {
            row[0] for row in con.execute("""
                SELECT column_name FROM information_schema.columns
                WHERE table_name = 'prediction_pbp_archive'
            """).fetchall()
        }
        supplement_table = con.execute("""
            SELECT COUNT(*) FROM information_schema.tables
            WHERE table_name = 'prediction_pbp_supplement_manifest'
        """).fetchone()[0]
        supplement = con.execute("""
            SELECT source_file_sha256, source_version, retrieved_at_utc
            FROM prediction_pbp_supplement_manifest WHERE season = ?
            ORDER BY retrieved_at_utc DESC, source_file_sha256 DESC LIMIT 1
        """, [season]).fetchall() if supplement_table else []
        player_games = con.execute("""
            SELECT game_id, team, attempts, completions, passing_yards,
                   carries, rushing_yards, targets, receptions, receiving_yards
            FROM player_stats
            WHERE season = ? AND player_id = ?
        """, [season, player_id]).df()
        position_games = con.execute("""
            SELECT game_id, defense_team, model_position, defense_schema_version,
                   passing_yards_allowed, passing_yards_allowed_complete,
                   rushing_yards_allowed, rushing_yards_allowed_complete,
                   receiving_yards_allowed, receiving_yards_allowed_complete,
                   targets_allowed, targets_allowed_complete
            FROM defense_actual_position
            WHERE season = ? AND model_position = ?
        """, [season, position]).df()
        snaps = con.execute("""
            SELECT game_id, team_normalized, offense_snaps, offense_pct
            FROM participation_availability
            WHERE season = ? AND player_id = ?
        """, [season, player_id]).df() if "participation_availability" in tables else None
    if player_games["game_id"].isna().any() or player_games["game_id"].duplicated().any():
        raise ValueError("Missing or duplicate player-game identifiers")
    if schedule["game_id"].isna().any() or schedule["game_id"].duplicated().any():
        raise ValueError("Missing or duplicate schedule game identifiers")
    target_rows = schedule[schedule["game_id"].eq(game_id)]
    if len(target_rows) != 1:
        raise ValueError(f"Unknown {season} game")
    target = target_rows.iloc[0]
    home = normalize_team(target["home_team"])
    away = normalize_team(target["away_team"])
    if home is None or away is None or home == away or team not in (home, away):
        raise ValueError("Invalid target matchup or team")
    opponent = away if team == home else home
    kickoff = pd.Timestamp(parse_kickoff_utc({
        "gameday": target["gameday"], "gametime": target["gametime"],
    }))
    if cutoff >= kickoff:
        raise ValueError("Feature cutoff must be before kickoff")
    if len(manifests) != 1:
        raise ValueError(f"No versioned {season} play-by-play archive")

    schedule["kickoff_utc"] = pd.to_datetime(
        schedule["gameday"].astype(str) + " " + schedule["gametime"].astype(str),
        errors="raise",
    ).dt.tz_localize(
        "America/New_York", ambiguous="raise", nonexistent="raise",
    ).dt.tz_convert("UTC")
    if schedule["kickoff_utc"].isna().any():
        raise ValueError("Missing scheduled kickoff")
    schedule["home_id"] = schedule["home_team"].map(normalize_team)
    schedule["away_id"] = schedule["away_team"].map(normalize_team)
    prior = schedule[
        schedule["game_id"].ne(game_id)
        & schedule["kickoff_utc"].lt(effective_cutoff)
        & schedule["home_score"].notna()
        & schedule["away_score"].notna()
    ].copy()
    completed_prior_games = set(prior["game_id"])
    source_evidence = _load_staged_source_evidence(season, effective_cutoff)

    archive = load_filtered_plays(
        season, columns=PBP_COLUMNS, database_path=database.CURRENT_DB_PATH,
    )
    digest, source_version, retrieved = manifests[0]
    if (
        archive.source.data_version != str(digest)[:12]
        or archive.source.source_version != str(source_version)
        or archive.source.retrieved_at_utc != str(retrieved)
    ):
        raise ValueError("Play-by-play archive version changed during construction")
    plays = archive.plays.copy()
    missing_columns = set(PBP_COLUMNS) - OPTIONAL_PBP_COLUMNS - set(plays.columns)
    if missing_columns:
        raise ValueError(f"Missing play columns: {sorted(missing_columns)}")
    if plays["season"].isna().any() or not plays["season"].eq(season).all():
        raise ValueError("Cross-season play-by-play data")
    if plays.duplicated(["game_id", "play_id"]).any():
        raise ValueError("Duplicate play identifiers")
    for column in OPTIONAL_PBP_COLUMNS:
        if column not in plays:
            plays[column] = pd.NA
    plays = plays.merge(
        prior[["game_id", "home_id", "away_id"]],
        on="game_id", how="inner", validate="many_to_one",
    )
    plays["offense_id"] = plays["posteam"].map(normalize_team)
    plays["defense_id"] = plays["defteam"].map(normalize_team)
    valid_teams = (
        ((plays["offense_id"] == plays["home_id"])
         & (plays["defense_id"] == plays["away_id"]))
        | ((plays["offense_id"] == plays["away_id"])
           & (plays["defense_id"] == plays["home_id"]))
    )
    if not valid_teams.all():
        raise ValueError("Play and schedule team identities disagree")

    def select_games(frame):
        frame = frame.sort_values(["kickoff_utc", "game_id"])
        return frame.tail(requested_games) if requested_games is not None else frame

    def team_schedule(team_id):
        return prior[prior["home_id"].eq(team_id) | prior["away_id"].eq(team_id)]

    team_games = team_schedule(team)
    opponent_games = team_schedule(opponent)
    selected_team_games = select_games(team_games)
    selected_opponent_games = select_games(opponent_games)
    position_games["defense_id"] = position_games["defense_team"].map(normalize_team)
    position_games = position_games[
        position_games["defense_id"].eq(opponent)
        & position_games["game_id"].isin(selected_opponent_games["game_id"])
    ].copy()
    if position_games["game_id"].isna().any() or position_games["game_id"].duplicated().any():
        raise ValueError("Missing or duplicate position-defense game identifiers")
    player_games["team_id"] = player_games["team"].map(normalize_team)
    player_game_ids = set(player_games.loc[
        player_games["team_id"].eq(team)
        & player_games["game_id"].isin(team_games["game_id"]), "game_id"
    ])
    selected_player_games = select_games(
        team_games[team_games["game_id"].isin(player_game_ids)]
    )
    player_prior_games = player_games[
        player_games["game_id"].isin(prior["game_id"])
    ].copy()
    season_average_metrics = (
        ("season_avg_passing_attempts", "attempts", "Player 2026 season-to-date passing attempts average before cutoff."),
        ("season_avg_passing_yards", "passing_yards", "Player 2026 season-to-date passing yards average before cutoff."),
        ("season_avg_rushing_attempts", "carries", "Player 2026 season-to-date rushing attempts average before cutoff."),
        ("season_avg_rushing_yards", "rushing_yards", "Player 2026 season-to-date rushing yards average before cutoff."),
        ("season_avg_targets", "targets", "Player 2026 season-to-date targets average before cutoff."),
        ("season_avg_receptions", "receptions", "Player 2026 season-to-date receptions average before cutoff."),
        ("season_avg_receiving_yards", "receiving_yards", "Player 2026 season-to-date receiving yards average before cutoff."),
    )
    matchup_games = player_games[player_games["team_id"].eq(team)].merge(
        selected_player_games[["game_id", "home_id", "away_id"]],
        on="game_id", how="inner", validate="one_to_one",
    )
    matchup_games = matchup_games[
        matchup_games["home_id"].eq(opponent) | matchup_games["away_id"].eq(opponent)
    ]
    offense_all = plays[plays["offense_id"].eq(team)]
    defense_all = plays[plays["defense_id"].eq(opponent)]
    offense = offense_all[offense_all["game_id"].isin(selected_team_games["game_id"])]
    defense = defense_all[defense_all["game_id"].isin(selected_opponent_games["game_id"])]
    player_team_plays = offense_all[
        offense_all["game_id"].isin(selected_player_games["game_id"])
    ]

    def game_coverage(selected, available):
        selected_ids = set(selected["game_id"])
        with_plays = set(available["game_id"])
        return {
            "requested_game_count": requested_games,
            "selected_game_count": len(selected_ids),
            "games_with_plays": len(selected_ids & with_plays),
            "complete": bool(selected_ids)
            and (requested_games is None or len(selected_ids) >= requested_games)
            and selected_ids.issubset(with_plays),
        }

    coverage = {
        "opponent": game_coverage(selected_opponent_games, defense),
        "team": game_coverage(selected_team_games, offense),
        "player": game_coverage(selected_player_games, player_team_plays),
    }
    features = []

    def add(feature_id, group, definition, value, source, version, games,
            sample_count, possible_count, transformation, *,
            source_timestamp=None, missing_reason=None, windowed=None):
        coverage_key = (
            "opponent" if group in (
                "opponent_defense", "defense_against_positions",
                "defensive_epa", "opponent_pressure",
            )
            else "team" if group in ("offensive_epa", "offensive_tendencies")
            else "player" if group in (
                "target_share", "red_zone_usage", "historical_matchup",
                "expected_snaps", "expected_playing_time",
            )
            else None
        )
        is_windowed = bool(coverage_key) if windowed is None else windowed
        window_coverage = coverage.get(coverage_key) if coverage_key else None
        status = (
            "missing" if sample_count == 0
            else "partial" if sample_count < possible_count
            or (window_coverage is not None and not window_coverage["complete"])
            else "available"
        )
        source_dataset = source
        evidence_dataset = None
        if source_dataset.startswith("prediction_pbp_archive"):
            evidence_dataset = "play_by_play"
        elif source_dataset == "participation_availability":
            evidence_dataset = "play_by_play"
        elif source_dataset == "player_stats":
            evidence_dataset = "player_stats"
        elif source_dataset == "schedules":
            evidence_dataset = "schedules"
        elif source_dataset == "staged_depth_charts":
            evidence_dataset = "depth_charts"
        elif source_dataset == "nflverse_ngs":
            evidence_dataset = (
                "nextgen_stats_passing" if feature_id.startswith("ngs_passing_")
                else "nextgen_stats_receiving" if feature_id.startswith("ngs_receiving_")
                else "nextgen_stats_rushing" if feature_id.startswith("ngs_rushing_")
                else None
            )
        evidence = source_evidence.get(evidence_dataset) if evidence_dataset else None
        source_time = source_timestamp
        if source_time is None and evidence is not None:
            source_time = evidence["source_last_modified"].isoformat()
        if source_time is None and source.startswith("prediction_pbp_archive"):
            source_time = str(retrieved)
        source_ids = sorted(set(games))
        requires_completed_prior_games = group not in {
            "home_field", "weather", "wind", "stadium_and_roof", "starting_role_changes",
        }
        lineage_ok = (
            set(source_ids).issubset(completed_prior_games)
            if requires_completed_prior_games else True
        )
        pregame_feature_eligible = bool(
            value is not None
            and evidence is not None
            and (
                not requires_completed_prior_games
                or (source_ids and lineage_ok and game_id not in source_ids)
            )
        )
        features.append({
            "feature_id": feature_id,
            "feature_group": group,
            "definition": definition,
            "source_dataset": source,
            "source_version": version,
            "source_timestamp_utc": source_time,
            "season": season,
            "game_id": game_id,
            "player_id": player_id,
            "position": position,
            "team_id": team,
            "opponent_id": opponent,
            "observation_cutoff_utc": effective_cutoff.isoformat(),
            "transformation_lineage": transformation,
            "source_game_ids": source_ids,
            "sample_count": sample_count,
            "possible_count": possible_count,
            "missing_status": status,
            "missing_reason": (
                missing_reason or "No valid observations in the selected window."
            ) if value is None else None,
            "window": window if is_windowed else None,
            "window_coverage": window_coverage,
            "value": value,
            "eligibility_classification": (
                "prospective_shadow_authenticated"
                if pregame_feature_eligible
                else "retrospective_unverified"
            ),
            "chronological_training_eligible": False,
            "pregame_feature_eligible": pregame_feature_eligible,
            "consumed_by_trained_model": False,
        })

    pbp_version = f"{source_version}:{digest}"
    pbp_lineage = (
        f"{season} prior scheduled games; {archive.source.filter_version}; "
        f"archive retrieved {retrieved}; completion/publication unverified"
    )
    supplement_version = None
    supplement_lineage = None
    if any(column not in columns and plays[column].notna().any()
           for column in OPTIONAL_PBP_COLUMNS):
        if (
            len(supplement) != 1
            or archive.supplement_data_version != str(supplement[0][0])[:12]
        ):
            raise ValueError("Supplemental play-by-play version is unverified")
        supplement_version = (
            f"{pbp_version};{supplement[0][1]}:{supplement[0][0]}"
        )
        supplement_lineage = (
            f"{pbp_lineage}; supplement retrieved {supplement[0][2]}"
        )

    def mean(feature_id, group, definition, frame, column, transform=None,
             *, source="prediction_pbp_archive", version=pbp_version,
             lineage=pbp_lineage):
        values = pd.to_numeric(frame[column], errors="raise").astype(float)
        known = values.notna() & np.isfinite(values)
        values = values.where(known)
        if transform is not None:
            values = transform(values).where(known)
        valid = values.notna()
        add(
            feature_id, group, definition,
            float(values[valid].mean()) if valid.any() else None,
            source, version,
            frame.loc[valid, "game_id"].tolist(), int(valid.sum()), len(frame),
            lineage,
        )

    mean("opponent_yards_allowed_per_play", "opponent_defense",
         "Mean yards gained per eligible play against the opponent.", defense, "yards_gained")
    mean("opponent_success_allowed", "opponent_defense",
         "Mean recorded offensive success against the opponent.", defense, "success")
    mean("opponent_explosive_rate", "opponent_defense",
         "Share of eligible opponent plays gaining at least 20 yards.", defense,
         "yards_gained", lambda value: value.ge(20).astype(float))
    for metric in (
        "passing_yards_allowed", "rushing_yards_allowed",
        "receiving_yards_allowed", "targets_allowed",
    ):
        values = pd.to_numeric(position_games[metric], errors="raise").astype(float)
        valid = (
            position_games[f"{metric}_complete"].eq(True)
            & values.notna() & np.isfinite(values)
        )
        versions = sorted(set(position_games.loc[valid, "defense_schema_version"].dropna()))
        if valid.any() and (
            len(versions) != 1
            or position_games.loc[valid, "defense_schema_version"].isna().any()
            or position_games.loc[valid, "defense_schema_version"].astype(str).str.strip().eq("").any()
        ):
            raise ValueError("Position-defense source version is missing or inconsistent")
        version = f"{versions[0]};data:unversioned" if versions else "unavailable"
        add(
            f"opponent_position_{metric}", "defense_against_positions",
            f"Mean {metric.replace('_', ' ')} per recorded complete {position} game.",
            float(values[valid].mean()) if valid.any() else None,
            "defense_actual_position", version,
            position_games.loc[valid, "game_id"].tolist(), int(valid.sum()),
            len(selected_opponent_games),
            "Prior same-season full-game position aggregates from player_stats; "
            "includes garbage time; publication and completion unverified",
        )
    for metric in (
        "attempts", "completions", "passing_yards", "carries",
        "rushing_yards", "targets", "receptions", "receiving_yards",
    ):
        values = pd.to_numeric(matchup_games[metric], errors="raise").astype(float)
        valid = values.notna() & np.isfinite(values)
        add(
            f"player_matchup_{metric}_per_game", "historical_matchup",
            f"Mean {metric.replace('_', ' ')} per recorded matchup for this team.",
            float(values[valid].mean()) if valid.any() else None,
            "player_stats", "data:unversioned",
            matchup_games.loc[valid, "game_id"].tolist(), int(valid.sum()),
            len(matchup_games),
            "Prior same-season full-game player records versus this opponent "
            "with the selected team; includes garbage time; "
            "publication and completion unverified",
        )
    for frame, group, prefix in (
        (defense, "defensive_epa", "opponent_epa_allowed"),
        (offense, "offensive_epa", "team_epa"),
    ):
        for suffix, subset in (
            ("overall", frame),
            ("passing", frame[frame["play_type"].eq("pass")]),
            ("rushing", frame[frame["play_type"].eq("run")]),
        ):
            mean(f"{prefix}_{suffix}", group,
                 f"Mean EPA per eligible {suffix} play.", subset, "epa")
    for play_type in ("pass", "run"):
        indicator = f"{play_type}_indicator"
        offense = offense.assign(**{
            indicator: offense["play_type"].eq(play_type).astype(float).where(
                offense["play_type"].notna()
            ),
        })
        mean(f"team_{play_type}_rate", "offensive_tendencies",
             f"Share of eligible team plays classified as {play_type}.",
             offense, indicator)

    dropbacks = defense[
        defense["qb_dropback"].eq(1)
        | defense["pass_attempt"].eq(1)
        | defense["sack"].eq(1)
    ]
    for column in ("sack", "qb_hit"):
        from_supplement = column not in columns and supplement_version is not None
        mean(f"opponent_{column}_rate", "opponent_pressure",
             f"Recorded {column} rate on opponent defensive dropbacks; not pressure rate.",
             dropbacks, column,
             source=("prediction_pbp_archive+prediction_pbp_supplement"
                     if from_supplement else "prediction_pbp_archive"),
             version=supplement_version if from_supplement else pbp_version,
             lineage=supplement_lineage if from_supplement else pbp_lineage)

    def opportunity_share(feature_id, group, definition, frame, identity_column,
                          *, red_zone=False):
        unknown_yardlines = 0
        if red_zone:
            yardline = pd.to_numeric(frame["yardline_100"], errors="raise")
            unknown_yardlines = int((~yardline.between(1, 99)).sum())
            frame = frame[yardline.between(1, 20)]
        identity = frame[identity_column].astype("string").str.strip()
        valid = identity.notna() & identity.ne("")
        observed = identity[valid]
        version = pbp_version
        lineage = pbp_lineage
        source = "prediction_pbp_archive+player_stats"
        if red_zone and "yardline_100" not in columns and supplement_version:
            version = supplement_version
            lineage = supplement_lineage
            source = "prediction_pbp_archive+prediction_pbp_supplement+player_stats"
        elif red_zone and "yardline_100" not in columns:
            version = f"{version};supplement:unavailable"
            source = "prediction_pbp_archive+prediction_pbp_supplement+player_stats"
        add(
            feature_id, group, definition,
            float(observed.eq(player_id).mean()) if len(observed) else None,
            source, f"{version};player_stats:unversioned",
            frame.loc[valid, "game_id"].tolist(), len(observed),
            len(frame) + unknown_yardlines,
            f"{lineage}; prior same-team player-game records are unversioned",
        )

    passes = player_team_plays[player_team_plays["pass_attempt"].eq(1)]
    runs = player_team_plays[player_team_plays["play_type"].eq("run")]
    opportunity_share(
        "player_target_share", "target_share",
        "Share of identified team pass targets in the player's prior team games.",
        passes, "receiver_player_id",
    )
    for feature_id, frame, identity in (
        ("player_red_zone_pass_share", passes, "passer_player_id"),
        ("player_red_zone_target_share", passes, "receiver_player_id"),
        ("player_red_zone_rush_share", runs, "rusher_player_id"),
    ):
        opportunity_share(
            feature_id, "red_zone_usage",
            "Share of identified team opportunities inside the opponent's 20-yard line.",
            frame, identity, red_zone=True,
        )

    latest = team_games.sort_values("kickoff_utc").tail(1)
    rest = (
        (pd.Timestamp(target["gameday"]).date()
         - pd.Timestamp(latest.iloc[0]["gameday"]).date()).days
        if not latest.empty else None
    )
    schedule_lineage = "Unversioned schedule; completion and publication unverified"
    add("team_rest_days", "rest_days", "Calendar days since the team's prior recorded game.",
        rest, "schedules", "unversioned", latest["game_id"].tolist(),
        len(latest), 1, schedule_lineage)
    for feature_id, column, definition in season_average_metrics:
        values = pd.to_numeric(player_prior_games[column], errors="coerce").astype(float)
        valid = values.notna() & np.isfinite(values)
        add(
            feature_id, "season_average", definition,
            float(values[valid].mean()) if valid.any() else None,
            "player_stats", "publisher_verified_player_stats",
            player_prior_games.loc[valid, "game_id"].tolist(),
            int(valid.sum()), len(player_prior_games),
            "Completed same-season prior player-game observations before cutoff; no previous-season fallback.",
            missing_reason="No completed same-season prior observations for this metric.",
            windowed=False,
        )
    location = target["location"]
    for label in ("home", "away", "neutral"):
        known = location in ("Home", "Neutral")
        value = None if not known else int(
            (label == "neutral" and location == "Neutral")
            or (label == "home" and location == "Home" and team == home)
            or (label == "away" and location == "Home" and team == away)
        )
        add(f"{label}_indicator", "home_field", f"Scheduled {label} indicator.",
            value, "schedules", "unversioned", [game_id], int(known), 1,
            schedule_lineage)

    snap_rows = pd.DataFrame()
    if snaps is not None:
        snaps["team_id"] = snaps["team_normalized"].map(normalize_team)
        snap_rows = snaps[
            snaps["team_id"].eq(team)
            & snaps["game_id"].isin(selected_player_games["game_id"])
        ]
        if snap_rows["game_id"].isna().any() or snap_rows["game_id"].duplicated().any():
            raise ValueError("Missing or duplicate snap observation identifiers")
    for metric, feature, group, definition in (
        ("offense_snaps", "prior_offensive_snaps_mean", "expected_snaps",
         "Mean recorded offensive snaps in selected prior player games; not expected snaps."),
        ("offense_pct", "prior_offensive_snap_share_mean", "expected_playing_time",
         "Mean recorded offensive snap share in selected prior player games; not expected playing time."),
    ):
        values = (
            pd.to_numeric(snap_rows[metric], errors="raise").astype(float)
            if not snap_rows.empty else pd.Series(dtype=float)
        )
        valid = values.notna() & np.isfinite(values) & values.ge(0)
        if metric == "offense_pct":
            valid &= values.le(1)
        add(
            feature, group, definition, float(values[valid].mean()) if valid.any() else None,
            "participation_availability", "data:unversioned",
            snap_rows.loc[valid, "game_id"].tolist() if not snap_rows.empty else [],
            int(valid.sum()), len(selected_player_games),
            "Prior same-team same-season snap observations; completion and publication unverified",
            missing_reason="No valid same-team same-season prior-game snap observations.",
        )
    for feature, group in (
        ("expected_offensive_snap_count", "expected_snaps"),
        ("expected_offensive_snap_share", "expected_playing_time"),
    ):
        add(feature, group, "Unavailable model-based expected workload.", None,
            "no_authorized_estimator", "unavailable", [], 0, 1,
            "No eligible workload estimator; observed workload is not substituted.",
            missing_reason=UNAVAILABLE_GROUPS[group])

    import contextual_extra_sources as extra

    role_value, role_time, previous_role = None, None, None
    role_version = "unavailable"
    role_lineage = (
        "Team depth-chart snapshot at or before the cutoff; GSIS player, team and "
        "position match; game-day status unverified"
    )
    role_reason = "A depth-chart snapshot at or before the cutoff is unavailable."
    depth, depth_provenance = None, None
    if extra_sources is not None and "depth" in extra_sources:
        depth, depth_provenance = extra_sources["depth"]
    elif season == SERVING_SEASON:
        from player_dashboard_players import load_upcoming_sources

        try:
            frames, provenance, _ = load_upcoming_sources(season, effective_cutoff)
            depth = extra.normalize_depth(frames["depth_charts"], season)
            depth_provenance = {
                "sha256": provenance["depth_charts"]["content_sha256"],
                "retrieved_at_utc": provenance["depth_charts"]["retrieved_at"],
            }
        except (ValueError, OSError, KeyError) as exc:
            role_reason = f"Depth-chart snapshot unavailable: {exc}"
    snapshot_time = None
    if depth is not None:
        role_value, snapshot_time = extra.depth_rank_as_of(
            depth, team, player_id, position, effective_cutoff,
        )
        role_version = f'depth_charts:{depth_provenance["sha256"]}'
        role_time = str(snapshot_time) if snapshot_time is not None else None
        role_lineage += f'; history retrieved {depth_provenance["retrieved_at_utc"]}'
        role_reason = (
            "The player is not listed at this position in the latest snapshot."
            if snapshot_time is not None else "No team snapshot exists at or before the cutoff."
        )
        appearances = team_games[team_games["game_id"].isin(player_game_ids)].sort_values(
            ["kickoff_utc", "game_id"]).tail(1)
        if not appearances.empty:
            previous_cutoff = appearances.iloc[0]["kickoff_utc"] - pd.Timedelta(minutes=CUTOFF_MINUTES)
            previous_role, _ = extra.depth_rank_as_of(
                depth, team, player_id, position, min(previous_cutoff, effective_cutoff),
            )
    add(
        "current_projected_depth_rank", "starting_role_changes",
        "Depth-chart rank of the selected player in the team's latest snapshot at or "
        "before the cutoff; not a confirmed start.",
        role_value, "staged_depth_charts", role_version,
        [game_id], int(role_value is not None), 1, role_lineage,
        source_timestamp=role_time, missing_reason=role_reason,
    )
    change = (
        role_value - previous_role
        if role_value is not None and previous_role is not None else None
    )
    add(
        "depth_rank_change_since_prior_game", "starting_role_changes",
        "Depth-chart rank at the cutoff minus the rank at the cutoff of the player's "
        "previous same-team appearance; positive means a lower role.",
        change, "staged_depth_charts", role_version, [], int(change is not None), 1,
        role_lineage, source_timestamp=role_time,
        missing_reason="No prior same-team appearance or no listed rank at one of the two cutoffs.",
    )
    roof_raw = target["roof"] if "roof" in target.index else None
    roof_class = (
        ROOF_CLASSES.get(str(roof_raw).strip().lower())
        if roof_raw is not None and pd.notna(roof_raw)
        else None
    )

    roof_games = [game_id] if roof_class is not None else []
    roof_source = "schedules"
    roof_version = "unversioned"
    roof_transformation = (
        "Schedule roof value mapped to a static venue class; "
        "schedule publication unverified."
    )

    # Same-season static venue classification fallback.
    # Do not infer game-day roof position.
    if (
        roof_class is None
        and season == SERVING_SEASON
        and {"stadium_id", "stadium", "roof"}.issubset(prior.columns)
        and {"stadium_id", "stadium"}.issubset(target.index)
        and pd.notna(target["stadium_id"])
        and pd.notna(target["stadium"])
    ):
        venue_history = prior.loc[
            prior["stadium_id"].eq(target["stadium_id"])
            & prior["stadium"].eq(target["stadium"])
            & prior["season"].eq(season)
            & prior["game_id"].ne(game_id)
            & (
                prior["kickoff_utc"] + pd.Timedelta(hours=24)
            ).le(effective_cutoff)
            & prior["roof"].notna()
        ].copy()

        venue_history["encoded_roof"] = (
            venue_history["roof"]
            .astype(str)
            .str.strip()
            .str.lower()
            .map(ROOF_CLASSES)
        )

        classes = venue_history["encoded_roof"].dropna().unique()

        if (
            len(venue_history) >= 2
            and venue_history["encoded_roof"].notna().all()
            and len(classes) == 1
        ):
            roof_class = float(classes[0])
            roof_games = sorted(
                venue_history["game_id"].astype(str).unique()
            )
            roof_source = "same_season_venue_roof_research"
            roof_version = "unversioned_experimental"
            roof_transformation = (
                "Consistent static roof classification from "
                "prior same-season scored games at the exact "
                "stadium ID and name. Conservative 24-hour "
                "kickoff buffer applied. Publication and completion "
                "timestamps are not independently authenticated. "
                "Experimental use only; game-day roof position "
                "is not inferred."
            )

    add(
        "venue_roof_class", "stadium_and_roof",
        "Scheduled-venue roof class: 0 open-air, "
        "1 retractable (open or closed), 2 fixed dome; "
        "game-day roof position is not used.",
        roof_class, roof_source, roof_version, roof_games,
        int(roof_class is not None), 1,
        roof_transformation,
        missing_reason=(
            "No valid schedule roof value or consistent "
            "eligible same-season venue classification."
        ),
    )

    add(
        "confirmed_starting_role_change", "starting_role_changes",
        "Confirmed starting-role transition; unavailable without comparable verified announcements.",
        None, "confirmed_starting_announcements", "unavailable", [], 0, 1,
        "Depth rank does not establish a confirmed start or a comparable transition.",
        missing_reason=UNAVAILABLE_GROUPS["starting_role_changes"],
    )

    rating_values, rating_games, elo_reason = _season_reset_elo(
        prior, target, (team, opponent), season,
    )
    for label, team_id in (("team", team), ("opponent", opponent)):
        value = rating_values.get(team_id)
        add(
            f"{label}_season_reset_elo", "elo",
            f"{label.title()} pre-week Elo from same-season results, neutral 1500 start, "
            "K=24 and scale=400; for 2026 games it is the separate 2026-only rating.",
            value, "schedules", "season-reset-neutral-preweek-elo-v1",
            rating_games, len(rating_games) if value is not None else 0, len(rating_games),
            "Same-season prior-week game results only; ties score 0.5; "
            "unverified final-result publication and completion; not the frozen historical Elo",
            missing_reason=elo_reason or "No prior same-season games for this team.",
        )

    forecast = None
    forecast_reason = UNAVAILABLE_GROUPS["weather"]
    forecast_tables = {"game_weather_forecasts", "weather_forecast_manifest", "game_weather_forecast_hourly"}
    if season == SERVING_SEASON and forecast_tables.issubset(tables):
        from weather_forecast_eligibility import load_latest_eligible_forecasts

        eligible = load_latest_eligible_forecasts(
            database_path=database.CURRENT_DB_PATH, as_of=effective_cutoff,
        )
        matching = eligible[eligible["game_id"].eq(game_id)]
        if len(matching) > 1:
            raise ValueError("Multiple latest eligible forecasts for target game")
        if len(matching) == 1:
            forecast_id = matching.iloc[0]["forecast_id"]
            with duckdb.connect(str(database.CURRENT_DB_PATH), read_only=True) as con:
                forecast_rows = con.execute("""
                    SELECT f.*, m.response_sha256
                    FROM game_weather_forecasts f
                    JOIN weather_forecast_manifest m
                      ON f.game_id = m.game_id AND f.forecast_id = m.forecast_id
                    WHERE f.season = ? AND f.game_id = ? AND f.forecast_id = ?
                """, [season, game_id, forecast_id]).df()
            if len(forecast_rows) != 1:
                raise ValueError("Eligible forecast identity is missing or duplicated")
            forecast = forecast_rows.iloc[0]
            retrieved_at = pd.Timestamp(forecast["retrieved_at_utc"])
            if (
                retrieved_at.tzinfo is None
                or retrieved_at.tz_convert("UTC") > effective_cutoff
                or retrieved_at != pd.Timestamp(matching.iloc[0]["retrieved_at_utc"])
                or pd.Timestamp(forecast["kickoff_utc"]) != kickoff
                or forecast["weather_data_type"] != "live_forecast"
            ):
                raise ValueError("Eligible forecast changed or is not cutoff-compatible")
            forecast_reason = "Forecast variable is missing or non-finite."
    for feature, group, column, definition in (
        ("forecast_temperature_f", "weather", "average_temperature_f", "Forecast game-window mean temperature in Fahrenheit."),
        ("forecast_humidity_pct", "weather", "average_humidity_pct", "Forecast game-window mean relative humidity percent."),
        ("forecast_precipitation_mm", "weather", "total_precipitation_mm", "Forecast total game-window precipitation in millimeters."),
        ("forecast_wind_mph", "wind", "average_wind_mph", "Forecast game-window mean sustained wind in mph."),
        ("forecast_gust_mph", "wind", "maximum_gust_mph", "Forecast maximum game-window gust in mph."),
    ):
        raw = forecast[column] if forecast is not None else None
        value = float(raw) if raw is not None and pd.notna(raw) and np.isfinite(float(raw)) else None
        if value is not None and (
            (column == "average_humidity_pct" and not 0 <= value <= 100)
            or (column in ("total_precipitation_mm", "average_wind_mph", "maximum_gust_mph") and value < 0)
        ):
            value = None
        version = str(forecast["response_sha256"]) if forecast is not None else "unavailable"
        timestamp = pd.Timestamp(forecast["retrieved_at_utc"]).isoformat() if forecast is not None else None
        add(
            feature, group, definition, value, "game_weather_forecasts", version,
            [game_id] if value is not None else [], int(value is not None), 1,
            "Existing forecast eligibility checks source, venue, coverage and cutoff; "
            "database row and metadata-snapshot authenticity are not independently established.",
            source_timestamp=timestamp, missing_reason=forecast_reason,
        )

    venue = None
    venue_reason = UNAVAILABLE_GROUPS["stadium_and_roof"]
    if {"stadium_id", "stadium"}.issubset(target.index):
        from stadium_registry import resolve_stadium

        if pd.notna(target["stadium_id"]) and pd.notna(target["stadium"]):
            candidate = resolve_stadium(str(target["stadium_id"]), str(target["stadium"]))
            if candidate and candidate.get("verification_status") == "verified":
                verified_date = pd.to_datetime(candidate.get("verification_date"), utc=True, errors="coerce")
                if pd.notna(verified_date) and verified_date + pd.Timedelta(days=2) <= effective_cutoff:
                    venue = candidate
    for feature, column, definition in (
        ("venue_physical_id", "physical_venue_id", "Verified venue metadata physical identifier."),
        ("venue_roof_type", "verified_roof_type", "Verified venue roof construction type, not game-day roof position."),
        ("venue_elevation_ft", "elevation_ft", "Recorded venue elevation in feet; may be approximate."),
    ):
        raw = venue.get(column) if venue is not None else None
        value = None if raw is None or pd.isna(raw) or str(raw).strip() == "" else str(raw)
        add(
            feature, "stadium_and_roof", definition, value, "stadium_metadata",
            "verified metadata; file version not bound to target schedule", [game_id] if value else [],
            int(value is not None), 1,
            "Exact schedule stadium ID/name match; verification date precedes cutoff; "
            "schedule row publication is not authenticated.",
            source_timestamp=str(venue["verification_date"]) if venue else None,
            missing_reason=venue_reason,
        )
    for feature, definition in (
        ("game_surface", "Verified current game playing surface."),
        ("game_roof_position", "Verified game-day open or closed roof position."),
    ):
        add(feature, "stadium_and_roof", definition, None, "game_venue_evidence",
            "unavailable", [], 0, 1, "Game-day metadata has no authenticated pregame evidence.",
            missing_reason=venue_reason)

    ngs_frames, ngs_provenance = None, None
    ngs_reason = UNAVAILABLE_GROUPS["next_gen_stats"]
    if extra_sources is not None and "ngs" in extra_sources:
        ngs_frames, ngs_provenance = extra_sources["ngs"]
    elif season == SERVING_SEASON:
        try:
            ngs_frames, ngs_provenance = extra.load_ngs(season)
            if pd.Timestamp(ngs_provenance["retrieved_at_utc"]) > effective_cutoff:
                ngs_frames = None
                ngs_reason = "The stored NGS snapshot was retrieved after the cutoff."
        except (OSError, ValueError, KeyError) as exc:
            ngs_reason = f"NGS source unavailable: {exc}"
    target_week = int(target["week"]) if "week" in target.index and pd.notna(target["week"]) else None
    ngs = (
        extra.ngs_values(ngs_frames, player_id, target_week, position, requested_games)
        if ngs_frames is not None and target_week is not None else {}
    )
    ngs_version = (
        ";".join(f"{k}:{v}" for k, v in sorted(ngs_provenance["sha256"].items()))
        if ngs_provenance else "unavailable"
    )
    for stat_type in extra.NGS_TYPES_BY_POSITION[position]:
        for metric in extra.NGS_COLUMNS[stat_type]:
            value, weeks = ngs.get((stat_type, metric), (None, []))
            add(
                f"ngs_{stat_type}_{metric}", "next_gen_stats",
                f"Mean {stat_type} {metric} over the player's earlier same-season NGS weeks.",
                value, "nflverse_nextgen_stats", ngs_version, [], len(weeks),
                requested_games or max(len(weeks), 1),
                "Earlier-week NGS rows only; weeks without a row are skipped; "
                "publication time unverified; no previous-season rows.",
                source_timestamp=ngs_provenance["retrieved_at_utc"] if ngs_provenance else None,
                missing_reason=ngs_reason if not ngs else "No earlier NGS weeks for this player.",
                windowed=True,
            )

    group_status = {
        group: (
            "partial_research_only"
            if any(row["feature_group"] == group and row["value"] is not None for row in features)
            else "unavailable"
        )
        for group in dict.fromkeys(row["feature_group"] for row in features)
    }
    unavailable_groups = {
        group: "; ".join(dict.fromkeys(
            row["missing_reason"] for row in features if row["feature_group"] == group
        ))
        for group, status in group_status.items() if status == "unavailable"
    }
    return {
        "version": VERSION,
        "features": features,
        "source_retrieved_at_utc": str(retrieved),
        "window": window,
        "window_coverage": coverage,
        "group_status": group_status,
        "unavailable_groups": unavailable_groups,
        "partial_groups": {
            group: reason for group, reason in PARTIAL_GROUPS.items()
            if group_status.get(group) == "partial_research_only"
        },
        "research_only": True,
        "player_team_membership_verified": False,
        "source_publication_verified": False,
        "source_completion_verified": False,
        "contextual_inference_authorized": False,
    }
