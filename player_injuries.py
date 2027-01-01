"""Historical NFL injury and availability research."""

from pathlib import Path

import pandas as pd

from team_identity import normalize_team

from player_role_features import (
    load_role_game_context,
)

RAW_PATH = Path("data/participation/raw")
INJURY_VERSION = "1.0.0"

KEYS = [
    "season",
    "week",
    "game_type",
    "team_normalized",
    "player_id",
]

PRACTICE_MAP = {
    "full participation in practice": "FULL",
    "limited participation in practice": "LIMITED",
    "did not participate in practice": "DNP",
}

PRACTICE_ORDER = {
    "DNP": 0,
    "LIMITED": 1,
    "FULL": 2,
}

DESIGNATION_MAP = {
    "questionable": "QUESTIONABLE",
    "doubtful": "DOUBTFUL",
    "out": "OUT",
}

INJURY_COLUMNS = [
    "report_primary_injury",
    "report_secondary_injury",
    "practice_primary_injury",
    "practice_secondary_injury",
]


def clean_text(values):

    return (
        values.astype("string")
        .str.strip()
        .replace("", pd.NA)
    )


def load_injury_reports(
    start_season=2016,
    end_season=2026,
    raw_path=RAW_PATH,
):

    frames = []

    for season in range(
        start_season,
        end_season + 1,
    ):

        print(
            f"Loading injury reports: {season}",
            flush=True,
        )

        path = (
            Path(raw_path)
            / f"injuries_{season}.parquet"
        )

        frame = pd.read_parquet(path)

        frame["source_season"] = season

        if "date_modified" not in frame.columns:
            frame["date_modified"] = pd.NaT

        frames.append(frame)

    reports = pd.concat(
        frames,
        ignore_index=True,
    )

    reports["season"] = (
        pd.to_numeric(
            reports["season"],
            errors="coerce",
        ).astype("Int64")
    )

    reports["week"] = (
        pd.to_numeric(
            reports["week"],
            errors="coerce",
        ).astype("Int64")
    )

    reports["player_id"] = clean_text(
        reports["gsis_id"]
    )

    reports["team_normalized"] = (
        reports["team"].map(normalize_team)
    )

    reports["game_type"] = (
        clean_text(reports["game_type"])
        .str.upper()
    )

    reports["injury_modified_utc"] = (
        pd.to_datetime(
            reports["date_modified"],
            utc=True,
            errors="coerce",
        )
    )

    for column in INJURY_COLUMNS:

        reports[column] = clean_text(
            reports[column]
        )

    reports["injury_practice_status_raw"] = (
        clean_text(reports["practice_status"])
    )

    reports["injury_game_status_raw"] = (
        clean_text(reports["report_status"])
    )

    reports["injury_practice_status"] = (
        reports["injury_practice_status_raw"]
        .str.lower()
        .map(PRACTICE_MAP)
        .astype("string")
    )

    reports["injury_game_designation"] = (
        reports["injury_game_status_raw"]
        .str.lower()
        .map(DESIGNATION_MAP)
        .astype("string")
    )

    reports["injury_practice_level"] = (
        reports["injury_practice_status"]
        .map(PRACTICE_ORDER)
        .astype("Int64")
    )

    reports["injury_reported_out"] = (
        reports["injury_game_designation"]
        .eq("OUT")
    )

    reports["injury_reported_doubtful"] = (
        reports["injury_game_designation"]
        .eq("DOUBTFUL")
    )

    reports["injury_reported_questionable"] = (
        reports["injury_game_designation"]
        .eq("QUESTIONABLE")
    )

    reports["injury_practice_full"] = (
        reports["injury_practice_status"]
        .eq("FULL")
    )

    reports["injury_practice_limited"] = (
        reports["injury_practice_status"]
        .eq("LIMITED")
    )

    reports["injury_practice_dnp"] = (
        reports["injury_practice_status"]
        .eq("DNP")
    )

    reasons = reports[INJURY_COLUMNS].apply(
        lambda column: column.str.lower()
    )

    non_injury = reasons.apply(
        lambda column: column.str.contains(
            r"not[\s-]+injury[\s-]+related",
            regex=True,
            na=False,
        )
    )

    illness = reasons.apply(
        lambda column: column.str.contains(
            r"\billness\b",
            regex=True,
            na=False,
        )
    )

    reports["injury_non_injury_reason"] = (
        non_injury.any(axis=1)
    )

    reports["injury_illness_reported"] = (
        illness.any(axis=1)
    )

    reports["injury_other_reason_reported"] = (
        (
            reasons.notna()
            & ~non_injury
            & ~illness
        ).any(axis=1)
    )

    reports["injury_reason_count"] = (
        reasons.notna().sum(axis=1)
    )

    reports["injury_timestamp_available"] = (
        reports["injury_modified_utc"].notna()
    )

    reports["injury_schema_version"] = (
        INJURY_VERSION
    )

    reports["publication_time_verified"] = False
    reports["pregame_feature_eligible"] = False
    reports["model_training_eligible"] = False

    return reports


