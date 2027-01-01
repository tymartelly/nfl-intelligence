
from pathlib import Path
from datetime import datetime, timezone
from io import StringIO
import hashlib
import json
import re

import requests
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
from nba_api.stats.static import teams

BASE = (
    "https://steezanomics.com"
    "/lab/nba/defense-vs-position/"
)

SEASON = "2026-27"

POSITIONS = {
    "PG": "point-guards",
    "SG": "shooting-guards",
    "SF": "small-forwards",
    "PF": "power-forwards",
    "C": "centers",
}

TARGETS = {
    "PTS": "pts",
    "AST": "ast",
    "REB": "reb",
    "PRA": "pra",
    "3PM": "fg3m",
    "STL": "stl",
    "BLK": "blk",
}

ROOT = Path("data/nba/defensive_matchups")

TEAM_NAMES = {
    team["full_name"]: (
        team["id"],
        team["abbreviation"]
    )
    for team in teams.get_teams()
}

TEAM_NAMES["LA Clippers"] = (
    1610612746, "LAC"
)

TEAM_NAMES["Los Angeles Clippers"] = (
    1610612746, "LAC"
)

EXPECTED_IDS = {
    team["id"] for team in teams.get_teams()
}


def identify_team(value):

    value = str(value)

    matches = {
        team_id
        for name, (team_id, abbreviation)
        in TEAM_NAMES.items()
        if name.lower() in value.lower()
    }

    if len(matches) != 1:

        raise ValueError(
            f"Unresolved team: {value!r}"
        )

    return matches.pop()


def clean_column(value):

    return re.sub(
        r"[^A-Z0-9+]",
        "",
        str(value).upper()
    )


