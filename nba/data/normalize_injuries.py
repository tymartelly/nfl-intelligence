import json
import hashlib
import re
import unicodedata
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

import pandas as pd

from nba.config import NBA_DATA_DIR, NBA_SEASON


def normalize_name(value):
    text = unicodedata.normalize(
        "NFKD", str(value or "")
    )

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    return re.sub(
        r"[^a-z0-9]", "", text.lower()
    )


def espn_player_id(athlete):

    ids = set()

    if athlete.get("id"):
        ids.add(str(athlete["id"]))

    for link in athlete.get("links", []):

        match = re.search(
            r"/id/(\d+)(?:/|$)",
            link.get("href", "")
        )

        if match:
            ids.add(match.group(1))

    return next(iter(ids)) if len(ids) == 1 else None


def normalize_status(injury):

    structured = (
        injury.get("status") or ""
    ).lower()

    comment = (
        injury.get("shortComment") or ""
    ).lower()

    labels = set()

    for label in (
        "probable",
        "questionable",
        "doubtful",
        "available",
        "out",
    ):
        if any(
            phrase in comment
            for phrase in (
                f"upgraded to {label}",
                f"downgraded to {label}",
                f"listed as {label}",
            )
        ):
            labels.add(label)

    if len(labels) > 1:
        return "UNKNOWN", "MULTIPLE_COMMENT_STATUSES"

    reported = next(iter(labels), None)

    if structured == "out":

        if reported and reported != "out":
            return "UNKNOWN", "STATUS_CONFLICT"

        return "OUT", "SECONDARY_SOURCE_ONLY"

    if structured == "day-to-day":

        if reported:
            return (
                reported.upper(),
                "COMMENT_DERIVED_UNVERIFIED"
            )

        return "DAY_TO_DAY", "SECONDARY_SOURCE_ONLY"

    return "UNKNOWN", "UNRECOGNIZED_STATUS"


def main():

    root = NBA_DATA_DIR / "injuries"

    manifest_path = sorted(
        (root / "manifests").glob(
            "espn_injuries_*.json"
        ),
        reverse=True,
    )[0]

    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    raw = Path(manifest["path"]).read_bytes()

    if hashlib.sha256(raw).hexdigest() != manifest["sha256"]:
        raise RuntimeError("Fingerprint mismatch.")

    data = json.loads(raw)

    season = data.get("season", {})

    if (
        season.get("displayName") != NBA_SEASON
        or season.get("type") != 2
    ):
        raise RuntimeError("Invalid season scope.")

    registry_dir = sorted(
        path for path in
        (NBA_DATA_DIR / "registry").iterdir()
        if path.is_dir()
        and (path / "registry_report.json").exists()
    )[-1]

    registry = pd.read_csv(
        registry_dir / "player_registry.csv"
    )

    rosters = pd.read_csv(
        registry_dir / "roster_snapshot.csv"
    )

    if set(registry["SEASON"]) != {NBA_SEASON}:
        raise RuntimeError("Registry season mismatch.")

    rosters["NAME_KEY"] = rosters[
        "PLAYER_NAME"
    ].map(normalize_name)

    rosters["TEAM_ABBR"] = rosters[
        "SOURCE_DATASET"
    ].str.removeprefix("roster_")

    aliases = {
        "GS": "GSW",
        "NY": "NYK",
        "NO": "NOP",
        "SA": "SAS",
        "UTAH": "UTA",
        "WSH": "WAS",
        "PHO": "PHX",
        "BKN": "BKN",
    }

    rows = []

    for group in data.get("injuries", []):

        for injury in group.get("injuries", []):

            athlete = injury.get("athlete") or {}
            team = athlete.get("team") or {}
            details = injury.get("details") or {}

            name = athlete.get("displayName")
            team_abbr = team.get("abbreviation")

            team_abbr = aliases.get(
                team_abbr, team_abbr
            )

            candidates = rosters[
                (rosters["NAME_KEY"] == normalize_name(name))
                & (rosters["TEAM_ABBR"] == team_abbr)
            ]

            ids = candidates[
                "PLAYER_ID"
            ].dropna().unique()

            nba_id = (
                int(ids[0])
                if len(ids) == 1
                else None
            )

            match_status = (
                "EXACT_NAME_TEAM"
                if len(ids) == 1
                else "AMBIGUOUS"
                if len(ids) > 1
                else "UNMATCHED"
            )

            status, quality = normalize_status(injury)

            rows.append({
                "SEASON": NBA_SEASON,
                "NBA_PLAYER_ID": nba_id,
                "ESPN_PLAYER_ID": espn_player_id(athlete),
                "ESPN_INJURY_ID": injury.get("id"),
                "PLAYER_NAME": name,
                "TEAM_ABBR": team_abbr,
                "MATCH_STATUS": match_status,
                "SOURCE_STATUS": injury.get("status"),
                "NORMALIZED_STATUS": status,
                "STATUS_QUALITY": quality,
                "INJURY_TYPE": details.get("type"),
                "INJURY_LOCATION": details.get("location"),
                "EXPECTED_RETURN_DATE": details.get("returnDate"),
                "SOURCE_POSITION": (
                    athlete.get("position") or {}
                ).get("abbreviation"),
                "SOURCE_RECORD_DATE": injury.get("date"),
                "SOURCE_TIMESTAMP": data.get("timestamp"),
                "RETRIEVED_AT": manifest["retrieved_at"],
                "SHORT_COMMENT": injury.get("shortComment"),
                "SOURCE_SHA256": manifest["sha256"],
                "HISTORICAL_TRAINING_ELIGIBLE": False,
                "GAME_ID": None,
            })

    frame = pd.DataFrame(rows)

    frame["NBA_PLAYER_ID"] = frame[
        "NBA_PLAYER_ID"
    ].astype("Int64")

    output = root / "normalized"
    output.mkdir(parents=True, exist_ok=True)

    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    run_dir = output / run_id
    run_dir.mkdir(exist_ok=False)

    frame.to_csv(
        run_dir / "injuries.csv",
        index=False
    )

    unresolved = frame[
        (frame["MATCH_STATUS"] != "EXACT_NAME_TEAM")
        | (frame["STATUS_QUALITY"] == "STATUS_CONFLICT")
        | frame["ESPN_PLAYER_ID"].isna()
    ]

    unresolved.to_csv(
        run_dir / "manual_review.csv",
        index=False
    )

    report = {
        "season": NBA_SEASON,
        "source_manifest": str(manifest_path),
        "registry_directory": str(registry_dir),
        "injury_records": len(frame),
        "matched_nba_players": int(
            frame["NBA_PLAYER_ID"].notna().sum()
        ),
        "extracted_espn_ids": int(
            frame["ESPN_PLAYER_ID"].notna().sum()
        ),
        "identity_match_distribution": dict(
            Counter(frame["MATCH_STATUS"])
        ),
        "normalized_status_distribution": dict(
            Counter(frame["NORMALIZED_STATUS"])
        ),
        "status_quality_distribution": dict(
            Counter(frame["STATUS_QUALITY"])
        ),
        "manual_review_records": len(unresolved),
        "historical_training_eligible": 0,
    }

    (run_dir / "normalization_report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=2))

    print("\nMANUAL REVIEW")

    print(unresolved[[
        "PLAYER_NAME",
        "TEAM_ABBR",
        "MATCH_STATUS",
        "SOURCE_STATUS",
        "NORMALIZED_STATUS",
        "STATUS_QUALITY",
    ]].to_string(index=False))

    print("\nOutput directory:", run_dir)


if __name__ == "__main__":
    main()