def resolve_weekly_reports(reports):

    print(
        "Resolving weekly injury records...",
        flush=True,
    )

    valid = reports.loc[
        reports[KEYS].notna().all(axis=1)
    ].copy()

    comparison_columns = KEYS + (
        INJURY_COLUMNS
        + [
            "injury_practice_status_raw",
            "injury_game_status_raw",
            "injury_modified_utc",
        ]
    )

    valid = valid.drop_duplicates(
        comparison_columns
    )

    conflicts = valid.duplicated(
        KEYS,
        keep=False,
    )

    print(
        "Conflicting weekly report records:",
        int(conflicts.sum()),
        flush=True,
    )

    quarantine = valid.loc[conflicts].copy()

    valid = valid.loc[~conflicts].copy()

    return valid, quarantine


def calculate_report_history(reports):

    print(
        "Calculating weekly injury history...",
        flush=True,
    )

    frame = reports.sort_values([
        "player_id",
        "season",
        "team_normalized",
        "week",
        "game_type",
    ]).reset_index(drop=True)

    group_keys = [
        "player_id",
        "season",
        "team_normalized",
    ]

    grouped = frame.groupby(
        group_keys,
        sort=False,
    )

    frame["injury_previous_report_week"] = (
        grouped["week"].shift(1)
    )

    frame["injury_weeks_since_previous_report"] = (
        frame["week"]
        - frame["injury_previous_report_week"]
    )

    frame["injury_prior_report_count"] = (
        grouped.cumcount()
    )

    consecutive = (
        frame["injury_weeks_since_previous_report"]
        .eq(1)
        .fillna(False)
    )

    frame["injury_previous_practice_level"] = (
        grouped["injury_practice_level"].shift(1)
    )

    comparable = (
        consecutive
        & frame["injury_practice_level"].notna()
        & frame[
            "injury_previous_practice_level"
        ].notna()
    )

    frame["injury_practice_change_comparable"] = (
        comparable
    )

    frame["injury_practice_level_change"] = (
        frame["injury_practice_level"]
        - frame["injury_previous_practice_level"]
    ).where(comparable)

    frame["injury_practice_improved"] = (
        frame["injury_practice_level_change"].gt(0)
    )

    frame["injury_practice_declined"] = (
        frame["injury_practice_level_change"].lt(0)
    )

    frame["injury_previous_game_designation"] = (
        grouped["injury_game_designation"].shift(1)
    )

    frame["injury_return_to_full_practice"] = (
        frame["injury_practice_status"].eq("FULL")
        & frame[
            "injury_previous_practice_level"
        ].lt(2)
    ).where(comparable)

    frame["_report_streak_group"] = (
        (~consecutive).cumsum()
    )

    frame["injury_consecutive_report_weeks"] = (
        frame.groupby(
            group_keys + ["_report_streak_group"],
            sort=False,
        ).cumcount() + 1
    )

    return frame.drop(
        columns="_report_streak_group"
    )


def align_injury_reports(context, reports):

    print(
        "Aligning injury reports to player games...",
        flush=True,
    )

    columns = KEYS + INJURY_COLUMNS + [
        column
        for column in reports.columns
        if column.startswith("injury_")
    ]

    columns = list(dict.fromkeys(columns))

    frame = context.merge(
        reports[columns],
        on=KEYS,
        how="left",
        validate="many_to_one",
        indicator="injury_merge",
    )

    frame["injury_report_matched"] = (
        frame["injury_merge"].eq("both")
    )

    frame["injury_report_age_hours"] = (
        (
            frame["role_cutoff_utc"]
            - frame["injury_modified_utc"]
        ).dt.total_seconds() / 3600
    )

    frame["injury_modified_before_cutoff"] = (
        frame["injury_report_age_hours"]
        .astype("Float64")
        .ge(0)
    )

    frame["injury_availability_status"] = (
        "no_matching_report"
    )

    frame.loc[
        frame["injury_report_matched"],
        "injury_availability_status",
    ] = "historical_report_only"

    frame["publication_time_verified"] = False
    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return frame.drop(columns="injury_merge")


def build_player_injury_features():

    raw = load_injury_reports()

    reports, quarantine = (
        resolve_weekly_reports(raw)
    )

    reports = calculate_report_history(
        reports
    )

    context = load_role_game_context()

    aligned = align_injury_reports(
        context,
        reports,
    )

    return {
        "raw_reports": raw,
        "weekly_reports": reports,
        "quarantine": quarantine,
        "player_features": aligned,
    }


def build_injury_feature_catalog(frame):

    excluded = {
        "injury_schema_version",
        "injury_modified_utc",
        "injury_practice_status_raw",
        "injury_game_status_raw",
    }

    columns = [
        column for column in frame.columns
        if column.startswith("injury_")
        and column not in excluded
    ]

    columns += INJURY_COLUMNS

    return pd.DataFrame([
        {
            "feature_name": column,
            "feature_family": "injury_availability",
            "source": "nflverse_injuries",
            "schema_version": INJURY_VERSION,
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        }
        for column in columns
    ])
