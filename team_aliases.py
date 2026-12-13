
TEAM_ALIASES = {
    "SD": "LAC",
    "OAK": "LV",
    "STL": "LA",
    "LAR": "LA",
    "WSH": "WAS"
}


def normalize_team(team):

    if team is None:
        return None

    return TEAM_ALIASES.get(team, team)


def normalized_team_sql(column):

    cases = " ".join(
        f"WHEN '{old}' THEN '{new}'"
        for old, new in TEAM_ALIASES.items()
    )

    return (
        f"CASE {column} "
        f"{cases} "
        f"ELSE {column} END"
    )


if __name__ == "__main__":

    print("NFL FRANCHISE ALIASES")

    for old, new in TEAM_ALIASES.items():
        print(f"{old} -> {new}")
