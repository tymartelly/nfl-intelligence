"""Read-only dashboard player selection."""

import hashlib
import json
from pathlib import Path

import duckdb
import pandas as pd

from player_dashboard_config import (
    DB_PATH,
    POSITIONS,
    SUPPORTED_SEASONS,
)

from team_identity import normalize_team

VERSION = "1.0.0"

SOURCE_ROOT = Path(__file__).resolve().parent
STAGING_ROOT = SOURCE_ROOT / "data" / "source_verification"
SOURCE_PATHS = {
    "rosters": "rosters/roster_{season}.csv",
    "depth_charts": "depth_charts/depth_charts_{season}.csv",
    "injuries": "injuries/injuries_{season}.csv",
}
BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/"


_CSV_CACHE = {}


def _read_verified_csv(path, digest):
    """Parse a staged CSV once per verified content digest."""
    key = (str(path), digest)
    if key not in _CSV_CACHE:
        if len(_CSV_CACHE) >= 16:
            _CSV_CACHE.clear()
        _CSV_CACHE[key] = pd.read_csv(path, low_memory=False)
    return _CSV_CACHE[key]


def load_upcoming_sources(season, cutoff, staging_root=STAGING_ROOT):
    """Load verified locally staged source bytes observed before the cutoff."""
    cutoff = pd.Timestamp(cutoff)
    if pd.isna(cutoff) or cutoff.tzinfo is None:
        raise ValueError("A timezone-aware game cutoff is required")
    as_of = min(cutoff.tz_convert("UTC"), pd.Timestamp.now(tz="UTC"))
    candidates = {name: [] for name in SOURCE_PATHS}
    for report_path in Path(staging_root).glob("*/staged_source_verification.json"):
        with report_path.open(encoding="utf-8") as file:
            report = json.load(file)
        for item in report["results"]:
            name = item.get("dataset")
            if name not in candidates:
                continue
            if item.get("url") != BASE_URL + SOURCE_PATHS[name].format(season=season):
                continue
            retrieved = pd.to_datetime(item.get("retrieved_at_utc"), utc=True, errors="coerce")
            if pd.notna(retrieved) and retrieved <= as_of:
                candidates[name].append((retrieved, report_path, item))

    frames, provenance = {}, {}
    for name, entries in candidates.items():
        if not entries:
            raise ValueError(f"No {name} snapshot retrieved before the game cutoff")
        retrieved, report_path, item = max(entries, key=lambda entry: (entry[0], str(entry[1])))
        expected_url = BASE_URL + SOURCE_PATHS[name].format(season=season)
        if item.get("url") != expected_url or item.get("staged_status") != "staged_verified":
            raise ValueError(f"Latest {name} snapshot failed source verification")
        path = report_path.parent / "staged" / f"{name}.csv"
        with path.open("rb") as file:
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        if digest != item.get("content_sha256"):
            raise ValueError(f"{name} snapshot fingerprint mismatch")
        frames[name] = _read_verified_csv(path, digest).copy()
        provenance[name] = {
            "url": expected_url,
            "retrieved_at": retrieved.isoformat(),
            "modified_at": item.get("source_last_modified_utc"),
            "content_sha256": digest,
        }
    return frames, provenance, as_of