def sha256(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def run():

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    output = ROOT / "snapshots" / stamp
    output.mkdir(parents=True, exist_ok=False)

    records = []
    manifests = []
    source_dates = set()

    session = requests.Session()

    for position, slug in POSITIONS.items():

        url = BASE + slug + "/"

        response = session.get(
            url, timeout=45
        )

        response.raise_for_status()

        if response.url.rstrip("/") != url.rstrip("/"):

            raise ValueError(
                "Unexpected source redirect."
            )

        raw = output / f"{position}.html"
        raw.write_bytes(response.content)

        soup = BeautifulSoup(
            response.text, "html.parser"
        )

        text = soup.get_text(" ", strip=True)

        assert (
            f"{SEASON} regular season" in text
        ), "Incorrect season."

        dates = set(re.findall(
            r"through\s+(\d{4}-\d{2}-\d{2})",
            text
        ))

        assert len(dates) == 1, (
            f"Unresolved source date: {dates}"
        )

        source_date = dates.pop()

        assert source_date >= "2026-10-01"
        assert source_date < "2027-07-01"

        source_dates.add(source_date)

        captions = [
            element.get_text(" ", strip=True)
            for element in soup.find_all("caption")
        ]

        assert any(
            "per game" in caption.lower()
            and SEASON in caption
            and "defense vs" in caption.lower()
            for caption in captions
        ), "Full-game table caption not verified."

        tables = pd.read_html(
            StringIO(response.text),
            displayed_only=False
        )

        candidates = []

        required = {
            "TEAM", "GP", *TARGETS.keys()
        }

        for table in tables:

            table.columns = [
                clean_column(c)
                for c in table.columns
            ]

            if required.issubset(table.columns):

                candidates.append(table)

        assert len(candidates) == 1

        table = candidates[0].copy()

        assert len(table) == 30

        table["team_id"] = table["TEAM"].map(
            identify_team
        )

        assert table["team_id"].is_unique

        assert set(
            table["team_id"]
        ) == EXPECTED_IDS

        for column in ["GP", *TARGETS.keys()]:

            table[column] = pd.to_numeric(
                table[column],
                errors="raise"
            )

            assert np.isfinite(
                table[column]
            ).all()

            assert table[column].ge(0).all()

        assert table["GP"].between(1, 82).all()

        assert (
            table["GP"] % 1 == 0
        ).all()

        pra_difference = (
            table["PRA"]
            - table["PTS"]
            - table["REB"]
            - table["AST"]
        ).abs()

        assert pra_difference.le(0.031).all(), (
            "PRA reconciliation failed."
        )

        table.to_csv(
            output / f"{position}.csv",
            index=False
        )

        for column, target in TARGETS.items():

            ranks = table[column].rank(
                ascending=False,
                method="min"
            )

            percentiles = (
                table[column].rank(
                    method="average"
                ) - 1
            ) / 29 * 100

            for i, row in table.iterrows():

                records.append({
                    "season": SEASON,
                    "through_date": source_date,
                    "opponent_id": int(
                        row["team_id"]
                    ),
                    "position": position,
                    "target": target,
                    "games": int(row["GP"]),
                    "allowance": float(row[column]),
                    "allowance_unit": "per game",
                    "dvp_rank": int(ranks.loc[i]),
                    "dvp_grade": float(
                        percentiles.loc[i]
                    ),
                    "source": "Steezanomics",
                    "source_url": url,
                })

        manifests.append({
            "position": position,
            "source_url": url,
            "through_date": source_date,
            "retrieved_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "html_sha256": sha256(raw),
            "csv_sha256": sha256(
                output / f"{position}.csv"
            ),
            "teams": 30,
        })

        print(
            f"PASS: {position} | 30 teams | "
            f"7 targets | Through {source_date}"
        )

    assert len(source_dates) == 1, (
        "Positional source dates differ."
    )

    result = pd.DataFrame(records)

    assert len(result) == 1050

    assert not result.duplicated([
        "opponent_id",
        "position",
        "target"
    ]).any()

    coverage = result.groupby([
        "position", "target"
    ]).size()

    assert len(coverage) == 35
    assert coverage.eq(30).all()

    assert result["dvp_rank"].between(
        1, 30
    ).all()

    assert result["dvp_grade"].between(
        0, 100
    ).all()

    data_file = output / "full_game_dvp.csv"

    result.to_csv(
        data_file, index=False
    )

    manifest = {
        "status": "FULL_GAME_DVP_COLLECTED",
        "season": SEASON,
        "through_date": source_dates.pop(),
        "source": "Steezanomics",
        "position_assignment":
            "ESPN depth charts with source fallbacks",
        "allowance_unit": "per game",
        "ranking_direction": "1 = most allowed",
        "rows": len(result),
        "team_position_combinations": 150,
        "targets": list(TARGETS.values()),
        "unsupported_targets": ["dd", "td"],
        "data_file": str(data_file.resolve()),
        "data_sha256": sha256(data_file),
        "positions": manifests,
        "independent_crosscheck_passed": False,
        "approved_for_dashboard": False,
    }

    manifest_file = output / "manifest.json"

    manifest_file.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8"
    )

    pointer = ROOT / "latest_candidate.json"

    temporary = pointer.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8"
    )

    temporary.replace(pointer)

    print("\n===== CHICAGO VS SMALL FORWARDS =====")

    print(result[
        result["opponent_id"].eq(1610612741)
        & result["position"].eq("SF")
    ][[
        "target", "allowance",
        "dvp_rank", "dvp_grade"
    ]].round(2).to_string(index=False))

    print("\n===== WASHINGTON VS CENTERS =====")

    print(result[
        result["opponent_id"].eq(1610612764)
        & result["position"].eq("C")
    ][[
        "target", "allowance",
        "dvp_rank", "dvp_grade"
    ]].round(2).to_string(index=False))

    print("\n===== COLLECTION COMPLETE =====")
    print("PASS: 150 team-position combinations.")
    print("PASS: 1,050 category-specific rankings.")
    print("PASS: Full-game positional allowances.")
    print("PASS: Rank 1 means most allowed.")
    print("PASS: Source files and hashes preserved.")
    print("PASS: Existing predictions unchanged.")
    print("Directory:", output)


if __name__ == "__main__":
    run()
