
"""Local NFL stadium inventory and roof classification."""

from pathlib import Path

import duckdb
import pandas as pd


DEFAULT_DB_PATH = Path("data/nfl_intelligence.duckdb")

ROOF_EXPOSURE = {
    "outdoors": "exposed",
    "open": "exposed",
    "dome": "sheltered",
    "closed": "sheltered",
}


def classify_roof(roof: str | None) -> str:
    """Classify weather exposure without guessing missing values."""

    if roof is None or pd.isna(roof):
        return "unknown"

    return ROOF_EXPOSURE.get(
        str(roof).strip().lower(),
        "unknown",
    )


def load_stadium_inventory(
    database_path: str | Path = DEFAULT_DB_PATH,
) -> pd.DataFrame:
    """Read historical stadium records from the local database."""

    con = duckdb.connect(
        str(database_path),
        read_only=True,
    )

    try:
        inventory = con.execute("""
            SELECT
                stadium_id,
                stadium,
                MIN(season) AS first_season,
                MAX(season) AS latest_season,
                COUNT(*) AS scheduled_games,
                STRING_AGG(
                    DISTINCT NULLIF(TRIM(roof), ''),
                    ', '
                ) AS recorded_roof_types,
                STRING_AGG(
                    DISTINCT NULLIF(TRIM(surface), ''),
                    ', '
                ) AS recorded_surface_types
            FROM schedules
            GROUP BY stadium_id, stadium
            ORDER BY stadium_id, first_season, stadium
        """).df()

    finally:
        con.close()

    inventory["venue_key"] = (
        inventory["stadium_id"].astype("string")
        + "|"
        + inventory["stadium"].astype("string")
    )

    inventory["latitude"] = pd.NA
    inventory["longitude"] = pd.NA
    inventory["timezone"] = pd.NA
    inventory["verified_roof_type"] = pd.NA
    inventory["physical_venue_id"] = pd.NA
    inventory["verification_source"] = pd.NA
    inventory["verification_status"] = "unverified"

    return inventory


if __name__ == "__main__":
    inventory = load_stadium_inventory()

    print("NFL STADIUM INVENTORY")
    print(inventory.to_string(index=False))

    print("\nINVENTORY SUMMARY")
    print(f"Venue records: {len(inventory)}")
    print(
        "Unique stadium identifiers:",
        inventory["stadium_id"].nunique(),
    )
    print(
        "Unique venue keys:",
        inventory["venue_key"].nunique(),
    )
    print(
        "Unverified venues:",
        (
            inventory["verification_status"]
            == "unverified"
        ).sum(),
    )
METADATA_PATH = Path("config/stadium_metadata.csv")


def load_stadium_metadata(
    path: str | Path = METADATA_PATH,
) -> pd.DataFrame:
    """Load persistent stadium metadata."""

    metadata = pd.read_csv(path, dtype="string")

    if metadata["venue_key"].isna().any():
        raise ValueError("Missing venue keys")

    if metadata["venue_key"].duplicated().any():
        raise ValueError("Duplicate venue keys")

    for column in ["latitude", "longitude"]:
        metadata[column] = pd.to_numeric(
            metadata[column],
            errors="coerce",
        )

    invalid = (
        ~metadata["latitude"].between(-90, 90)
        | ~metadata["longitude"].between(-180, 180)
    )

    metadata["coordinates_valid"] = ~invalid

    metadata["weather_ready"] = (
        metadata["coordinates_valid"]
        & metadata["timezone"].notna()
        & metadata["physical_venue_id"].notna()
        & metadata["verified_roof_type"].isin(
            [
                "outdoor",
                "fixed",
                "retractable",
                "partially_covered",
            ]
        )
        & metadata["verification_status"].eq("verified")
    )

    return metadata


def resolve_stadium(
    stadium_id: str,
    stadium_name: str,
    metadata: pd.DataFrame | None = None,
) -> dict | None:
    """Resolve a game to its exact stadium record."""

    if metadata is None:
        metadata = load_stadium_metadata()

    venue_key = f"{stadium_id}|{stadium_name}"

    matches = metadata.loc[
        metadata["venue_key"] == venue_key
    ]

    if len(matches) != 1:
        return None

    return matches.iloc[0].to_dict()


def resolve_weather_exposure(
    roof_type: str | None,
    game_roof: str | None = None,
) -> str:
    """Resolve provisional field exposure."""

    if roof_type is None or pd.isna(roof_type):
        return "unknown"

    roof_type = str(roof_type).strip().lower()

    if roof_type == "outdoor":
        return "exposed"

    if roof_type == "fixed":
        return "sheltered"

    if roof_type == "retractable":
        if game_roof is None or pd.isna(game_roof):
            return "unknown"

        game_roof = str(game_roof).strip().lower()

        if game_roof == "open":
            return "exposed"

        if game_roof == "closed":
            return "sheltered"

        return "unknown"

    if roof_type == "partially_covered":
        return "modified"

    return "unknown"
def resolve_field_exposure(
    field_exposure: str | None,
    game_roof: str | None = None,
) -> str:
    """Resolve actual playing-field weather exposure."""

    if field_exposure is None or pd.isna(field_exposure):
        return "unknown"

    exposure = str(field_exposure).strip().lower()

    if exposure in {"exposed", "sheltered", "modified"}:
        return exposure

    if exposure == "conditional":
        if game_roof is None or pd.isna(game_roof):
            return "unknown"

        roof = str(game_roof).strip().lower()

        if roof == "open":
            return "exposed"

        if roof == "closed":
            return "sheltered"

    return "unknown"
RESEARCH_METADATA_PATH = Path(
    "config/stadium_metadata_research.csv"
)


def load_research_stadium_metadata(
    path=RESEARCH_METADATA_PATH,
):
    metadata = load_stadium_metadata(path)

    metadata["research_ready"] = (
        metadata["research_ready"]
        .astype("string")
        .str.strip()
        .str.lower()
        .eq("true")
        .fillna(False)
    )

    metadata["research_ready"] = (
        metadata["research_ready"]
        & metadata["coordinates_valid"].fillna(False)
        & metadata["timezone_check"].eq("valid_identifier")
        & metadata["physical_venue_id"].notna()
        & metadata["field_exposure"].eq("exposed")
    ).fillna(False)

    metadata["weather_ready"] = metadata["research_ready"]

    return metadata