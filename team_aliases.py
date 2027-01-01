"""Compatibility interface for canonical franchise identity."""

from team_identity import (
    TEAM_ALIASES,
    normalize_team,
    normalized_team_sql,
)


if __name__ == "__main__":

    print("NFL FRANCHISE ALIASES")

    for old, new in TEAM_ALIASES.items():

        print(f"{old} -> {new}")
