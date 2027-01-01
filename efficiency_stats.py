"""Historical efficiency statistics for completed 2026 regular-season games."""

import polars as pl

from efficiency_provider import HISTORICAL_SEASON, load_historical_plays

MIN_SAMPLE_PLAYS = 150
TEAM_STAT_COLUMNS = [
    "games",
    "total_plays",
    "passing_plays",
    "rushing_plays",
    "yards_plays",
    "total_yards",
    "yards_per_play",
    "passing_yards_plays",
    "passing_yards",
    "rushing_yards_plays",
    "rushing_yards",
    "epa_plays",
    "total_epa",
    "epa_per_play",
    "success_plays",
    "successful_plays",
    "success_rate",
    "explosive_plays",
    "explosive_play_rate",
]


def _resolve_plays(plays: pl.DataFrame | None = None) -> pl.DataFrame:
    """Return supplied historical plays or load the cached 2026 dataset."""

    return plays if plays is not None else load_historical_plays()


def _limit_to_week(
    plays: pl.DataFrame,
    through_week: int | None,
) -> pl.DataFrame:
    """Limit a dataset to the requested completed week, when provided."""

    if through_week is None:
        return plays
    return plays.filter(pl.col("week") <= through_week)


def _stat_expressions() -> list[pl.Expr]:
    """Build aggregates with explicit denominators and null-safe totals."""

    yards_valid = pl.col("yards_gained").is_finite().fill_null(False)
    epa_valid = pl.col("epa").is_finite().fill_null(False)
    success_valid = (
        pl.col("success").is_in([0.0, 1.0]).fill_null(False)
    )
    pass_play = (pl.col("play_type") == "pass").fill_null(False)
    run_play = (pl.col("play_type") == "run").fill_null(False)
    passing_yards_valid = yards_valid & pass_play
    rushing_yards_valid = yards_valid & run_play
    explosive_play = yards_valid & (
        (pass_play & (pl.col("yards_gained") >= 20))
        | (run_play & (pl.col("yards_gained") >= 10))
    )

    return [
        pl.col("game_id").n_unique().alias("games"),
        pl.len().alias("total_plays"),
        pass_play.sum().alias("passing_plays"),
        run_play.sum().alias("rushing_plays"),
        yards_valid.sum().alias("yards_plays"),
        pl.when(yards_valid.sum() > 0)
        .then(pl.col("yards_gained").filter(yards_valid).sum())
        .otherwise(None)
        .alias("total_yards"),
        pl.when(yards_valid.sum() > 0)
        .then(pl.col("yards_gained").filter(yards_valid).mean())
        .otherwise(None)
        .round(2)
        .alias("yards_per_play"),
        passing_yards_valid.sum().alias("passing_yards_plays"),
        pl.when(passing_yards_valid.sum() > 0)
        .then(pl.col("yards_gained").filter(passing_yards_valid).sum())
        .otherwise(None)
        .alias("passing_yards"),
        rushing_yards_valid.sum().alias("rushing_yards_plays"),
        pl.when(rushing_yards_valid.sum() > 0)
        .then(pl.col("yards_gained").filter(rushing_yards_valid).sum())
        .otherwise(None)
        .alias("rushing_yards"),
        epa_valid.sum().alias("epa_plays"),
        pl.when(epa_valid.sum() > 0)
        .then(pl.col("epa").filter(epa_valid).sum())
        .otherwise(None)
        .round(3)
        .alias("total_epa"),
        pl.when(epa_valid.sum() > 0)
        .then(pl.col("epa").filter(epa_valid).mean())
        .otherwise(None)
        .round(3)
        .alias("epa_per_play"),
        success_valid.sum().alias("success_plays"),
        (pl.col("success") == 1.0).fill_null(False).sum()
        .alias("successful_plays"),
        pl.when(success_valid.sum() > 0)
        .then(pl.col("success").filter(success_valid).mean() * 100)
        .otherwise(None)
        .round(2)
        .alias("success_rate"),
        explosive_play.sum().alias("explosive_plays"),
        pl.when(yards_valid.sum() > 0)
        .then(explosive_play.sum() / yards_valid.sum() * 100)
        .otherwise(None)
        .round(2)
        .alias("explosive_play_rate"),
    ]


def _aggregate_statistics(
    plays: pl.DataFrame,
    group_columns: list[str],
) -> pl.DataFrame:
    """Aggregate eligible plays by the supplied team or play dimensions."""

    if group_columns:
        return plays.group_by(group_columns).agg(_stat_expressions())
    return plays.select(_stat_expressions())


def _team_side_statistics(
    plays: pl.DataFrame,
    team_column: str,
    side: str,
) -> pl.DataFrame:
    """Aggregate one team's offensive or defensive play involvement."""

    return (
        _aggregate_statistics(plays, [team_column])
        .rename({team_column: "team"})
        .with_columns(pl.lit(side).alias("side"))
        .select(["team", "side", *TEAM_STAT_COLUMNS])
    )


def get_historical_team_statistics(
    plays: pl.DataFrame | None = None,
    through_week: int | None = None,
) -> pl.DataFrame:
    """Return offense and defense aggregates for each team through a week."""

    historical_plays = _limit_to_week(
        _resolve_plays(plays),
        through_week,
    )
    offense = _team_side_statistics(historical_plays, "posteam", "Offense")
    defense = _team_side_statistics(historical_plays, "defteam", "Defense")
    return pl.concat([offense, defense]).sort(["team", "side"])