def build_upcoming_player_population(season, week, teams, position, frames, provenance, as_of):
    """Join weekly roster, depth and injury reports by team and GSIS ID."""
    rosters = frames["rosters"].copy()
    depth = frames["depth_charts"].copy()
    injuries = frames["injuries"].copy()
    required = {
        "rosters": (rosters, {"season", "week", "team", "gsis_id", "full_name", "position", "status"}),
        "depth_charts": (depth, {"dt", "team", "gsis_id", "pos_abb", "pos_slot", "pos_rank"}),
        "injuries": (injuries, {"season", "week", "team", "gsis_id", "report_status"}),
    }
    for name, (frame, columns) in required.items():
        missing = columns - set(frame.columns)
        if missing:
            raise ValueError(f"Missing {name} columns: {sorted(missing)}")

    for frame in (rosters, depth, injuries):
        team_names = frame["team"].dropna().unique()
        frame["team_normalized"] = frame["team"].map(
            {name: normalize_team(name) for name in team_names}
        )
        frame["gsis_id"] = frame["gsis_id"].astype("string").str.strip().replace("", pd.NA)
    roster = rosters[
        rosters["season"].eq(season) & rosters["week"].eq(week)
        & rosters["team_normalized"].isin(teams) & rosters["position"].eq(position)
    ].copy()
    missing_ids = int(roster["gsis_id"].isna().sum())
    roster = roster.dropna(subset=["gsis_id"])
    if roster.duplicated(["team_normalized", "gsis_id"]).any():
        raise ValueError("Conflicting weekly roster identities")

    depth["snapshot_time"] = pd.to_datetime(depth["dt"], utc=True, errors="coerce")
    depth = depth[
        depth["team_normalized"].isin(teams)
        & depth["snapshot_time"].le(as_of)
        & depth["snapshot_time"].ge(pd.Timestamp(f"{season}-01-01", tz="UTC"))
        & depth["snapshot_time"].lt(pd.Timestamp(f"{season + 2}-01-01", tz="UTC"))
    ].copy()
    latest = depth.groupby("team_normalized")["snapshot_time"].transform("max")
    depth = depth[depth["snapshot_time"].eq(latest) & depth["pos_abb"].eq(position)].copy()
    depth["pos_rank"] = pd.to_numeric(depth["pos_rank"], errors="coerce")
    depth["slot_rank"] = depth.groupby(["team_normalized", "pos_slot"])["pos_rank"].transform("min")
    depth["listed_starter"] = depth["pos_rank"].eq(depth["slot_rank"]) & depth["pos_rank"].notna()
    depth = depth.dropna(subset=["gsis_id"])
    depth = depth.groupby(["team_normalized", "gsis_id"], as_index=False).agg(
        depth_rank=("pos_rank", "min"), depth_time=("snapshot_time", "max"),
        listed_starter=("listed_starter", "max")
    )

    injuries = injuries[
        injuries["season"].eq(season) & injuries["week"].eq(week)
        & injuries["team_normalized"].isin(teams)
    ].copy()
    severity = {"OUT": 3, "DOUBTFUL": 2, "QUESTIONABLE": 1}
    injuries["designation"] = injuries["report_status"].astype("string").str.strip().str.upper()
    injuries["severity"] = injuries["designation"].map(severity).fillna(0)
    injuries = injuries.dropna(subset=["gsis_id"]).sort_values("severity").drop_duplicates(
        ["team_normalized", "gsis_id"], keep="last"
    )
    players = roster.merge(depth, how="left", on=["team_normalized", "gsis_id"], validate="one_to_one")
    players = players.merge(
        injuries[["team_normalized", "gsis_id", "designation"]],
        how="left", on=["team_normalized", "gsis_id"], validate="one_to_one",
    )
    status = players["status"].astype("string").str.upper().fillna("")
    designation = players["designation"].fillna("")
    players["selectable"] = ~status.isin(["RES", "INA", "CUT", "RET", "TRC", "TRD", "EXE"]) & ~designation.eq("OUT")
    players["role"] = "Unconfirmed role"
    players.loc[players["depth_rank"].notna(), "role"] = "Backup"
    players.loc[players["listed_starter"].fillna(False).astype(bool), "role"] = "Projected starter"
    players["availability"] = "Unconfirmed"
    players.loc[status.eq("ACT"), "availability"] = "Roster active; game-day status unconfirmed"
    players.loc[designation.isin(["QUESTIONABLE", "DOUBTFUL"]), "availability"] = designation.str.title()
    players.loc[status.isin(["RES", "INA", "CUT", "RET", "TRC", "TRD", "EXE"]), "availability"] = (
        "Unavailable roster designation: " + status
    )
    players.loc[designation.eq("OUT"), "availability"] = "Ruled out"
    players["confidence"] = "Reported; game-day status not confirmed"
    players["player_id"] = players["gsis_id"]
    players["player_display_name"] = players["full_name"].fillna(players["gsis_id"])
    players["model_position"] = position
    players["population_status"] = players["role"] + " | " + players["availability"]
    players["player_label"] = (
        players["player_display_name"] + " | " + players["team_normalized"] + " | "
        + players["role"] + " | " + players["availability"]
    )
    players["source_details"] = "; ".join(
        f'{name}: {source["url"]} (retrieved {source["retrieved_at"]}; '
        f'publisher last modified {source["modified_at"] or "unknown"})'
        for name, source in provenance.items()
    )
    players["pregame_population_verified"] = False
    players["active_status_verified"] = False
    players["prediction_authorized"] = False
    players.attrs["missing_identifier_count"] = missing_ids
    return players.sort_values(["team_normalized", "depth_rank", "player_display_name"], na_position="last").reset_index(drop=True)


