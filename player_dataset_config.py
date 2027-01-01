"""Historical player research dataset configuration."""

from dataclasses import dataclass, asdict

VERSION = "1.0.0"

START_SEASON = 2016
END_SEASON = 2026

POSITIONS = ("QB", "RB", "WR", "TE")

DATASET_KEYS = (
    "season",
    "game_id",
    "player_id",
    "team_normalized",
)

LEGACY_TARGET_SCHEMA_VERSION = "1.0.0"

TARGET_SCHEMA_VERSION = "2.0.0"

# Original 13-pair target schema; remains the default for existing callers.
LEGACY_POSITION_TARGETS = {
    "QB": (
        "passing_yards",
        "passing_tds",
        "rushing_yards",
    ),
    "RB": (
        "rushing_yards",
        "receiving_yards",
        "receptions",
        "rushing_tds",
    ),
    "WR": (
        "receiving_yards",
        "receptions",
        "receiving_tds",
    ),
    "TE": (
        "receiving_yards",
        "receptions",
        "receiving_tds",
    ),
}

# Target schema 2.0.0: all 25 developed position-target pairs.
POSITION_TARGETS = {
    "QB": (
        "passing_yards",
        "passing_tds",
        "passing_attempts",
        "passing_completions",
        "passing_interceptions",
        "rushing_yards",
        "rushing_attempts",
        "rushing_tds",
    ),
    "RB": (
        "rushing_yards",
        "rushing_attempts",
        "rushing_tds",
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
    ),
    "WR": (
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
        "rushing_yards",
        "rushing_attempts",
    ),
    "TE": (
        "receiving_yards",
        "receptions",
        "targets",
        "receiving_tds",
    ),
}

# Targets whose observed column differs from the target name.
TARGET_SOURCE_COLUMNS = {
    "passing_attempts": "attempts",
    "passing_completions": "completions",
    "rushing_attempts": "carries",
}

# Targets absent from player_historical_actuals; observed values come from
# the player_stats table through TARGET_SOURCE_COLUMNS or the same name.
PLAYER_STATS_TARGETS = (
    "passing_attempts",
    "passing_completions",
    "rushing_attempts",
    "targets",
)

FEATURE_BLOCKS = (
    "player",
    "participation",
    "defense",
    "environment",
)

OPTIONAL_DEFENSIVE_FAMILIES = (
    "coverage",
    "front",
    "explosive",
    "situational",
)


@dataclass(frozen=True)
class SeasonPartition:

    name: str
    start_season: int
    end_season: int

    @property
    def seasons(self):

        return tuple(
            range(
                self.start_season,
                self.end_season + 1,
            )
        )


DEFAULT_PARTITIONS = (
    SeasonPartition(
        "development",
        2016,
        2022,
    ),
    SeasonPartition(
        "validation",
        2023,
        2024,
    ),
    SeasonPartition(
        "holdout",
        2025,
        2026,
    ),
)

DATASET_RULES = {
    "chronological_order_required": True,
    "random_partitioning_allowed": False,
    "game_group_isolation_required": True,
    "current_game_outcomes_as_features": False,
    "feature_outcome_separation_required": True,
    "missing_values_preserved": True,
    "missing_values_equal_zero": False,
    "fit_preprocessing_on_development_only": True,
    "holdout_parameter_selection_allowed": False,
    "market_features_allowed": False,
    "weather_features_allowed": False,
    "historical_participant_selection_disclosed": True,
    "pregame_population_verified": False,
    "source_fingerprints_required": True,
    "research_only": True,
    "training_authorized": False,
    "prediction_authorized": False,
}


def get_position_targets(
    position,
    schema_version=LEGACY_TARGET_SCHEMA_VERSION,
):

    position = str(position).upper()

    if schema_version == LEGACY_TARGET_SCHEMA_VERSION:

        table = LEGACY_POSITION_TARGETS

    elif schema_version == TARGET_SCHEMA_VERSION:

        table = POSITION_TARGETS

    else:

        raise ValueError(
            f"Unsupported target schema: {schema_version}"
        )

    if position not in table:

        raise ValueError(
            f"Unsupported position: {position}"
        )

    return table[position]


def validate_partitions(
    partitions=DEFAULT_PARTITIONS,
):

    partitions = tuple(partitions)

    if len(partitions) != 3:

        raise ValueError(
            "Three chronological partitions required"
        )

    expected_names = (
        "development",
        "validation",
        "holdout",
    )

    if tuple(
        item.name for item in partitions
    ) != expected_names:

        raise ValueError(
            "Invalid partition ordering"
        )

    observed_seasons = []

    for partition in partitions:

        if (
            partition.start_season
            > partition.end_season
        ):

            raise ValueError(
                "Invalid season range"
            )

        observed_seasons.extend(
            partition.seasons
        )

    expected_seasons = list(
        range(
            START_SEASON,
            END_SEASON + 1,
        )
    )

    if observed_seasons != expected_seasons:

        raise ValueError(
            "Partition overlap, gap, "
            "or chronological ordering error"
        )

    return True


def get_season_partition(
    season,
    partitions=DEFAULT_PARTITIONS,
):

    validate_partitions(partitions)

    for partition in partitions:

        if season in partition.seasons:

            return partition.name

    raise ValueError(
        f"Season outside configured range: {season}"
    )


def get_dataset_config():

    return {
        "version": VERSION,
        "start_season": START_SEASON,
        "end_season": END_SEASON,
        "positions": POSITIONS,
        "dataset_keys": DATASET_KEYS,
        "position_targets": {
            position: tuple(targets)
            for position, targets
            in LEGACY_POSITION_TARGETS.items()
        },
        "target_schema_version": LEGACY_TARGET_SCHEMA_VERSION,
        "position_targets_v2": dict(POSITION_TARGETS),
        "target_schema_version_v2": TARGET_SCHEMA_VERSION,
        "feature_blocks": FEATURE_BLOCKS,
        "optional_defensive_families": (
            OPTIONAL_DEFENSIVE_FAMILIES
        ),
        "partitions": [
            asdict(item)
            for item in DEFAULT_PARTITIONS
        ],
        "rules": dict(DATASET_RULES),
    }
