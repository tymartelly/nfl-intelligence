
import nflreadpy as nfl

from database import (
    initialize_database,
    save_table,
    database_status
)

SEASONS = list(range(2016, 2027))


def sync_players():

    initialize_database()

    print("Downloading NFL player statistics...")

    players = nfl.load_player_stats(
        seasons=SEASONS,
        summary_level="week"
    ).to_pandas()

    if players.empty:
        raise ValueError("Player statistics dataset is empty.")

    print(f"Player statistics records: {len(players):,}")

    save_table("player_stats", players)

    print("\nAvailable player statistics:")

    for column in players.columns:
        print(f" - {column}")

    print("\nPlayer statistics synchronization complete!")

    print("\nDatabase Registry:")

    print(
        database_status().to_string(index=False)
    )


if __name__ == "__main__":
    sync_players()