def get_historical_passing_rushing_splits(
    plays: pl.DataFrame | None = None,
    through_week: int | None = None,
) -> pl.DataFrame:
    """Return passing/rushing breakdowns for team offense and defense."""

    historical_plays = _limit_to_week(
        _resolve_plays(plays),
        through_week,
    )

    def summarize(team_column: str, side: str) -> pl.DataFrame:
        return (
            _aggregate_statistics(
                historical_plays,
                [team_column, "play_type"],
            )
            .rename({team_column: "team"})
            .with_columns(pl.lit(side).alias("side"))
            .select(["team", "side", "play_type", *TEAM_STAT_COLUMNS])
        )

    return pl.concat([
        summarize("posteam", "Offense"),
        summarize("defteam", "Defense"),
    ]).sort(["team", "side", "play_type"])


def get_completed_game_statistics(
    game_id: str,
    plays: pl.DataFrame | None = None,
) -> pl.DataFrame:
    """Summarize offensive statistics for one completed game."""

    game = _resolve_plays(plays).filter(pl.col("game_id") == game_id)
    if game.is_empty():
        raise ValueError("No completed-game data found.")

    offense = _team_side_statistics(game, "posteam", "Offense").rename({
        "team": "posteam",
    })
    opponents = (
        game.group_by("posteam")
        .agg(pl.col("defteam").first().alias("defteam"))
    )
    return (
        offense.join(opponents, on="posteam", how="left")
        .select(["posteam", "defteam", "side", *TEAM_STAT_COLUMNS])
        .sort("posteam")
    )


def get_completed_game_breakdown(
    game_id: str,
    plays: pl.DataFrame | None = None,
) -> pl.DataFrame:
    """Summarize the selected game's pass and run plays by both teams."""

    game = _resolve_plays(plays).filter(pl.col("game_id") == game_id)
    if game.is_empty():
        raise ValueError("No completed-game data found.")

    return (
        _aggregate_statistics(
            game,
            ["posteam", "defteam", "play_type"],
        )
        .rename({"total_plays": "plays"})
        .sort(["posteam", "play_type"])
    )


def get_league_averages(
    plays: pl.DataFrame | None = None,
    through_week: int | None = None,
) -> pl.DataFrame:
    """Return per-play league reference rates for the included dataset."""

    historical_plays = _limit_to_week(
        _resolve_plays(plays),
        through_week,
    )
    categories = [
        ("Overall", historical_plays),
        ("Passing", historical_plays.filter(pl.col("play_type") == "pass")),
        ("Rushing", historical_plays.filter(pl.col("play_type") == "run")),
    ]
    summaries = []
    for category, data in categories:
        summary = _aggregate_statistics(data, []).with_columns(
            pl.lit(category).alias("category")
        )
        summaries.append(summary)

    return pl.concat(summaries).select([
        "category",
        *TEAM_STAT_COLUMNS,
    ])


def get_sample_size_warnings(
    team_statistics: pl.DataFrame,
    team: str,
    minimum_plays: int = MIN_SAMPLE_PLAYS,
) -> list[str]:
    """Describe offense/defense samples below the configured play minimum."""

    if minimum_plays < 1:
        raise ValueError("Minimum sample size must be at least one play.")

    warnings = []
    for side in ("Offense", "Defense"):
        sample = team_statistics.filter(
            (pl.col("team") == team) & (pl.col("side") == side)
        )
        play_count = (
            int(sample["total_plays"][0])
            if not sample.is_empty()
            else 0
        )
        if play_count < minimum_plays:
            warnings.append(
                f"{side} sample: {play_count} plays; "
                f"fewer than the {minimum_plays}-play guideline."
            )
    return warnings


def _csv_with_season_metadata(
    statistics: pl.DataFrame,
    plays: pl.DataFrame,
) -> str:
    """Serialize a historical table with season and coverage metadata."""

    season = (
        int(plays["season"].max())
        if not plays.is_empty() and plays["season"].max() is not None
        else HISTORICAL_SEASON
    )
    latest_week = (
        int(plays["week"].max())
        if not plays.is_empty() and plays["week"].max() is not None
        else None
    )
    return statistics.with_columns([
        pl.lit(season).alias("season"),
        pl.lit(latest_week, dtype=pl.Int64).alias("latest_included_week"),
    ]).select([
        "season",
        "latest_included_week",
        *statistics.columns,
    ]).write_csv()


def get_historical_team_statistics_csv(
    plays: pl.DataFrame | None = None,
    through_week: int | None = None,
) -> str:
    """Export season-to-date offense and defense aggregates as CSV."""

    historical_plays = _limit_to_week(
        _resolve_plays(plays),
        through_week,
    )
    statistics = get_historical_team_statistics(historical_plays)
    return _csv_with_season_metadata(statistics, historical_plays)


def get_historical_passing_rushing_csv(
    plays: pl.DataFrame | None = None,
    through_week: int | None = None,
) -> str:
    """Export season-to-date passing/rushing splits as CSV."""

    historical_plays = _limit_to_week(
        _resolve_plays(plays),
        through_week,
    )
    statistics = get_historical_passing_rushing_splits(historical_plays)
    return _csv_with_season_metadata(statistics, historical_plays)


if __name__ == "__main__":
    historical_plays = load_historical_plays()
    print(get_historical_team_statistics(historical_plays))
