"""Bulk stadium geographic verification using OpenStreetMap."""

import argparse
import json
import math

from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pandas as pd


METADATA_PATH = Path("config/stadium_metadata.csv")
REPORT_PATH = Path("config/stadium_verification_report.csv")

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

SEARCH_RADIUS_M = 750
MATCH_DISTANCE_M = 250


def distance_m(lat1, lon1, lat2, lon2):
    """Calculate geographic distance in meters."""

    radius = 6371000

    p1 = math.radians(lat1)
    p2 = math.radians(lat2)

    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)

    a = (
        math.sin(dp / 2) ** 2
        + math.cos(p1)
        * math.cos(p2)
        * math.sin(dl / 2) ** 2
    )

    return radius * 2 * math.asin(
        math.sqrt(min(1.0, a))
    )


def validate_timezone(name):
    try:
        ZoneInfo(str(name))
        return "valid_identifier"

    except (ZoneInfoNotFoundError, ValueError):
        return "unresolved_identifier"


def load_venues():
    metadata = pd.read_csv(METADATA_PATH)

    if metadata["venue_key"].duplicated().any():
        raise ValueError("Duplicate venue keys")

    for column in ["latitude", "longitude"]:
        metadata[column] = pd.to_numeric(
            metadata[column], errors="raise"
        )

    if not metadata["latitude"].between(-90, 90).all():
        raise ValueError("Invalid latitude")

    if not metadata["longitude"].between(-180, 180).all():
        raise ValueError("Invalid longitude")

    venues = []

    for venue_id, group in metadata.groupby(
        "physical_venue_id"
    ):
        coordinates = group[
            ["latitude", "longitude"]
        ].drop_duplicates()

        if len(coordinates) != 1:
            raise ValueError(
                f"Inconsistent coordinates: {venue_id}"
            )

        row = group.iloc[0].to_dict()

        row["stadium_aliases"] = " | ".join(
            sorted(group["stadium"].unique())
        )

        row["registry_records"] = len(group)

        venues.append(row)

    return pd.DataFrame(venues)


def build_overpass_query(venues):
    statements = []

    for _, venue in venues.iterrows():
        lat = float(venue["latitude"])
        lon = float(venue["longitude"])

        statements.append(
            f'nwr(around:{SEARCH_RADIUS_M},{lat},{lon})'
            '["leisure"="stadium"];'
        )

    return (
        "[out:json][timeout:90];\n(\n"
        + "\n".join(statements)
        + "\n);\nout center;"
    )


def fetch_osm_stadiums(query, allow_network=False):
    if not allow_network:
        raise PermissionError("Network access disabled")

    request = Request(
        OVERPASS_URL,
        data=urlencode({"data": query}).encode(),
        headers={
            "User-Agent": "NFL-Intelligence/1.0",
            "Content-Type":
                "application/x-www-form-urlencoded",
        },
    )

    with urlopen(request, timeout=120) as response:
        payload = json.loads(response.read())

    if payload.get("remark"):
        raise RuntimeError(payload["remark"])

    return payload["elements"]


def build_verification_report(venues, elements):
    records = []

    for _, venue in venues.iterrows():
        candidates = []

        for element in elements:
            center = element.get("center", element)

            lat = center.get("lat")
            lon = center.get("lon")

            if lat is None or lon is None:
                continue

            distance = distance_m(
                float(venue["latitude"]),
                float(venue["longitude"]),
                lat,
                lon,
            )

            if distance <= SEARCH_RADIUS_M:
                candidates.append(
                    (distance, element, lat, lon)
                )

        candidates.sort(key=lambda x: x[0])

        record = {
            "physical_venue_id":
                venue["physical_venue_id"],
            "stadium_aliases":
                venue["stadium_aliases"],
            "registry_records":
                venue["registry_records"],
            "registry_latitude": venue["latitude"],
            "registry_longitude": venue["longitude"],
            "timezone": venue["timezone"],
            "timezone_check":
                validate_timezone(venue["timezone"]),
            "field_exposure": venue["field_exposure"],
            "candidate_count": len(candidates),
            "coordinate_status": "no_match",
            "osm_name": None,
            "osm_latitude": None,
            "osm_longitude": None,
            "distance_m": None,
            "osm_source": None,
            "osm_candidate_details": None,
            "checked_at_utc":
                datetime.now(timezone.utc).isoformat(),
            "manual_review_required": True,
        }

        if candidates:
            distance, element, lat, lon = candidates[0]

            record.update({
                "osm_name":
                    element.get("tags", {}).get("name"),
                "osm_latitude": lat,
                "osm_longitude": lon,
                "distance_m": round(distance, 2),
                "osm_source": (
                    "https://www.openstreetmap.org/"
                    f"{element['type']}/{element['id']}"
                ),
                "coordinate_status": (
                    "nearby_candidate"
                    if distance <= MATCH_DISTANCE_M
                    else "distance_review_required"
                ),
                "osm_candidate_details": json.dumps([
                    {
                        "name": item.get("tags", {}).get("name"),
                        "distance_m": round(dist, 2),
                        "source": (
                            "https://www.openstreetmap.org/"
                            f"{item['type']}/{item['id']}"
                        ),
                    }
                    for dist, item, _, _ in candidates
                ]),
            })

        records.append(record)

    return pd.DataFrame(records)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--allow-network",
        action="store_true",
    )

    args = parser.parse_args()

    venues = load_venues()
    query = build_overpass_query(venues)

    print("STADIUM VERIFICATION")
    print("Physical venues:", len(venues))
    print("Search radius:", SEARCH_RADIUS_M, "meters")
    print("Network enabled:", args.allow_network)

    if not args.allow_network:
        print("\nDry run complete.")
        print("No network requests made.")
        return

    elements = fetch_osm_stadiums(
        query,
        allow_network=True,
    )

    report = build_verification_report(
        venues,
        elements,
    )

    report.to_csv(REPORT_PATH, index=False)

    print("\nCOORDINATE REVIEW")
    print(
        report["coordinate_status"]
        .value_counts(dropna=False)
    )

    print("\nTIMEZONE REVIEW")
    print(
        report["timezone_check"]
        .value_counts(dropna=False)
    )

    print("\nOSM objects returned:", len(elements))
    print("Report saved:", REPORT_PATH)
    print("Original stadium metadata unchanged.")


if __name__ == "__main__":
    main()