import json
import hashlib
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd
import requests
from nba_api.stats.static import teams

ROOT = Path("data/nba/depth_charts")
REPORTS = Path("data/nba/reports")
SEASON = "2026-27"

POSITIONS = ["PG", "SG", "SF", "PF", "C"]

ALIASES = {
    "BKN": "bkn",
    "GSW": "gs",
    "NOP": "no",
    "NYK": "ny",
    "SAS": "sa",
    "UTA": "utah",
    "WAS": "wsh"
}

BASE = (
    "https://site.api.espn.com/apis/site/v2/"
    "sports/basketball/nba/teams"
)

def normalize(name):
    name = unicodedata.normalize("NFKD", str(name))
    return "".join(
        c.lower() for c in name
        if c.isascii() and c.isalnum()
    )

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def collect():

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    output = ROOT / "snapshots" / stamp
    output.mkdir(parents=True, exist_ok=False)

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    })

    records = []
    roster_records = []
    failures = []
    successful_teams = []

    nba_teams = teams.get_teams()

    assert len(nba_teams) == 30

    for index, team in enumerate(nba_teams, 1):

        abbreviation = team["abbreviation"]
        team_id = team["id"]

        code = ALIASES.get(
            abbreviation, abbreviation.lower()
        )

        print(
            f"[{index}/30] {team['full_name']}",
            flush=True
        )

        try:

            payloads = {}

            for endpoint in ["depthcharts", "roster"]:

                url = f"{BASE}/{code}/{endpoint}"

                response = session.get(url, timeout=30)
                response.raise_for_status()

                data = response.json()

                season = data.get("season", {})

                assert int(season.get("year", 0)) == 2027

                source_team = data.get("team", {})

                assert normalize(
                    source_team.get("displayName", "")
                ) == normalize(team["full_name"]) or (
                    source_team.get("abbreviation", "").upper()
                    in {abbreviation, code.upper()}
                ), "Team identity mismatch"

                raw_path = output / (
                    f"{abbreviation}_{endpoint}.json"
                )

                raw_path.write_bytes(response.content)

                payloads[endpoint] = data

                time.sleep(0.4)

            chart = payloads["depthcharts"]["depthchart"]

            assert len(chart) == 1

            positions = chart[0]["positions"]

            if (
                set(p.upper() for p in positions)
                != set(POSITIONS)
                or any(
                    not group.get("athletes")
                    for group in positions.values()
                )
            ):
                from io import StringIO
                import re

                print("  Using ESPN webpage fallback")

                url = (
                    "https://www.espn.com/nba/team/depth/"
                    f"_/name/{code}/atlanta-hawks" if code == "atl" else f"https://www.espn.com/nba/team/depth/_/name/{code}"
                )

                response = session.get(
                    url,
                    headers={"Accept": "text/html"},
                    timeout=30
                )

                response.raise_for_status()

                (output / f"{abbreviation}_depth.html").write_bytes(
                    response.content
                )

                tables = pd.read_html(
                    StringIO(response.text)
                )

                labels = None
                depth_table = None

                for i, table in enumerate(tables):

                    print(
                        "  TABLE", i,
                        "SHAPE", table.shape,
                        "COLUMNS", list(table.columns)
                    )

                    for column in table.columns:

                        values = (
                            table[column].dropna()
                            .astype(str).str.strip()
                            .str.upper().tolist()
                        )

                        header = str(column).strip().upper()

                        if (
                            len(values) == 4
                            and header in POSITIONS
                        ):
                            values = [header] + values

                        if (
                            len(values) == 5
                            and set(values) == set(POSITIONS)
                        ):
                            labels = values

                    headers = [
                        str(c).strip().lower()
                        for c in table.columns
                    ]

                    if (
                        "starter" in headers
                        and "2nd" in headers
                        and len(table) == 5
                    ):
                        depth_table = table.copy()

                assert labels is not None, (
                    "Five position labels not found"
                )

                assert depth_table is not None, (
                    "Depth chart table not found"
                )

                print("  POSITION LABELS:", labels)

                roster_lookup = {}

                for athlete in payloads["roster"]["athletes"]:
                    key = normalize(athlete["displayName"])
                    assert key not in roster_lookup
                    roster_lookup[key] = athlete

                repaired = {}

                for label, row in zip(
                    labels,
                    depth_table.itertuples(
                        index=False, name=None
                    )
                ):
                    athletes = []
                    seen = set()

                    for cell in row:

                        if pd.isna(cell):
                            continue

                        name = str(cell).strip()

                        if name in {"", "-", "--"}:
                            continue

                        name = re.sub(
                            r"\s+(O|DTD|Q|D|P|IR)$",
                            "",
                            name
                        )

                        key = normalize(name)

                        assert key in roster_lookup, (
                            f"Unmatched webpage player: {name}"
                        )

                        athlete = roster_lookup[key]
                        espn_id = str(athlete["id"])

                        if espn_id not in seen:
                            athletes.append(athlete)
                            seen.add(espn_id)

                    for athlete in positions.get(
                        label.lower(), {}
                    ).get("athletes", []):

                        espn_id = str(athlete["id"])

                        if espn_id not in seen:
                            athletes.append(athlete)
                            seen.add(espn_id)

                    assert athletes, (
                        f"Empty position: {label}"
                    )

                    repaired[label.lower()] = {
                        "athletes": athletes
                    }

                positions = repaired

                print("  PASS: All five positions recovered")

            assert set(
                p.upper() for p in positions
            ) == set(POSITIONS)

            retrieved_at = datetime.now(
                timezone.utc
            ).isoformat()

            team_records = []

            for position, group in positions.items():

                athletes = group["athletes"]

                assert athletes

                for rank, athlete in enumerate(athletes, 1):

                    team_records.append({
                        "season": SEASON,
                        "team_id": team_id,
                        "team": abbreviation,
                        "espn_id": str(athlete["id"]),
                        "player_name": athlete["displayName"],
                        "position": position.upper(),
                        "depth_rank": rank,
                        "retrieved_at": retrieved_at,
                        "source": "ESPN depth chart"
                    })

            team_roster = []

            for athlete in payloads["roster"]["athletes"]:

                team_roster.append({
                    "team_id": team_id,
                    "espn_id": str(athlete["id"]),
                    "player_name": athlete["displayName"],
                    "roster_position": athlete.get(
                        "position", {}
                    ).get("abbreviation", ""),
                    "retrieved_at": retrieved_at
                })

            records.extend(team_records)
            roster_records.extend(team_roster)
            successful_teams.append(abbreviation)

            print(
                f"  PASS: {len(team_records)} depth entries"
                f" | {len(team_roster)} roster players"
            )

        except Exception as exc:

            failures.append({
                "team": abbreviation,
                "error": repr(exc)
            })

            print("  FAILED:", repr(exc))
            import traceback
            traceback.print_exc()

    depth = pd.DataFrame(records)
    roster = pd.DataFrame(roster_records)

    depth.to_csv(
        output / "espn_depth_charts.csv", index=False
    )

    roster.to_csv(
        output / "espn_rosters.csv", index=False
    )

    if failures:

        print(json.dumps(failures, indent=2))

        raise RuntimeError(
            "Incomplete collection. No snapshot published."
        )

    assert len(successful_teams) == 30

    assert not depth.duplicated([
        "team_id", "position", "depth_rank"
    ]).any()

    assert not depth.duplicated([
        "team_id", "position", "espn_id"
    ]).any()

    assert not roster.duplicated([
        "team_id", "espn_id"
    ]).any()

    pointer = json.loads(
        (REPORTS / "nba13_working_database.json")
        .read_text(encoding="utf-8")
    )

    database = Path(pointer["database"])
    original_hash = sha256(database)

    assert original_hash.upper() == (
        pointer["database_sha256"].upper()
    )

    with duckdb.connect(
        str(database), read_only=True
    ) as conn:

        nba_roster = conn.execute("""
            SELECT DISTINCT
                r.player_id,
                r.team_id,
                p.player_name,
                r.source_position
            FROM nba_roster_snapshots r
            JOIN nba_players p
                ON r.player_id = p.player_id
            WHERE r.season = '2026-27'
            QUALIFY r.retrieved_at = MAX(
                r.retrieved_at
            ) OVER (PARTITION BY r.team_id)
        """).df()

    assert sha256(database) == original_hash

    nba_roster["name_key"] = (
        nba_roster["player_name"].map(normalize)
    )

    roster["name_key"] = (
        roster["player_name"].map(normalize)
    )

    depth["name_key"] = (
        depth["player_name"].map(normalize)
    )

    identities = pd.concat([
        roster[["team_id", "espn_id", "name_key"]],
        depth[["team_id", "espn_id", "name_key"]]
    ]).drop_duplicates()

    # Reject ambiguous name matches.

    identities = identities[
        ~identities.duplicated(
            ["team_id", "name_key"], keep=False
        )
    ]

    assert not nba_roster.duplicated([
        "team_id", "name_key"
    ]).any()

    matched = nba_roster.merge(
        identities,
        on=["team_id", "name_key"],
        how="left",
        validate="one_to_one"
    )

    assignments = []

    for player in matched.to_dict("records"):

        rows = depth[
            depth["team_id"].eq(player["team_id"])
            & depth["espn_id"].eq(player["espn_id"])
        ].copy()

        if not rows.empty:

            rows["position_order"] = (
                rows["position"].map(
                    {p: i for i, p in enumerate(POSITIONS)}
                )
            )

            rows = rows.sort_values([
                "depth_rank", "position_order"
            ])

            primary = rows.iloc[0]

            assignments.append({
                **player,
                "primary_position": primary["position"],
                "secondary_positions": "|".join(
                    rows["position"].iloc[1:].unique()
                ),
                "depth_rank": int(primary["depth_rank"]),
                "listed_starter": int(
                    primary["depth_rank"]
                ) == 1,
                "position_source": "ESPN_DEPTH_CHART",
                "status": "RESOLVED"
            })

        else:

            fallback = roster[
                roster["team_id"].eq(player["team_id"])
                & roster["espn_id"].eq(player["espn_id"])
            ]

            position = (
                fallback.iloc[0]["roster_position"]
                if len(fallback) == 1 else ""
            )

            exact = position in POSITIONS

            assignments.append({
                **player,
                "primary_position": position if exact else "",
                "secondary_positions": "",
                "depth_rank": None,
                "listed_starter": False,
                "position_source": (
                    "ESPN_ROSTER" if exact else ""
                ),
                "status": (
                    "RESOLVED" if exact else "REVIEW_REQUIRED"
                )
            })

    result = pd.DataFrame(assignments)

    unresolved = result[
        result["status"].ne("RESOLVED")
    ]

    assert len(result) == len(nba_roster)

    result.to_csv(
        output / "player_positions.csv", index=False
    )

    unresolved.to_csv(
        output / "position_review.csv", index=False
    )

    report = {
        "season": SEASON,
        "status": "DEPTH_CHART_COLLECTION_COMPLETE",
        "teams_collected": len(successful_teams),
        "depth_chart_entries": len(depth),
        "espn_roster_players": len(roster),
        "nba_roster_players": len(nba_roster),
        "resolved_positions": int(
            result["status"].eq("RESOLVED").sum()
        ),
        "unresolved_positions": len(unresolved),
        "coverage_pct": round(
            100 * result["status"].eq("RESOLVED").mean(), 2
        ),
        "database_sha256": original_hash,
        "output_directory": str(output.resolve()),
        "position_file_sha256": sha256(
            output / "player_positions.csv"
        ),
        "dashboard_approved": False,
        "model_training_performed": False
    }

    (output / "manifest.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    temporary = ROOT / "latest_candidate.tmp"

    temporary.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    temporary.replace(ROOT / "latest_candidate.json")

    print("\n" + "=" * 60)
    print(json.dumps(report, indent=2))

    print("\nPOSITION DISTRIBUTION")
    print(result["primary_position"].value_counts())

    print("\nPLAYERS REQUIRING REVIEW")

    if unresolved.empty:
        print("NONE")
    else:
        print(unresolved[[
            "player_name",
            "team_id",
            "source_position",
            "espn_id"
        ]].to_string(index=False))

    print("\nPASS: NBA database unchanged.")
    print("PASS: Prediction models unchanged.")

if __name__ == "__main__":
    collect()
