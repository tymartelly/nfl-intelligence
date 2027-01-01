"""Historical depth chart and roster normalization."""

from pathlib import Path

import numpy as np
import pandas as pd

from team_identity import normalize_team

RAW_PATH = Path("data/participation/raw")
ROLE_SCHEMA_VERSION = "1.0.0"

OFFENSIVE_LINE_POSITIONS = {
    "LT", "LG", "C", "RG", "RT",
    "G", "T", "OT", "OG", "OL",
}


def clean_text(values):

    return (
        values.astype("string")
        .str.strip()
        .replace("", pd.NA)
    )


def normalize_position(values):

    return clean_text(values).str.upper()


def load_depth_charts(
    start_season=2016,
    end_season=2026,
    raw_path=RAW_PATH,
):

    raw_path = Path(raw_path)

    frames = []

    for season in range(
        start_season,
        end_season + 1,
    ):

        print(
            f"Normalizing depth charts: {season}",
            flush=True,
        )

        raw = pd.read_parquet(
            raw_path / f"depth_charts_{season}.parquet"
        )

        frame = pd.DataFrame(index=raw.index)

        frame["source_season"] = season

        frame["player_id"] = clean_text(
            raw["gsis_id"]
        )

        if "depth_team" in raw.columns:

            frame["season"] = raw["season"]
            frame["week"] = raw["week"]

            frame["team_normalized"] = (
                raw["club_code"].map(normalize_team)
            )

            frame["player_name"] = clean_text(
                raw["full_name"]
            )

            frame["position"] = normalize_position(
                raw["position"]
            )

            frame["depth_position"] = normalize_position(
                raw["depth_position"]
            )

            frame["depth_rank"] = pd.to_numeric(
                raw["depth_team"],
                errors="coerce",
            )

            frame["formation"] = clean_text(
                raw["formation"]
            )

            frame["game_type"] = clean_text(
                raw["game_type"]
            )

            frame["position_slot"] = pd.NA
            frame["position_group"] = pd.NA
            frame["source_timestamp"] = pd.NA

            frame["depth_format"] = (
                "historical_weekly"
            )

        else:

            frame["season"] = season
            frame["week"] = pd.NA

            frame["team_normalized"] = (
                raw["team"].map(normalize_team)
            )

            frame["player_name"] = clean_text(
                raw["player_name"]
            )

            frame["position"] = normalize_position(
                raw["pos_abb"]
            )

            frame["depth_position"] = frame["position"]

            frame["depth_rank"] = pd.to_numeric(
                raw["pos_rank"],
                errors="coerce",
            )

            frame["position_slot"] = raw["pos_slot"]

            frame["position_group"] = clean_text(
                raw["pos_grp"]
            )

            frame["source_timestamp"] = clean_text(
                raw["dt"]
            )

            frame["formation"] = pd.NA
            frame["game_type"] = pd.NA

            frame["depth_format"] = (
                "timestamped"
            )

        frames.append(frame)

    depth = pd.concat(
        frames,
        ignore_index=True,
    )

    depth["raw_depth_rank"] = depth["depth_rank"]

    rank = pd.to_numeric(
        depth["depth_rank"],
        errors="coerce",
    )

    valid_rank = (
        rank.notna()
        & rank.ge(1)
        & np.isfinite(rank)
        & rank.mod(1).eq(0)
    )

    depth["depth_rank"] = (
        rank.where(valid_rank).astype("Int64")
    )

    depth["listed_first_rank"] = (
        depth["depth_rank"].eq(1)
    )

    depth["listed_reserve_rank"] = (
        depth["depth_rank"].gt(1)
    )

    depth["offensive_line_position"] = (
        depth["depth_position"].isin(
            OFFENSIVE_LINE_POSITIONS
        )
    )

    depth["identity_available"] = (
        depth["player_id"].notna()
    )

    depth["role_schema_version"] = (
        ROLE_SCHEMA_VERSION
    )

    depth["role_source"] = "nflverse_depth_charts"

    depth["publication_time_verified"] = False
    depth["pregame_feature_eligible"] = False
    depth["model_training_eligible"] = False

    return depth


def load_weekly_rosters(
    start_season=2016,
    end_season=2026,
    raw_path=RAW_PATH,
):

    raw_path = Path(raw_path)

    frames = []

    columns = [
        "season",
        "week",
        "game_type",
        "team",
        "gsis_id",
        "full_name",
        "position",
        "depth_chart_position",
        "status",
        "status_description_abbr",
    ]

    for season in range(
        start_season,
        end_season + 1,
    ):

        print(
            f"Normalizing weekly rosters: {season}",
            flush=True,
        )

        frame = pd.read_parquet(
            raw_path / f"weekly_rosters_{season}.parquet",
            columns=columns,
        )

        frames.append(frame)

    rosters = pd.concat(
        frames,
        ignore_index=True,
    )

    rosters["player_id"] = clean_text(
        rosters["gsis_id"]
    )

    rosters["team_normalized"] = (
        rosters["team"].map(normalize_team)
    )

    for column in (
        "position",
        "depth_chart_position",
        "status",
        "status_description_abbr",
    ):

        rosters[column] = normalize_position(
            rosters[column]
        )

    rosters["roster_status_recorded"] = (
        rosters["status"].notna()
    )

    rosters["listed_active_roster"] = (
        rosters["status"].eq("ACT")
    )

    rosters["listed_inactive_status"] = (
        rosters["status"].eq("INA")
    )

    rosters["listed_reserve_status"] = (
        rosters["status"].eq("RES")
    )

    rosters["listed_development_status"] = (
        rosters["status"].eq("DEV")
    )

    rosters["identity_available"] = (
        rosters["player_id"].notna()
    )

    rosters["role_schema_version"] = (
        ROLE_SCHEMA_VERSION
    )

    rosters["role_source"] = (
        "nflverse_weekly_rosters"
    )

    rosters["publication_time_verified"] = False
    rosters["pregame_feature_eligible"] = False
    rosters["model_training_eligible"] = False

    return rosters


def summarize_role_coverage(depth, rosters):

    depth_summary = depth.groupby(
        ["season", "depth_format"]
    ).agg(
        records=("player_id", "size"),
        players=("player_id", "nunique"),
        identified_records=("identity_available", "sum"),
        valid_ranks=("depth_rank", "count"),
    )

    roster_summary = rosters.groupby(
        "season"
    ).agg(
        records=("player_id", "size"),
        players=("player_id", "nunique"),
        identified_records=("identity_available", "sum"),
        recorded_status=("roster_status_recorded", "sum"),
    )

    return depth_summary, roster_summary
