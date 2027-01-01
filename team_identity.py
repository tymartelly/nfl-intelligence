
import pandas as pd


TEAM_IDENTITY_VERSION = "1.1.0"

TEAM_ALIASES = {
    "SD": "LAC",
    "OAK": "LV",
    "STL": "LA",
    "LAR": "LA",
    "WSH": "WAS",
    "JAC": "JAX",
}


def normalize_team(team):
    """Normalize historical franchise abbreviations."""

    if team is None or pd.isna(team):
        return None

    team = str(team).strip().upper()

    if not team:
        return None

    return TEAM_ALIASES.get(team, team)


def normalize_team_columns(
    frame,
    columns=("team", "opponent_team"),
):
    """Add normalized franchise identifiers."""

    frame = frame.copy()

    for column in columns:

        if column in frame.columns:

            frame[f"{column}_normalized"] = (
                frame[column].map(normalize_team)
            )

    return frame


def same_franchise(team_a, team_b):
    """Determine whether two codes identify one franchise."""

    first = normalize_team(team_a)
    second = normalize_team(team_b)

    return (
        first is not None
        and second is not None
        and first == second
    )


def normalized_team_sql(column):
    """Apply the canonical franchise mapping in DuckDB."""

    expression = (
        f"NULLIF(UPPER(TRIM(CAST({column} AS VARCHAR))), '')"
    )

    cases = " ".join(
        f"WHEN '{old}' THEN '{new}'"
        for old, new in TEAM_ALIASES.items()
    )

    return (
        f"CASE {expression} "
        f"{cases} "
        f"ELSE {expression} END"
    )