def load_dashboard_players(
    season,
    game,
    position,
    mode="Historical Research",
    database_path=None,
):

    if database_path is None:
        if mode == "Upcoming Matchups":
            from database import CURRENT_DB_PATH
            database_path = CURRENT_DB_PATH
        else:
            database_path = DB_PATH


    if (
        type(season) is not int
        or season not in SUPPORTED_SEASONS
    ):

        raise ValueError("Unsupported season")

    if position not in POSITIONS:

        raise ValueError("Unsupported position")

    if int(game["season"]) != season:

        raise ValueError("Game season mismatch")

    teams = (
        normalize_team(game["away_team"]),
        normalize_team(game["home_team"]),
    )

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        if mode == "Historical Research":

            if not game["completed"]:

                raise ValueError(
                    "Completed game required"
                )

            players = connection.execute(
                """
                SELECT DISTINCT
                    player_id,
                    player_display_name,
                    model_position,
                    team_normalized
                FROM central_feature_context
                WHERE season = ?
                  AND game_id = ?
                  AND model_position = ?
                  AND team_normalized IN (?, ?)
                  AND player_id IS NOT NULL
                """,
                [
                    season,
                    game["game_id"],
                    position,
                    *teams,
                ],
            ).df()

            population_status = (
                "Historical recorded participant"
            )

        elif mode == "Upcoming Matchups":

            if game["completed"]:

                raise ValueError(
                    "Upcoming game required"
                )

            frames, provenance, as_of = load_upcoming_sources(season, game["cutoff_utc"])
            players = build_upcoming_player_population(
                season, int(game["week"]), teams, position, frames, provenance, as_of
            )

            if players.empty:
                frames, provenance, as_of = load_upcoming_sources(
                    season, pd.Timestamp.now(tz="UTC")
                )
                players = build_upcoming_player_population(
                    season, int(game["week"]), teams, position,
                    frames, provenance, as_of
                )
                players["selectable"] = False
                players["prediction_authorized"] = False
                players["pregame_population_verified"] = False
                players["source_details"] = (
                    "Browsing only: latest roster retrieved outside "
                    "the prediction cutoff. " + players["source_details"]
                )

            if players.empty:
                roster_data = frames["rosters"]

                eligible_weeks = roster_data.loc[
                    roster_data["season"].eq(season)
                    & roster_data["week"].lt(int(game["week"])),
                    "week"
                ].dropna()

                if not eligible_weeks.empty:
                    fallback_week = int(eligible_weeks.max())

                    fallback_frames = {
                        name: frame.copy()
                        for name, frame in frames.items()
                    }

                    # Never carry old injury designations
                    # into a different game week.
                    fallback_frames["injuries"] = (
                        frames["injuries"].iloc[0:0].copy()
                    )

                    players = build_upcoming_player_population(
                        season,
                        fallback_week,
                        teams,
                        position,
                        fallback_frames,
                        provenance,
                        as_of
                    )

                    players["selectable"] = False
                    players["prediction_authorized"] = False
                    players["pregame_population_verified"] = False
                    players["active_status_verified"] = False

                    players["availability"] = (
                        "Upcoming game-week status unconfirmed"
                    )

                    players["population_status"] = (
                        players["role"] + " | Provisional roster"
                    )

                    players["player_label"] = (
                        players["player_display_name"]
                        + " | "
                        + players["team_normalized"]
                        + " | "
                        + players["role"]
                    )

                    players["source_details"] = (
                        f"Browsing only: Week {fallback_week} roster "
                        f"for upcoming Week {game['week']}. "
                        "Game-week roster not yet published. "
                        + players["source_details"]
                    )

            return players

        else:

            raise ValueError(
                "Unsupported dashboard mode"
            )

    players = players.copy()

    if players["player_id"].duplicated().any():

        raise ValueError(
            "Conflicting player identities"
        )

    players["player_display_name"] = (
        players["player_display_name"]
        .fillna(players["player_id"])
    )

    players["player_label"] = (
        players["player_display_name"].astype(str)
        + " | "
        + players["team_normalized"].astype(str)
        + " | "
        + players["model_position"].astype(str)
    )

    players["population_status"] = population_status

    players["pregame_population_verified"] = False

    players["active_status_verified"] = False

    players["prediction_authorized"] = False

    return players.sort_values(
        ["team_normalized", "player_display_name"]
    ).reset_index(drop=True)


def select_dashboard_player(players, player_id):

    selected = players.loc[
        players["player_id"] == player_id
    ]

    if len(selected) != 1:

        raise ValueError(
            "Exactly one matching player required"
        )

    return selected.iloc[0].to_dict()
