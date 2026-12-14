import polars as pl

from efficiency_provider import load_historical_plays


def get_completed_game_statistics(game_id: str) -> pl.DataFrame:
    """Summarize actual performance in a completed game."""

    plays = load_historical_plays()

    game = plays.filter(
        pl.col("game_id") == game_id
    )

    if game.is_empty():
        raise ValueError(
            "No completed-game data found."
        )

    return (
        game.group_by("posteam")
        .agg([
            pl.col("defteam").first().alias("defteam"),
            pl.len().alias("total_plays"),
            pl.col("yards_gained").sum().alias("total_yards"),
            pl.col("yards_gained").mean().round(2).alias("yards_per_play"),
            pl.col("epa").sum().round(3).alias("total_epa"),
            pl.col("epa").mean().round(3).alias("epa_per_play"),
            (
                pl.col("success")
                .filter(pl.col("success").is_in([0.0, 1.0]))
                .mean()
                * 100
            ).round(2).alias("success_rate"),
        ])
        .sort("posteam")
    )

def get_completed_game_breakdown(
    game_id: str
) -> pl.DataFrame:
    """Summarize recorded passing and rushing plays."""

    plays = load_historical_plays()

    game = plays.filter(
        pl.col("game_id") == game_id
    )

    if game.is_empty():
        raise ValueError(
            "No completed-game data found."
        )

    return (
        game.group_by([
            "posteam",
            "defteam",
            "play_type"
        ])
        .agg([
            pl.len().alias("plays"),

            pl.col("yards_gained")
            .sum()
            .alias("total_yards"),

            pl.col("yards_gained")
            .mean()
            .round(2)
            .alias("yards_per_play"),

            pl.col("epa")
            .sum()
            .round(3)
            .alias("total_epa"),

            pl.col("epa")
            .mean()
            .round(3)
            .alias("epa_per_play"),

            (
                pl.col("success")
                .filter(pl.col("success").is_in([0.0, 1.0]))
                .mean()
                * 100
            )
            .round(2)
            .alias("success_rate"),
        ])
        .sort(["posteam", "play_type"])
    )
def get_league_averages() -> pl.DataFrame:
    """Calculate descriptive averages across completed games."""

    plays = load_historical_plays()

    def summarize(data, category):
        return data.select([
            pl.lit(category).alias("category"),

            pl.len().alias("total_plays"),

            pl.col("game_id")
            .n_unique()
            .alias("games"),

            pl.col("yards_gained")
            .mean()
            .round(3)
            .alias("yards_per_play"),

            pl.col("epa")
            .mean()
            .round(4)
            .alias("epa_per_play"),

            (
                pl.col("success")
                .filter(pl.col("success").is_in([0.0, 1.0]))
                .mean()
                * 100
            )
            .round(2)
            .alias("success_rate"),
        ])

    overall = summarize(plays, "Overall")

    passing = summarize(
        plays.filter(pl.col("play_type") == "pass"),
        "Passing"
    )

    rushing = summarize(
        plays.filter(pl.col("play_type") == "run"),
        "Rushing"
    )

    return pl.concat([
        overall,
        passing,
        rushing
    ])
if __name__ == "__main__":
    plays = load_historical_plays()

    game_id = plays["game_id"].unique().sort()[0]

    print(f"Completed game: {game_id}")
    print(get_completed_game_statistics(game_id))