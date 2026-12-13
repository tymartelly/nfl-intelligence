
from team_stats import get_team_statistics


def get_defensive_statistics(season):

    stats = get_team_statistics(season)

    defense = stats[
        [
            "team",
            "games",
            "total_points_against",
            "points_allowed_per_game"
        ]
    ].copy()

    defense = defense.sort_values(
        ["points_allowed_per_game", "team"],
        ascending=[True, True]
    ).reset_index(drop=True)

    defense.insert(
        0,
        "rank",
        defense["points_allowed_per_game"]
        .rank(method="min")
        .astype(int)
    )

    return defense


if __name__ == "__main__":
    print(
        get_defensive_statistics(2026)
        .to_string(index=False)
    )
