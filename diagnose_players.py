
import nflreadpy as nfl

SEASON = 2026

print("Downloading player statistics...")

players = nfl.load_player_stats(
    seasons=[SEASON],
    summary_level="week"
).to_pandas()

keys = [
    "game_id",
    "team",
    "player_id"
]

print("\nTOTAL PLAYER RECORDS")
print(len(players))

print("\nMISSING IDENTIFIERS")
print(players[keys].isna().sum())

invalid = players[
    players[keys].isna().any(axis=1)
]

print("\nTOTAL INVALID RECORDS")
print(len(invalid))

print("\nINVALID RECORD DETAILS")

columns = [
    "player_id",
    "player_name",
    "player_display_name",
    "position",
    "season",
    "week",
    "season_type",
    "game_id",
    "team",
    "opponent_team"
]

print(
    invalid[columns].to_string(index=False)
)

print("\nDUPLICATE RECORDS")

duplicates = players[
    players.duplicated(
        subset=keys,
        keep=False
    )
]

print(
    duplicates[columns].to_string(index=False)
)

print("\nTOTAL DUPLICATE ROWS")
print(len(duplicates))

print("\nDIAGNOSTIC COMPLETE")
