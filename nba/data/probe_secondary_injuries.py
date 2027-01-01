import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import requests

from nba.config import NBA_SEASON, NBA_DATA_DIR

ROOT = NBA_DATA_DIR / "injuries"

SOURCES = {
    "espn_injuries_page":
        "https://www.espn.com/nba/injuries",

    "espn_injuries_api":
        "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries",

    "nba_official_home":
        "https://official.nba.com/",
}


def main():
    (ROOT / "raw").mkdir(parents=True, exist_ok=True)
    (ROOT / "reports").mkdir(parents=True, exist_ok=True)
    (ROOT / "manifests").mkdir(parents=True, exist_ok=True)

    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    results = []

    for name, url in SOURCES.items():
        record = {
            "source": name,
            "url": url,
            "season_scope": "UNVERIFIED",
            "requested_season": NBA_SEASON,
            "retrieved_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

        try:
            response = requests.get(
                url,
                timeout=30,
            )

            record["http_status"] = (
                response.status_code
            )

            record["final_url"] = response.url

            response.raise_for_status()

            content_type = response.headers.get(
                "Content-Type", ""
            )

            record["content_type"] = content_type

            extension = (
                "json"
                if "json" in content_type
                else "html"
            )

            path = (
                ROOT / "raw"
                / f"{name}_{run_id}.{extension}"
            )

            path.write_bytes(response.content)

            record["path"] = str(path)
            record["bytes"] = len(response.content)

            record["sha256"] = hashlib.sha256(
                response.content
            ).hexdigest()

            if extension == "json":
                data = response.json()

                if isinstance(data, dict):
                    record["top_level_keys"] = list(data)

                    if isinstance(data.get("injuries"), list):
                        record["injury_groups"] = len(
                            data["injuries"]
                        )

            record["status"] = "ACCESSIBLE"

        except Exception as exc:
            record["status"] = "FAIL"
            record["error"] = str(exc)

        results.append(record)

        print(json.dumps(record, indent=2))

    path = (
        ROOT / "reports"
        / f"secondary_probe_{run_id}.json"
    )

    path.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    print("\nReport:", path)


if __name__ == "__main__":
    main()
