"""Historical player snap participation and research features."""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from team_identity import normalize_team

DEFAULT_DB_PATH = Path("data/nfl_intelligence.duckdb")
RAW_DATA_PATH = Path("data/participation/raw")

PARTICIPATION_VERSION = "1.0.0"

KEYS = [
    "season",
    "game_id",
    "player_id",
    "team_normalized",
]

SNAP_COLUMNS = (
    "offense_snaps",
    "offense_pct",
    "defense_snaps",
    "defense_pct",
    "st_snaps",
    "st_pct",
)

ROLLING_WINDOWS = (3, 5, 8)

PARTICIPATION_METRICS = (
    "offense_snaps",
    "offense_pct",
    "defense_snaps",
    "defense_pct",
    "st_snaps",
    "st_pct",
)


def load_snap_counts(
    start_season=2016,
    end_season=2026,
    raw_path=RAW_DATA_PATH,
    database_path=DEFAULT_DB_PATH,
):

    raw_path = Path(raw_path)

    if start_season > end_season:
        raise ValueError("Invalid season range")

    players = pd.read_parquet(
        raw_path / "players.parquet"
    )

    mapping = players[
        ["pfr_id", "gsis_id"]
    ].rename(columns={
        "pfr_id": "pfr_player_id",
        "gsis_id": "player_id",
    })

    for column in mapping.columns:

        mapping[column] = (
            mapping[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    mapping = (
        mapping.dropna()
        .drop_duplicates()
    )

    ambiguous = (
        mapping.groupby("pfr_player_id")
        ["player_id"].nunique()
    )

    mapping = mapping.loc[
        ~mapping["pfr_player_id"].isin(
            ambiguous[ambiguous > 1].index
        )
    ]

    frames = []

    for season in range(
        start_season,
        end_season + 1,
    ):

        path = raw_path / (
            f"snap_counts_{season}.parquet"
        )

        if not path.exists():
            raise FileNotFoundError(path)

        frames.append(
            pd.read_parquet(path)
        )

    snaps = pd.concat(
        frames,
        ignore_index=True,
    )

    snaps["pfr_player_id"] = (
        snaps["pfr_player_id"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    snaps = snaps.merge(
        mapping,
        on="pfr_player_id",
        how="left",
        validate="many_to_one",
    )

    snaps["team_normalized"] = (
        snaps["team"].map(normalize_team)
    )

    snaps["opponent_normalized"] = (
        snaps["opponent"].map(normalize_team)
    )

    snaps["identity_matched"] = (
        snaps["player_id"].notna()
    )

    for column in SNAP_COLUMNS:

        values = pd.to_numeric(
            snaps[column],
            errors="coerce",
        )

        invalid = (
            values.lt(0)
            | ~np.isfinite(values)
        )

        if column.endswith("_pct"):
            invalid = invalid | values.gt(1)

        else:
            invalid = invalid | (
                values.notna()
                & values.mod(1).ne(0)
            )

        snaps[f"raw_{column}"] = values

        snaps[f"{column}_invalid"] = (
            invalid & values.notna()
        )

        snaps[column] = values.mask(invalid)

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as db:

        schedules = db.execute("""
            SELECT
                season,
                game_id,
                gameday,
                gametime,
                home_team,
                away_team
            FROM schedules
            WHERE season BETWEEN ? AND ?
              AND home_score IS NOT NULL
              AND away_score IS NOT NULL
        """, [
            start_season,
            end_season,
        ]).fetchdf()

    if schedules.duplicated(
        ["season", "game_id"]
    ).any():
        raise ValueError(
            "Duplicate completed schedule keys"
        )

    snaps = snaps.merge(
        schedules,
        on=["season", "game_id"],
        how="left",
        validate="many_to_one",
        indicator="schedule_match",
    )

    snaps["completed_game_matched"] = (
        snaps["schedule_match"].eq("both")
    )

    home = snaps["home_team"].map(
        normalize_team
    )

    away = snaps["away_team"].map(
        normalize_team
    )

    snaps["team_membership_valid"] = (
        (
            snaps["team_normalized"].eq(home)
            & snaps["opponent_normalized"].eq(away)
        )
        | (
            snaps["team_normalized"].eq(away)
            & snaps["opponent_normalized"].eq(home)
        )
    ).fillna(False)

    snaps["game_order_timestamp"] = (
        pd.to_datetime(
            snaps["gameday"].astype("string")
            + " "
            + snaps["gametime"].astype("string"),
            errors="coerce",
        )
    )

    snaps["participation_record_valid"] = (
        snaps["identity_matched"]
        & snaps["completed_game_matched"]
        & snaps["team_membership_valid"]
        & snaps["game_order_timestamp"].notna()
    )

    valid = snaps.loc[
        snaps["participation_record_valid"]
    ]

    if valid.duplicated(KEYS).any():
        raise ValueError(
            "Duplicate normalized participation keys"
        )

    snaps["participation_schema_version"] = (
        PARTICIPATION_VERSION
    )

    snaps["participation_source"] = (
        "nflverse_pfr_snap_counts"
    )

    snaps["participation_data_type"] = (
        "historical_game_actual"
    )

    snaps["pregame_feature_eligible"] = False
    snaps["model_training_eligible"] = False

    return snaps


def calculate_participation_features(snaps):

    frame = snaps.loc[
        snaps["participation_record_valid"]
    ].copy()

    frame = frame.sort_values([
        "player_id",
        "season",
        "game_order_timestamp",
        "game_id",
    ]).reset_index(drop=True)

    groups = ["player_id", "season"]

    chronology_conflicts = frame.duplicated(
        groups + ["game_order_timestamp"],
        keep=False,
    )

    conflict_count = int(
        chronology_conflicts.sum()
    )

    if conflict_count:

        print(
            "Quarantined ambiguous chronology records:",
            conflict_count,
        )

        frame = frame.loc[
            ~chronology_conflicts
        ].reset_index(drop=True)

    if frame.duplicated(
        groups + ["game_order_timestamp"]
    ).any():
        raise ValueError(
            "Unresolved chronological conflicts"
        )

    grouped = frame.groupby(groups, sort=False)

    features = {}
    features["snap_prior_games_recorded"] = grouped.cumcount()

    def restore_index(result):
        return result.reset_index(
            level=[0, 1], drop=True
        ).reindex(frame.index)

    for metric in PARTICIPATION_METRICS:

        print(f"Calculating {metric}...", flush=True)

        shifted = grouped[metric].shift(1)

        prior = shifted.groupby(
            [frame[key] for key in groups],
            sort=False,
        )

        for window in ROLLING_WINDOWS:

            prefix = f"snap_last_{window}_{metric}"

            rolling = prior.rolling(
                window, min_periods=1
            )

            features[f"{prefix}_mean"] = (
                restore_index(rolling.mean())
            )

            features[f"{prefix}_sample_count"] = (
                restore_index(rolling.count())
                .fillna(0).astype(int)
            )

            features[f"{prefix}_std"] = (
                restore_index(rolling.std())
            )

        expanding = prior.expanding(min_periods=1)

        features[f"snap_std_{metric}_mean"] = (
            restore_index(expanding.mean())
        )

        features[f"snap_std_{metric}_sample_count"] = (
            restore_index(expanding.count())
            .fillna(0).astype(int)
        )

        features[f"snap_std_{metric}_std"] = (
            restore_index(expanding.std())
        )

    for metric in ("offense_snaps", "offense_pct"):

        print(f"Calculating role trends: {metric}", flush=True)

        prefix = f"snap_role_{metric}"

        recent = restore_index(
            grouped[metric].shift(1)
            .groupby([frame[key] for key in groups], sort=False)
            .rolling(3, min_periods=3).mean()
        )

        baseline = restore_index(
            grouped[metric].shift(4)
            .groupby([frame[key] for key in groups], sort=False)
            .rolling(5, min_periods=5).mean()
        )

        features[f"{prefix}_recent_mean"] = recent
        features[f"{prefix}_baseline_mean"] = baseline
        features[f"{prefix}_absolute_change"] = recent - baseline

        features[f"{prefix}_relative_change"] = (
            (recent - baseline)
            / baseline.where(baseline.gt(0))
        )

        features[f"{prefix}_comparable"] = (
            recent.notna() & baseline.notna()
        )

    print("Assembling participation features...", flush=True)

    feature_frame = pd.DataFrame(
        features,
        index=frame.index,
    )

    frame = pd.concat(
        [frame, feature_frame],
        axis=1,
    )

    frame["participation_feature_type"] = (
        "prior_recorded_game_research"
    )

    frame["pregame_feature_eligible"] = False
    frame["model_training_eligible"] = False

    return frame


def build_player_participation(
    start_season=2016,
    end_season=2026,
    database_path=DEFAULT_DB_PATH,
    raw_path=RAW_DATA_PATH,
):

    snaps = load_snap_counts(
        start_season=start_season,
        end_season=end_season,
        raw_path=raw_path,
        database_path=database_path,
    )

    return calculate_participation_features(
        snaps
    )


def align_player_participation(
    participation,
    start_season=2016,
    end_season=2026,
    database_path=DEFAULT_DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as db:

        context = db.execute("""
            SELECT
                season,
                game_id,
                player_id,
                team_normalized,
                model_position
            FROM player_feature_context
            WHERE season BETWEEN ? AND ?
        """, [
            start_season,
            end_season,
        ]).fetchdf()

    candidate_columns = [
        column
        for column in participation.columns
        if column.startswith("snap_")
    ]

    aligned = context.merge(
        participation[
            KEYS
            + list(SNAP_COLUMNS)
            + candidate_columns
        ],
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator="participation_merge",
    )

    aligned["participation_available"] = (
        aligned["participation_merge"].eq("both")
    )

    aligned["participation_availability_status"] = (
        np.where(
            aligned["participation_available"],
            "historical_research_only",
            "participation_unavailable",
        )
    )

    aligned["pregame_feature_eligible"] = False
    aligned["model_training_eligible"] = False

    if len(aligned) != len(context):
        raise ValueError(
            "Player context record count changed"
        )

    return aligned


def build_participation_feature_catalog(frame):

    candidates = [
        column for column in frame.columns
        if column.startswith("snap_")
    ]

    return pd.DataFrame([
        {
            "feature_name": column,
            "feature_family": "snap_participation",
            "source": "nflverse_pfr_snap_counts",
            "schema_version": PARTICIPATION_VERSION,
            "research_only": True,
            "pregame_feature_eligible": False,
            "model_training_eligible": False,
        }
        for column in candidates
    ])
